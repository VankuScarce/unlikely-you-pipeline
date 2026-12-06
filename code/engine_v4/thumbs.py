"""Thumbnails for the long video: rendered from the same plates + ink figure, white headline text with a red stroke (user 2026-12-05)."""
import sys, os, math
import numpy as np, cv2, cairo
from engine import *
import fx as FX, poses as PO
from shots import C, at
OUT = os.path.join(EP, 'long', 'thumbs')
RED = (0.88, 0.11, 0.09)

def text_layer(lines, x, y, size, anchor='l', shadow=True):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.select_font_face('Inter Display', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    yy = y
    for ln, sz in lines:
        c.set_font_size(sz); e = c.text_extents(ln)
        xx = x - (e.width/2 + e.x_bearing if anchor == 'c' else 0) - (e.width + e.x_bearing if anchor == 'r' else 0)
        if shadow:
            for r in range(14, 0, -2):
                c.move_to(xx + 4, yy + 6); c.text_path(ln); c.set_source_rgba(0, 0, 0, 0.06); c.set_line_width(r*2); c.stroke()
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(xx, yy); c.text_path(ln); c.set_source_rgba(0.02, 0.02, 0.03, 1); c.set_line_width(max(26, sz*0.13)); c.stroke()
        c.move_to(xx, yy); c.text_path(ln); c.set_source_rgb(*RED); c.set_line_width(max(18, sz*0.09)); c.stroke()
        c.move_to(xx, yy); c.text_path(ln); c.set_source_rgb(1, 1, 1); c.fill()
        yy += sz*1.02
    s.flush()
    return np.ndarray((H, s.get_stride()//4, 4), np.uint8, s.get_data())[:, :W].astype(np.float32)/255

def shoot(name, plate, cam, figs, pre=(), a=3.0, t=2.0, text=None, grade=None):
    sh = Shot(0, plate, cam, figs=figs, pre=pre, a=a, hand=0.0, name=name); sh.t1 = 10
    fr = render_plate_shot(sh, t, 0.5)
    if grade: fr = fr*grade
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xs - W/2)/(W/2))**2 + ((ys - H/2)/(H/2))**2)
    fr = fr*(1 - 0.35*np.clip(r - 0.55, 0, 1)**1.5)[..., None]
    out0 = np.clip(cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA)*255, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, 'src', name + '.png'), out0)
    if text:
        L = text_layer(*text); fr = fr*(1 - L[..., 3:4]) + L[..., :3]
    out = np.clip(cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA)*255, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, name + '.jpg'), out, [cv2.IMWRITE_JPEG_QUALITY, 92])

EY = [(972, 30), (1099, 87)]
# A: the cat towers over you on the carpet
for nm, txt in (('A_cat_dontmove', [("DON'T", 200), ('MOVE.', 200)]), ('A_cat_2cm', [('2 CM', 230), ('TALL', 150)])):
    shoot(nm, 'cat_landed', C(1.12, 0.47, 0.50),
          [Fig(560, 985, 0.30, lambda t, u: PO.look(t, 1.0), rim=(0.70, 0.82, 1.0, 0.9))],
          pre=[FX.eyes(EY, r=14, base=1.1, pulse=0.0, gain=1.4)], a=1.5, text=(txt, 1240, 560, 0, 'l'), grade=1.08)
# B: hanging from the cable, the phone glow above
shoot('B_cable', 'k_up', at(1080, 470, 2.3), [Fig(CABLE_KUP if False else 1094, 470, 0.20, lambda t, u: PO.hang(1.0, tremble=0), rim=RIM_PHONE, ground=False, fists=True)],
      a=2.5, text=([('80 METRES', 150), ('UP', 150)], 90, 300, 0, 'l'), grade=1.12)
# C: the giant bedroom from the pillow
shoot('C_pillow', 'pillow_top', C(1.15, 0.5, 0.52), [Fig(1180, 900, 0.30, lambda t, u: PO.look(0.0, 0.9), rim=RIM_MOON)],
      a=3.5, text=([('2 CM', 220), ('TALL', 140)], 120, 330, 0, 'l'), grade=1.15)
print('ok')
