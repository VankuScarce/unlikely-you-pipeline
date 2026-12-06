"""2.5D camera for painted frames: depth parallax (dolly / truck / crane / orbit),
depth-of-field with rack focus, floating dust motes lit by the frame, grain + vignette.

A shot = painted image + depth (disparity 0 far .. 1 near) + camera keyframes.
Camera params (all interpolated with ease):
  z    : zoom of the whole frame (1 = fit)
  tx,ty: truck/crane in px at 1080p; near layers move by tx*(d-d0)*par
  dolly: forward move, near layers scale more: scale = z*(1 + dolly*(d-d0))
  rot  : roll in degrees
  f    : focus disparity (0..1), a: aperture (max blur px for |d-f|=1)
  cx,cy: framing centre in source (0..1)
"""
import numpy as np, cv2, math, os
W, H = 1920, 1080
_cache = {}

def ease(t):
    t = min(max(t, 0.0), 1.0); return t*t*(3-2*t)

def load(path, dpath=None, gamma=0.75):
    key = (path, dpath)
    if key in _cache: return _cache[key]
    im = cv2.imread(path, cv2.IMREAD_COLOR).astype(np.float32)/255
    dpath = dpath or path.replace('.png', '_depth.png')
    d = cv2.imread(dpath, -1).astype(np.float32)/65535
    # work at 1.25x 1080p so zoom/dolly stay sharp
    sw = int(W*1.25); sh = int(sw*im.shape[0]/im.shape[1])
    if sh < int(H*1.25): sh = int(H*1.25); sw = int(sh*im.shape[1]/im.shape[0])
    im = cv2.resize(im, (sw, sh), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(im, (0, 0), 1.2); im = np.clip(im + 0.6*(im-bl), 0, 1)   # gentle unsharp after upscale
    d = cv2.resize(d, (sw, sh), interpolation=cv2.INTER_CUBIC)
    d = np.clip(d, 0, 1)**gamma
    d = cv2.dilate(d, np.ones((5, 5), np.uint8))       # foreground wins at edges
    d = cv2.GaussianBlur(d, (0, 0), 2.0)
    _cache[key] = (im, d); return im, d

def lerp_cam(keys, t):
    """keys: list of (time, dict). returns dict at time t with smoothstep between keys"""
    if t <= keys[0][0]: return dict(keys[0][1])
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease((t-t0)/max(t1-t0, 1e-6)); out = dict(a)
            for n in b: out[n] = a.get(n, b[n]) + (b[n]-a.get(n, b[n]))*k
            return out
    return dict(keys[-1][1])

DEF = dict(z=1.0, tx=0.0, ty=0.0, dolly=0.0, rot=0.0, f=0.5, a=0.0, cx=0.5, cy=0.5, d0=0.3, par=1.0, ex=1.0)

def warp(im, d, cam):
    c = dict(DEF); c.update(cam)
    sh, sw = d.shape
    base = max(W/sw, H/sh)                      # fit scale
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    # output pixel -> centred, unrotated
    ang = math.radians(c['rot']); ca, sa = math.cos(ang), math.sin(ang)
    X = xs - W/2; Y = ys - H/2
    Xr = ca*X + sa*Y; Yr = -sa*X + ca*Y
    ccx = c['cx']*sw; ccy = c['cy']*sh
    qx = ccx + Xr/(base*c['z']); qy = ccy + Yr/(base*c['z'])
    for _ in range(4):
        dd = cv2.remap(d, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - c['d0']
        s = base*c['z']*(1 + c['dolly']*dd)
        qx = ccx + (Xr - c['tx']*dd*c['par'])/s
        qy = ccy + (Yr - c['ty']*dd*c['par'])/s
    out = cv2.remap(im, qx, qy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    dw = cv2.remap(d, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(out, 0, 1), dw, c

def dof(img, dw, f, a):
    if a <= 0.05: return img
    coc = np.clip(np.abs(dw-f)*a, 0, a)
    levels = [0, 1.5, 3.5, 7, 12, 18]; levels = [l for l in levels if l <= a+0.01] or [0]
    if levels[-1] < a: levels.append(a)
    blurs = [img if l == 0 else cv2.GaussianBlur(img, (0, 0), l) for l in levels]
    out = np.zeros_like(img); L = np.array(levels, np.float32)
    idx = np.clip(np.searchsorted(L, coc) - 1, 0, len(L)-2)
    lo = L[idx]; hi = L[idx+1]; k = ((coc-lo)/np.maximum(hi-lo, 1e-6))[..., None]
    for i in range(len(L)-1):
        m = (idx == i)[..., None]
        out += m*((1-k)*blurs[i] + k*blurs[i+1])
    return out

class Motes:
    """floating dust in 3D (x,y in 0..1 of frame, disparity d). lit by local frame brightness."""
    def __init__(s, n=140, seed=1, dmin=0.15, dmax=1.0, drift=(0.004, -0.006), size=1.0, bright=1.0):
        r = np.random.default_rng(seed)
        s.p = np.c_[r.random(n), r.random(n), r.uniform(dmin, dmax, n)]
        s.ph = r.random((n, 2))*6.28; s.drift = np.array(drift); s.size = size; s.bright = bright
        s.r = r.uniform(0.6, 1.4, n)
    def draw(s, frame, t, cam, light=None):
        c = dict(DEF); c.update(cam)
        acc = np.zeros(frame.shape[:2], np.float32)
        lum = cv2.GaussianBlur(cv2.cvtColor(frame.astype(np.float32), cv2.COLOR_BGR2GRAY), (0, 0), 25) if light is None else light
        for (x, y, d), ph, rr in zip(s.p, s.ph, s.r):
            xx = (x + s.drift[0]*t*(0.5+d) + 0.01*math.sin(t*0.7+ph[0])) % 1.0
            yy = (y + s.drift[1]*t*(0.5+d) + 0.01*math.sin(t*0.53+ph[1])) % 1.0
            dd = d - c['d0']
            sc = c['z']*(1+c['dolly']*dd)
            px = W/2 + ((xx-0.5)*W*sc + c['tx']*dd*c['par'])
            py = H/2 + ((yy-0.5)*H*sc + c['ty']*dd*c['par'])
            if not (-40 < px < W+40 and -40 < py < H+40): continue
            coc = abs(d-c['f'])*max(c['a'], 4)
            rad = (1.2 + 3.0*d)*s.size*rr*sc + coc*0.9
            L = lum[int(min(max(py, 0), H-1)), int(min(max(px, 0), W-1))]
            inten = s.bright*(0.25 + 2.2*L*L)*(1.6/(1+coc*0.5))*(0.75+0.25*math.sin(t*1.3+ph[0]))
            R = int(rad*2.5)+2; x0, y0 = int(px)-R, int(py)-R
            yy_, xx_ = np.mgrid[0:2*R+1, 0:2*R+1].astype(np.float32)
            g = np.exp(-(((xx_+x0-px)**2 + (yy_+y0-py)**2)/(2*rad*rad)))*inten*0.35
            ax0, ay0 = max(x0, 0), max(y0, 0); ax1, ay1 = min(x0+2*R+1, W), min(y0+2*R+1, H)
            if ax1 <= ax0 or ay1 <= ay0: continue
            acc[ay0:ay1, ax0:ax1] += g[ay0-y0:ay1-y0, ax0-x0:ax1-x0]
        tint = np.array([0.80, 0.90, 1.0], np.float32)   # BGR warm-ish white
        return np.clip(frame + acc[..., None]*tint, 0, 1)

_vig = None
def finish(img, t, grain=0.022, vig=0.35, seed=0):
    global _vig
    if _vig is None:
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xs-W/2)/(W/2))**2 + ((ys-H/2)/(H/2))**2)
        _vig = (1 - vig*np.clip(r-0.45, 0, 1)**1.6)[..., None].astype(np.float32)
    img = img*_vig
    rng = np.random.default_rng(int(t*1000)+seed)
    n = rng.normal(0, grain, (H//2, W//2)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(img + n*(0.4+0.6*img), 0, 1)

def render(shot, t):
    """shot = dict(img=path, keys=[(t,cam),...], motes=Motes|None, grain, vig, fx=callable(frame,t,cam)->frame)"""
    im, d = load(shot['img'], shot.get('depth'), shot.get('gamma', 0.75))
    cam = lerp_cam(shot['keys'], t)
    fr, dw, c = warp(im, d, cam)
    if shot.get('pre'): fr = shot['pre'](fr, dw, t, c)
    fr = dof(fr, dw, c['f'], c['a'])
    if shot.get('motes'): fr = shot['motes'].draw(fr, t, c)
    if shot.get('fx'): fr = shot['fx'](fr, dw, t, c)
    fr = fr*c.get('ex', 1.0)
    return finish(fr, t, shot.get('grain', 0.022), shot.get('vig', 0.35))
