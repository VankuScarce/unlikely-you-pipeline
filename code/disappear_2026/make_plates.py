"""Generate 28 rich, layered animated-feature 1920x1080 plates for 'Could You Disappear Completely in 2026?'
(Code-drawn 2.5D fallback per docs/00). Detailed silhouettes, cornices, window frames, organic trees,
real lampposts on every light, wet asphalt reflections, sidewalk depth, painterly canvas texture.
No people, no text boxes, no floating dust."""
import math, os, random, sys
from pathlib import Path
import cairo, cv2, numpy as np

W, H = 1920, 1080
OUT = Path(os.environ.get('EP_DIR', r'C:\Users\VankuScarce\unlikely-you-pipeline\episodes\disappear_2026')) / 'long' / 'plates'
OUT.mkdir(parents=True, exist_ok=True)


def surf_ctx():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return s, c


def finish_plate(s, seed=1, bloom=0.26, tex=0.014):
    s.flush()
    bgra = np.ndarray((H, s.get_stride() // 4, 4), np.uint8, s.get_data())[:, :W, :3].copy()
    im = bgra.astype(np.float32) / 255.0
    bright = np.clip(im - 0.50, 0, 1)
    gl = cv2.GaussianBlur(bright, (0, 0), 20) + 0.55 * cv2.GaussianBlur(bright, (0, 0), 54)
    im = np.clip(im + bloom * gl, 0, 1)
    rng = np.random.default_rng(seed)
    n1 = cv2.resize(rng.normal(0, 1, (H // 28, W // 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    brush = cv2.GaussianBlur(0.65 * n1 + 0.35 * n2, (9, 3), 0)[..., None]
    im = np.clip(im + tex * brush, 0, 1)
    return np.clip(im * 255 + 0.5, 0, 255).astype(np.uint8)


def vgrad(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for off, col in stops:
        if len(col) == 3:
            g.add_color_stop_rgb(off, *col)
        else:
            g.add_color_stop_rgba(off, *col)
    return g


def rgrad(x, y, r, col, a0=0.85, a1=0.0):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a0)
    g.add_color_stop_rgba(0.42, col[0], col[1], col[2], a0 * 0.45)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], a1)
    return g


def glow_lamp(c, x, y, r, col=(1.0, 0.72, 0.34), a=0.72, bulb=True):
    c.set_source(rgrad(x, y, r, col, a))
    c.arc(x, y, r, 0, math.tau)
    c.fill()
    if bulb:
        c.set_source_rgba(1.0, 0.96, 0.86, min(1.0, a + 0.25))
        c.arc(x, y, max(4, r * 0.055), 0, math.tau)
        c.fill()


def street_lamppost(c, px, py_bot, py_top, arm_dir=1, arm_w=85, r=210, col=(1.0, 0.72, 0.34), a=0.68):
    # Tapered cast-iron / steel lamppost with base pedestal & curved neck
    c.set_source(vgrad(c, px - 12, 0, px + 12, 0, [(0, (0.08, 0.10, 0.13)), (0.5, (0.18, 0.21, 0.26)), (1, (0.06, 0.07, 0.10))]))
    c.move_to(px - 18, py_bot); c.line_to(px + 18, py_bot); c.line_to(px + 12, py_bot - 52); c.line_to(px - 12, py_bot - 52); c.close_path(); c.fill()
    c.move_to(px - 9, py_bot - 52); c.line_to(px + 9, py_bot - 52); c.line_to(px + 5, py_top + 18); c.line_to(px - 5, py_top + 18); c.close_path(); c.fill()
    c.set_source_rgb(0.10, 0.12, 0.15); c.set_line_width(7)
    lx = px + arm_dir * arm_w
    c.move_to(px, py_top + 24); c.curve_to(px, py_top - 12, px + arm_dir * arm_w * 0.55, py_top - 12, lx, py_top + 8); c.stroke()
    # Lantern housing
    c.set_source_rgb(0.08, 0.09, 0.12); c.rectangle(lx - 18, py_top + 4, 36, 12); c.fill()
    glow_lamp(c, lx, py_top + 20, r, col, a)


def cloud_sky(c, y_bot, top=(0.05, 0.09, 0.15), bot=(0.14, 0.23, 0.32), seed=1):
    c.set_source(vgrad(c, 0, 0, 0, y_bot, [(0, top), (0.65, (0.5 * (top[0] + bot[0]), 0.5 * (top[1] + bot[1]), 0.5 * (top[2] + bot[2]))), (1, bot)]))
    c.rectangle(0, 0, W, y_bot); c.fill()
    rnd = random.Random(seed)
    for _ in range(9):
        cx = rnd.uniform(100, W - 100); cy = rnd.uniform(60, y_bot * 0.72)
        rx = rnd.uniform(190, 420); ry = rnd.uniform(28, 68)
        c.save(); c.translate(cx, cy); c.scale(rx, ry)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, min(1.0, bot[0] + 0.08), min(1.0, bot[1] + 0.09), min(1.0, bot[2] + 0.10), 0.28)
        g.add_color_stop_rgba(1, bot[0], bot[1], bot[2], 0.0)
        c.arc(0, 0, 1, 0, math.tau); c.set_source(g); c.fill(); c.restore()


def pine_tree(c, x, y_base, h, col=(0.08, 0.14, 0.13)):
    # Organic multi-tiered pine boughs with slight ragged width variation
    c.set_source_rgb(0.11, 0.09, 0.08)
    c.rectangle(x - h * 0.03, y_base - h * 0.22, h * 0.06, h * 0.22); c.fill()
    tiers = 5
    for k in range(tiers):
        u = k / tiers
        yb = y_base - h * (0.14 + u * 0.68)
        yt = yb - h * (0.34 - u * 0.12)
        hw = h * (0.28 - u * 0.16)
        c.set_source_rgb(col[0] + u * 0.02, col[1] + u * 0.03, col[2] + u * 0.02)
        c.move_to(x - hw, yb)
        c.curve_to(x - hw * 0.55, (yb + yt) * 0.55, x - hw * 0.18, yt + 14, x, yt)
        c.curve_to(x + hw * 0.18, yt + 14, x + hw * 0.55, (yb + yt) * 0.55, x + hw, yb)
        c.curve_to(x + hw * 0.35, yb + 12, x - hw * 0.35, yb + 12, x - hw, yb)
        c.close_path(); c.fill()


def building(c, x, y, w, h, col, cols=4, rows=7, lit=0.32, seed=1,
             warm=(0.98, 0.72, 0.36), cool=(0.38, 0.68, 0.90), cornice=True, escapef=False):
    c.set_source(vgrad(c, x, y, x + w, y, [(0, col), (0.85, col), (1, (col[0] * 0.72, col[1] * 0.72, col[2] * 0.75))]))
    c.rectangle(x, y, w, h); c.fill()
    if cornice:
        c.set_source_rgb(col[0] * 1.3 + 0.03, col[1] * 1.3 + 0.03, col[2] * 1.3 + 0.04)
        c.rectangle(x - 6, y - 14, w + 12, 16); c.fill()
        c.set_source_rgba(0.02, 0.03, 0.05, 0.6); c.rectangle(x, y + 2, w, 6); c.fill()
    c.set_source_rgba(0.65, 0.80, 0.95, 0.08); c.rectangle(x, y, 4, h); c.fill()
    rnd = random.Random(seed)
    if cols and rows:
        pw = (w - 28) / max(1, cols); ph = (h - 40) / max(1, rows)
        for r in range(rows):
            for cl in range(cols):
                wx = x + 16 + cl * pw; wy = y + 22 + r * ph
                ww, wh = pw * 0.62, ph * 0.62
                # Dark window frame & sill
                c.set_source_rgba(0.03, 0.04, 0.06, 0.9); c.rectangle(wx - 2, wy - 2, ww + 4, wh + 4); c.fill()
                if rnd.random() < lit:
                    wcol = warm if rnd.random() < 0.72 else cool
                    c.set_source(vgrad(c, wx, wy, wx, wy + wh, [(0, wcol), (1, (wcol[0] * 0.65, wcol[1] * 0.62, wcol[2] * 0.58))]))
                    c.rectangle(wx, wy, ww, wh); c.fill()
                else:
                    c.set_source_rgba(0.08, 0.13, 0.20, 0.88); c.rectangle(wx, wy, ww, wh); c.fill()
                # Mullion cross + sill
                c.set_source_rgba(0.06, 0.08, 0.11, 0.8); c.rectangle(wx + ww * 0.48, wy, 2.5, wh); c.fill()
                c.set_source_rgba(0.32, 0.36, 0.44, 0.35); c.rectangle(wx - 4, wy + wh + 1, ww + 8, 4); c.fill()
    if escapef:
        c.set_source_rgba(0.04, 0.05, 0.07, 0.75); c.set_line_width(3)
        for ry in range(int(y + 70), int(y + h - 50), 90):
            c.rectangle(x + 18, ry, w * 0.52, 24); c.stroke()


def wet_road(c, y0, col_top=(0.07, 0.10, 0.14), col_bot=(0.13, 0.17, 0.23), refls=(), sidewalk=48):
    # Elevated concrete sidewalk + beveled curb
    if sidewalk > 0:
        c.set_source(vgrad(c, 0, y0 - sidewalk, 0, y0, [(0, (0.14, 0.17, 0.22)), (1, (0.19, 0.23, 0.29))]))
        c.rectangle(0, y0 - sidewalk, W, sidewalk); c.fill()
        c.set_source_rgba(0.42, 0.50, 0.60, 0.28)
        for sx in range(80, W, 190):
            c.move_to(sx, y0 - sidewalk); c.line_to(sx - 35, y0); c.stroke()
        c.set_source_rgb(0.24, 0.28, 0.35); c.rectangle(0, y0 - 8, W, 10); c.fill()
    c.set_source(vgrad(c, 0, y0, 0, H, [(0, col_top), (1, col_bot)]))
    c.rectangle(0, y0, W, H - y0); c.fill()
    # Soft organic puddle sheen ellipses instead of hard trapezoids
    for rx, rw, rcol, alpha in refls:
        c.save(); c.translate(rx, y0 + (H - y0) * 0.50); c.scale(rw * 1.1, (H - y0) * 0.48)
        g = cairo.RadialGradient(0, -0.35, 0.05, 0, 0, 1.0)
        g.add_color_stop_rgba(0, rcol[0], rcol[1], rcol[2], alpha * 0.95)
        g.add_color_stop_rgba(0.55, rcol[0], rcol[1], rcol[2], alpha * 0.35)
        g.add_color_stop_rgba(1, rcol[0], rcol[1], rcol[2], 0.0)
        c.arc(0, 0, 1, 0, math.tau); c.set_source(g); c.fill(); c.restore()


def sedan_shape(c, cx, cy, sc=1.0, body=(0.32, 0.36, 0.42), facing=1, lights=True):
    c.save(); c.translate(cx, cy); c.scale(sc * facing, sc)
    c.set_source_rgba(0.02, 0.03, 0.05, 0.72)
    c.save(); c.scale(1.0, 0.14); c.arc(0, 10, 218, 0, math.tau); c.fill(); c.restore()
    # Main body gradient
    g = vgrad(c, 0, -155, 0, -20, [(0, (body[0] * 1.25, body[1] * 1.25, body[2] * 1.28)), (0.55, body), (1, (body[0] * 0.65, body[1] * 0.65, body[2] * 0.7))])
    c.move_to(-198, -24); c.curve_to(-205, -78, -158, -94, -104, -100)
    c.line_to(-46, -150); c.curve_to(-4, -156, 62, -152, 98, -100)
    c.curve_to(168, -94, 204, -74, 200, -24); c.close_path()
    c.set_source(g); c.fill()
    # Bumpers & door seam
    c.set_source_rgb(0.10, 0.12, 0.14); c.rectangle(-204, -44, 26, 22); c.fill(); c.rectangle(180, -44, 26, 22); c.fill()
    c.set_source_rgba(0.08, 0.10, 0.13, 0.65); c.set_line_width(2.5)
    c.move_to(22, -96); c.line_to(24, -26); c.stroke()
    c.move_to(-70, -96); c.line_to(-75, -28); c.stroke()
    # Windows & pillar + mirror
    c.set_source(vgrad(c, 0, -142, 0, -92, [(0, (0.20, 0.30, 0.42)), (1, (0.07, 0.11, 0.16))]))
    c.move_to(-86, -95); c.line_to(-42, -138); c.line_to(18, -138); c.line_to(18, -95); c.close_path(); c.fill()
    c.move_to(28, -95); c.line_to(28, -138); c.line_to(84, -95); c.close_path(); c.fill()
    c.set_source_rgb(0.18, 0.21, 0.26); c.rectangle(76, -102, 18, 12); c.fill()
    for wx in (-122, 124):
        c.set_source_rgb(0.04, 0.05, 0.07); c.arc(wx, -14, 37, 0, math.tau); c.fill()
        c.set_source_rgb(0.46, 0.52, 0.58); c.arc(wx, -14, 20, 0, math.tau); c.fill()
        c.set_source_rgb(0.18, 0.21, 0.25); c.arc(wx, -14, 7, 0, math.tau); c.fill()
    if lights:
        c.set_source_rgba(0.95, 0.94, 0.78, 0.95); c.arc(192, -52, 9, 0, math.tau); c.fill()
        c.set_source_rgba(0.95, 0.22, 0.18, 0.90); c.arc(-192, -54, 8, 0, math.tau); c.fill()
    c.restore()


def pole_cam(c, px, py, h=520, box_side=1):
    c.set_source(vgrad(c, px - 16, 0, px + 16, 0, [(0, (0.14, 0.11, 0.09)), (0.4, (0.26, 0.20, 0.16)), (1, (0.09, 0.07, 0.06))]))
    c.rectangle(px - 16, py - h, 32, h); c.fill()
    c.set_source_rgb(0.16, 0.18, 0.22); c.rectangle(px - 74, py - h + 32, 148, 11); c.fill()
    c.set_source_rgb(0.28, 0.34, 0.40)
    for ix in (px - 58, px + 58): c.rectangle(ix - 5, py - h + 18, 10, 16); c.fill()
    bx = px + box_side * 24; by = py - h * 0.58
    c.set_source_rgb(0.05, 0.06, 0.08); c.rectangle(bx - 18, by - 16, 36, 46); c.fill()
    c.set_source_rgba(0.32, 0.48, 0.65, 0.85); c.arc(bx, by + 6, 8, 0, math.tau); c.fill()


# ==============================================================================
# PLATES (28)
# ==============================================================================

def p_harbor_street_rain():
    s, c = surf_ctx()
    cloud_sky(c, 740, (0.04, 0.08, 0.14), (0.13, 0.22, 0.31), seed=1)
    for x, w, h, sd in [(650, 190, 320, 2), (880, 175, 270, 3), (1090, 230, 350, 4), (1440, 240, 390, 5), (1710, 210, 440, 6)]:
        building(c, x, 700 - h, w, h, (0.09, 0.13, 0.19), cols=4, rows=6, lit=0.30, seed=sd)
    # Foreground harbor diner building with brick dado, awning stripes & cozy interior booths
    building(c, 0, 130, 620, 590, (0.15, 0.14, 0.17), cols=3, rows=2, lit=0.2, seed=8)
    c.set_source(vgrad(c, 70, 390, 560, 675, [(0, (0.98, 0.72, 0.34, 0.94)), (1, (0.82, 0.44, 0.16, 0.78))]))
    c.rectangle(70, 390, 490, 265); c.fill()
    c.set_source_rgba(0.14, 0.10, 0.08, 0.65)
    c.rectangle(110, 550, 100, 105); c.fill(); c.rectangle(415, 550, 100, 105); c.fill()
    c.set_source_rgb(0.10, 0.08, 0.08)
    for mx in (225, 390): c.rectangle(mx, 390, 12, 265); c.fill()
    c.set_source_rgb(0.32, 0.13, 0.13); c.move_to(25, 360); c.line_to(590, 360); c.line_to(615, 405); c.line_to(25, 405); c.close_path(); c.fill()
    wet_road(c, 745, refls=[(310, 175, (1.0, 0.64, 0.25), 0.55), (1180, 75, (0.42, 0.76, 0.96), 0.36), (1465, 95, (1.0, 0.74, 0.36), 0.45)])
    c.set_source_rgba(0.05, 0.07, 0.10, 0.7); c.set_line_width(3)
    c.move_to(0, 150); c.curve_to(650, 225, 1050, 235, 1390, 175); c.stroke()
    pole_cam(c, 1390, 742, h=595, box_side=-1)
    street_lamppost(c, 1525, 742, 200, arm_dir=-1, arm_w=65, r=190, col=(1.0, 0.74, 0.36), a=0.65)
    glow_lamp(c, 315, 510, 250, (1.0, 0.66, 0.28), 0.34, bulb=False)
    return finish_plate(s, 101)


def p_diner_counter():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.14, 0.11, 0.10)), (0.55, (0.24, 0.18, 0.14)), (1, (0.12, 0.09, 0.08))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source(vgrad(c, 80, 140, 80, 620, [(0, (0.06, 0.11, 0.18)), (1, (0.14, 0.23, 0.33))]))
    c.rectangle(80, 140, 840, 470); c.fill()
    street_lamppost(c, 260, 605, 260, arm_dir=1, arm_w=35, r=135, col=(1.0, 0.72, 0.35), a=0.45)
    street_lamppost(c, 710, 605, 310, arm_dir=-1, arm_w=30, r=115, col=(0.45, 0.78, 0.95), a=0.38)
    c.set_source_rgb(0.18, 0.13, 0.11); c.set_line_width(14); c.rectangle(80, 140, 840, 470); c.stroke()
    c.set_source_rgb(0.28, 0.22, 0.19); c.rectangle(980, 140, 940, 520); c.fill()
    for ux in (1220, 1370):
        c.set_source(vgrad(c, ux, 280, ux + 90, 280, [(0, (0.38, 0.40, 0.44)), (0.5, (0.78, 0.80, 0.84)), (1, (0.30, 0.32, 0.36))]))
        c.rectangle(ux, 270, 95, 220); c.fill()
    c.set_source(vgrad(c, 0, 650, 0, 740, [(0, (0.55, 0.42, 0.32)), (1, (0.38, 0.26, 0.18))]))
    c.rectangle(760, 650, 1160, 95); c.fill()
    c.set_source_rgb(0.20, 0.14, 0.11); c.rectangle(810, 745, 1110, 335); c.fill()
    c.set_source_rgb(0.90, 0.86, 0.80); c.rectangle(1040, 588, 52, 65); c.fill()
    c.set_source_rgb(0.15, 0.14, 0.14); c.rectangle(1036, 578, 60, 12); c.fill()
    # Ceiling pendant fixture holding bulb
    c.set_source_rgb(0.10, 0.08, 0.08); c.rectangle(1376, 0, 8, 95); c.fill()
    c.set_source_rgb(0.24, 0.20, 0.18); c.move_to(1335, 115); c.line_to(1425, 115); c.line_to(1405, 88); c.line_to(1355, 88); c.close_path(); c.fill()
    glow_lamp(c, 1380, 122, 260, (1.0, 0.76, 0.38), 0.65)
    c.set_source(vgrad(c, 0, 745, 0, H, [(0, (0.14, 0.11, 0.10)), (1, (0.20, 0.16, 0.14))]))
    c.rectangle(0, 745, 810, 335); c.fill()
    return finish_plate(s, 102)


