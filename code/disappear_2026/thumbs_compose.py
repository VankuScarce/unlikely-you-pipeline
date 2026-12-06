"""Text styles over thumbs/src/*.png (user 2026-12-05): 'thick' = heavy white text with red stroke,
'box' = white text in one red rounded box (like the plane video's NO PILOTS LEFT)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.join(os.path.dirname(__file__), '..', 'thumbs')
BLK = os.path.join(os.environ.get('FONT_DIR', '/usr/share/fonts/opentype/inter'), 'InterDisplay-Black.otf')
RED = (236, 32, 40); W, H = 1280, 720

def shadow(im, draw_fn, blur=14, alpha=200, off=(6, 8)):
    m = Image.new('L', (W, H), 0); draw_fn(ImageDraw.Draw(m), off, alpha)
    m = m.filter(ImageFilter.GaussianBlur(blur))
    im.paste(Image.new('RGB', (W, H), (0, 0, 0)), (0, 0), m)

def thick(name, lines, x, y, out):
    im = Image.open(os.path.join(D, 'src', name + '.png')).convert('RGB')
    def txt(d, off, a, fill=None, st=0, sf=None):
        yy = y
        for t, sz in lines:
            f = ImageFont.truetype(BLK, sz)
            d.text((x + off[0], yy + off[1]), t, font=f, fill=fill if fill else a, stroke_width=st, stroke_fill=sf if sf else a); yy += sz*0.98
    shadow(im, lambda d, off, a: txt(d, off, a, st=12))
    d = ImageDraw.Draw(im)
    txt(d, (0, 0), 0, fill=(255, 255, 255), st=9, sf=RED)
    im.save(os.path.join(D, out), quality=93)

def box(name, lines, cx, cy, out, pad=(34, 20), r=16):
    im = Image.open(os.path.join(D, 'src', name + '.png')).convert('RGB')
    fs = [ImageFont.truetype(BLK, sz) for _, sz in lines]
    ws = [ImageDraw.Draw(im).textbbox((0, 0), t, font=f, anchor='ls') for (t, _), f in zip(lines, fs)]
    capn = [-f.getbbox('H', anchor='ls')[1] for f in fs]
    gap = [0.24*lines[i][1] + capn[i+1] for i in range(len(lines) - 1)] + [0]
    bw = max(b[2] - b[0] for b in ws) + 2*pad[0]
    cap = [f.getbbox('H', anchor='ls')[1] for f in fs]          # cap height (negative)
    th = sum(gap[:-1]) - cap[0]
    bh = th + 2*pad[1] + 8
    x0, y0 = cx - bw/2, cy - bh/2
    shadow(im, lambda d, off, a: d.rounded_rectangle((x0 + off[0], y0 + off[1], x0 + bw + off[0], y0 + bh + off[1]), r, fill=a), blur=18, alpha=150)
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), r, fill=RED)
    yy = y0 + pad[1] - cap[0] + 4
    for (t, _), f, g in zip(lines, fs, gap):
        d.text((cx, yy), t, font=f, fill=(255, 255, 255), anchor='ms'); yy += g
    im.save(os.path.join(D, out), quality=93)

S = [('A_cat_dontmove', [("DON'T", 132), ('MOVE.', 132)], 820, 330),
     ('A_cat_2cm', [('2 CM', 150), ('TALL', 100)], 820, 330),
     ('B_cable', [('80 METRES', 100), ('UP', 100)], 60, 170),
     ('C_pillow', [('2 CM', 145), ('TALL', 95)], 80, 190)]
for n, L, x, y in S:
    thick(n, L, x, y - L[0][1], n + '_thick.jpg')
BX = {'A_cat_dontmove': (1050, 360), 'A_cat_2cm': (1050, 360), 'B_cable': (330, 230), 'C_pillow': (300, 250)}
BS = {'B_cable': 0.85, 'A_cat_dontmove': 0.72, 'A_cat_2cm': 0.8}
for n, L, x, y in S:
    box(n, [(t, int(sz*BS.get(n, 0.92))) for t, sz in L], *BX[n], n + '_box.jpg')
print('ok')
