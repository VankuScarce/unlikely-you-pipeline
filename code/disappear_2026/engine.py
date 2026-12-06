"""Render engine for 'Could You Disappear Completely in 2026?' (adapted from engine_v4):
2.5D parallax plates + ink 'you' figure + animated plate fx + dark-glass DAY / PINGS HUD.
1920x1080 @ 24 fps."""
import json, math, os, random, sys
from pathlib import Path
import cairo, cv2, numpy as np

R = Path(__file__).resolve().parent
ROOT = R.parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import envload  # noqa

EP = os.environ['EP_DIR']
sys.path.insert(0, str(R))
sys.path.insert(0, str(ROOT / 'code' / 'plane_landing'))
sys.path.insert(0, str(ROOT / 'code' / 'characters'))
import cam25d

W, H = 1920, 1080
cam25d.W, cam25d.H = W, H
import ep03
from ep03 import ink_fig, INK
from rig import ellipse
import poses as PO

FPS = 24
PL = os.path.join(EP, 'long', 'plates')
TL = json.load(open(os.path.join(EP, 'long', 'build', 'timeline.json'), encoding='utf-8'))
LINE = {s['id']: s for s in TL['lines']}
TOTAL = TL['total']

RIM_MOON = (0.58, 0.78, 1.0, 0.80)
RIM_CYAN = (0.45, 0.86, 1.0, 0.88)
RIM_WARM = (1.0, 0.64, 0.30, 0.85)
RIM_DAWN = (1.0, 0.82, 0.58, 0.82)
RIM_NEON = (0.96, 0.36, 0.34, 0.82)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def clamp(x, a=0.0, b=1.0):
    return min(max(x, a), b)


def lerp(a, b, k):
    return a + (b - a) * k


def T(line, word=None, k=0, off=0.0):
    seg = LINE[line]
    if word is None:
        return seg['words'][0]['s'] - 0.12 + off
    ms = [w for w in seg['words'] if word.lower() in w['w'].lower()]
    if not ms:
        raise KeyError(f'{word!r} not in {line}: ' + ' '.join(w['w'] for w in seg['words']))
    return ms[min(k, len(ms) - 1)]['s'] - 0.06 + off


def TE(line, word=None, k=-1, off=0.0):
    seg = LINE[line]
    if word is None:
        return seg['words'][-1]['e'] + off
    ms = [w for w in seg['words'] if word.lower() in w['w'].lower()]
    if not ms:
        return seg['words'][-1]['e'] + off
    return ms[k]['e'] + off


_plates = {}


def plate(name):
    if name in _plates:
        v = _plates.pop(name)
        _plates[name] = v
        return v
    while len(_plates) >= 6:
        _plates.pop(next(iter(_plates)))
    cam25d._cache.clear()
    im, d = cam25d.load(os.path.join(PL, name + '.png'))
    _plates[name] = (im, d)
    return im, d