def p_harbor_alley_pole():
    s, c = surf_ctx()
    cloud_sky(c, 750, (0.04, 0.08, 0.14), (0.14, 0.24, 0.34), seed=3)
    for x, w, h, sd in [(580, 220, 420, 11), (860, 190, 360, 12), (1100, 210, 310, 13), (1380, 240, 380, 14), (1680, 240, 440, 15)]:
        building(c, x, 705 - h, w, h, (0.08, 0.12, 0.17), cols=4, rows=7, lit=0.25, seed=sd, escapef=(sd == 11))
    wet_road(c, 750, refls=[(240, 95, (1.0, 0.72, 0.35), 0.38), (960, 110, (1.0, 0.74, 0.36), 0.45), (1290, 80, (0.35, 0.75, 0.95), 0.34)])
    street_lamppost(c, 920, 708, 290, arm_dir=1, arm_w=55, r=210, col=(1.0, 0.74, 0.36), a=0.52)
    c.set_source(vgrad(c, 220, 0, 340, 0, [(0, (0.15, 0.12, 0.10)), (0.5, (0.27, 0.21, 0.18)), (1, (0.09, 0.07, 0.06))]))
    c.rectangle(220, 0, 110, 980); c.fill()
    c.set_source_rgb(0.05, 0.06, 0.08); c.rectangle(325, 290, 120, 140); c.fill()
    c.set_source_rgb(0.14, 0.18, 0.22); c.rectangle(335, 305, 100, 110); c.fill()
    c.set_source_rgba(0.25, 0.52, 0.68, 0.85); c.arc(385, 360, 24, 0, math.tau); c.fill()
    return finish_plate(s, 103)


