"""Render engine for the long 2 cm video: AI-painted plates + 2.5D camera + ink 'you' figure + plate effects,
transitions, a small dark-glass HUD (clock + distance to the phone), grade and grain. 1920x1080 @ 24 fps.
Shots are defined in shots.py; this module holds the machinery."""
import sys, os, json, math, random
import numpy as np, cv2, cairo
R = os.path.dirname(os.path.abspath(__file__))
EP = os.environ['EP_DIR']  # episode working folder (see code/engine_v4/README.md)
sys.path.insert(0, R); sys.path.insert(0, os.path.join(EP, 'render'))
sys.path.insert(0, os.path.join(R, '..', 'plane_landing')); sys.path.insert(0, os.path.join(R, '..', 'characters'))
import cam25d
W, H = 1920, 1080
cam25d.W, cam25d.H = W, H
import ep03
from ep03 import ink_fig, INK
from rig import ellipse
import poses as PO
FPS = 24
PL = os.path.join(EP, 'long', 'plates')
TL = json.load(open(os.path.join(EP, 'long', 'build', 'timeline.json')))
LINE = {s['id']: s for s in TL['lines']}
TOTAL = TL['total']

RIM_MOON = (0.62, 0.74, 1.0, 0.75)
RIM_PHONE = (0.60, 0.80, 1.0, 0.85)
RIM_WARM = (1.0, 0.62, 0.28, 0.85)
RIM_DAWN = (1.0, 0.82, 0.58, 0.8)
RIM_LAMP = (1.0, 0.78, 0.45, 0.8)

def ease(t):
    t = min(max(t, 0.0), 1.0); return t*t*(3 - 2*t)
def clamp(x, a=0.0, b=1.0): return min(max(x, a), b)
def lerp(a, b, k): return a + (b - a)*k

# ------------------------------------------------------------------ timeline anchors
def T(line, word=None, k=0, off=0.0):
    """time of a line start (its first word, minus a small lead) or of the k-th word containing `word`"""
    seg = LINE[line]
    if word is None: return seg['words'][0]['s'] - 0.12 + off
    ms = [w for w in seg['words'] if word.lower() in w['w'].lower()]
    if not ms: raise KeyError(f'{word!r} not in {line}: ' + ' '.join(w['w'] for w in seg['words']))
    return ms[k]['s'] - 0.06 + off
def TE(line, word=None, k=-1, off=0.0):
    seg = LINE[line]
    if word is None: return seg['words'][-1]['e'] + off
    ms = [w for w in seg['words'] if word.lower() in w['w'].lower()]
    return ms[k]['e'] + off

# ------------------------------------------------------------------ plates
_plates = {}
def plate(name):
    if name in _plates:
        v = _plates.pop(name); _plates[name] = v; return v
    while len(_plates) >= 6: _plates.pop(next(iter(_plates)))
    cam25d._cache.clear()
    im, d = cam25d.load(os.path.join(PL, name + '.png'))
    _plates[name] = (im, d); return im, d