def dof_fast(img, dw, f, a):
    if a <= 0.3:
        return img
    coc = np.clip(np.abs(dw - f) * a, 0, a)
    h, w = img.shape[:2]
    i2 = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    c2 = cv2.resize(coc, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    levels = [0, 1.5, 3.5, 7, 12, 18]
    levels = [l for l in levels if l <= a + 0.01] or [0]
    if levels[-1] < a:
        levels.append(a)
    blurs = [i2 if l == 0 else cv2.GaussianBlur(i2, (0, 0), l / 2) for l in levels]
    L = np.array(levels, np.float32)
    idx = np.clip(np.searchsorted(L, c2) - 1, 0, len(L) - 2)
    lo = L[idx]
    hi = L[idx + 1]
    k = ((c2 - lo) / np.maximum(hi - lo, 1e-6))[..., None]
    out = np.zeros_like(i2)
    for i in range(len(L) - 1):
        m = (idx == i)[..., None]
        out += m * ((1 - k) * blurs[i] + k * blurs[i + 1])
    up = cv2.resize(out, (w, h), interpolation=cv2.INTER_LINEAR)
    s = np.clip(1 - coc / 1.5, 0, 1)[..., None]
    return img * s + up * (1 - s)


cv2.setNumThreads(1)


class Fig:
    def __init__(s, x, y, h, pose, face=1, rim=RIM_MOON, wind=0.0, ground=True, fists=False, shadow=0.38, dv=None, alpha=1.0):
        s.x, s.y, s.h, s.pose, s.face, s.rim, s.wind, s.ground, s.fists, s.shadow, s.dv, s.alpha = (
            x, y, h, pose, face, rim, wind, ground, fists, shadow, dv, alpha
        )

    def at(s, t, u):
        v = lambda q: q(t, u) if callable(q) else q
        return v(s.x), v(s.y), v(s.h), v(s.face), v(s.alpha)


def draw_figs(im, d, figs, t, u, k):
    if not figs:
        return im, d, None
    sh, sw = d.shape
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    ctx = cairo.Context(surf)
    ctx.scale(k, k)
    shadow = cairo.ImageSurface(cairo.FORMAT_A8, sw, sh)
    sctx = cairo.Context(shadow)
    sctx.scale(k, k)
    dvs = []
    for F in figs:
        x, y, hh, face, al = F.at(t, u)
        if al <= 0.01:
            continue
        s = hh * H / 520.0
        P = F.pose(t, u)
        dv = F.dv if F.dv is not None else float(d[int(clamp(y * k, 0, sh - 1)), int(clamp(x * k, 0, sw - 1))])
        dvs.append(dv)
        if F.ground and F.shadow:
            g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
            g.add_color_stop_rgba(0, 0, 0, 0, F.shadow * al)
            g.add_color_stop_rgba(1, 0, 0, 0, 0)
            sctx.save()
            sctx.translate(x, y + 2 * s)
            sctx.scale(115 * s, 18 * s)
            sctx.arc(0, 0, 1, 0, 2 * math.pi)
            sctx.set_source(g)
            sctx.fill()
            sctx.restore()
        if al < 1:
            ctx.push_group()
        ctx.save()
        if F.rim:
            o = max(0.7, 3.0 * s)
            ctx.push_group()
            ep03._ink_fig(ctx, x + o * face, y - o * 0.7, s, P, face, 'you', F.wind, False)
            m = ctx.pop_group()
            ctx.set_source_rgba(*F.rim)
            ctx.mask(m)
        ep03._ink_fig(ctx, x, y, s, P, face, 'you', F.wind, False)
        ctx.restore()
        if al < 1:
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(al)
    surf.flush()
    shadow.flush()
    L = np.ndarray((sh, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :sw].astype(np.float32) / 255
    S = np.ndarray((sh, shadow.get_stride()), np.uint8, shadow.get_data())[:, :sw].astype(np.float32) / 255
    a = L[..., 3]
    M = np.float32([[1, 0, 10 * k], [0, 1, 6 * k]])
    ds = cv2.GaussianBlur(cv2.warpAffine(a, M, (sw, sh)), (0, 0), 5 * k)
    out = im * (1 - np.clip(S + 0.30 * ds, 0, 0.85))[..., None]
    out = out * (1 - a[..., None]) + L[..., :3]
    d2 = d
    if dvs:
        m = a > 0.3
        if m.any():
            d2 = d.copy()
            d2[m] = dvs[0]
    return out, d2, (dvs[0] if dvs else None)


class Shot:
    def __init__(s, t0, plate, cam, figs=(), pre=(), post=(), tin='cut', hud=True, a=2.6, f=None, hand=1.0, grade=None, name=''):
        s.t0, s.plate, s.cam, s.figs, s.pre, s.post = t0, plate, cam, list(figs), list(pre), list(post)
        s.tin, s.hud, s.a, s.f, s.hand, s.grade, s.name = tin, hud, a, f, hand, grade, name
        s.t1 = None
        s.seed = random.Random(name or plate).random() * 100


def cam_at(keys, u):
    if isinstance(keys, dict):
        return dict(keys)
    if u <= keys[0][0]:
        return dict(keys[0][1])
    for (u0, a), (u1, b) in zip(keys, keys[1:]):
        if u <= u1:
            kk = ease((u - u0) / max(u1 - u0, 1e-6))
            out = dict(a)
            for n in b:
                out[n] = a.get(n, b[n]) + (b[n] - a.get(n, b[n])) * kk
            return out
    return dict(keys[-1][1])


IMPULSES = []


def shake_at(t):
    x = y = r = 0.0
    for tb, st in IMPULSES:
        dt = t - tb
        if 0 <= dt < 1.1:
            e = st * math.exp(-dt * 5.2)
            x += e * math.sin(dt * 61)
            y += e * math.sin(dt * 47 + 1)
            r += e * 0.25 * math.sin(dt * 39 + 2)
    return x, y, r


def render_plate_shot(sh, t, u):
    im, d = plate(sh.plate)
    k = d.shape[1] / W
    im = im.copy() if sh.pre else im
    for fx in sh.pre:
        im = fx(im, d, t, u, k)
    im, d2, dv = draw_figs(im, d, sh.figs, t, u, k)
    c = cam_at(sh.cam, u)
    if getattr(sh, 'follow', None):
        fi, ox, oy = sh.follow
        fx_, fy_, _, _, _ = sh.figs[fi].at(t, u)
        c['cx'] = (fx_ + ox) / W
        c['cy'] = (fy_ + oy) / H
    z = c.get('z', 1.0)
    hd = sh.hand
    sx, sy, sr = shake_at(t)
    base = max(W / d.shape[1], H / d.shape[0])
    c['cx'] = c.get('cx', 0.5) + (hd * 2.8 * math.sin(t * 0.41 + sh.seed) + 20 * sx) / (d.shape[1] * base * z)
    c['cy'] = c.get('cy', 0.5) + (hd * 2.0 * math.sin(t * 0.33 + sh.seed * 1.7) + 20 * sy) / (d.shape[0] * base * z)
    c['rot'] = c.get('rot', 0.0) + hd * 0.11 * math.sin(t * 0.27 + sh.seed) + 0.85 * sr
    if 'd0' not in c:
        c['d0'] = dv if dv is not None else 0.45
    fr, dw, _ = cam25d.warp(im, d2, c)
    a = c.get('a', sh.a)
    f = c.get('f', sh.f if sh.f is not None else (dv if dv is not None else 0.55))
    fr = dof_fast(fr, dw, f, a)
    for fx in sh.post:
        fr = fx(fr, t, u)
    return fr


def dir_blur(fr, L, axis=1):
    if L < 2:
        return fr
    small = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    n = max(1, int(L / 4))
    kern = np.ones((1, n), np.float32) / n if axis == 1 else np.ones((n, 1), np.float32) / n
    small = cv2.filter2D(small, -1, kern)
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)


def whip(fr, k, sign=1):
    if k <= 0.01:
        return fr
    sh = int(sign * k * k * 420)
    fr = np.roll(fr, sh, axis=1)
    b = dir_blur(fr, 40 + 340 * k)
    return fr * (1 - min(1, k * 1.6)) + b * min(1, k * 1.6)


def apply_transitions(fr, sh, nxt, t):
    dt0 = t - sh.t0
    dt1 = sh.t1 - t
    tin = sh.tin
    tout = nxt.tin if nxt else 'cut'
    if tin == 'black':
        fr = fr * ease(dt0 / 0.45)
    if tin == 'slowblack':
        fr = fr * ease(dt0 / 1.2)
    if tout in ('black', 'slowblack') and dt1 < 0.35:
        fr = fr * ease(dt1 / 0.35)
    if tout == 'fadeout' and dt1 < 1.2:
        fr = fr * ease(dt1 / 1.2)
    if tin == 'whip' and dt0 < 0.22:
        fr = whip(fr, 1 - dt0 / 0.22, -1)
    if tout == 'whip' and dt1 < 0.22:
        fr = whip(fr, 1 - dt1 / 0.22, -1)
    if tin == 'flash' and dt0 < 0.35:
        a = (1 - dt0 / 0.35) ** 2 * 0.42
        fr = fr + (np.array([0.62, 0.78, 0.95], np.float32) - fr) * a
    if tin == 'zoom' and dt0 < 0.3:
        kk = 1 - dt0 / 0.3
        s = 1 + 0.10 * kk * kk
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        fr = fr * (1 - 0.5 * kk) + cv2.GaussianBlur(fr, (0, 0), 6) * 0.5 * kk
    if tin == 'dip' and dt0 < 0.18:
        fr = fr * ease(dt0 / 0.18)
    if tout == 'dip' and dt1 < 0.14:
        fr = fr * ease(dt1 / 0.14)
    return fr


_vig = None


def finish(fr, t, grade=None):
    global _vig
    if grade:
        ex = grade.get('ex', 1.0)
        tint = np.array(grade.get('tint', (1, 1, 1)), np.float32)
        fr = fr * ex * tint
        if grade.get('sat') is not None:
            g = fr.mean(axis=2, keepdims=True)
            fr = g + (fr - g) * grade['sat']
    if _vig is None:
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xs - W / 2) / (W / 2)) ** 2 + ((ys - H / 2) / (H / 2)) ** 2)
        _vig = (1 - 0.30 * np.clip(r - 0.52, 0, 1) ** 1.6)[..., None].astype(np.float32)
    fr = fr * _vig
    rng = np.random.default_rng(int(t * 1000))
    n = cv2.resize(rng.normal(0, 0.013, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(fr + n * (0.4 + 0.6 * fr), 0, 1)


# ------------------------------------------------------------------ HUD: DAY N · HH:MM + PINGS
HUD_DAY = []     # (t, day_int, hour_min_minutes)
HUD_PINGS = []   # (t, count_int)
HUD_SPIN = []    # (t0, t1)


def stepval(keys, t):
    v = keys[0][1]
    for tk, val in keys:
        if t >= tk:
            v = val
        else:
            break
    return v


def key_day_time(keys, t):
    if t <= keys[0][0]:
        return keys[0][1], keys[0][2]
    for (t0, d0, m0), (t1, d1, m1) in zip(keys, keys[1:]):
        if t <= t1:
            if d0 == d1:
                m = m0 + (m1 - m0) * clamp((t - t0) / max(t1 - t0, 1e-6))
                return d0, m
            return d0, m0
    return keys[-1][1], keys[-1][2]


def fmt_hm(m):
    m = int(m) % 1440
    h = m // 60
    mi = m % 60
    return f'{h:02d}:{mi:02d}'


def hud(fr, t, alpha):
    if alpha <= 0.01 or not HUD_DAY:
        return fr
    day, hm = key_day_time(HUD_DAY, t)
    pings = int(stepval(HUD_PINGS, t)) if HUD_PINGS else 0
    for a, b in HUD_SPIN:
        if a <= t < b:
            r = random.Random(int(t * 24))
            day = r.randint(1, 14)
            hm = r.randint(0, 1439)
    left_txt = f'DAY {day} · {fmt_hm(hm)}'
    right_txt = f'{pings} PING' if pings == 1 else f'{pings} PINGS'

    x0, y0, hgt = 54, 46, 56
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 520, 120)
    ctx = cairo.Context(surf)
    ep03.font(ctx, 25)
    e1 = ctx.text_extents(left_txt).x_advance
    e2 = ctx.text_extents(right_txt).x_advance
    wdt = int(26 + e1 + 28 + 26 + e2 + 26)

    def rr(c, x, y, w, h, r):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
        c.close_path()

    crop = fr[y0:y0 + hgt, x0:x0 + wdt]
    gl = cv2.GaussianBlur(crop, (0, 0), 14) * 0.36 + np.array([0.05, 0.035, 0.03], np.float32)
    rr(ctx, 0, 0, wdt, hgt, hgt / 2)
    ctx.set_source_rgba(1, 1, 1, 1)
    ctx.fill()
    surf.flush()
    mask = np.ndarray((120, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:hgt, :wdt, 3].astype(np.float32) / 255
    fr = fr.copy()
    fr[y0:y0 + hgt, x0:x0 + wdt] = crop * (1 - mask[..., None] * alpha) + gl * mask[..., None] * alpha

    surf2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, wdt + 4, hgt + 4)
    c2 = cairo.Context(surf2)
    rr(c2, 0.5, 0.5, wdt - 1, hgt - 1, hgt / 2 - 0.5)
    c2.set_line_width(1.2)
    c2.set_source_rgba(1, 1, 1, 0.18)
    c2.stroke()
    cream = (0.95, 0.94, 0.90, 1)
    col_ping = (0.36, 0.88, 1.0, 1) if pings == 0 else (0.98, 0.54, 0.24, 1)
    ep03.ltext(c2, left_txt, 24, 37, 25, cream)
    x = 24 + e1 + 14
    c2.arc(x, 28, 2.5, 0, math.tau)
    c2.set_source_rgba(1, 1, 1, 0.45)
    c2.fill()
    x += 18
    # Small radar pulse glyph
    c2.set_source_rgba(*col_ping)
    c2.arc(x + 4, 28, 4.2, 0, math.tau)
    c2.fill()
    c2.set_line_width(1.8)
    c2.arc(x + 4, 28, 9.0, -0.9, 0.9)
    c2.stroke()
    ep03.ltext(c2, right_txt, x + 22, 37, 25, col_ping)
    surf2.flush()
    L = np.ndarray((hgt + 4, surf2.get_stride() // 4, 4), np.uint8, surf2.get_data())[:, :wdt + 4].astype(np.float32) / 255
    reg = fr[y0:y0 + hgt + 4, x0:x0 + wdt + 4]
    fr[y0:y0 + hgt + 4, x0:x0 + wdt + 4] = reg * (1 - L[..., 3:4] * alpha) + L[..., :3] * alpha
    return fr