def p_harbor_headlights():
    s, c = surf_ctx()
    cloud_sky(c, 720, (0.04, 0.07, 0.13), (0.13, 0.22, 0.31), seed=4)
    for x, w, h, sd in [(0, 260, 480, 21), (280, 210, 410, 22), (1440, 230, 390, 23), (1700, 220, 460, 24)]:
        building(c, x, 680 - h, w, h, (0.08, 0.12, 0.18), cols=3, rows=7, lit=0.26, seed=sd)
    wet_road(c, 720, refls=[(955, 195, (0.95, 0.94, 0.80), 0.58), (380, 95, (1.0, 0.72, 0.34), 0.35), (1500, 95, (1.0, 0.72, 0.34), 0.35)])
    street_lamppost(c, 360, 682, 230, arm_dir=1, arm_w=45, r=180, col=(1.0, 0.72, 0.34), a=0.55)
    street_lamppost(c, 1540, 682, 245, arm_dir=-1, arm_w=45, r=180, col=(1.0, 0.72, 0.34), a=0.55)
    sedan_shape(c, 955, 740, sc=0.76, body=(0.38, 0.42, 0.48), facing=1, lights=False)
    glow_lamp(c, 880, 698, 195, (0.95, 0.96, 1.0), 0.80)
    glow_lamp(c, 1030, 698, 195, (0.95, 0.96, 1.0), 0.80)
    return finish_plate(s, 104)


