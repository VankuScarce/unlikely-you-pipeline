"""Plate effects. pre-effects: f(im, d, t, u, k) on the work-res plate (design coords * k);
post-effects: f(frame, t, u) on the 1920x1080 frame. Colours are BGR."""
import math, random
import numpy as np, cv2, cairo
from engine import W, H, ease, clamp, IMPULSES

def _blob(shape, pts, r):
    m = np.zeros(shape, np.float32)
    for (x, y) in pts: cv2.circle(m, (int(x), int(y)), max(1, int(r)), 1.0, -1)
    return cv2.GaussianBlur(m, (0, 0), max(1, r*0.8))

def eyes(pts, r=22, col=(0.05, 0.55, 0.45), base=0.55, pulse=0.25, open_at=None, blinks=(), gain=1.0):
    """glowing cat eyes (design px points). open_at: absolute time the eyes open (closed before).
    blinks: absolute times of quick blinks."""
    cache = {}
    def f(im, d, t, u, k):
        key = im.shape
        if key not in cache:
            cache[key] = (_blob(im.shape[:2], [(x*k, y*k) for x, y in pts], r*k*1.1),
                          cv2.GaussianBlur(_blob(im.shape[:2], [(x*k, y*k) for x, y in pts], r*k*1.4), (0, 0), r*k*1.2))
        m, glow = cache[key]
        o = 1.0
        if open_at is not None: o = ease((t - open_at)/0.35)
        for b in blinks:
            dt = abs(t - b)
            if dt < 0.12: o = min(o, dt/0.12)
        im = im*(1 - m[..., None]*(1 - o)*0.88)
        g = (base + pulse*math.sin(t*1.7))*o*gain
        return im + (glow*g)[..., None]*np.array(col, np.float32)
    return f

def glow_pulse(rect, amt=0.10, speed=1.3, thresh=0.78):
    """brighten the bright pixels inside rect (design px x0,y0,x1,y1) - a screen breathing"""
    cache = {}
    def f(im, d, t, u, k):
        if im.shape not in cache:
            x0, y0, x1, y1 = [int(v*k) for v in rect]
            lum = im.mean(axis=2); m = np.zeros(im.shape[:2], np.float32)
            m[y0:y1, x0:x1] = (lum[y0:y1, x0:x1] > thresh)
            cache[im.shape] = cv2.GaussianBlur(m, (0, 0), 6*k)
        m = cache[im.shape]
        return im*(1 + m[..., None]*amt*(0.5 + 0.5*math.sin(t*speed)))
    return f

