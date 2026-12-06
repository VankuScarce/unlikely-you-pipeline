"""Three thumbnail options for the plane landing video (no spoilers). Usage: python3 thumbs03.py OUT_DIR"""
import sys, os, math, cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ep03 as E
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.environ.get('FONT_DIR', '/usr/share/fonts/opentype/inter'), 'InterDisplay-Black.otf')
W, H = E.W, E.H

def surface(draw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s); draw(ctx)
    E.vignette(ctx, 0.45)
    p = os.path.join(OUT, '_tmp.png'); s.write_to_png(p); im = Image.open(p).convert('RGB'); os.remove(p); return im

def boxed(im, txt, cx, cy, size, fg, bg, pad=(46, 22), radius=26):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size)
    l, t, r, b = d.textbbox((0, 0), txt, font=f); w, h = r-l, b-t
    x0, y0 = cx-w/2-pad[0], cy-h/2-pad[1]
    if bg: d.rounded_rectangle((x0, y0, x0+w+2*pad[0], y0+h+2*pad[1]), radius, fill=bg)
    d.text((cx-w/2-l, cy-h/2-t), txt, font=f, fill=fg, stroke_width=0 if bg else 10, stroke_fill=(0, 0, 0))

def save(im, name):
    im.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, name), quality=93)

# A: you in the captain's seat, first officer slumped. "PILOTS: 0"
def a(ctx):
    E.bgimg(ctx, 'cockpit', z=1.35, cx=0.5, cy=0.52, bright=1.05)
    for x in (700, 960, 1220): E.glow(ctx, x, 690, 120, (0.3, 0.8, 1), 0.10)
    ctx.save(); E.bg_space(ctx)
    E.slumped_pilot(ctx, 1920-470, 470, 72, -1, 0.0)
    E.head_back(ctx, 455, 335, 76, 'you', 0.0, tilt=0.12, light=E.CK_LIGHT)
    ctx.restore(); E.ck_mask(ctx)
im = surface(a); boxed(im, 'PILOTS: 0', 1000, 200, 150, (255, 255, 255), (226, 44, 44)); save(im, 'thumb_A_pilots_0.jpg')

# B: blind in the fog, hand on the stick. "DON'T."
def b(ctx):
    E.bgimg(ctx, 'cockpitfog', z=1.35, cx=0.42, cy=0.5, bright=0.95)
    ctx.save(); E.bg_space(ctx)
    E.head_back(ctx, 455, 335, 76, 'you', 0.0, tilt=0.12, light=(0.75, 0.85, 1.0, 0.95))
    ctx.restore(); E.ck_mask(ctx)
    E.fog(ctx, 0.18, (0.55, 0.57, 0.6), 0.0)
    ctx.set_source_rgba(0.6, 0.0, 0.0, 0.18); ctx.paint()
im = surface(b)
boxed(im, "DON'T.", 1300, 330, 260, (255, 236, 200), None)
boxed(im, '400 FT', 1300, 560, 84, (20, 20, 24), (255, 200, 40), pad=(34, 16), radius=18)
save(im, 'thumb_B_dont.jpg')

# C: the jet at night from outside. "WHO'S FLYING?"
def c_(ctx):
    E.bgimg(ctx, 'exterior', z=1.2, cx=0.78, cy=0.36, bright=1.0)
    E.glow(ctx, 1500, 380, 50, (1, 1, 1), 0.6)
im = surface(c_); boxed(im, "WHO'S FLYING?", 640, 840, 140, (255, 255, 255), (226, 44, 44)); save(im, 'thumb_C_whos_flying.jpg')

ims = [Image.open(os.path.join(OUT, n)).resize((640, 360)) for n in ('thumb_A_pilots_0.jpg', 'thumb_B_dont.jpg', 'thumb_C_whos_flying.jpg')]
sheet = Image.new('RGB', (1940, 400), (24, 24, 28)); d = ImageDraw.Draw(sheet); f = ImageFont.truetype(FONT, 30)
for i, im in enumerate(ims):
    sheet.paste(im, (10+i*645, 30)); d.text((14+i*645, -2), 'ABC'[i], font=f, fill=(255, 255, 255))
sheet.save(os.path.join(OUT, 'thumbnail_options.jpg'), quality=90)