def p_apt_kitchen_morning():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.14, 0.17, 0.22)), (1, (0.22, 0.24, 0.29))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source(vgrad(c, 0, 90, 0, 560, [(0, (0.14, 0.24, 0.38)), (1, (0.48, 0.44, 0.50))]))
    c.rectangle(160, 90, 740, 470); c.fill()
    for x, w, h, sd in [(200, 120, 240, 31), (360, 140, 290, 32), (550, 110, 210, 33), (710, 150, 260, 34)]:
        building(c, x, 560 - h, w, h, (0.10, 0.14, 0.20), cols=3, rows=6, lit=0.25, seed=sd, cornice=False)
    c.set_source_rgb(0.18, 0.16, 0.16); c.set_line_width(14); c.rectangle(160, 90, 740, 470); c.stroke()
    c.set_line_width(6); c.move_to(530, 90); c.line_to(530, 560); c.stroke()
    c.set_source_rgb(0.24, 0.20, 0.17); c.rectangle(1040, 0, 880, 360); c.fill()
    c.set_source_rgba(1.0, 0.80, 0.46, 0.72); c.rectangle(1065, 355, 815, 10); c.fill()
    glow_lamp(c, 1460, 385, 220, (1.0, 0.76, 0.42), 0.50, bulb=False)
    c.set_source_rgb(0.36, 0.24, 0.16); c.rectangle(860, 620, 1060, 46); c.fill()
    c.set_source_rgb(0.20, 0.15, 0.12); c.rectangle(900, 666, 1020, 414); c.fill()
    c.set_source_rgb(0.18, 0.11, 0.08); c.rectangle(980, 586, 115, 34); c.fill()
    c.set_source_rgb(0.14, 0.24, 0.48); c.rectangle(1150, 592, 90, 28); c.fill()
    c.set_source_rgb(0.76, 0.78, 0.82); c.rectangle(1290, 600, 70, 20); c.fill()
    c.set_source_rgb(0.86, 0.70, 0.24); c.arc(1430, 608, 12, 0, math.tau); c.fill()
    c.set_source(vgrad(c, 0, 740, 0, H, [(0, (0.18, 0.14, 0.12)), (1, (0.26, 0.20, 0.16))]))
    c.rectangle(0, 740, 900, 340); c.fill()
    return finish_plate(s, 105)


def p_apt_hallway_door():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, W, H, [(0, (0.14, 0.15, 0.19)), (1, (0.24, 0.20, 0.18))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source(vgrad(c, 0, 150, 0, 820, [(0, (0.28, 0.42, 0.58)), (1, (0.16, 0.24, 0.34))]))
    c.rectangle(1160, 140, 390, 690); c.fill()
    c.set_source_rgb(0.28, 0.22, 0.18); c.rectangle(1120, 120, 46, 720); c.fill()
    c.rectangle(1120, 120, 470, 42); c.fill(); c.rectangle(1540, 120, 46, 720); c.fill()
    # Wall sconce fixture
    c.set_source_rgb(0.18, 0.15, 0.13); c.rectangle(632, 0, 16, 125); c.fill()
    glow_lamp(c, 640, 138, 250, (1.0, 0.78, 0.46), 0.55)
    c.set_source(vgrad(c, 0, 820, 0, H, [(0, (0.22, 0.16, 0.12)), (1, (0.30, 0.22, 0.16))]))
    c.rectangle(0, 820, W, 260); c.fill()
    return finish_plate(s, 106)


def p_bathroom_mirror():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.12, 0.16, 0.20)), (1, (0.20, 0.24, 0.28))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source(vgrad(c, 500, 110, 500, 640, [(0, (0.28, 0.38, 0.48)), (1, (0.18, 0.25, 0.33))]))
    c.rectangle(540, 110, 840, 520); c.fill()
    c.set_source_rgba(0.95, 0.92, 0.85, 0.65); c.set_line_width(10); c.rectangle(540, 110, 840, 520); c.stroke()
    c.set_source_rgb(0.24, 0.26, 0.30); c.rectangle(760, 74, 400, 22); c.fill()
    glow_lamp(c, 960, 95, 310, (1.0, 0.86, 0.66), 0.50)
    c.set_source_rgb(0.30, 0.32, 0.35); c.rectangle(0, 700, W, 380); c.fill()
    c.set_source_rgb(0.14, 0.14, 0.18); c.rectangle(1160, 610, 54, 90); c.fill()
    c.set_source_rgb(0.32, 0.24, 0.18); c.rectangle(1260, 668, 160, 34); c.fill()
    return finish_plate(s, 107)


def p_bus_station_bin():
    s, c = surf_ctx()
    cloud_sky(c, 740, (0.12, 0.20, 0.32), (0.58, 0.44, 0.34), seed=8)
    c.set_source_rgb(0.16, 0.20, 0.25); c.rectangle(0, 90, W, 65); c.fill()
    for sx in (260, 920, 1620):
        c.set_source_rgb(0.20, 0.24, 0.29); c.rectangle(sx, 155, 34, 595); c.fill()
    c.set_source(vgrad(c, 1120, 280, 1880, 660, [(0, (0.28, 0.33, 0.40)), (1, (0.16, 0.20, 0.26))]))
    c.rectangle(1120, 280, 780, 390); c.fill()
    c.set_source_rgba(0.95, 0.78, 0.42, 0.72)
    for wx in range(1170, 1820, 145): c.rectangle(wx, 330, 115, 110); c.fill()
    wet_road(c, 740, (0.16, 0.19, 0.23), (0.24, 0.27, 0.31), sidewalk=0)
    c.set_source_rgba(0.92, 0.72, 0.22, 0.85); c.rectangle(0, 785, W, 12); c.fill()
    c.set_source_rgb(0.22, 0.25, 0.28); c.rectangle(340, 655, 290, 95); c.fill()
    c.set_source_rgb(0.32, 0.35, 0.38); c.rectangle(690, 625, 84, 125); c.fill()
    return finish_plate(s, 108)