def dof_fast(img, dw, f, a):
    """depth of field: blur pyramid composed at half resolution, sharp layer kept at full resolution"""
    if a <= 0.3: return img
    coc = np.clip(np.abs(dw - f)*a, 0, a)
    h, w = img.shape[:2]
    i2 = cv2.resize(img, (w//2, h//2), interpolation=cv2.INTER_AREA); c2 = cv2.resize(coc, (w//2, h//2), interpolation=cv2.INTER_AREA)
    levels = [0, 1.5, 3.5, 7, 12, 18]; levels = [l for l in levels if l <= a + 0.01] or [0]
    if levels[-1] < a: levels.append(a)
    blurs = [i2 if l == 0 else cv2.GaussianBlur(i2, (0, 0), l/2) for l in levels]
    L = np.array(levels, np.float32)
    idx = np.clip(np.searchsorted(L, c2) - 1, 0, len(L) - 2)
    lo = L[idx]; hi = L[idx + 1]; k = ((c2 - lo)/np.maximum(hi - lo, 1e-6))[..., None]
    out = np.zeros_like(i2)
    for i in range(len(L) - 1):
        m = (idx == i)[..., None]
        out += m*((1 - k)*blurs[i] + k*blurs[i + 1])
    up = cv2.resize(out, (w, h), interpolation=cv2.INTER_LINEAR)
    s = np.clip(1 - coc/1.5, 0, 1)[..., None]
    return img*s + up*(1 - s)
cv2.setNumThreads(1)

# ------------------------------------------------------------------ figure
class Fig:
    """x, y: design px (1920x1080 space) of the feet (or the cable point for hang/climb), may be callables f(t,u).
    h: figure height as a fraction of the frame height. pose: f(t,u) -> P."""
    def __init__(s, x, y, h, pose, face=1, rim=RIM_MOON, wind=0.0, ground=True, fists=False, shadow=0.35, dv=None, alpha=1.0):
        s.x, s.y, s.h, s.pose, s.face, s.rim, s.wind, s.ground, s.fists, s.shadow, s.dv, s.alpha = x, y, h, pose, face, rim, wind, ground, fists, shadow, dv, alpha
    def at(s, t, u):
        v = lambda q: q(t, u) if callable(q) else q
        return v(s.x), v(s.y), v(s.h), v(s.face), v(s.alpha)

def fists(ctx, P, rim):
    for g in P['grips']:
        ellipse(ctx, g[0] + 2, g[1] + 2, 17, 14); ctx.set_source_rgba(*INK); ctx.fill()
        ctx.move_to(g[0] - 12, g[1] - 9); ctx.curve_to(g[0] - 4, g[1] - 15, g[0] + 10, g[1] - 14, g[0] + 17, g[1] - 5)
        ctx.set_line_width(2.6); ctx.set_source_rgba(*rim[:3], 0.7); ctx.stroke()

def draw_figs(im, d, figs, t, u, k):
    """composite figures into the plate (work res). returns im, d, dv of the first figure"""
    if not figs: return im, d, None
    sh, sw = d.shape
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh); ctx = cairo.Context(surf); ctx.scale(k, k)
    shadow = cairo.ImageSurface(cairo.FORMAT_A8, sw, sh); sctx = cairo.Context(shadow); sctx.scale(k, k)
    dvs = []
    for F in figs:
        x, y, hh, face, al = F.at(t, u)
        if al <= 0.01: continue
        s = hh*H/520.0
        P = F.pose(t, u)
        dv = F.dv if F.dv is not None else float(d[int(clamp(y*k, 0, sh - 1)), int(clamp(x*k, 0, sw - 1))])
        dvs.append(dv)
        if F.ground and F.shadow:
            g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0, F.shadow*al); g.add_color_stop_rgba(1, 0, 0, 0, 0)
            sctx.save(); sctx.translate(x, y + 2*s); sctx.scale(110*s if P.get('lean', 0) < 1 else 300*s, 16*s); sctx.arc(0, 0, 1, 0, 2*math.pi); sctx.set_source(g); sctx.fill(); sctx.restore()
        if al < 1: ctx.push_group()
        ctx.save()
        if F.rim:
            o = max(0.7, 3.0*s)
            ctx.push_group(); ep03._ink_fig(ctx, x + o*face, y - o*0.7, s, P, face, 'you', F.wind, False); m = ctx.pop_group()
            ctx.set_source_rgba(*F.rim); ctx.mask(m)
        ep03._ink_fig(ctx, x, y, s, P, face, 'you', F.wind, False); ctx.restore()
        if F.fists:
            ctx.save(); ep03.place(ctx, x, y, s, face, P); fists(ctx, P, F.rim); ctx.restore()
        if al < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(al)
    surf.flush(); shadow.flush()
    L = np.ndarray((sh, surf.get_stride()//4, 4), np.uint8, surf.get_data())[:, :sw].astype(np.float32)/255
    S = np.ndarray((sh, shadow.get_stride()), np.uint8, shadow.get_data())[:, :sw].astype(np.float32)/255
    a = L[..., 3]
    # soft drop shadow of the figure itself
    M = np.float32([[1, 0, 10*k], [0, 1, 6*k]])
    ds = cv2.GaussianBlur(cv2.warpAffine(a, M, (sw, sh)), (0, 0), 5*k)
    out = im*(1 - np.clip(S + 0.30*ds, 0, 0.85))[..., None]
    out = out*(1 - a[..., None]) + L[..., :3]
    d2 = d
    if dvs:
        m = a > 0.3
        if m.any(): d2 = d.copy(); d2[m] = dvs[0]
    return out, d2, (dvs[0] if dvs else None)

# ------------------------------------------------------------------ shots
class Shot:
    def __init__(s, t0, plate, cam, figs=(), pre=(), post=(), tin='cut', hud=True, a=3.0, f=None, hand=1.0, grade=None, name=''):
        s.t0, s.plate, s.cam, s.figs, s.pre, s.post = t0, plate, cam, list(figs), list(pre), list(post)
        s.tin, s.hud, s.a, s.f, s.hand, s.grade, s.name = tin, hud, a, f, hand, grade, name
        s.t1 = None; s.seed = random.Random(name or plate).random()*100

def cam_at(keys, u):
    if isinstance(keys, dict): return dict(keys)
    if u <= keys[0][0]: return dict(keys[0][1])
    for (u0, a), (u1, b) in zip(keys, keys[1:]):
        if u <= u1:
            kk = ease((u - u0)/max(u1 - u0, 1e-6)); out = dict(a)
            for n in b: out[n] = a.get(n, b[n]) + (b[n] - a.get(n, b[n]))*kk
            return out
    return dict(keys[-1][1])

IMPULSES = []          # (time, strength) camera shake impulses (BOOMs, impacts)
def shake_at(t):
    x = y = r = 0.0
    for tb, st in IMPULSES:
        dt = t - tb
        if 0 <= dt < 1.2:
            e = st*math.exp(-dt*5.0)
            x += e*math.sin(dt*61); y += e*math.sin(dt*47 + 1); r += e*0.25*math.sin(dt*39 + 2)
    return x, y, r

def render_plate_shot(sh, t, u):
    im, d = plate(sh.plate)
    k = d.shape[1]/W
    im = im.copy() if sh.pre else im
    for fx in sh.pre: im = fx(im, d, t, u, k)
    im, d2, dv = draw_figs(im, d, sh.figs, t, u, k)
    c = cam_at(sh.cam, u)
    if getattr(sh, 'follow', None):
        fi, ox, oy = sh.follow; fx_, fy_, _, _, _ = sh.figs[fi].at(t, u)
        c['cx'] = (fx_ + ox)/W; c['cy'] = (fy_ + oy)/H
    # handheld drift + shakes (px at output -> source normalized)
    z = c.get('z', 1.0); hd = sh.hand
    sx, sy, sr = shake_at(t)
    base = max(W/d.shape[1], H/d.shape[0])
    c['cx'] = c.get('cx', 0.5) + (hd*3.0*math.sin(t*0.41 + sh.seed) + 22*sx)/(d.shape[1]*base*z)
    c['cy'] = c.get('cy', 0.5) + (hd*2.2*math.sin(t*0.33 + sh.seed*1.7) + 22*sy)/(d.shape[0]*base*z)
    c['rot'] = c.get('rot', 0.0) + hd*0.12*math.sin(t*0.27 + sh.seed) + 0.9*sr
    if 'd0' not in c: c['d0'] = dv if dv is not None else 0.4
    fr, dw, cc = cam25d.warp(im, d2, c)
    a = c.get('a', sh.a)
    f = c.get('f', sh.f if sh.f is not None else (dv if dv is not None else 0.6))
    fr = dof_fast(fr, dw, f, a)
    for fx in sh.post: fr = fx(fr, t, u)
    return fr

# ------------------------------------------------------------------ transitions & finishing
def dir_blur(fr, L, axis=1):
    if L < 2: return fr
    small = cv2.resize(fr, (W//4, H//4), interpolation=cv2.INTER_AREA)
    n = max(1, int(L/4))
    kern = np.ones((1, n), np.float32)/n if axis == 1 else np.ones((n, 1), np.float32)/n
    small = cv2.filter2D(small, -1, kern)
    bl = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    return bl

def whip(fr, k, sign=1):
    """k 0..1 strength"""
    if k <= 0.01: return fr
    sh = int(sign*k*k*420)
    fr = np.roll(fr, sh, axis=1)
    b = dir_blur(fr, 40 + 340*k)
    return fr*(1 - min(1, k*1.6)) + b*min(1, k*1.6)

def apply_transitions(fr, sh, nxt, t):
    dt0 = t - sh.t0; dt1 = sh.t1 - t
    tin = sh.tin; tout = nxt.tin if nxt else 'cut'
    if tin == 'black': fr = fr*ease(dt0/0.45)
    if tin == 'slowblack': fr = fr*ease(dt0/1.4)
    if tout in ('black', 'slowblack') and dt1 < 0.35: fr = fr*ease(dt1/0.35)
    if tout == 'fadeout' and dt1 < 1.2: fr = fr*ease(dt1/1.2)
    if tin == 'whip' and dt0 < 0.22: fr = whip(fr, 1 - dt0/0.22, -1)
    if tout == 'whip' and dt1 < 0.22: fr = whip(fr, 1 - dt1/0.22, -1)
    if tin == 'flash' and dt0 < 0.35:
        a = (1 - dt0/0.35)**2*0.42; fr = fr + (np.array([0.62, 0.78, 0.95], np.float32) - fr)*a
    if tin == 'zoom' and dt0 < 0.3:
        kk = 1 - dt0/0.3; s = 1 + 0.10*kk*kk
        M = cv2.getRotationMatrix2D((W/2, H/2), 0, s); fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        fr = fr*(1 - 0.5*kk) + cv2.GaussianBlur(fr, (0, 0), 6)*0.5*kk
    if tin == 'dip' and dt0 < 0.18: fr = fr*ease(dt0/0.18)
    if tout == 'dip' and dt1 < 0.14: fr = fr*ease(dt1/0.14)
    return fr

_vig = None
def finish(fr, t, grade=None):
    global _vig
    if grade:
        ex = grade.get('ex', 1.0); tint = np.array(grade.get('tint', (1, 1, 1)), np.float32)
        fr = fr*ex*tint
        if grade.get('sat') is not None:
            g = fr.mean(axis=2, keepdims=True); fr = g + (fr - g)*grade['sat']
    if _vig is None:
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xs - W/2)/(W/2))**2 + ((ys - H/2)/(H/2))**2)
        _vig = (1 - 0.32*np.clip(r - 0.5, 0, 1)**1.6)[..., None].astype(np.float32)
    fr = fr*_vig
    rng = np.random.default_rng(int(t*1000))
    n = cv2.resize(rng.normal(0, 0.014, (H//2, W//2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(fr + n*(0.4 + 0.6*fr), 0, 1)

# ------------------------------------------------------------------ HUD: clock + distance to the phone
HUD_TIME = []    # (t, minutes since midnight, may exceed 1440 or be negative for before midnight)
HUD_DIST = []    # (t, metres)
HUD_SPIN = []    # (t0, t1) rewind spin windows

def keyval(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1: return a + (b - a)*clamp((t - t0)/max(t1 - t0, 1e-6))
    return keys[-1][1]

def fmt_time(m):
    m = int(m) % 1440; h = m//60; mi = m % 60
    ap = 'AM' if h < 12 else 'PM'; h12 = h % 12 or 12
    return f'{h12}:{mi:02d} {ap}'

def fmt_dist(x):
    if x >= 0.995: return f'{x:.1f} m'
    return f'{int(round(x*100))} cm'

def hud(fr, t, alpha):
    if alpha <= 0.01: return fr
    m = keyval(HUD_TIME, t); dist = keyval(HUD_DIST, t)
    for a, b in HUD_SPIN:
        if a <= t < b: m += random.Random(int(t*24)).randint(0, 600)
    ts, ds = fmt_time(m), fmt_dist(dist)
    x0, y0, hgt = 54, 46, 58
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 460, 120); ctx = cairo.Context(surf)
    ep03.font(ctx, 27); e1 = ctx.text_extents(ts).x_advance
    ep03.font(ctx, 27); e2 = ctx.text_extents(ds).x_advance
    wdt = int(24 + e1 + 26 + 30 + e2 + 26)
    def rr(x, y, w, h, r):
        ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi/2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi/2)
        ctx.arc(x + r, y + h - r, r, math.pi/2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5*math.pi); ctx.close_path()
    # glass: blur + darken the frame under the pill
    crop = fr[y0:y0 + hgt, x0:x0 + wdt]
    gl = cv2.GaussianBlur(crop, (0, 0), 14)*0.38 + np.array([0.05, 0.035, 0.03], np.float32)
    rr(0, 0, wdt, hgt, hgt/2); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    surf.flush()
    mask = np.ndarray((120, surf.get_stride()//4, 4), np.uint8, surf.get_data())[:hgt, :wdt, 3].astype(np.float32)/255
    fr = fr.copy()
    fr[y0:y0 + hgt, x0:x0 + wdt] = crop*(1 - mask[..., None]*alpha) + gl*mask[..., None]*alpha
    surf2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, wdt + 4, hgt + 4); c2 = cairo.Context(surf2); ctx = c2
    rr(0.5, 0.5, wdt - 1, hgt - 1, hgt/2 - 0.5); c2.set_line_width(1.2); c2.set_source_rgba(1, 1, 1, 0.16); c2.stroke()
    cream = (0.95, 0.93, 0.88, 1); mustard = (0.92, 0.70, 0.28, 1)
    ep03.ltext(c2, ts, 24, 39, 27, cream)
    x = 24 + e1 + 13
    c2.arc(x, 29, 2.6, 0, 2*math.pi); c2.set_source_rgba(1, 1, 1, 0.45); c2.fill()
    x += 15
    # small phone glyph
    rr(x, 17, 15, 25, 3.5); c2.set_line_width(2.2); c2.set_source_rgba(*mustard); c2.stroke()
    c2.rectangle(x + 5.5, 37, 4, 1.6); c2.fill()
    ep03.ltext(c2, ds, x + 26, 39, 27, mustard)
    surf2.flush()
    L = np.ndarray((hgt + 4, surf2.get_stride()//4, 4), np.uint8, surf2.get_data())[:, :wdt + 4].astype(np.float32)/255
    reg = fr[y0:y0 + hgt + 4, x0:x0 + wdt + 4]
    fr[y0:y0 + hgt + 4, x0:x0 + wdt + 4] = reg*(1 - L[..., 3:4]*alpha) + L[..., :3]*alpha
    return fr
