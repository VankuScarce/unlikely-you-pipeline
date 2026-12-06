"""Painted explainer illustrations (AI-painted full-frame cutaways in long/illus/) brought to life with coded
animation on top: flowing refrigerant, glowing coils, heat shimmer, frost growth, breath, touch grid...
Usage: python3 illus2.py stills NAME t1,t2,.. OUT.jpg | python3 illus2.py clip NAME OUT.mp4"""
import sys, os, math
import numpy as np, cv2, cairo
from engine import W, H, finish, ink_fig, PO, EP
import fx as FXM
ILL = os.path.join(EP, 'long', 'illus')
_img = {}
def base(name):
    if name not in _img:
        _img[name] = cv2.resize(cv2.imread(os.path.join(ILL, name + '.png')), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    return _img[name]
def ease(x): x = min(1.0, max(0.0, x)); return x*x*(3 - 2*x)

def layer():
    S = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(S)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); return S, c
def arr(S):
    S.flush(); return np.ndarray((H, S.get_stride()//4, 4), np.uint8, S.get_data())[:, :W].astype(np.float32)/255
def add_glow(im, S, sig=10, gain=1.0):
    g = arr(S)[..., :3]
    return im + gain*(g*0.6 + cv2.GaussianBlur(g, (0, 0), sig) + 0.6*cv2.GaussianBlur(g, (0, 0), sig*4))
def over(im, S):
    a = arr(S); return im*(1 - a[..., 3:4]) + a[..., :3]
def camera(im, t, dur, z0=1.0, z1=1.08, cx=0.5, cy=0.5):
    z = z0 + (z1 - z0)*ease(t/dur)
    M = np.float32([[z, 0, (1 - z)*W*cx], [0, z, (1 - z)*H*cy]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def shimmer(im, rect, t, amp=3.0, speed=3.0, wl=26.0, k=1.0):
    x0, y0, x1, y1 = rect
    sub = im[y0:y1, x0:x1]
    ys, xs = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    fade = np.clip(xs/30, 0, 1)*np.clip((x1 - x0 - xs)/30, 0, 1)*np.clip(ys/40, 0, 1)
    dx = amp*k*fade*np.sin(ys/wl + t*speed*2.1 + xs/57) + amp*0.5*k*fade*np.sin(ys/(wl*0.43) - t*speed*3.3)
    out = cv2.remap(sub, xs + dx, ys - k*fade*1.5*np.sin(xs/31 + t*speed), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    im = im.copy(); im[y0:y1, x0:x1] = out; return im

# ---------------------------------------------------------------- FRIDGE CUTAWAY (s31)
def serpentine():
    ys = [163, 217, 270, 327, 380, 437, 493, 547, 603, 657]
    xl, xr = 733, 887
    pts = [(910, 52), (910, 148), (897, 163)]
    for i, y in enumerate(ys):
        if i % 2 == 0: pts.append((xl, y))
        else: pts.append((xr, y))
        if i < len(ys) - 1:          # U-bend to the next row
            y2 = ys[i + 1]; cxb = xl if i % 2 == 0 else xr; r = (y2 - y)/2; sgn = -1 if i % 2 == 0 else 1
            for a in np.linspace(-math.pi/2, math.pi/2, 9)[1:-1]:
                pts.append((cxb + sgn*r*math.cos(a), y + r + r*math.sin(a)))
    pts += [(933, 657), (933, 700), (930, 760), (880, 790)]
    return pts
EVAP = serpentine()
def plen(p): return np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(p), axis=0).T))]
def pat(p, L, d):
    d = min(max(d, 0), L[-1] - 1e-3); i = max(0, min(np.searchsorted(L, d) - 1, len(p) - 2))
    u = (d - L[i])/max(1e-6, L[i + 1] - L[i]); return p[i][0] + (p[i + 1][0] - p[i][0])*u, p[i][1] + (p[i + 1][1] - p[i][1])*u
EL = plen(EVAP)
COIL = (1006, 112, 1092, 842)

def fridge(t, dur, cue=None):
    im = base('fridge_cut').copy()
    # compressor hum: tiny jitter of the compressor area
    x0, y0, x1, y1 = 715, 735, 905, 905
    j = int(round(1.2*math.sin(t*90)))
    im[y0:y1, x0:x1] = np.roll(im[y0:y1, x0:x1], j, axis=1)
    on = ease((t - 0.6)/1.0); warm = ease((t - 2.4)/2.5); cold = ease((t - 1.2)/2.5)
    # heat shimmer rising from the coil gap (warm air)
    im = shimmer(im, (1000, 40, 1160, 900), t, amp=2.6*warm, speed=2.2)
    S, c = layer()
    # 1) cold refrigerant pulses travel through the evaporator (blue), pick up heat
    for k in range(34):
        d = (t*170 + k*EL[-1]/34) % EL[-1]
        x, y = pat(EVAP, EL, d); u = d/EL[-1]
        col = (0.55 + 0.45*u, 0.8 - 0.25*u, 1.0 - 0.75*u)        # blue -> warmer as it absorbs heat
        c.set_source_rgba(*col, 0.6*on); c.arc(x, y, 4.0, 0, 6.3); c.fill()
    # pipe glow: whole serpentine breathes cold blue
    c.set_source_rgba(0.45, 0.75, 1.0, 0.22*cold*(0.8 + 0.2*math.sin(t*2))); c.set_line_width(9)
    c.move_to(*EVAP[0]); [c.line_to(*p) for p in EVAP[1:]]; c.stroke()
    # 2) warmth leaving the food and drifting into the frosty back wall
    for k, (sx, sy) in enumerate([(560, 230), (628, 256), (605, 430), (650, 440), (640, 560), (560, 760)]):
        for m in range(2):
            u = (t*0.32 + k*0.17 + m*0.5) % 1.0
            x = sx + (760 - sx)*u; y = sy - 35*math.sin(u*math.pi) + 8*math.sin(t*2 + k)
            a = on*math.sin(u*math.pi)*0.5
            c.set_source_rgba(1.0, 0.55, 0.2, a); c.set_line_width(4)
            c.move_to(x - 46, y + 6*math.sin(t*3 + k)); c.curve_to(x - 30, y - 10, x - 14, y + 10, x, y); c.stroke()
    # 3) hot gas climbs the condenser coil behind the fridge: warm bands travel upward
    cx0, cy0, cx1, cy1 = COIL
    for k in range(6):
        y = cy1 - ((t*120 + k*(cy1 - cy0)/6) % (cy1 - cy0))
        gr = cairo.LinearGradient(0, y - 40, 0, y + 40)
        gr.add_color_stop_rgba(0, 1.0, 0.45, 0.12, 0); gr.add_color_stop_rgba(0.5, 1.0, 0.45, 0.12, 0.42*warm); gr.add_color_stop_rgba(1, 1.0, 0.45, 0.12, 0)
        c.set_source(gr); c.rectangle(cx0, y - 40, cx1 - cx0, 80); c.fill()
    g = add_glow(np.zeros_like(im), S, sig=8)
    # coil glow only where the dark coil tubes are (mask from the painting), plus soft spill on the wall
    coil = im[cy0:cy1, cx0:cx1]
    m = np.clip((0.28 - coil.mean(axis=2))/0.2, 0, 1)[..., None]
    gm = np.zeros_like(im); gm[cy0:cy1, cx0:cx1] = g[cy0:cy1, cx0:cx1]*(0.08 + 0.92*m)
    g[cy0:cy1, cx0:cx1] = 0
    im = im + g + cv2.GaussianBlur(gm, (0, 0), 1.5)*1.1
    spill = np.zeros((H, W), np.float32); spill[cy0:cy1, cx0 - 10:cx1 + 70] = 1
    spill = cv2.GaussianBlur(spill, (0, 0), 60)[..., None]
    im = im + spill*np.array([0.05, 0.16, 0.42], np.float32)*warm*(0.8 + 0.2*math.sin(t*3))
    im = im + (np.array([0.10, 0.06, 0.0], np.float32)*cold*(0.6 + 0.4*math.sin(t*1.3)))*_mask_inside()
    return camera(np.clip(im, 0, 1.3), t, dur, 1.0, 1.10, 0.62, 0.45)
_mi = None
def _mask_inside():
    global _mi
    if _mi is None:
        m = np.zeros((H, W), np.float32); m[60:880, 420:700] = 1; _mi = cv2.GaussianBlur(m, (0, 0), 40)[..., None]
    return _mi

# ---------------------------------------------------------------- COLD FLOOR: losing heat through the skin (s24-25)
_frost = None
def frost_field():
    global _frost
    if _frost is None:
        rng = np.random.default_rng(3)
        n = sum(cv2.resize(rng.random((H//s_, W//s_)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)*w
                for s_, w in ((64, 0.35), (16, 0.25), (4, 0.2), (2, 0.2)))
        # distance from the pane edges: frost grows inward from the frame
        m = np.zeros((H, W), np.uint8)
        for (x0, y0, x1, y1) in [(818, 0, 943, 115), (957, 0, 1100, 115), (1110, 0, 1235, 115), (818, 128, 943, 280), (957, 128, 1100, 280), (1110, 128, 1235, 280)]:
            m[y0 + 3:y1 - 3, x0 + 3:x1 - 3] = 1
        dist = cv2.distanceTransform(m, cv2.DIST_L2, 5)
        _frost = (m > 0, dist, n)
    return _frost

def coldfloor(t, dur, cue=None):
    im = base('cold_floor').copy()
    # moonlight dims and returns as a cloud passes
    cloud = 1 - 0.18*math.exp(-((t - 3.5)/1.2)**2)
    im = im*cloud
    # frost creeping over the window panes
    inside, dist, n = frost_field()
    grow = 3 + 20*ease(t/dur)
    fm = np.clip((grow - dist + 22*(n - 0.5))/4, 0, 1)*inside*(0.55 + 0.45*(n > 0.5))
    fm = cv2.GaussianBlur(fm.astype(np.float32), (0, 0), 1.2)[..., None]
    im = im*(1 - 0.6*fm) + np.array([0.98, 0.93, 0.86], np.float32)*0.6*fm
    # you: small figure in the moonlight, shivering, losing heat
    S, c = layer(); G, g = layer()
    x, y, s = 960, 760, 0.30
    P = PO.shiver(t, amt=0.4 + 0.6*ease(t/dur)) if hasattr(PO, 'shiver') else PO.stand(t)
    ink_fig(c, x, y, s, P, face=1, rim=(0.62, 0.8, 1.0, 0.9))
    # body heat: warm aura that fades to nothing, rings of heat leaving through the skin
    temp = 1 - 0.8*ease((t - 0.5)/(dur - 1.0))
    g.push_group(); ink_fig(g, x, y, s, P, face=1, rim=(0, 0, 0, 0)); mk = g.pop_group()
    g.set_source_rgba(1.0, 0.5, 0.15, 0.55*temp); g.mask(mk)
    im = over(im, S)
    im = add_glow(im, G, sig=6, gain=0.8)
    # breath: a puff every ~1.6 s from the mouth, rising and fading
    hx, hy = x + 16, y - 148
    for k in range(3):
        ph = (t/1.6 - k) % 3.0
        if ph < 1.4:
            u = ph/1.4; r = 6 + 26*u
            px, py = hx + 30*u, hy - 30*u
            puff = np.zeros((H, W), np.float32)
            cv2.circle(puff, (int(px), int(py)), int(r), 1, -1)
            puff = cv2.GaussianBlur(puff, (0, 0), 6 + 6*u)[..., None]
            im = im + puff*np.array([0.85, 0.85, 0.8], np.float32)*0.35*(1 - u)
    im = shimmer(im, (x - 120, y - 260, x + 120, y + 10), t, amp=1.6*temp, speed=2.5)
    return camera(np.clip(im, 0, 1.3), t, dur, 1.0, 1.22, 0.5, 0.62)

# ---------------------------------------------------------------- TOUCHSCREEN CUTAWAY (s50)
GTOP, GRID0, GRID1, PIX0, PIX1 = 432, 545, 612, 630, 668
POSTS = [x*1.5 for x in (175, 300, 425, 508, 620, 752, 862, 980, 1115, 1220)]
def finger(c, fx, fy):
    """a big fingertip pressing down from above, lit by the screen glow from below (soft, painterly)."""
    c.save(); c.translate(fx, fy)
    sk = cairo.LinearGradient(-120, 0, 120, 0)
    for o, col in ((0, (0.22, 0.17, 0.20)), (0.35, (0.55, 0.43, 0.42)), (0.6, (0.62, 0.50, 0.50)), (1, (0.20, 0.15, 0.18))): sk.add_color_stop_rgb(o, *col)
    c.move_to(-120, -1100); c.line_to(-118, -150); c.curve_to(-116, 10, 116, 10, 118, -150); c.line_to(120, -1100); c.close_path()
    c.set_source(sk); c.fill_preserve()
    up = cairo.LinearGradient(0, -260, 0, 0)      # blue screen light on the underside of the pad
    up.add_color_stop_rgba(0, 0.3, 0.55, 1.0, 0); up.add_color_stop_rgba(1, 0.45, 0.7, 1.0, 0.45)
    c.set_source(up); c.fill()
    nail = cairo.LinearGradient(0, -330, 0, -120)
    nail.add_color_stop_rgba(0, 0.72, 0.62, 0.62, 0.9); nail.add_color_stop_rgba(1, 0.85, 0.78, 0.78, 0.9)
    c.new_sub_path(); c.move_to(-70, -340); c.line_to(-70, -170); c.curve_to(-70, -110, 70, -110, 70, -170); c.line_to(70, -340); c.close_path()
    c.set_source(nail); c.fill()
    c.set_source_rgba(0.12, 0.08, 0.1, 0.35); c.set_line_width(4)
    for yy in (-520, -548, -880, -905): c.move_to(-100, yy); c.curve_to(-40, yy + 14, 40, yy + 14, 100, yy); c.stroke()
    c.restore()

_fing = None
def paste_finger(im, fx, fy, sc=1.5):
    global _fing
    if _fing is None:
        f = cv2.imread(os.path.join(ILL, 'finger_green.png')).astype(np.float32)/255
        b, g_, r = f[..., 0], f[..., 1], f[..., 2]
        a = 1 - np.clip((g_ - np.maximum(r, b) - 0.10)/0.18, 0, 1)
        f[..., 1] = np.minimum(g_, np.maximum(r, b) + 0.02)
        ys, xs = np.where(a > 0.5); tipy = ys.max(); tipx = int(xs[ys > tipy - 5].mean())
        f = cv2.resize(np.dstack([f*0.85, a]), None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
        _fing = (f, int(tipx*sc), int(tipy*sc))
    f, tx, ty = _fing
    x0, y0 = int(fx - tx), int(fy - ty)
    hh, ww = f.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0); X0, Y0 = max(0, x0), max(0, y0)
    X1, Y1 = min(W, x0 + ww), min(H, y0 + hh)
    if X1 <= X0 or Y1 <= Y0: return im
    sub = f[sy0:sy0 + Y1 - Y0, sx0:sx0 + X1 - X0]
    im = im.copy(); a = sub[..., 3:4]
    im[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1]*(1 - a) + sub[..., :3]*a
    return im

def touch(t, dur, cue=None):
    D = (cue or {}).get('lift', 3.6) - 3.6
    im = base('phone_glass_cut').copy()
    # finger: down 0.4-1.8, holds, lifts 3.6-4.4 ; tiny you walks in 4.6 and stamps 5.8+
    fx = 760
    fy = GTOP + 4 - 760*(1 - ease((t - 0.4)/1.4)) - 760*ease((t - 3.6 - D)/0.8)
    det = ease((t - 1.6)/0.3)*(1 - ease((t - 3.6 - D)/0.3))
    near = ease((fy - (GTOP - 500))/480)*(1 - ease((t - 3.6 - D)/0.6))
    S, c = layer(); G, g = layer()
    # electric field lines from the sensor grid reaching up to the fingertip
    for k, x in enumerate(np.linspace(fx - 300, fx + 300, 13)):
        pull = near*max(0.0, 1 - abs(x - fx)/330)
        if pull <= 0.02: continue
        g.set_source_rgba(0.45, 0.8, 1.0, 0.55*pull); g.set_line_width(2.2)
        g.move_to(x, GRID0 + 10)
        g.curve_to(x, GTOP - 60*pull, fx + (x - fx)*0.55, fy - 40, fx + (x - fx)*0.18, fy - 6)
        g.stroke()
    # the sensor cells under the finger light up, with a ripple spreading along the grid
    for k in range(len(POSTS) - 1):
        xa, xb = POSTS[k], POSTS[k + 1]; xm = (xa + xb)/2
        lit = det*max(0.0, 1 - abs(xm - fx)/260)
        rip = det*max(0.0, 1 - abs(abs(xm - fx) - (t - 1.6)*500)/120)*0.6
        a = min(1.0, lit + rip)
        if a > 0:
            g.set_source_rgba(0.4, 0.85, 1.0, 0.45*a); g.rectangle(xa + 6, GRID0 + 8, xb - xa - 12, GRID1 - GRID0 - 16); g.fill()
    # pixels under the touch flash brighter
    if det > 0:
        gr = cairo.RadialGradient(fx, (PIX0 + PIX1)/2, 10, fx, (PIX0 + PIX1)/2, 360)
        gr.add_color_stop_rgba(0, 0.8, 0.95, 1, 0.75*det); gr.add_color_stop_rgba(1, 0.3, 0.6, 1, 0)
        g.set_source(gr); g.rectangle(0, PIX0, W, PIX1 - PIX0); g.fill()
    # the finger (painted sprite on green, keyed)
    if fy > -200: im = paste_finger(im, fx, fy)
    # contact glow / reflection of the finger in the glass
    if fy > GTOP - 300:
        ref = np.zeros((H, W), np.float32); cv2.ellipse(ref, (fx, GTOP + 4), (150, 10), 0, 0, 360, 1, -1)
        im = im + cv2.GaussianBlur(ref, (0, 0), 14)[..., None]*np.array([1.0, 0.8, 0.45], np.float32)*0.5*near
    # tiny you on the glass
    on = ease((t - 4.6 - D)/0.5)
    if on > 0:
        T, tc = layer()
        tx = 1500 - 260*ease((t - 4.6 - D)/1.3)
        P = PO.walk(t, 0.7) if t < 5.9 + D else (PO.jump(((t - 5.9 - D)*1.4) % 1.0) if hasattr(PO, 'jump') else PO.stand(t))
        ink_fig(tc, tx, GTOP + 2, 0.2, P, face=-1, rim=(0.55, 0.8, 1.0, 0.95))
        fa = arr(T); im = im*(1 - fa[..., 3:4]*on) + fa[..., :3]*on
        # its tiny field: a faint flicker in the glass that never reaches the grid
        if t > 5.9 + D:
            ph = ((t - 5.9 - D)*1.4) % 1.0
            fl2 = np.zeros((H, W), np.float32); cv2.ellipse(fl2, (int(tx), GTOP + 18), (16, 8), 0, 0, 360, 1, -1)
            im = im + cv2.GaussianBlur(fl2, (0, 0), 5)[..., None]*np.array([1.0, 0.85, 0.5], np.float32)*0.35*max(0, 1 - ph*2)
    im = add_glow(im, G, sig=7, gain=0.9)
    return camera(np.clip(im, 0, 1.3), t, dur, 1.0, 1.08, 0.45, 0.5)


# ---------------------------------------------------------------- shared helpers for sprites / camera follow
def key_green(f):
    b, g_, r = f[..., 0], f[..., 1], f[..., 2]
    a = 1 - np.clip((g_ - np.maximum(r, b) - 0.10)/0.18, 0, 1)
    f = f.copy(); f[..., 1] = np.minimum(g_, np.maximum(r, b) + 0.02)
    return np.dstack([f, a]).astype(np.float32)

def paste(im, spr, x, y, ax, ay, sc=1.0, ang=0.0, alpha=1.0, vblur=0, gain=1.0):
    """paste rgba sprite so that its pixel (ax, ay) lands on (x, y), scaled sc, rotated ang (deg)"""
    hh, ww = spr.shape[:2]
    ax, ay = float(ax), float(ay)
    M = cv2.getRotationMatrix2D((ax, ay), float(ang), float(sc)); M[0, 2] += x - ax; M[1, 2] += y - ay
    cs = np.array([[0, 0, 1], [ww, 0, 1], [0, hh, 1], [ww, hh, 1]], np.float32) @ M.T
    X0, Y0 = max(0, int(cs[:, 0].min()) - 2), max(0, int(cs[:, 1].min()) - 2)
    X1, Y1 = min(W, int(cs[:, 0].max()) + 3), min(H, int(cs[:, 1].max()) + 3)
    if X1 <= X0 or Y1 <= Y0: return im
    M2 = M.copy(); M2[0, 2] -= X0; M2[1, 2] -= Y0
    o = cv2.warpAffine(spr, M2, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if vblur > 1:
        kk = int(vblur)|1; ker = np.ones((kk, 1), np.float32)/kk; o = cv2.filter2D(o, -1, ker)
    a = o[..., 3:4]*alpha
    im = im.copy(); im[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1]*(1 - a) + o[..., :3]*gain*a
    return im

def cam_follow(im, z, px, py):
    """zoom z with the image point (px, py) at screen centre, clamped to stay inside the painting"""
    hw, hh = W/2/z, H/2/z
    px = min(max(px, hw), W - hw); py = min(max(py, hh), H - hh)
    M = np.float32([[z, 0, W/2 - z*px], [0, z, H/2 - z*py]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def glow_dot(im, x, y, r, col, a, sig=None):
    x0, y0 = int(x - r*4), int(y - r*4); x1, y1 = int(x + r*4) + 1, int(y + r*4) + 1
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0: return im
    ys, xs = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    g = np.exp(-((xs - x)**2 + (ys - y)**2)/(2*(sig or r)**2))[..., None]
    im[Y0:Y1, X0:X1] += g*np.array(col, np.float32)*a
    return im

def fig_layer(im, x, y, s, P, face=1, rim=(0.9, 0.75, 0.5, 0.9), alpha=1.0, shadow=0.0):
    T_, tc = layer()
    if shadow > 0:
        sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (int(x), int(y + 2)), (int(s*170), int(s*26)), 0, 0, 360, 1, -1)
        im = im*(1 - cv2.GaussianBlur(sh, (0, 0), s*30 + 2)[..., None]*shadow*alpha)
    ink_fig(tc, x, y, s, P, face=face, rim=rim)
    fa = arr(T_); return im*(1 - fa[..., 3:4]*alpha) + fa[..., :3]*alpha

def cue_of(cue, **d):
    out = dict(d); out.update(cue or {}); return out

# ---------------------------------------------------------------- BEE: you weigh about the same as a honey bee (s09)
WING_ROOT = (583, 517)
_wm = None
def wing_mask():
    global _wm
    if _wm is None:
        m = np.zeros((H, W), np.float32)
        cv2.fillPoly(m, [np.int32([(590, 520), (520, 470), (420, 420), (330, 410), (290, 430), (330, 465), (430, 500), (520, 525)])], 1)
        _wm = cv2.GaussianBlur(m, (0, 0), 6)
    return _wm

def bee(t, dur, cue=None):
    cu = cue_of(cue, buzz=(0.5, 1.6))
    im = base('bee').copy()
    # warm lamp breathing in the top-left corner
    lamp = np.zeros((H, W), np.float32); cv2.circle(lamp, (140, 40), 260, 1, -1)
    lamp = cv2.GaussianBlur(lamp, (0, 0), 120)[..., None]
    im = im + lamp*np.array([0.10, 0.30, 0.55], np.float32)*(0.18 + 0.05*math.sin(t*7.3)*math.sin(t*2.9))
    # wings: short buzz (fan of rotated copies = blurred flutter) between rest phases
    b0, b1 = cu['buzz']
    buzz = ease((t - b0)/0.15)*(1 - ease((t - b1)/0.2))
    m = wing_mask()[..., None]
    if buzz > 0:
        acc = np.zeros_like(im)
        for a in np.linspace(-11, 11, 7):
            M = cv2.getRotationMatrix2D(WING_ROOT, a*buzz, 1.0)
            acc += cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        acc /= 7
        im = im*(1 - m*buzz) + (acc*0.8 + im*0.2)*m*buzz
    else:   # resting: wings settle with a small slow tremble
        a = 1.2*math.sin(t*5.0)*math.exp(-max(0, t - b1)*0.8)
        M = cv2.getRotationMatrix2D(WING_ROOT, a, 1.0)
        im = im*(1 - m) + cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)*m
    # antennae twitch: tiny rotation of the head-front area
    hm = np.zeros((H, W), np.float32); cv2.ellipse(hm, (765, 560), (70, 60), 0, 0, 360, 1, -1); hm = cv2.GaussianBlur(hm, (0, 0), 14)[..., None]
    a = 1.5*math.sin(t*3.3)*math.sin(t*1.1)
    im = im*(1 - hm) + cv2.warpAffine(im, cv2.getRotationMatrix2D((735, 520), a, 1.0), (W, H), borderMode=cv2.BORDER_REFLECT)*hm
    # you: standing beside the bee on the worktop, looking at it
    P = PO.look(t, 0.15) if t < dur*0.55 else PO.hands_look(t)
    im = fig_layer(im, 1200, 712, 1.3, P, face=-1, rim=(0.45, 0.75, 1.0, 0.9), shadow=0.55)
    return camera(np.clip(im, 0, 1.3), t, dur, 1.0, 1.07, 0.55, 0.62)

# ---------------------------------------------------------------- MINE SHAFT: Haldane's mouse (s13)
_mouse = None
def mice():
    global _mouse
    if _mouse is None:
        f = key_green(cv2.imread(os.path.join(ILL, 'mouse_green.png')).astype(np.float32)/255)
        out = []
        for x0, x1 in ((0, 415), (415, 815), (815, 1280)):
            s = f[:, x0:x1]; ys, xs = np.where(s[..., 3] > 0.5)
            s = s[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5].copy()
            ys, xs = np.where(s[..., 3] > 0.5)
            out.append((s, (xs.mean(), ys.mean()), (xs.mean(), ys.max())))   # sprite, centre, feet
        _mouse = out
    return _mouse

_stars = None
def stars_mask():
    global _stars
    if _stars is None:
        im = base('mineshaft'); lum = im.mean(axis=2)
        top = np.zeros_like(lum); top[:150] = 1
        loc = (lum - cv2.GaussianBlur(lum, (0, 0), 4)) > 0.12
        m = (loc*top).astype(np.float32)
        n, lab = cv2.connectedComponents(m.astype(np.uint8))
        rng = np.random.default_rng(5); ph = rng.uniform(0, 6.3, n + 1).astype(np.float32); sp = rng.uniform(1.5, 4.0, n + 1).astype(np.float32)
        _stars = (cv2.GaussianBlur(m, (0, 0), 1.2), lab, ph, sp)
    return _stars

SHAFT_X, SHAFT_TOP, SHAFT_FLOOR = 945, 175, 1012
def mineshaft(t, dur, cue=None):
    cu = cue_of(cue, drop=4.1, bottom=8.1, shock=9.3, walk=10.4, you=11.9)
    im = base('mineshaft').copy()
    # stars twinkle
    m, lab, ph, sp = stars_mask()
    tw = (0.5 + 0.5*np.sin(ph*1.0 + sp*t))[lab]
    im = im + (m*tw*0.35)[..., None]*np.array([1.0, 0.95, 0.85], np.float32)
    # lanterns flicker (headframe + tunnel)
    for (lx, ly, r) in ((915, 120, 22), (1000, 955, 18)):
        f = 0.75 + 0.15*math.sin(t*11 + lx) + 0.1*math.sin(t*23.7 + ly)
        im = glow_dot(im, lx, ly, r, (0.25, 0.6, 1.0), 0.35*f, sig=r*2.2)
    # the mouse: drops in at the top, falls slowly (air resistance), lands, is stunned, walks away
    (fs, fc, _), (ls, _, lf), (ws, _, wf) = mice()
    td, tb = cu['drop'], cu['bottom']
    sc = 0.24
    shake = 0.0
    if t < td:
        my = SHAFT_TOP - 60; mx = SHAFT_X
    elif t < tb:
        u = (t - td)/(tb - td)
        my = (SHAFT_TOP - 40) + (SHAFT_FLOOR - 30 - (SHAFT_TOP - 40))*(0.25*u + 0.75*u**1.15)
        mx = SHAFT_X + 9*math.sin(t*2.3)
        ang = 14*math.sin(t*1.7) - 8
        im = paste(im, fs, mx, my, fc[0], fc[1], sc, ang, vblur=9*(0.4 + 0.6*min(1, u*3)))
    else:
        dt = t - tb
        shake = math.exp(-dt*7)*math.sin(dt*60)*4
        if t < cu['walk']:
            sq = 1 + 0.25*math.exp(-dt*9)*math.cos(dt*30)
            im = paste(im, ls, SHAFT_X - 8, SHAFT_FLOOR + 2, lf[0], lf[1], sc*0.92, 0)
            mx, my = SHAFT_X, SHAFT_FLOOR - 20
        else:
            w = t - cu['walk']; step = 0.6 + 0.4*abs(math.sin(w*9))
            mx = SHAFT_X - 8 + 46*w; s2 = sc*0.92*(1 - 0.10*min(1, w/2))
            my = SHAFT_FLOOR - 20 - 3*w
            im = paste(im, ws, mx, SHAFT_FLOOR + 2 - 4*w - 2*abs(math.sin(w*9)), wf[0], wf[1], s2, 1.5*math.sin(w*9))
    # camera: wide establishing, then follow the falling mouse down the shaft, then pull back out
    if t < td - 0.6:
        z, px, py = 1.0 + 0.12*ease(t/(td - 0.6)), 960, 480
    elif t < tb + 0.4:
        k = ease((t - (td - 0.6))/0.8)
        fy = min(max((SHAFT_TOP - 60) if t < td else my, 0), H)
        z = 1.12 + (1.9 - 1.12)*k; px = 960 + (SHAFT_X - 960)*k; py = 480 + (fy - 480)*k
    elif t < cu['you']:
        z, px, py = 1.9, SHAFT_X + (mx - SHAFT_X)*0.6, H
    else:
        k = ease((t - cu['you'])/1.6); z = 1.9 + (1.15 - 1.9)*k; px = SHAFT_X + (960 - SHAFT_X)*k; py = H + (560 - H)*k
    im = np.clip(im, 0, 1.3)
    out = cam_follow(im, z, px, py + shake)
    return out

# ---------------------------------------------------------------- CAT vs a seven-storey building (s20)
_win = None
def windows():
    global _win
    if _win is None:
        im = base('cat_building'); b, g_, r = im[..., 0], im[..., 1], im[..., 2]
        m = ((r > 0.62) & (g_ > 0.45) & (b < 0.55) & (r - b > 0.25)).astype(np.uint8)
        m[:, 940:] = 0; m[1000:] = 0
        n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((5, 5), np.uint8)))
        keep = [i for i in range(1, n) if 120 < st[i, cv2.CC_STAT_AREA] < 4000 and st[i, cv2.CC_STAT_HEIGHT] > 14]
        rng = np.random.default_rng(11); sel = rng.choice(keep, size=min(9, len(keep)), replace=False)
        masks = []
        for k, i in enumerate(sel):
            mm = cv2.GaussianBlur((lab == i).astype(np.float32), (0, 0), 2.5)
            masks.append((mm[..., None], rng.uniform(0.3, 5.0), rng.random() < 0.5))
        _win = masks
    return _win

def eyelid(im, cx, cy, rx, ry, close):
    """close an eye by stretching the fur just above it down over the eye"""
    if close <= 0.01: return im
    x0, x1 = cx - rx - 6, cx + rx + 6; y0, y1 = cy - ry - 3*ry, cy + ry + 4
    sub = im[y0:y1, x0:x1].copy(); hh, ww = sub.shape[:2]
    ys, xs = np.mgrid[0:hh, 0:ww].astype(np.float32)
    lid = (cy - ry - y0) + 2*ry*close            # lid edge row
    src_y = np.where(ys < lid, ys*(cy - ry - y0)/max(lid, 1), ys)
    out = cv2.remap(sub, xs, src_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    m = np.zeros((hh, ww), np.float32); cv2.ellipse(m, (ww//2, int(cy - y0)), (rx + 4, int(ry*1.6) + 4 + int(2*ry*close)), 0, 0, 360, 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    im = im.copy(); im[y0:y1, x0:x1] = sub*(1 - m) + out*m; return im

def catbuilding(t, dur, cue=None):
    cu = cue_of(cue, building=3.3, look=dur - 0.5, blink=(2.2,))
    im = base('cat_building').copy()
    # windows switch off / on across the building
    for mm, tt, on0 in windows():
        st = 1.0 if on0 else 0.0
        if t > tt: st = 1 - st
        k = ease((t - tt)/0.08) if t > tt else 0.0
        v = (1 - k)*(1.0 if on0 else 0.0) + k*(0.0 if on0 else 1.0)
        im = im*(1 - mm*(1 - v)*0.82)
    # street lamps flicker softly, moon halo breathes
    for (lx, ly) in ((235, 880), (520, 990), (1462, 1030)):
        im = glow_dot(im, lx, ly, 10, (0.3, 0.65, 1.0), 0.18*(0.8 + 0.2*math.sin(t*9 + lx)), sig=26)
    im = glow_dot(im, 1575, 210, 30, (0.85, 0.9, 1.0), 0.10 + 0.03*math.sin(t*0.9), sig=70)
    # the cat breathes (slow rise of the chest/head)
    x0, x1, y0, y1 = 930, 1460, 0, 1020
    sub = im[y0:y1, x0:x1]; hh, ww = sub.shape[:2]
    ys, xs = np.mgrid[0:hh, 0:ww].astype(np.float32)
    wx = np.clip((xs - 40)/80, 0, 1)*np.clip((ww - xs)/60, 0, 1)
    dy = 3.2*math.sin(t*1.5)*(1 - ys/hh)*wx
    im[y0:y1, x0:x1] = cv2.remap(sub, xs, ys + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    eyes_dy = int(round(3.2*math.sin(t*1.5)*(1 - 190/hh)))
    # blinks, and the eyes catch the light when it looks at you
    bl = 0.0
    for b in cu['blink']:
        d = abs(t - b); bl = max(bl, 1 - d/0.14) if d < 0.14 else bl
    im = eyelid(im, 1081, 180 - eyes_dy, 17, 13, bl); im = eyelid(im, 1167, 199 - eyes_dy, 14, 11, bl)
    lk = ease((t - cu['look'] + 0.6)/0.5)
    for (ex, ey, r) in ((1081, 180, 15), (1167, 199, 12)):
        im = glow_dot(im, ex, ey - eyes_dy, r, (0.10, 0.75, 0.85), (0.06 + 0.2*lk)*(1 - bl), sig=r*1.1)
    # camera: from street level up to the full frame (building + cat), then creep into the eyes
    im = np.clip(im, 0, 1.3)
    k1 = ease(t/cu['building']); k2 = ease((t - cu['building'] - 0.6)/max(0.5, dur - cu['building'] - 0.6))
    z = 1.45 + (1.0 - 1.45)*k1 + 0.42*k2
    px = 700 + (960 - 700)*k1 + (1124 - 960)*k2
    py = 800 + (540 - 800)*k1 + (190 - 540)*k2
    return cam_follow(im, z, px, py)

# ---------------------------------------------------------------- FACE ID: looking for a face 90x bigger (s51)
LENS = (846, 392)
_face = None
def face_dots():
    """dot cloud of the face the phone expects: a big oval in front of the glass, with brow, eye sockets, nose, lips"""
    global _face
    if _face is None:
        rng = np.random.default_rng(2); pts = []
        cx, cy, ax, ay = 965, 500, 400, 470
        for v in np.arange(-1, 1.001, 0.05):
            for u in np.arange(-1, 1.001, 0.04):
                if u*u + v*v*1.0 > 1: continue
                u2, v2 = u + rng.normal(0, 0.006), v + rng.normal(0, 0.006)
                z = math.sqrt(max(0, 1 - u2*u2 - v2*v2))                       # sphere-ish depth
                for ex in (-0.36, 0.36):                                          # eye sockets
                    de = ((u2 - ex)/0.2)**2 + ((v2 + 0.12)/0.11)**2
                    if de < 1: z -= 0.7*(1 - de)
                dn = (u2/0.1)**2 + ((v2 - 0.1)/0.32)**2                           # nose ridge
                if dn < 1: z += 0.35*(1 - dn)
                dm = (u2/0.32)**2 + ((v2 - 0.55)/0.06)**2                         # mouth line
                if dm < 1: z -= 0.5*(1 - dm)
                x = cx + ax*u2*(0.92 + 0.08*z); y = cy + ay*v2*(0.95 + 0.05*z)
                pts.append((x, y, z, math.hypot(x - LENS[0], y - LENS[1])))
        _face = np.array(pts, np.float32)
    return _face

def faceid(t, dur, cue=None):
    cu = cue_of(cue, looking=1.7, bigger=3.2, fail=3.75)
    im = base('faceid_cam').copy()
    # tiny you standing on the glass, lit by the room
    you_x, you_y, you_s = 1010, 880, 0.30
    P = PO.look(t, 0.6) if t < cu['fail'] else PO.hands_look(t)
    im = fig_layer(im, you_x, you_y, you_s, P, face=-1, rim=(0.55, 0.8, 1.0, 0.95), shadow=0.4)
    # sensor wakes: the dot projector next to the lens glows deep red
    wake = ease((t - 0.2)/0.4)
    im = glow_dot(im, LENS[0] + 34, LENS[1], 5, (0.25, 0.2, 1.0), 0.6*wake, sig=7)
    im = glow_dot(im, LENS[0], LENS[1], 4, (1.0, 0.6, 0.4), 0.25*wake, sig=6)
    # dots spread out from the projector, settle into the shape of the face it is looking for
    F = face_dots()
    reach = 1800*ease((t - 0.5)/1.6)
    fail = ease((t - cu['fail'])/0.25); fade = 1 - 0.85*ease((t - cu['fail'] - 0.5)/0.6)
    jit = 26*math.sin((t - cu['fail'])*40)*math.exp(-max(0, t - cu['fail'])*5)*(t > cu['fail'])
    scan = cu['looking'] + ((t - cu['looking'])*0.9 % 1.4)                  # bright scan band sweeping down
    band_y = 40 + (t - cu['looking'])*0.0
    S, c = layer()
    for x, y, z, dist in F:
        if dist > reach: continue
        a = (0.15 + 0.85*max(0.0, z)**1.3)*min(1, (reach - dist)/120)
        if t > cu['looking']:
            by = 40 + 1100*(((t - cu['looking'])/1.4) % 1.0)
            a *= 1 + 1.2*math.exp(-((y - by)/60)**2)
        x2 = x + jit
        r = 1.8 + 2.2*max(0.0, z)
        c.set_source_rgba(0.95, 0.25, 0.35, min(1, a)*0.8*fade); c.arc(x2, y, r, 0, 6.3); c.fill()
    # the few dots that actually land on you flash briefly, then the match fails (no face found)
    hit = ease((t - cu['bigger'])/0.2)*(1 - ease((t - cu['fail'] - 0.4)/0.4))
    for k in range(7):
        hx = you_x - 8 + (k % 3)*8; hy = you_y - 120 + (k//3)*24
        c.set_source_rgba(1.0, 0.45, 0.5, 0.9*hit); c.arc(hx, hy, 2.2, 0, 6.3); c.fill()
    im = add_glow(im, S, sig=5, gain=0.85)
    im = im*(1 - 0.12*fail*math.exp(-max(0, t - cu['fail'])*3))
    return camera(np.clip(im, 0, 1.3), t, dur, 1.0, 1.10, 0.52, 0.62)


# ---------------------------------------------------------------- STRENGTH: you lift a sugar cube, an ant carries a leaf (s46)
_as = None
def ant_sugar():
    global _as
    if _as is None:
        f = key_green(cv2.imread(os.path.join(ILL, 'ant_sugar_green.png')).astype(np.float32)/255)
        out = []
        for x0, x1 in ((0, 700), (700, 1280)):
            s = f[:, x0:x1]; ys, xs = np.where(s[..., 3] > 0.5)
            s = s[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5].copy()
            ys, xs = np.where(s[..., 3] > 0.5)
            out.append((s, (float(xs.mean()), float(ys.max()))))          # sprite, bottom-centre anchor
        _as = out
    return _as

def lift_pose(t, k, face=-1):
    """crouched with hands low (k=0) -> both arms straight up holding something over the head (k=1)"""
    P = PO.crouch(t, max(0.0, 1 - 1.6*k)) if k < 0.62 else PO.stand(t, 0.4)
    for a in ('armN', 'armF'):
        sh = P[a]['sh']; o = 6 if a == 'armN' else -6
        lo = (sh[0] + 34 + o, sh[1] + 150); hi = (sh[0] + 2 + o, sh[1] - 140)
        e = ease(k); wr = (lo[0] + (hi[0] - lo[0])*e, lo[1] + (hi[1] - lo[1])*e)
        P[a] = PO.arm(sh, wr, 'back')
    return P

def antsugar(t, dur, cue=None):
    cu = cue_of(cue, crouch=4.3, lift=6.4, ant=8.8)
    im = base('counter_sugar').copy()
    # warm lamp breathing top right, moon window
    im = glow_dot(im, 1820, 110, 40, (0.25, 0.55, 1.0), 0.10 + 0.03*math.sin(t*6.1)*math.sin(t*2.3), sig=120)
    (ant, aa), (cube, ca) = ant_sugar()
    S_ = 0.8; FY = 840
    # you walk in from the right to the cube, crouch, lift it over your head
    x = 1500 - 330*ease(t/2.6)
    if t < 2.6: P = PO.walk(t, 0.8)
    elif t < cu['crouch']: P = PO.look(t, -0.4)
    else:
        k = ease((t - cu['lift'])/1.2) if t > cu['lift'] else 0.0
        P = lift_pose(t, k)
        if t > cu['crouch'] and t < cu['lift']: P = lift_pose(t, 0.0)
    k = ease((t - cu['lift'])/1.2) if t > cu['lift'] else 0.0
    bob = 6*math.sin((t - cu['lift'] - 1.2)*3.2)*(t > cu['lift'] + 1.2)
    cx = 1080 + (x - 1080)*k
    cyb = FY + 2 - (FY + 2 - (FY - 505*S_ + bob))*k       # bottom of the cube: on the counter -> above the head
    # ant walks in from the left carrying its leaf
    ta = t - cu['ant']
    if ta > 0:
        axp = -380 + 300*ta; ab = 4*abs(math.sin(ta*9))
        im = paste(im, ant, axp, FY - 24 - ab, aa[0], aa[1], 0.8, 1.2*math.sin(ta*9))
    im = fig_layer(im, x, FY, S_, P, face=-1, rim=(0.45, 0.65, 1.0, 0.9), shadow=0.5)
    if k > 0:
        sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (int(cx), FY + 4), (int(150*(1 - 0.5*k)), 20), 0, 0, 360, 1, -1)
        im = im*(1 - cv2.GaussianBlur(sh, (0, 0), 18)[..., None]*0.35*(1 - k))
    im = paste(im, cube, cx, cyb, ca[0], ca[1], 0.72, -3*k*math.sin(t*2.1))
    # camera: close on you, opening wide when the ant comes in
    o = ease((t - cu['ant'] + 0.4)/2.2)
    z = 1.35 - 0.3*o; px = 1180 - 330*o; py = 620 - 40*k + 60*o
    return cam_follow(np.clip(im, 0, 1.3), z, px, py)

# ---------------------------------------------------------------- NOTHING 2 CM TALL LOOKS LIKE US (s63)
def creatures(t, dur, cue=None):
    cu = cue_of(cue, you=3.7, wide=6.1)
    im = base('tiny_creatures').copy()
    im = glow_dot(im, 1405, 50, 40, (0.85, 0.9, 1.0), 0.06 + 0.03*math.sin(t*0.8), sig=90)
    for fxf in (FXM.breathe((150, 560), 70, 0.035, 0.7), FXM.breathe((540, 600), 40, 0.06, 1.6), FXM.breathe((1555, 625), 70, 0.04, 3.0)):
        im = fxf(im, None, t, 0, 1.0)
    im = FXM.swing((1690, 560, 1800, 640), (1760, 620), 4.0, 5.0)(im, None, t, 0, 1.0)            # ant's antennae
    im = FXM.swing((1610, 560, 1700, 660), (1600, 630), 1.6, 7.0)(im, None, t, 0, 1.0)            # shrew's snout
    im = glow_dot(im, 1250, 585, 18, (1.0, 0.95, 0.85), 0.10*(0.5 + 0.5*math.sin(t*1.3)), sig=22)   # moon glint on the beetle
    for ex, ey in ((235, 545), (545, 498)):
        im = glow_dot(im, ex, ey, 6, (0.6, 0.85, 1.0), 0.12*(0.6 + 0.4*math.sin(t*2 + ex)), sig=8)
    # you: walk into the empty patch between the frog and the beetle, look around at your neighbours
    on = ease((t - cu['you'] + 1.2)/0.4)
    if on > 0:
        x = 1080 - 130*ease((t - cu['you'] + 1.2)/1.6)
        P = PO.walk(t, 0.6) if t < cu['you'] + 0.4 else (PO.look(t, 0.1) if t < cu['wide'] else PO.hands_look(t))
        fc = -1 if t < cu['you'] + 1.6 else 1
        im = fig_layer(im, x, 655, 0.33, P, face=fc, rim=(0.6, 0.75, 1.0, 0.95), shadow=0.4, alpha=on)
    # camera: a slow pan along the log from the spider to the ant, back to you, then wide
    p1 = ease(t/max(0.5, cu['you'] - 0.6)); p2 = ease((t - cu['you'] + 0.6)/1.4); p3 = ease((t - cu['wide'])/2.0)
    px = 330 + (1600 - 330)*p1 + (950 - 1600)*p2 + (960 - 950)*p3
    z = 2.1 - 0.2*p2 - 0.8*p3
    py = 580 + (540 - 580)*p3
    return cam_follow(np.clip(im, 0, 1.3), z, px, py)

SCENES = {'fridge': (fridge, 8.0), 'coldfloor': (coldfloor, 8.0), 'touch': (touch, 8.0),
          'bee': (bee, 3.8), 'mineshaft': (mineshaft, 13.5), 'catbuilding': (catbuilding, 6.0), 'faceid': (faceid, 4.6),
          'antsugar': (antsugar, 12.7), 'creatures': (creatures, 9.3)}
def render(name, t, dur=None, cue=None):
    fn, d0 = SCENES[name]; return fn(t, dur or d0, cue)
def frame(name, t):
    return finish(np.ascontiguousarray(render(name, t).astype(np.float32)), t)

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[3].split(',')]
        row = [cv2.resize(np.clip(frame(sys.argv[2], t)*255, 0, 255).astype(np.uint8), (640, 360)) for t in ts]
        cv2.imwrite(sys.argv[4], np.vstack([np.hstack(row[i:i + 3]) for i in range(0, len(row), 3)]))
    else:
        name, out = sys.argv[2], sys.argv[3]; fn, dur = SCENES[name]
        tmp = os.path.join(os.environ.get('TE_TMP', '/tmp/te'), f'ill2_{name}'); os.makedirs(tmp, exist_ok=True)
        for i in range(int(dur*24)):
            cv2.imwrite(f'{tmp}/{i:05d}.jpg', np.clip(frame(name, i/24)*255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
        os.system(f'ffmpeg -v error -y -framerate 24 -i {tmp}/%05d.jpg -c:v libx264 -crf 18 -pix_fmt yuv420p {out}')