def p_highway_bus_away():
    s, c = surf_ctx()
    cloud_sky(c, 650, (0.12, 0.22, 0.36), (0.86, 0.58, 0.36), seed=9)
    c.set_source_rgb(0.16, 0.21, 0.28); c.move_to(0, 650); c.curve_to(450, 540, 1200, 560, W, 640); c.line_to(W, 650); c.close_path(); c.fill()
    c.set_source_rgb(0.14, 0.16, 0.19); c.rectangle(0, 650, W, 430); c.fill()
    c.set_source_rgb(0.20, 0.22, 0.26); c.move_to(260, H); c.line_to(960, 650); c.line_to(1180, 650); c.line_to(1680, H); c.close_path(); c.fill()
    c.set_source_rgba(0.90, 0.72, 0.26, 0.85)
    for k in range(6):
        u = k / 6.0; yy = 670 + 380 * u * u; hh = 10 + 28 * u
        c.rectangle(970 + 30 * u, yy, 10 + 12 * u, hh); c.fill()
    c.set_source_rgb(0.24, 0.28, 0.35); c.rectangle(985, 585, 130, 82); c.fill()
    glow_lamp(c, 1002, 652, 42, (1.0, 0.20, 0.18), 0.90)
    glow_lamp(c, 1098, 652, 42, (1.0, 0.20, 0.18), 0.90)
    return finish_plate(s, 109)


def p_gravel_lot_car():
    s, c = surf_ctx()
    cloud_sky(c, 680, (0.18, 0.28, 0.38), (0.50, 0.58, 0.64), seed=10)
    # Distant misty ridge + two organic layered pine belts
    c.set_source_rgb(0.14, 0.21, 0.24); c.move_to(0, 680); c.curve_to(480, 520, 1280, 540, W, 620); c.line_to(W, 680); c.close_path(); c.fill()
    rnd = random.Random(42)
    for x in range(-40, W + 40, 110):
        pine_tree(c, x + rnd.uniform(-20, 20), 680, rnd.uniform(290, 420), (0.08, 0.15, 0.14))
    for x in range(15, W + 40, 135):
        pine_tree(c, x + rnd.uniform(-20, 20), 688, rnd.uniform(240, 350), (0.10, 0.18, 0.16))
    c.set_source(vgrad(c, 0, 680, 0, H, [(0, (0.28, 0.26, 0.23)), (1, (0.20, 0.19, 0.17))]))
    c.rectangle(0, 680, W, 400); c.fill()
    sedan_shape(c, 1280, 775, sc=1.55, body=(0.36, 0.40, 0.45), facing=-1, lights=False)
    return finish_plate(s, 110)


def p_car_interior_dash():
    s, c = surf_ctx()
    cloud_sky(c, 480, (0.24, 0.36, 0.48), (0.52, 0.60, 0.66), seed=11)
    c.set_source_rgb(0.14, 0.22, 0.18); c.rectangle(0, 320, W, 190); c.fill()
    c.set_source_rgb(0.22, 0.24, 0.27); c.move_to(620, 620); c.line_to(920, 420); c.line_to(1020, 420); c.line_to(1380, 620); c.close_path(); c.fill()
    c.set_source_rgb(0.07, 0.08, 0.10)
    c.move_to(0, 0); c.line_to(260, 0); c.line_to(80, 650); c.line_to(0, 650); c.close_path(); c.fill()
    c.move_to(W, 0); c.line_to(W - 260, 0); c.line_to(W - 80, 650); c.line_to(W, 650); c.close_path(); c.fill()
    c.rectangle(0, 0, W, 72); c.fill()
    c.set_source(vgrad(c, 0, 590, 0, H, [(0, (0.14, 0.15, 0.18)), (1, (0.08, 0.09, 0.11))]))
    c.rectangle(0, 590, W, 490); c.fill()
    for dx in (540, 740):
        c.set_source_rgb(0.04, 0.06, 0.08); c.arc(dx, 790, 82, 0, math.tau); c.fill()
        c.set_source_rgba(0.35, 0.80, 0.92, 0.65); c.set_line_width(4); c.arc(dx, 790, 74, 0.75 * math.pi, 2.25 * math.pi); c.stroke()
        c.set_source_rgba(1.0, 0.45, 0.20, 0.95); c.set_line_width(5); c.move_to(dx, 790); c.line_to(dx + 46, 745); c.stroke()
    c.set_source_rgb(0.06, 0.07, 0.09); c.set_line_width(36); c.arc(640, 860, 235, 0, math.tau); c.stroke()
    return finish_plate(s, 111)


def p_county_pole_cam():
    s, c = surf_ctx()
    cloud_sky(c, 690, (0.20, 0.30, 0.42), (0.58, 0.64, 0.70), seed=12)
    c.set_source_rgb(0.18, 0.25, 0.16); c.rectangle(0, 620, W, 460); c.fill()
    c.set_source_rgb(0.24, 0.26, 0.29); c.move_to(0, H); c.line_to(780, 635); c.line_to(1020, 635); c.line_to(1460, H); c.close_path(); c.fill()
    c.set_source_rgb(0.26, 0.20, 0.15)
    for fx in range(1180, W, 160): c.rectangle(fx, 635, 22, 160); c.fill()
    c.rectangle(1160, 675, W - 1160, 14); c.fill(); c.rectangle(1160, 730, W - 1160, 14); c.fill()
    pole_cam(c, 1560, 960, h=760, box_side=-1)
    c.set_source_rgb(0.10, 0.18, 0.34)
    c.move_to(1450, 215); c.line_to(1635, 175); c.line_to(1670, 260); c.line_to(1485, 300); c.close_path(); c.fill()
    return finish_plate(s, 112)


def p_trailhead_woods():
    s, c = surf_ctx()
    cloud_sky(c, 740, (0.16, 0.26, 0.34), (0.40, 0.50, 0.54), seed=13)
    rnd = random.Random(61)
    for x in range(-30, W + 40, 95):
        pine_tree(c, x, 735, rnd.uniform(340, 560), (0.09, 0.16, 0.14))
    c.set_source(vgrad(c, 0, 720, 0, H, [(0, (0.24, 0.21, 0.17)), (1, (0.17, 0.15, 0.12))]))
    c.rectangle(0, 720, W, 360); c.fill()
    c.set_source_rgb(0.30, 0.25, 0.20); c.move_to(1160, H); c.curve_to(1220, 850, 1460, 760, 1650, 720); c.line_to(1720, 720); c.curve_to(1560, 800, 1460, 920, 1450, H); c.close_path(); c.fill()
    sedan_shape(c, 420, 825, sc=1.45, body=(0.35, 0.39, 0.44), facing=1, lights=False)
    return finish_plate(s, 113)


