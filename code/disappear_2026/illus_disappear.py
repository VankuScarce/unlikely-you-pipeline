"""Full-screen animated fact illustrations for 'Could You Disappear Completely in 2026?'
Real objects drawn and animated continuously at 24 fps:
  tpms_car       - car tire pressure sensors broadcasting 32-bit RF rings to roadside antenna
  ble_mesh       - strangers' phones sweeping BLE/Wi-Fi arcs around your phoneless ink silhouette
  biometrics_scan - partial-occlusion face geometry + stride/gait cadence arc lock
  mail_scan      - USPS high-speed optical sorting conveyor scanning the birthday envelope
Usage: python illus_disappear.py stills NAME t1,t2,.. OUT.jpg"""
import math, os, sys
from pathlib import Path
import cairo, cv2, numpy as np

R = Path(__file__).resolve().parent
sys.path.insert(0, str(R))
sys.path.insert(0, str(R.parent / 'plane_landing'))
sys.path.insert(0, str(R.parent / 'characters'))
from engine import W, H, ease, clamp, ink_fig
import poses as PO


def layer():
    S = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(S)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return S, c


def arr(S):
    S.flush()
    return np.ndarray((H, S.get_stride() // 4, 4), np.uint8, S.get_data())[:, :W].astype(np.float32) / 255.0


def add_glow(im, S, sig=10, gain=1.0):
    g = arr(S)[..., :3]
    return im + gain * (g * 0.65 + cv2.GaussianBlur(g, (0, 0), sig) + 0.5 * cv2.GaussianBlur(g, (0, 0), sig * 3.2))


def over(im, S):
    a = arr(S)
    return im * (1.0 - a[..., 3:4]) + a[..., :3]


def camera(im, t, dur, z0=1.0, z1=1.10, cx=0.5, cy=0.5):
    z = z0 + (z1 - z0) * ease(t / max(dur, 1e-3))
    M = np.float32([[z, 0, (1 - z) * W * cx], [0, z, (1 - z) * H * cy]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _bg_slate(c, top=(0.06, 0.09, 0.14), bot=(0.12, 0.17, 0.24)):
    # Note: engine renders BGR numpy arrays; Cairo ARGB memory maps R->ch2, G->ch1, B->ch0!
    # Wait: engine uses cv2 BGR floats, and Cairo RGB matches standard (R, G, B) in ImageSurface data!
    # Let's stay consistent with illus2.py: Cairo's BGRA memory in numpy IS BGR!
    # Wait: in Cairo set_source_rgb(r, g, b), byte 0 is B, byte 1 is G, byte 2 is R -> numpy [:,:,:3] IS BGR!
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    c.rectangle(0, 0, W, H)
    c.set_source(g)
    c.fill()


# ------------------------------------------------------------------ 1. TPMS CAR CUTAWAY
def tpms_car(t, dur, cue=None):
    S, c = layer()
    _bg_slate(c, (0.06, 0.10, 0.16), (0.14, 0.19, 0.26))
    # Wet road & scrolling dashed lane stripes
    c.set_source_rgb(0.09, 0.11, 0.14)
    c.rectangle(0, 690, W, 390)
    c.fill()
    c.set_source_rgba(0.62, 0.72, 0.84, 0.35)
    c.rectangle(0, 686, W, 4)
    c.fill()
    off = (t * 480) % 240
    c.set_source_rgba(0.75, 0.65, 0.32, 0.55)
    for x in range(-240, W + 240, 240):
        c.rectangle(x - off, 850, 120, 14)
        c.fill()

    # Translucent dark-steel 2010 hatchback cutaway body centered slightly left
    cx, cy = 790, 690
    c.save()
    c.translate(cx, cy)
    # ground shadow
    c.set_source_rgba(0.02, 0.03, 0.05, 0.75)
    c.save(); c.scale(1.0, 0.15); c.arc(0, 18, 430, 0, math.tau); c.fill(); c.restore()
    # body outline
    c.move_to(-390, -40)
    c.curve_to(-400, -145, -310, -180, -210, -195)
    c.line_to(-85, -300)
    c.curve_to(40, -312, 160, -295, 225, -195)
    c.curve_to(355, -180, 415, -135, 410, -40)
    c.close_path()
    c.set_source_rgba(0.18, 0.26, 0.36, 0.55)
    c.fill_preserve()
    c.set_line_width(4)
    c.set_source_rgba(0.50, 0.76, 0.96, 0.75)
    c.stroke()
    # interior glass cabin outline
    c.move_to(-185, -192); c.line_to(-75, -280); c.line_to(145, -280); c.line_to(205, -192); c.close_path()
    c.set_source_rgba(0.28, 0.45, 0.62, 0.35); c.fill()
    c.restore()

    # Glowing roadside antenna pole on the far right (receiving telemetry)
    ax, ay = 1660, 430
    c.set_source_rgb(0.14, 0.16, 0.20); c.rectangle(ax - 10, ay, 20, 290); c.fill()
    c.set_source_rgb(0.08, 0.10, 0.13); c.rectangle(ax - 32, ay - 35, 64, 52); c.fill()

    im = arr(S)[..., :3]
    G, g = layer()
    # Rotating front & rear wheels + valve-stem amber TPMS nodes pulsing every 0.8s
    ang = t * 7.5
    wheels = [(cx - 235, cy - 34), (cx + 245, cy - 34)]
    for wi, (wx, wy) in enumerate(wheels):
        g.set_source_rgba(0.15, 0.22, 0.28, 0.9); g.arc(wx, wy, 72, 0, math.tau); g.fill()
        g.set_line_width(8); g.set_source_rgba(0.55, 0.82, 0.98, 0.7); g.arc(wx, wy, 72, 0, math.tau); g.stroke()
        g.set_line_width(3); g.arc(wx, wy, 42, 0, math.tau); g.stroke()
        for sp in range(5):
            a = ang + sp * math.tau / 5.0
            g.move_to(wx, wy); g.line_to(wx + 40 * math.cos(a), wy + 40 * math.sin(a)); g.stroke()
        # TPMS transmitter at valve radius
        va = ang + wi * 1.4
        vx = wx + 46 * math.cos(va)
        vy = wy + 46 * math.sin(va)
        g.set_source_rgba(1.0, 0.60, 0.18, 0.98); g.arc(vx, vy, 9, 0, math.tau); g.fill()
        # Expanding RF beacon rings traveling outward & toward receiver antenna
        for k in range(4):
            ph = (t * 0.95 + k * 0.25 + wi * 0.12) % 1.0
            rr = 20 + ph * 460
            al = (1.0 - ph) ** 1.4 * 0.65
            g.set_source_rgba(1.0, 0.65, 0.22, al)
            g.set_line_width(3.2 * (1.0 - ph * 0.5))
            g.arc(vx, vy, rr, 0, math.tau); g.stroke()
        # Signal packet arcs curving toward antenna
        for k in range(3):
            u = (t * 1.15 + k * 0.33 + wi * 0.2) % 1.0
            px = vx + (ax - vx) * u
            py = vy + (ay - vy) * u - 140 * math.sin(u * math.pi)
            g.set_source_rgba(0.35, 0.88, 1.0, math.sin(u * math.pi) * 0.9)
            g.arc(px, py, 6, 0, math.tau); g.fill()

    # Antenna receiver ping glow
    pulse = 0.55 + 0.45 * math.sin(t * 7.2)
    g.set_source_rgba(1.0, 0.38, 0.20, 0.9 * pulse); g.arc(ax, ay - 10, 14, 0, math.tau); g.fill()
    g.set_source_rgba(1.0, 0.45, 0.22, 0.32 * pulse); g.arc(ax, ay - 10, 48, 0, math.tau); g.fill()

    im = add_glow(im, G, sig=9, gain=1.05)
    return camera(np.clip(im, 0, 1.25), t, dur, 1.0, 1.10, 0.52, 0.55)


# ------------------------------------------------------------------ 2. AMBIENT BLE MESH AROUND YOU
def ble_mesh(t, dur, cue=None):
    S, c = layer()
    _bg_slate(c, (0.05, 0.08, 0.14), (0.11, 0.16, 0.24))
    # Subtle perspective sidewalk plane
    c.set_source_rgb(0.11, 0.14, 0.19)
    c.rectangle(0, 620, W, 460)
    c.fill()
    c.set_source_rgba(0.35, 0.55, 0.78, 0.28)
    for gx in range(-200, W + 400, 180):
        c.move_to(gx, 620); c.line_to(gx - 220, H); c.stroke()

    im = arr(S)[..., :3]
    G, g = layer()
    # Crowded passersby silhouettes walking both directions, each carrying a glowing pocket phone scanning BLE waves
    peds = [
        (260, 740, 1.0, 130, 0.0),
        (580, 680, 0.82, -110, 0.3),
        (1340, 710, 0.90, -145, 0.6),
        (1650, 780, 1.08, -120, 0.15),
        (1080, 665, 0.78, 95, 0.45),
        (410, 840, 1.15, 160, 0.8),
        (1460, 860, 1.18, -155, 0.55),
    ]
    yx = 720 + t * 58
    yy = 780

    for x0, y0, sc, vel, ph0 in peds:
        px = ((x0 + t * vel) % (W + 300)) - 150
        # subtle pedestrian body silhouette
        g.set_source_rgba(0.18, 0.25, 0.34, 0.85)
        g.arc(px, y0 - 155 * sc, 20 * sc, 0, math.tau); g.fill()
        g.rectangle(px - 18 * sc, y0 - 130 * sc, 36 * sc, 92 * sc); g.fill()
        g.rectangle(px - 16 * sc, y0 - 40 * sc, 12 * sc, 40 * sc); g.fill()
        g.rectangle(px + 4 * sc, y0 - 40 * sc, 12 * sc, 40 * sc); g.fill()
        # glowing phone beacon in pocket / hand
        bx, by = px + 14 * sc, y0 - 95 * sc
        g.set_source_rgba(0.35, 0.86, 1.0, 0.92); g.arc(bx, by, 6 * sc, 0, math.tau); g.fill()
        for k in range(3):
            ph = (t * 0.85 + ph0 + k * 0.33) % 1.0
            rr = (25 + ph * 340) * sc
            al = (1.0 - ph) ** 1.5 * 0.48
            g.set_source_rgba(0.32, 0.84, 1.0, al); g.set_line_width(2.6); g.arc(bx, by, rr, 0, math.tau); g.stroke()
        # Link ping line when sweep crosses near "you"
        dist = math.hypot(bx - yx, by - (yy - 110))
        if dist < 560:
            al = (1.0 - dist / 560.0) * (0.4 + 0.6 * max(0.0, math.sin(t * 5.0 + ph0 * 6.0))) * 0.72
            g.set_source_rgba(1.0, 0.56, 0.22, al)
            g.set_line_width(2.2)
            g.move_to(bx, by); g.line_to(yx, yy - 110); g.stroke()

    im = add_glow(im, G, sig=8, gain=1.0)
    # Composite your phoneless ink figure clearly in the middle path (dark amber/cyan contour stands out inside the radio field)
    Y_S, yc = layer()
    P = PO.walk(t, speed=0.85, run=0.35)
    ink_fig(yc, yx, yy, 0.34, P, face=1, rim=(0.95, 0.62, 0.24, 0.92))
    im = over(im, Y_S)
    return camera(np.clip(im, 0, 1.25), t, dur, 1.0, 1.09, 0.50, 0.60)


# ------------------------------------------------------------------ 3. FACE OCCLUSION + GAIT GEOMETRY
def biometrics_scan(t, dur, cue=None):
    S, c = layer()
    _bg_slate(c, (0.06, 0.09, 0.15), (0.12, 0.16, 0.24))
    # Subtle surveillance optical reticle arcs framing left (face) & right (gait)
    c.set_source_rgba(0.32, 0.72, 0.92, 0.18); c.set_line_width(2)
    c.arc(490, 520, 320, 0, math.tau); c.stroke()
    c.set_source_rgba(0.28, 0.38, 0.48, 0.30)
    c.rectangle(940, 810, 860, 4)
    c.fill()

    # Left half: Stylized close-up profile/three-quarter head silhouette with low beanie + dark glasses
    hx, hy = 490, 540
    c.set_source_rgb(0.16, 0.21, 0.28)
    c.arc(hx, hy - 20, 165, 0, math.tau); c.fill()
    c.move_to(hx - 125, hy + 120); c.line_to(hx + 125, hy + 120); c.line_to(hx + 165, hy + 340); c.line_to(hx - 165, hy + 340); c.close_path(); c.fill()
    # Mustard beanie pulled low
    c.set_source_rgb(0.84, 0.60, 0.20)
    c.arc(hx, hy - 95, 175, math.pi, math.tau); c.fill()
    c.rectangle(hx - 178, hy - 110, 356, 48); c.fill()
    # Dark sunglasses across eyes
    c.set_source_rgb(0.04, 0.05, 0.08)
    c.rectangle(hx - 125, hy - 48, 108, 52); c.fill()
    c.rectangle(hx + 18, hy - 48, 108, 52); c.fill()
    c.rectangle(hx - 18, hy - 34, 36, 12); c.fill()
    # Scarf pulled up over lower jaw
    c.set_source_rgb(0.76, 0.18, 0.16)
    c.rectangle(hx - 155, hy + 48, 310, 145); c.fill()

    im = arr(S)[..., :3]
    G, g = layer()
    # Periocular landmark lock nodes pulsing around eye bridge & brow
    scan_y = hy - 160 + ((t * 140) % 280)
    g.set_source_rgba(0.35, 0.90, 1.0, 0.45); g.set_line_width(3)
    g.move_to(hx - 190, scan_y); g.line_to(hx + 190, scan_y); g.stroke()
    pts = [(hx - 95, hy - 58), (hx - 40, hy - 62), (hx, hy - 35), (hx + 40, hy - 62), (hx + 95, hy - 58), (hx, hy + 8), (hx - 70, hy + 18), (hx + 70, hy + 18)]
    g.set_source_rgba(0.38, 0.92, 1.0, 0.85); g.set_line_width(2.2)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        g.move_to(x1, y1); g.line_to(x2, y2); g.stroke()
    g.set_line_width(2)
    g.move_to(pts[0][0], pts[0][1]); g.line_to(pts[2][0], pts[2][1]); g.line_to(pts[4][0], pts[4][1]); g.stroke()
    for px, py in pts:
        g.set_source_rgba(1.0, 0.42, 0.22, 0.95); g.arc(px, py, 5.5, 0, math.tau); g.fill()

    # Right half: Walking ink figure + live skeletal stride cadence arcs
    Y_S, yc = layer()
    fx, fy = 1360, 810
    sc_h = 0.46
    s_u = sc_h * H / 520.0
    P = PO.walk(t, speed=1.0, run=0.45)
    ink_fig(yc, fx, fy, sc_h, P, face=1, rim=(0.40, 0.85, 1.0, 0.9))
    im = add_glow(im, G, sig=7, gain=0.95)
    im = over(im, Y_S)

    # Gait arcs glowing over the stride on right
    G2, g2 = layer()
    g2.save(); g2.translate(fx, fy); g2.scale(s_u, s_u)
    for legk in ('legN', 'legF'):
        L = P[legk]
        g2.set_source_rgba(0.35, 0.90, 1.0, 0.82); g2.set_line_width(4)
        g2.move_to(*L['hip']); g2.line_to(*L['knee']); g2.line_to(*L['ankle']); g2.stroke()
        g2.set_source_rgba(1.0, 0.50, 0.20, 0.95)
        for pt in (L['hip'], L['knee'], L['ankle']):
            g2.arc(pt[0], pt[1], 7, 0, math.tau); g2.fill()
    # Stride ground arc
    phase = math.sin(t * 5.4)
    g2.set_source_rgba(0.38, 0.88, 1.0, 0.65); g2.set_line_width(3)
    g2.arc(0, 10, 95 * abs(phase) + 30, math.pi * 0.08, math.pi * 0.92); g2.stroke()
    g2.restore()
    im = add_glow(im, G2, sig=6, gain=0.95)
    return camera(np.clip(im, 0, 1.25), t, dur, 1.0, 1.08, 0.50, 0.52)


# ------------------------------------------------------------------ 4. USPS MAIL ISOLATION & INFORMED DELIVERY SCAN
def mail_scan(t, dur, cue=None):
    S, c = layer()
    _bg_slate(c, (0.06, 0.09, 0.14), (0.12, 0.16, 0.22))
    # Brushed steel postal conveyor belt track running left->right at y=580
    c.set_source_rgb(0.14, 0.17, 0.22); c.rectangle(0, 560, W, 130); c.fill()
    c.set_source_rgb(0.24, 0.28, 0.34); c.rectangle(0, 554, W, 10); c.fill()
    c.rectangle(0, 686, W, 10); c.fill()
    # Optical scanner bridge overhead at x=860
    c.set_source_rgb(0.10, 0.12, 0.16); c.rectangle(760, 150, 220, 420); c.fill()
    c.set_source_rgb(0.20, 0.25, 0.32); c.rectangle(745, 135, 250, 32); c.fill()

    # Stream of muted-tan envelopes passing along conveyor belt
    im = arr(S)[..., :3]
    E, ce = layer()
    u = clamp((t - 0.3) / max(dur - 0.8, 1.0))
    # Hero handwritten birthday envelope slows slightly as it passes scan gate x=860
    hero_x = 180 + u * 1160
    for k in range(7):
        ex = ((hero_x + (k - 3) * 280) % (W + 300)) - 150
        ey = 438
        if abs(ex - hero_x) < 90:
            continue
        ce.set_source_rgb(0.56, 0.54, 0.50); ce.rectangle(ex, ey, 195, 118); ce.fill()
        ce.set_source_rgba(0.25, 0.28, 0.32, 0.6); ce.rectangle(ex + 150, ey + 14, 28, 34); ce.fill()
        ce.set_line_width(3)
        for lx in range(3): ce.move_to(ex + 32, ey + 52 + lx * 16); ce.line_to(ex + 130, ey + 52 + lx * 16); ce.stroke()

    # Hero birthday envelope (muted warm paper, small stamp, wavy harbor postmark lines, handwritten strokes)
    hx, hy = hero_x, 428
    ce.set_source_rgb(0.74, 0.70, 0.62); ce.rectangle(hx, hy, 220, 130); ce.fill()
    ce.set_source_rgb(0.22, 0.34, 0.62); ce.rectangle(hx + 170, hy + 14, 34, 40); ce.fill()
    # Postmark circle & wavy ink lines
    ce.set_source_rgba(0.18, 0.22, 0.32, 0.85); ce.set_line_width(2.5)
    ce.arc(hx + 152, hy + 34, 18, 0, math.tau); ce.stroke()
    for wl in range(3):
        ce.move_to(hx + 110, hy + 22 + wl * 10); ce.curve_to(hx + 130, hy + 16 + wl * 10, hx + 145, hy + 28 + wl * 10, hx + 165, hy + 22 + wl * 10); ce.stroke()
    # Handwritten address strokes
    ce.set_source_rgba(0.12, 0.14, 0.20, 0.90); ce.set_line_width(3.4)
    for row, ln in enumerate((95, 128, 112)):
        ce.move_to(hx + 42, hy + 62 + row * 18)
        ce.curve_to(hx + 42 + ln * 0.35, hy + 57 + row * 18, hx + 42 + ln * 0.7, hy + 67 + row * 18, hx + 42 + ln, hy + 61 + row * 18)
        ce.stroke()

    # Dark smartphone screen preview bottom-right showing scanned grayscale envelope once hero passes scanner gate!
    reveal = ease((hero_x - 840) / 140.0)
    px0, py0, pw, ph = 1420, 560, 290, 470
    ce.set_source_rgb(0.05, 0.06, 0.09); ce.rectangle(px0, py0, pw, ph); ce.fill()
    ce.set_source_rgb(0.14, 0.18, 0.25); ce.set_line_width(6); ce.rectangle(px0, py0, pw, ph); ce.stroke()
    if reveal > 0.02:
        ce.set_source_rgba(0.62, 0.65, 0.70, reveal)
        ce.rectangle(px0 + 26, py0 + 145, 238, 145); ce.fill()
        ce.set_source_rgba(0.12, 0.14, 0.18, reveal); ce.set_line_width(3)
        for row, ln in enumerate((95, 130, 112)):
            ce.move_to(px0 + 60, py0 + 215 + row * 18); ce.line_to(px0 + 60 + ln, py0 + 215 + row * 18); ce.stroke()
        ce.arc(px0 + 225, py0 + 178, 16, 0, math.tau); ce.stroke()

    im = over(im, E)
    # Optical cyan scanner laser beam slit at x=870
    G, g = layer()
    beam_al = 0.75 + 0.25 * math.sin(t * 28.0)
    g.set_source_rgba(0.32, 0.88, 1.0, beam_al); g.set_line_width(6)
    g.move_to(870, 380); g.line_to(870, 560); g.stroke()
    g.set_source_rgba(0.32, 0.88, 1.0, 0.28); g.rectangle(845, 385, 50, 175); g.fill()
    if reveal > 0.02:
        g.set_source_rgba(0.38, 0.86, 1.0, 0.55 * reveal); g.set_line_width(3)
        g.rectangle(px0 + 24, py0 + 143, 242, 149); g.stroke()
    im = add_glow(im, G, sig=9, gain=1.0)
    return camera(np.clip(im, 0, 1.25), t, dur, 1.0, 1.09, 0.52, 0.48)


SCENES = {
    'tpms_car': tpms_car,
    'ble_mesh': ble_mesh,
    'biometrics_scan': biometrics_scan,
    'mail_scan': mail_scan,
}


def render(name, t, dur, cue=None):
    return SCENES[name](t, dur, cue)


if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        name = sys.argv[2]
        ts = [float(x) for x in sys.argv[3].split(',')]
        out = sys.argv[4]
        tiles = [cv2.resize(np.clip(render(name, t, max(ts) + 0.5) * 255, 0, 255).astype(np.uint8), (640, 360)) for t in ts]
        cv2.imwrite(out, np.hstack(tiles))
        print('ok stills', out)