def sway(y0, y1, amp=3.0, speed=1.1, wl=120):
    """carpet fibres swaying: horizontal displacement for rows y0..y1 (design px), stronger near the camera"""
    def f(im, d, t, u, k):
        h, w = im.shape[:2]
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        wgt = np.clip((ys/k - y0)/(y1 - y0), 0, 1)*(0.4 + 0.6*d)
        dx = amp*k*wgt*np.sin(t*speed + xs/(wl*k) + ys/(260*k))
        return cv2.remap(im, xs + dx, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return f

def shimmer(rect, amp=2.0):
    """heat haze inside rect (design px)"""
    def f(im, d, t, u, k):
        x0, y0, x1, y1 = [int(v*k) for v in rect]
        sub = im[y0:y1, x0:x1]
        hh, ww = sub.shape[:2]
        ys, xs = np.mgrid[0:hh, 0:ww].astype(np.float32)
        dx = amp*k*np.sin(ys/(9*k) - t*6.0)*np.sin(xs/(40*k) + t*1.3)
        im = im.copy(); im[y0:y1, x0:x1] = cv2.remap(sub, xs + dx, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return im
    return f

def wobble(c, rx, ry, hits, amp=7.0):
    """water drop wobbling (design px centre, radii) after each hit time"""
    def f(im, d, t, u, k):
        a = 0.0
        for th in hits:
            dt = t - th
            if dt >= 0: a += amp*math.exp(-dt*2.2)*math.sin(dt*14)
        a += 0.8*math.sin(t*2.1)
        if abs(a) < 0.05: return im
        cx, cy, Rx, Ry = c[0]*k, c[1]*k, rx*k*1.25, ry*k*1.25
        x0, x1 = int(cx - Rx), int(cx + Rx); y0, y1 = int(cy - Ry), int(cy + Ry)
        sub = im[y0:y1, x0:x1]; hh, ww = sub.shape[:2]
        ys, xs = np.mgrid[0:hh, 0:ww].astype(np.float32)
        nx = (xs - ww/2)/(ww/2); ny = (ys - hh/2)/(hh/2); r = np.sqrt(nx*nx + ny*ny)
        m = np.clip(1 - r, 0, 1)**0.7
        sx = 1 + a*0.012*m; sy = 1 - a*0.012*m
        mx = ww/2 + (xs - ww/2)/sx; my = hh/2 + (ys - hh/2)/sy + a*0.6*k*m
        im = im.copy(); im[y0:y1, x0:x1] = cv2.remap(sub, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return im
    return f

def drip(nozzle, floor_y, impacts, fall=0.42, rmax=11):
    """a drop grows at the nozzle, falls and splashes at floor_y at each impact time (design px)"""
    def f(im, d, t, u, k):
        sh, sw = im.shape[:2]
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh); c = cairo.Context(s); c.scale(k, k)
        nx, ny = nozzle
        prev = [-9.0] + list(impacts)
        for i, ti in enumerate(impacts):
            t_start = max(prev[i] + 0.05, ti - fall - 2.2)
            if t < t_start or t > ti + 0.8: continue
            if t < ti - fall:     # growing
                g = clamp((t - t_start)/max(ti - fall - t_start, 0.1)); r = rmax*(0.35 + 0.65*g); y = ny + r*0.9
            elif t < ti:          # falling
                q = (t - (ti - fall))/fall; r = rmax; y = ny + rmax + (floor_y - ny - rmax)*q*q
            else:
                y = None
            if y is not None:
                c.save(); c.translate(nx, y); c.scale(r*0.85, r*1.15)
                c.arc(0, 0, 1, 0, 2*math.pi); c.set_source_rgba(0.85, 0.80, 0.72, 0.55); c.fill(); c.restore()
                c.arc(nx - r*0.3, y - r*0.35, r*0.25, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
            else:                 # splash crown + droplets
                q = (t - ti)/0.8
                c.save(); c.translate(nx, floor_y); c.scale(1, 0.32)
                c.arc(0, 0, 18 + 120*q, 0, 2*math.pi); c.set_line_width(4*(1 - q)); c.set_source_rgba(1, 0.95, 0.9, 0.7*(1 - q)); c.stroke(); c.restore()
                rnd = random.Random(i)
                for j in range(9):
                    vx = rnd.uniform(-90, 90); vy = rnd.uniform(-260, -120); tt = q*0.8
                    px = nx + vx*tt; py = floor_y + vy*tt + 0.5*900*tt*tt
                    if py < floor_y + 4:
                        c.arc(px, py, rnd.uniform(2, 4.5)*(1 - q*0.5), 0, 2*math.pi); c.set_source_rgba(1, 0.97, 0.92, 0.8*(1 - q)); c.fill()
        s.flush()
        L = np.ndarray((sh, s.get_stride()//4, 4), np.uint8, s.get_data())[:, :sw].astype(np.float32)/255
        return im*(1 - L[..., 3:4]) + L[..., :3]
    return f

def second_hand(c, r, col=(0.15, 0.18, 0.75)):
    """clock second hand ticking (design px centre, radius). y squashed a little for perspective"""
    def f(im, d, t, u, k):
        sec = math.floor(t) + min(1.0, (t % 1.0)/0.08)
        over = 0.03*math.exp(-((t % 1.0))*20)*math.sin((t % 1.0)*60)
        a = (sec + over)/60*2*math.pi + 0.7
        sh, sw = im.shape[:2]
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh); cx = cairo.Context(s); cx.scale(k, k)
        cx.translate(*c); cx.scale(1, 0.98)
        cx.move_to(-0.18*r*math.sin(a), 0.18*r*math.cos(a)); cx.line_to(0.86*r*math.sin(a), -0.86*r*math.cos(a))
        cx.set_line_width(3.2); cx.set_source_rgba(col[2], col[1], col[0], 0.95); cx.stroke()
        cx.arc(0, 0, 7, 0, 2*math.pi); cx.fill()
        s.flush()
        L = np.ndarray((sh, s.get_stride()//4, 4), np.uint8, s.get_data())[:, :sw].astype(np.float32)/255
        return im*(1 - L[..., 3:4]) + L[..., :3]
    return f

def windows_off(t0, t1, seed=3):
    """lit windows of the night city switch off one by one between t0 and t1"""
    cache = {}
    def f(im, d, t, u, k):
        if im.shape not in cache:
            lum = im.mean(axis=2); warm = (im[..., 2] > im[..., 0] + 0.12) & (lum > 0.42)
            n, lab = cv2.connectedComponents(warm.astype(np.uint8))
            rnd = random.Random(seed); offs = np.array([9e9] + [rnd.uniform(t0, t1) for _ in range(n - 1)], np.float32)
            cache[im.shape] = (lab, offs)
        lab, offs = cache[im.shape]
        dark = (offs[lab] < t).astype(np.float32)
        dark = cv2.dilate(dark, np.ones((3, 3), np.uint8))
        dark = cv2.GaussianBlur(dark, (0, 0), 1.5)
        return im*(1 - 0.72*dark[..., None])
    return f

def heartbeat(t0, bpm=110, amt=0.018):
    def f(fr, t, u):
        ph = ((t - t0)*bpm/60) % 1.0
        b = math.exp(-ph*9) + 0.6*math.exp(-max(0, ph - 0.22)*9)*(ph > 0.22)
        s = 1 + amt*b
        M = cv2.getRotationMatrix2D((W/2, H/2), 0, s)
        return cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return f

def frosted(k0=0.0):
    def f(fr, t, u):
        q = ease((u - k0)/0.25) if k0 else 1.0
        b = cv2.GaussianBlur(fr, (0, 0), 3 + 22*q)
        bloom = cv2.GaussianBlur(np.clip(b - 0.45, 0, 1), (0, 0), 30)*1.4*q
        return np.clip(fr*(1 - q) + b*q + bloom, 0, 1)
    return f

def darken_over(t0, t1, to=0.55):
    def f(fr, t, u):
        return fr*(1 - (1 - to)*ease((t - t0)/max(t1 - t0, 1e-3)))
    return f

def moblur(axis=1, amt=30):
    from engine import dir_blur
    def f(fr, t, u):
        return fr*0.4 + dir_blur(fr, amt, axis)*0.6
    return f

def heart_glow(c, r, t0, hz=6.0, col=(0.10, 0.18, 0.75), amt=0.35):
    """a fast warm heartbeat glowing through the fur at design point c (shrew: 1000+ bpm, shown as a rapid flutter)"""
    cache = {}
    def f(im, d, t, u, k):
        if t < t0: return im
        if im.shape not in cache:
            m = np.zeros(im.shape[:2], np.float32); cv2.circle(m, (int(c[0]*k), int(c[1]*k)), int(r*k), 1.0, -1)
            cache[im.shape] = cv2.GaussianBlur(m, (0, 0), r*k*0.6)[..., None]
        m = cache[im.shape]
        ph = ((t - t0)*hz) % 1.0
        b = math.exp(-ph*6)*ease((t - t0)/0.4)
        return im + m*np.array(col, np.float32)*amt*b + m*im*0.25*b
    return f

def neurons(c, t_on, t_in0, t_in1, t_lose0, t_lose1, n=90, R=760, seed=4):
    """glowing brain cells around design point c: they gather into a grain-sized speck (the cells keep their size)
    and then almost all of them go dark"""
    rng = np.random.default_rng(seed)
    cells = []
    for i in range(n):
        a = rng.uniform(0, 2*math.pi); rr = R*math.sqrt(rng.uniform(0.04, 1.0))
        p = (c[0] + rr*math.cos(a), c[1] + rr*math.sin(a)*0.62)
        dend = []
        for j in range(int(rng.integers(3, 6))):
            ang = rng.uniform(0, 2*math.pi); L = rng.uniform(30, 75); pts = [(0.0, 0.0)]
            for s in range(4):
                ang += rng.normal(0, 0.45); pts.append((pts[-1][0] + L/4*math.cos(ang), pts[-1][1] + L/4*math.sin(ang)))
            dend.append(pts)
        cells.append((p, dend, rng.uniform(0, 6.3), rng.random() < 0.05))
    links = [(i, j) for i in range(n) for j in range(i + 1, n)
             if math.hypot(cells[i][0][0] - cells[j][0][0], cells[i][0][1] - cells[j][0][1]) < 150 and rng.random() < 0.55]
    def f(im, d, t, u, k):
        on = ease((t - t_on)/0.8)
        if on <= 0: return im
        g = ease((t - t_in0)/max(0.1, t_in1 - t_in0)); sc = 1 - 0.985*g     # spread of the network
        hh, ww = im.shape[:2]
        S = cairo.ImageSurface(cairo.FORMAT_ARGB32, ww, hh); cx = cairo.Context(S)
        cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.scale(k, k)
        lose = ease((t - t_lose0)/max(0.1, t_lose1 - t_lose0))
        P = [(c[0] + (p[0] - c[0])*sc, c[1] + (p[1] - c[1])*sc) for p, _, _, _ in cells]
        alive = [1.0 if keep else 1 - lose for _, _, _, keep in cells]
        cx.set_line_width(1.6)
        for i, j in links:
            a = 0.22*on*min(alive[i], alive[j])*(1 - 0.7*g)
            if a < 0.01: continue
            cx.set_source_rgba(1.0, 0.85, 0.55, a); cx.move_to(*P[i]); cx.line_to(*P[j]); cx.stroke()
        for (p, dend, ph, keep), q, al in zip(cells, P, alive):
            a = on*al*(0.6 + 0.4*math.sin(t*2.2 + ph))*(1 - 0.88*g*(1 - 0.75*lose))
            if a < 0.01: continue
            cx.save(); cx.translate(*q)
            cx.set_source_rgba(1.0, 0.82, 0.5, 0.55*a); cx.set_line_width(2.2)
            for pts in dend:
                cx.move_to(*pts[0]); [cx.line_to(*pp) for pp in pts[1:]]; cx.stroke()
            cx.set_source_rgba(1.0, 0.9, 0.7, 0.9*a); cx.arc(0, 0, 7, 0, 6.3); cx.fill()
            cx.restore()
        S.flush()
        L = np.ndarray((hh, S.get_stride()//4, 4), np.uint8, S.get_data())[:, :ww, :3].astype(np.float32)/255
        return im + L*0.8 + cv2.GaussianBlur(L, (0, 0), 6*k)*1.2 + cv2.GaussianBlur(L, (0, 0), 24*k)*0.8
    return f

# ------------------------------------------------------------------ v3: living details on the story plates
def _softrect(shape, rect, k, feather=18):
    x0, y0, x1, y1 = [int(v*k) for v in rect]
    m = np.zeros(shape[:2], np.float32); m[max(0, y0):y1, max(0, x0):x1] = 1
    return cv2.GaussianBlur(m, (0, 0), max(1, feather*k))

def swing(rect, pivot, amp=2.0, speed=1.0, hits=(), hit_amp=6.0, decay=1.6, phase=0.0, feather=18):
    """rotate the painted region `rect` about `pivot` (design px): continuous sway of amp degrees, plus damped
    swings after each hit time (a lamp after a boom, a cable when touched, a cat's tail)"""
    cache = {}
    def f(im, d, t, u, k):
        a = amp*math.sin(t*speed + phase)
        for th in hits:
            dt = t - th
            if dt >= 0: a += hit_amp*math.exp(-dt*decay)*math.sin(dt*4.2)
        if abs(a) < 0.01: return im
        if im.shape not in cache: cache[im.shape] = _softrect(im.shape, rect, k, feather)[..., None]
        m = cache[im.shape]
        M = cv2.getRotationMatrix2D((pivot[0]*k, pivot[1]*k), a, 1.0)
        r = cv2.warpAffine(im, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return im*(1 - m) + r*m
    return f

def billow(rect, amp=4.0, speed=0.9, wl=90, feather=20):
    """curtains / plants: horizontal ripple inside rect, growing towards the bottom (hanging cloth)"""
    cache = {}
    def f(im, d, t, u, k):
        x0, y0, x1, y1 = [int(v*k) for v in rect]
        X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(im.shape[1], x1), min(im.shape[0], y1)
        sub = im[Y0:Y1, X0:X1]; hh, ww = sub.shape[:2]
        if hh < 4 or ww < 4: return im
        ys, xs = np.mgrid[0:hh, 0:ww].astype(np.float32)
        if im.shape not in cache:
            fm = np.clip(xs/(feather*k), 0, 1)*np.clip((ww - xs)/(feather*k), 0, 1)
            cache[im.shape] = fm*(0.25 + 0.75*ys/hh)
        w = cache[im.shape]
        dx = amp*k*w*(np.sin(t*speed + ys/(wl*k)) + 0.5*np.sin(t*speed*1.7 - ys/(wl*0.6*k) + xs/(70*k)))
        im = im.copy(); im[Y0:Y1, X0:X1] = cv2.remap(sub, xs + dx, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return im
    return f

def flicker(pt, r, col=(0.25, 0.6, 1.0), amt=0.25, speed=1.0):
    """warm flame / bulb flicker glow at a design point"""
    cache = {}
    def f(im, d, t, u, k):
        if im.shape not in cache:
            m = np.zeros(im.shape[:2], np.float32); cv2.circle(m, (int(pt[0]*k), int(pt[1]*k)), max(1, int(r*k)), 1.0, -1)
            cache[im.shape] = cv2.GaussianBlur(m, (0, 0), r*k*1.5)[..., None]
        v = 0.7 + 0.18*math.sin(t*11*speed + pt[0]) + 0.12*math.sin(t*23.7*speed + pt[1]) + 0.08*math.sin(t*5.1*speed)
        return im + cache[im.shape]*np.array(col, np.float32)*amt*v
    return f

_steam_noise = None
def _snoise():
    global _steam_noise
    if _steam_noise is None:
        rng = np.random.default_rng(9)
        n = sum(cv2.resize(rng.random((512//s, 256//s)).astype(np.float32), (256, 512), interpolation=cv2.INTER_CUBIC)*w for s, w in ((32, 0.5), (8, 0.3), (4, 0.2)))
        _steam_noise = (n - n.min())/(n.max() - n.min())
    return _steam_noise

def steam(base, height=420, width=60, strength=0.35, t_on=None, life=None, seed=0, col=(0.92, 0.92, 0.9)):
    """a rising plume of steam from `base` (design px). life: seconds until it has faded away after t_on
    (the thimble cools fast, the teapot keeps steaming)"""
    def f(im, d, t, u, k):
        s = strength
        if t_on is not None:
            s *= ease((t - t_on)/0.4)
            if life is not None: s *= max(0.0, 1 - (t - t_on)/life)**1.5
        if s <= 0.005: return im
        bx, by = base[0]*k, base[1]*k; Hh = int(height*k); Ww = int(width*k*5)
        x0, y0 = int(bx - Ww/2), int(by - Hh)
        X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(im.shape[1], x0 + Ww), min(im.shape[0], int(by))
        if X1 <= X0 or Y1 <= Y0: return im
        ys, xs = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        h = np.clip((by - ys)/(height*k), 0, 1)                      # 0 at the base -> 1 at the top
        cx = bx + k*(18*np.sin(h*5.5 - t*1.6 + seed) + 30*h*np.sin(h*2.3 - t*0.7 + seed*2))
        w = k*width*(0.35 + 1.3*h)
        core = np.exp(-((xs - cx)/w)**2)
        N = _snoise(); nh, nw = N.shape
        ny = ((ys/k*0.8 + t*90) % nh).astype(np.int32); nx = (((xs - cx)/k*0.9 + 128 + seed*37) % nw).astype(np.int32)
        tex = N[ny, nx]
        a = core*np.clip(tex*1.6 - 0.35, 0, 1)*np.clip(h*8, 0, 1)*(1 - h)**1.3*s
        a = cv2.GaussianBlur(a, (0, 0), 3*k)[..., None]
        im = im.copy(); im[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1]*(1 - a*0.6) + np.array(col, np.float32)*a
        return im
    return f

def breathe(c, r, amp=0.02, rate=1.2, t0=None):
    """an animal breathing: slow radial swell of the region around c (design px)"""
    def f(im, d, t, u, k):
        s = amp*(0.5 + 0.5*math.sin(t*rate*2*math.pi))
        cx, cy, R = c[0]*k, c[1]*k, r*k
        x0, y0 = int(max(0, cx - R*1.3)), int(max(0, cy - R*1.3)); x1, y1 = int(min(im.shape[1], cx + R*1.3)), int(min(im.shape[0], cy + R*1.3))
        sub = im[y0:y1, x0:x1]; hh, ww = sub.shape[:2]
        ys, xs = np.mgrid[0:hh, 0:ww].astype(np.float32)
        dx, dy = xs + x0 - cx, ys + y0 - cy; rr = np.sqrt(dx*dx + dy*dy)/R
        w = np.clip(1 - rr, 0, 1)**1.5
        sc = 1/(1 + s*w)
        im = im.copy(); im[y0:y1, x0:x1] = cv2.remap(sub, cx - x0 + dx*sc, cy - y0 + dy*sc, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return im
    return f

def moon_cloud(rect, t_mid, width=1.6, depth=0.22):
    """moonlight through a window dims as a cloud passes (rect = the window + the light it throws)"""
    cache = {}
    def f(im, d, t, u, k):
        g = depth*math.exp(-((t - t_mid)/width)**2)
        if g < 0.005: return im
        if im.shape not in cache: cache[im.shape] = _softrect(im.shape, rect, k, 80)[..., None]
        return im*(1 - cache[im.shape]*g)
    return f


# ------------------------------------------------------------------ disappear_2026 urban & rain fx
def rain_streaks(strength=0.32, wind=-0.22, n=75, seed=11):
    """crisp angled rain lines (real rain streaks, NOT circular floating dust)"""
    rnd = random.Random(seed)
    drops = [(rnd.uniform(0, 1.2), rnd.uniform(0, 1), rnd.uniform(0.65, 1.35), rnd.uniform(28, 62)) for _ in range(n)]
    def f(fr, t, u):
        S = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        cx = cairo.Context(S)
        cx.set_line_cap(cairo.LINE_CAP_ROUND)
        cx.set_line_width(1.6)
        for x0, y0, spd, L in drops:
            y = ((y0 + t * spd * 1.45) % 1.15) * H - 60
            x = ((x0 + t * spd * wind) % 1.15) * W
            cx.set_source_rgba(0.84, 0.90, 0.98, strength)
            cx.move_to(x, y)
            cx.line_to(x + wind * L, y + L)
            cx.stroke()
        S.flush()
        ov = np.ndarray((H, S.get_stride() // 4, 4), np.uint8, S.get_data())[:, :W].astype(np.float32) / 255
        return np.clip(fr + ov[..., :3] * 0.65, 0, 1)
    return f


def ir_led_blink(pt, r=18, col=(0.18, 0.22, 0.98), pulses=(), period=None):
    """brief sharp infrared/status LED flash on a street camera box at exact timestamps or periodic interval"""
    cache = {}
    def f(im, d, t, u, k):
        hit = 0.0
        for tp in pulses:
            dt = t - tp
            if 0.0 <= dt < 0.45:
                hit = max(hit, math.exp(-dt * 9.0))
        if period:
            ph = (t % period) / period
            if ph < 0.22:
                hit = max(hit, math.exp(-ph * 18.0))
        if hit <= 0.01:
            return im
        if im.shape not in cache:
            m = np.zeros(im.shape[:2], np.float32)
            cv2.circle(m, (int(pt[0] * k), int(pt[1] * k)), max(2, int(r * k)), 1.0, -1)
            cache[im.shape] = cv2.GaussianBlur(m, (0, 0), r * k * 1.3)[..., None]
        return np.clip(im + cache[im.shape] * np.array(col, np.float32) * hit * 1.35, 0, 1)
    return f


def headlight_sweep(pt1, pt2, t0, t1, r=170):
    """approaching headlights growing bright on wet street"""
    cache = {}
    def f(im, d, t, u, k):
        q = ease((t - t0) / max(t1 - t0, 0.1))
        if q <= 0.01:
            return im
        if im.shape not in cache:
            m = np.zeros(im.shape[:2], np.float32)
            for p in (pt1, pt2):
                cv2.circle(m, (int(p[0] * k), int(p[1] * k)), int(r * k * 0.55), 1.0, -1)
            cache[im.shape] = cv2.GaussianBlur(m, (0, 0), r * k)[..., None]
        return np.clip(im + cache[im.shape] * np.array([0.82, 0.92, 1.0], np.float32) * (0.15 + 0.85 * q), 0, 1)
    return f


def window_rain(rect, n=18, seed=7):
    """animated vertical rain rivulets trickling inside window rect (x0,y0,x1,y1 design px)"""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = rect
    rivs = [(rnd.uniform(x0 + 12, x1 - 12), rnd.uniform(0, 1), rnd.uniform(0.16, 0.36)) for _ in range(n)]
    def f(im, d, t, u, k):
        sh, sw = im.shape[:2]
        S = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
        cx = cairo.Context(S); cx.scale(k, k)
        cx.set_line_cap(cairo.LINE_CAP_ROUND)
        for rx, ph, spd in rivs:
            yy = y0 + ((ph + t * spd) % 0.92) * (y1 - y0)
            cx.set_source_rgba(0.85, 0.92, 1.0, 0.48)
            cx.set_line_width(2.2)
            cx.move_to(rx, max(y0, yy - 32)); cx.line_to(rx + math.sin(yy * 0.04) * 2.5, yy); cx.stroke()
            cx.arc(rx + math.sin(yy * 0.04) * 2.5, yy, 2.8, 0, math.tau); cx.fill()
        S.flush()
        L = np.ndarray((sh, S.get_stride() // 4, 4), np.uint8, S.get_data())[:, :sw].astype(np.float32) / 255
        return im * (1 - L[..., 3:4]) + L[..., :3]
    return f