def p_regional_bus_back():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.07, 0.10, 0.15)), (1, (0.14, 0.16, 0.21))]))
    c.rectangle(0, 0, W, H); c.fill()
    for wx in (80, 560, 1040, 1480):
        c.set_source(vgrad(c, wx, 180, wx, 520, [(0, (0.07, 0.13, 0.22)), (1, (0.16, 0.24, 0.34))]))
        c.rectangle(wx, 180, 420, 320); c.fill()
        glow_lamp(c, wx + 220, 380, 90, (1.0, 0.72, 0.36), 0.38, bulb=False)
    c.set_source_rgb(0.76, 0.84, 0.96); c.rectangle(580, 75, 760, 14); c.fill()
    glow_lamp(c, 960, 90, 300, (0.85, 0.90, 1.0), 0.30, bulb=False)
    for sx, sy in [(140, 530), (360, 560), (1380, 560), (1580, 530)]:
        c.set_source_rgb(0.16, 0.20, 0.27); c.rectangle(sx, sy, 180, 310); c.fill()
    c.set_source_rgb(0.11, 0.13, 0.17); c.rectangle(0, 820, W, 260); c.fill()
    return finish_plate(s, 114)


def p_diner_booths_day():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.20, 0.16, 0.14)), (1, (0.14, 0.11, 0.10))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source(vgrad(c, 160, 120, 160, 620, [(0, (0.45, 0.60, 0.72)), (1, (0.64, 0.70, 0.74))]))
    c.rectangle(160, 120, 1180, 490); c.fill()
    c.set_source_rgb(0.18, 0.25, 0.20); c.rectangle(160, 460, 1180, 150); c.fill()
    c.set_source_rgb(0.24, 0.18, 0.14); c.set_line_width(14); c.rectangle(160, 120, 1180, 490); c.stroke()
    c.set_source_rgb(0.46, 0.15, 0.15); c.rectangle(120, 610, 230, 390); c.fill()
    c.set_source_rgb(0.68, 0.64, 0.56); c.rectangle(350, 720, 420, 38); c.fill()
    c.set_source_rgb(0.84, 0.82, 0.78); c.rectangle(530, 665, 48, 55); c.fill()
    c.set_source_rgb(0.18, 0.14, 0.12); c.rectangle(0, 880, W, 200); c.fill()
    c.set_source_rgb(0.16, 0.12, 0.10); c.rectangle(1514, 0, 12, 145); c.fill()
    glow_lamp(c, 1520, 160, 240, (1.0, 0.78, 0.44), 0.55)
    return finish_plate(s, 115)


def p_city_brokers_tower():
    s, c = surf_ctx()
    cloud_sky(c, 820, (0.04, 0.08, 0.16), (0.14, 0.25, 0.38), seed=16)
    for x, w, h, sd in [(40, 260, 720, 71), (320, 240, 600, 72), (610, 280, 760, 73), (980, 230, 660, 74), (1260, 290, 740, 75), (1600, 310, 670, 76)]:
        building(c, x, 772 - h, w, h, (0.08, 0.13, 0.20), cols=5, rows=12, lit=0.45, seed=sd, escapef=(sd in (72, 75)))
    wet_road(c, 820, refls=[(480, 130, (0.35, 0.78, 1.0), 0.45), (1460, 110, (1.0, 0.68, 0.32), 0.42)])
    street_lamppost(c, 430, 776, 360, arm_dir=1, arm_w=55, r=180, col=(0.35, 0.82, 1.0), a=0.52)
    street_lamppost(c, 1510, 776, 340, arm_dir=-1, arm_w=55, r=180, col=(1.0, 0.66, 0.32), a=0.52)
    return finish_plate(s, 116)


def p_transit_concourse():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, 760, [(0, (0.10, 0.16, 0.24)), (1, (0.19, 0.27, 0.36))]))
    c.rectangle(0, 0, W, 760); c.fill()
    c.set_source_rgba(0.65, 0.82, 0.96, 0.22); c.set_line_width(14)
    for ay in (140, 260, 390):
        c.move_to(80, ay); c.curve_to(960, ay - 90, 960, ay - 90, 1840, ay); c.stroke()
    c.set_source_rgb(0.05, 0.08, 0.13); c.rectangle(660, 260, 600, 140); c.fill()
    c.set_source_rgba(0.35, 0.85, 0.95, 0.65)
    for r in range(3): c.rectangle(695, 290 + r * 34, 340 - r * 55, 14); c.fill()
    wet_road(c, 760, (0.15, 0.20, 0.27), (0.23, 0.28, 0.36), refls=[(960, 240, (0.42, 0.82, 1.0), 0.35)], sidewalk=0)
    glow_lamp(c, 960, 320, 240, (0.45, 0.85, 1.0), 0.35, bulb=False)
    return finish_plate(s, 117)


def p_night_crosswalk():
    s, c = surf_ctx()
    cloud_sky(c, 730, (0.05, 0.09, 0.15), (0.14, 0.23, 0.33), seed=18)
    building(c, 0, 110, 560, 580, (0.11, 0.14, 0.19), cols=4, rows=8, lit=0.40, seed=81, escapef=True)
    building(c, 1320, 130, 600, 560, (0.10, 0.13, 0.18), cols=4, rows=7, lit=0.36, seed=82)
    wet_road(c, 730, refls=[(380, 135, (1.0, 0.65, 0.28), 0.45), (1560, 125, (0.35, 0.80, 1.0), 0.42)])
    c.set_source_rgba(0.76, 0.80, 0.86, 0.68)
    for cx in range(440, 1480, 190):
        c.move_to(cx, 815); c.line_to(cx + 95, 815); c.line_to(cx + 75, 985); c.line_to(cx - 25, 985); c.close_path(); c.fill()
    pole_cam(c, 1500, 725, h=590, box_side=-1)
    street_lamppost(c, 340, 725, 220, arm_dir=1, arm_w=55, r=200, col=(1.0, 0.72, 0.34), a=0.58)
    return finish_plate(s, 118)


def p_self_checkout_aisle():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.18, 0.24, 0.30)), (0.65, (0.25, 0.31, 0.37)), (1, (0.16, 0.20, 0.25))]))
    c.rectangle(0, 0, W, H); c.fill()
    for lx in (280, 960, 1580):
        c.set_source_rgba(0.82, 0.94, 1.0, 0.85); c.rectangle(lx - 140, 75, 280, 20); c.fill()
        glow_lamp(c, lx, 85, 240, (0.72, 0.92, 1.0), 0.38, bulb=False)
    for kx, ky, kw, kh in [(1120, 440, 230, 420), (1440, 420, 250, 460)]:
        c.set_source_rgb(0.22, 0.26, 0.32); c.rectangle(kx, ky, kw, kh); c.fill()
        c.set_source_rgba(0.32, 0.82, 1.0, 0.72); c.rectangle(kx + 24, ky + 32, kw - 48, 120); c.fill()
        c.set_source_rgb(0.08, 0.10, 0.13); c.rectangle(kx + 80, ky - 110, 18, 110); c.fill()
        c.set_source_rgba(0.95, 0.28, 0.24, 0.85); c.arc(kx + 89, ky - 88, 9, 0, math.tau); c.fill()
    wet_road(c, 830, (0.22, 0.26, 0.30), (0.28, 0.32, 0.37), refls=[(1250, 140, (0.35, 0.82, 1.0), 0.38)], sidewalk=0)
    return finish_plate(s, 119)


def p_corner_bodega():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.18, 0.13, 0.10)), (1, (0.12, 0.09, 0.08))]))
    c.rectangle(0, 0, W, H); c.fill()
    rnd = random.Random(91)
    c.set_source_rgb(0.26, 0.18, 0.12); c.rectangle(80, 180, 680, 620); c.fill()
    for ry in range(230, 740, 125):
        c.set_source_rgb(0.18, 0.12, 0.08); c.rectangle(80, ry, 680, 14); c.fill()
        for bx in range(110, 720, 44):
            col = rnd.choice([(0.85, 0.35, 0.22), (0.28, 0.65, 0.55), (0.88, 0.72, 0.28), (0.38, 0.54, 0.82)])
            c.set_source_rgb(*col); c.rectangle(bx, ry - 70, 28, 70); c.fill()
    c.set_source_rgb(0.32, 0.23, 0.16); c.rectangle(1240, 630, 640, 260); c.fill()
    c.set_source_rgb(0.45, 0.42, 0.36); c.rectangle(1360, 520, 150, 110); c.fill()
    c.set_source_rgb(0.10, 0.08, 0.08); c.rectangle(1015, 0, 10, 130); c.fill()
    glow_lamp(c, 1020, 150, 300, (1.0, 0.75, 0.36), 0.72)
    c.set_source_rgb(0.17, 0.13, 0.11); c.rectangle(0, 860, W, 220); c.fill()
    return finish_plate(s, 120)


def p_alley_stoop():
    s, c = surf_ctx()
    cloud_sky(c, 790, (0.06, 0.10, 0.16), (0.14, 0.21, 0.29), seed=21)
    building(c, 0, 40, 640, 710, (0.16, 0.12, 0.12), cols=3, rows=6, lit=0.25, seed=96, escapef=True)
    building(c, 1340, 80, 580, 670, (0.13, 0.11, 0.12), cols=2, rows=6, lit=0.20, seed=97)
    c.set_source_rgb(0.24, 0.23, 0.24); c.rectangle(420, 690, 320, 110); c.fill()
    c.rectangle(460, 740, 300, 60); c.fill()
    wet_road(c, 790, refls=[(520, 110, (1.0, 0.70, 0.34), 0.38)])
    # Wall lantern mounted on brownstone corner
    c.set_source_rgb(0.08, 0.08, 0.10); c.rectangle(480, 290, 22, 28); c.fill()
    glow_lamp(c, 490, 320, 210, (1.0, 0.72, 0.34), 0.65)
    return finish_plate(s, 121)


def p_leasing_glass_desk():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.14, 0.18, 0.23)), (1, (0.22, 0.26, 0.31))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source(vgrad(c, 200, 120, 200, 660, [(0, (0.20, 0.32, 0.44)), (1, (0.34, 0.46, 0.56))]))
    c.rectangle(200, 120, 1520, 560); c.fill()
    c.set_source_rgb(0.15, 0.17, 0.20); c.set_line_width(14); c.rectangle(200, 120, 1520, 560); c.stroke()
    c.set_source_rgb(0.32, 0.34, 0.38); c.rectangle(1040, 640, 660, 220); c.fill()
    c.set_source_rgba(0.68, 0.85, 0.96, 0.30); c.rectangle(1040, 490, 660, 150); c.fill()
    c.set_source_rgb(0.12, 0.15, 0.19); c.rectangle(1240, 510, 170, 115); c.fill()
    glow_lamp(c, 1320, 560, 160, (0.40, 0.82, 1.0), 0.42, bulb=False)
    c.set_source_rgb(0.18, 0.20, 0.24); c.rectangle(0, 840, W, 240); c.fill()
    return finish_plate(s, 122)


def p_motel_neon_night():
    s, c = surf_ctx()
    cloud_sky(c, 770, (0.05, 0.08, 0.15), (0.14, 0.19, 0.28), seed=23)
    c.set_source_rgb(0.16, 0.18, 0.22); c.rectangle(160, 240, 1760, 530); c.fill()
    c.set_source_rgb(0.10, 0.12, 0.16); c.rectangle(160, 220, 1760, 32); c.fill()
    c.set_source_rgba(1.0, 0.68, 0.28, 0.85); c.rectangle(260, 400, 320, 210); c.fill()
    for dx in (760, 1080, 1400, 1700):
        c.set_source_rgb(0.24, 0.28, 0.34); c.rectangle(dx, 380, 140, 360); c.fill()
        c.set_source_rgb(0.10, 0.11, 0.14); c.rectangle(dx + 58, 330, 24, 16); c.fill()
        glow_lamp(c, dx + 70, 345, 75, (1.0, 0.72, 0.34), 0.45)
    c.set_source_rgba(0.95, 0.22, 0.22, 0.92); c.rectangle(170, 250, 1740, 10); c.fill()
    glow_lamp(c, 420, 255, 220, (0.95, 0.22, 0.22), 0.40, bulb=False)
    wet_road(c, 770, refls=[(420, 140, (1.0, 0.60, 0.26), 0.45), (1050, 220, (0.95, 0.24, 0.24), 0.32)])
    return finish_plate(s, 123)


def p_boatyard_drydock():
    s, c = surf_ctx()
    cloud_sky(c, 720, (0.28, 0.38, 0.48), (0.64, 0.72, 0.76), seed=24)
    c.set_source_rgb(0.26, 0.36, 0.44); c.rectangle(0, 620, W, 140); c.fill()
    c.set_source_rgba(0.18, 0.23, 0.28, 0.6); c.set_line_width(8)
    c.move_to(260, 620); c.line_to(380, 280); c.line_to(560, 330); c.stroke()
    c.set_source(vgrad(c, 0, 720, 0, H, [(0, (0.28, 0.24, 0.20)), (1, (0.19, 0.16, 0.14))]))
    c.rectangle(0, 720, W, 360); c.fill()
    c.set_source_rgb(0.16, 0.24, 0.34)
    c.move_to(820, 520); c.curve_to(1160, 480, 1650, 440, 1880, 380)
    c.line_to(1880, 740); c.curve_to(1500, 770, 1120, 750, 880, 680); c.close_path(); c.fill()
    c.set_source_rgb(0.55, 0.22, 0.18); c.rectangle(880, 650, 980, 45); c.fill()
    c.set_source_rgb(0.24, 0.18, 0.12)
    for cx in (1040, 1460): c.rectangle(cx, 700, 46, 120); c.fill()
    return finish_plate(s, 124)


def p_attic_room_night():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.13, 0.10, 0.09)), (1, (0.22, 0.17, 0.14))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source_rgb(0.10, 0.08, 0.07)
    c.move_to(0, 0); c.line_to(480, 0); c.line_to(0, 360); c.close_path(); c.fill()
    c.move_to(W, 0); c.line_to(W - 480, 0); c.line_to(W, 360); c.close_path(); c.fill()
    c.set_source(vgrad(c, 980, 190, 980, 620, [(0, (0.08, 0.15, 0.26)), (1, (0.18, 0.28, 0.40))]))
    c.rectangle(980, 190, 460, 410); c.fill()
    glow_lamp(c, 1120, 460, 80, (1.0, 0.72, 0.34), 0.45, bulb=False)
    glow_lamp(c, 1340, 490, 65, (0.45, 0.80, 0.95), 0.38, bulb=False)
    c.set_source_rgb(0.18, 0.14, 0.11); c.set_line_width(12); c.rectangle(980, 190, 460, 410); c.stroke()
    c.set_source_rgb(0.30, 0.22, 0.16); c.rectangle(900, 660, 620, 45); c.fill()
    c.set_source_rgb(0.20, 0.14, 0.10); c.rectangle(940, 705, 42, 160); c.fill(); c.rectangle(1440, 705, 42, 160); c.fill()
    # Desk lamp shade + base on left of desk
    c.set_source_rgb(0.24, 0.20, 0.18); c.rectangle(1012, 585, 16, 75); c.fill()
    c.set_source_rgb(0.46, 0.32, 0.18); c.move_to(985, 585); c.line_to(1055, 585); c.line_to(1042, 548); c.line_to(998, 548); c.close_path(); c.fill()
    glow_lamp(c, 1020, 565, 250, (1.0, 0.74, 0.35), 0.72, bulb=False)
    c.set_source_rgb(0.68, 0.62, 0.54); c.rectangle(1560, 290, 130, 165); c.fill()
    c.set_source_rgb(0.65, 0.18, 0.16); c.rectangle(1560, 290, 130, 34); c.fill()
    c.set_source(vgrad(c, 0, 840, 0, H, [(0, (0.17, 0.13, 0.10)), (1, (0.24, 0.18, 0.14))]))
    c.rectangle(0, 840, W, 240); c.fill()
    return finish_plate(s, 125)


def p_pharmacy_aisle():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.16, 0.20, 0.25)), (1, (0.22, 0.26, 0.31))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source(vgrad(c, 80, 140, 80, 660, [(0, (0.07, 0.13, 0.21)), (1, (0.14, 0.22, 0.32))]))
    c.rectangle(80, 140, 680, 540); c.fill()
    street_lamppost(c, 330, 675, 295, arm_dir=1, arm_w=35, r=180, col=(1.0, 0.72, 0.36), a=0.45)
    c.set_source_rgb(0.25, 0.27, 0.32); c.rectangle(1180, 260, 310, 560); c.fill()
    rnd = random.Random(109)
    for ry in range(290, 720, 110):
        for rx in range(1205, 1455, 65):
            col = rnd.choice([(0.72, 0.48, 0.46), (0.48, 0.62, 0.74), (0.74, 0.66, 0.45), (0.56, 0.68, 0.56)])
            c.set_source_rgb(*col); c.rectangle(rx, ry, 48, 76); c.fill()
    c.set_source_rgb(0.14, 0.16, 0.20); c.rectangle(975, 0, 10, 105); c.fill()
    glow_lamp(c, 980, 120, 280, (1.0, 0.85, 0.62), 0.52)
    c.set_source_rgb(0.18, 0.20, 0.24); c.rectangle(0, 820, W, 260); c.fill()
    return finish_plate(s, 126)


def p_mailbox_curb_rain():
    s, c = surf_ctx()
    cloud_sky(c, 740, (0.04, 0.08, 0.14), (0.14, 0.23, 0.33), seed=27)
    building(c, 0, 120, 440, 575, (0.10, 0.13, 0.18), cols=3, rows=7, lit=0.30, seed=121)
    building(c, 1380, 160, 540, 535, (0.09, 0.12, 0.17), cols=4, rows=6, lit=0.25, seed=122)
    wet_road(c, 740, refls=[(1130, 150, (0.24, 0.54, 0.92), 0.45), (720, 135, (1.0, 0.70, 0.32), 0.42)])
    street_lamppost(c, 670, 700, 195, arm_dir=1, arm_w=65, r=230, col=(1.0, 0.74, 0.36), a=0.64)
    # Iconic deep-blue steel USPS street collection box on sidewalk edge
    c.set_source_rgba(0.02, 0.03, 0.05, 0.7); c.rectangle(1032, 735, 196, 18); c.fill()
    c.set_source(vgrad(c, 1020, 460, 1240, 460, [(0, (0.10, 0.24, 0.52)), (0.5, (0.18, 0.38, 0.74)), (1, (0.07, 0.17, 0.38))]))
    c.rectangle(1020, 505, 220, 238); c.fill()
    c.arc(1130, 505, 110, math.pi, math.tau); c.fill()
    c.set_source_rgb(0.76, 0.18, 0.18); c.rectangle(1020, 588, 220, 16); c.fill()
    c.set_source_rgb(0.68, 0.72, 0.78); c.rectangle(1060, 512, 140, 22); c.fill()
    return finish_plate(s, 127)


def p_bus_seat_phone():
    s, c = surf_ctx()
    c.set_source(vgrad(c, 0, 0, 0, H, [(0, (0.05, 0.08, 0.12)), (1, (0.11, 0.14, 0.19))]))
    c.rectangle(0, 0, W, H); c.fill()
    c.set_source(vgrad(c, 80, 80, 80, 440, [(0, (0.12, 0.22, 0.36)), (1, (0.36, 0.38, 0.48))]))
    c.rectangle(80, 80, 1100, 340); c.fill()
    c.set_source_rgb(0.16, 0.19, 0.26); c.rectangle(460, 420, 1180, 660); c.fill()
    c.set_source_rgb(0.08, 0.10, 0.14); c.rectangle(620, 560, 640, 380); c.fill()
    c.set_source_rgb(0.05, 0.06, 0.08); c.rectangle(860, 505, 175, 120); c.fill()
    glow_lamp(c, 945, 535, 190, (0.32, 0.74, 1.0), 0.58, bulb=False)
    return finish_plate(s, 128)


PLATES = {
    'harbor_street_rain': p_harbor_street_rain,
    'diner_counter': p_diner_counter,
    'harbor_alley_pole': p_harbor_alley_pole,
    'harbor_headlights': p_harbor_headlights,
    'apt_kitchen_morning': p_apt_kitchen_morning,
    'apt_hallway_door': p_apt_hallway_door,
    'bathroom_mirror': p_bathroom_mirror,
    'bus_station_bin': p_bus_station_bin,
    'highway_bus_away': p_highway_bus_away,
    'gravel_lot_car': p_gravel_lot_car,
    'car_interior_dash': p_car_interior_dash,
    'county_pole_cam': p_county_pole_cam,
    'trailhead_woods': p_trailhead_woods,
    'regional_bus_back': p_regional_bus_back,
    'diner_booths_day': p_diner_booths_day,
    'city_brokers_tower': p_city_brokers_tower,
    'transit_concourse': p_transit_concourse,
    'night_crosswalk': p_night_crosswalk,
    'self_checkout_aisle': p_self_checkout_aisle,
    'corner_bodega': p_corner_bodega,
    'alley_stoop': p_alley_stoop,
    'leasing_glass_desk': p_leasing_glass_desk,
    'motel_neon_night': p_motel_neon_night,
    'boatyard_drydock': p_boatyard_drydock,
    'attic_room_night': p_attic_room_night,
    'pharmacy_aisle': p_pharmacy_aisle,
    'mailbox_curb_rain': p_mailbox_curb_rain,
    'bus_seat_phone': p_bus_seat_phone,
}

if __name__ == '__main__':
    names = sys.argv[1:] or list(PLATES.keys())
    for n in names:
        img = PLATES[n]()
        p = OUT / f'{n}.png'
        cv2.imwrite(str(p), img)
        print('ok plate', n, p.stat().st_size // 1024, 'kB', flush=True)
