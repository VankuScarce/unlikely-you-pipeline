"""Renderer: 'Could You Land a Passenger Plane With Zero Experience?'
Ink Line style: AI-painted backgrounds + code-drawn ink stick figures, inserts and diagram cards.
Usage:
  python3 ep03.py plan VO_DIR
  python3 ep03.py still T out.png VO_DIR
  python3 ep03.py shotstills OUT_DIR VO_DIR [ids...]
  python3 ep03.py video out.mp4 t0 t1 VO_DIR"""
import sys, os, json, math, subprocess, wave, random, cairo, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pilot'))
from style import W, H, c, ease, back, prog, rrect, text, text_paper, grain, vignette
from dynamic_test import kword, shake, blur_paint, noise1
from rig import pose, place, stroke_path, taper, ellipse, contact_shadow
from shots03 import SHOTS, ALT

FPS = 24
LEAD_CARD, LEAD, TAIL = 1.35, 0.25, 0.45
BGDIR = os.path.join(HERE, '..', 'bg')

def wav_dur(p):
    with wave.open(p) as w: return w.getnframes()/w.getframerate()

def plan(vo_dir):
    tl = []; t = 0.0
    for sid, card, scene, p, txt in SHOTS:
        if not txt:
            d = p.get('dur', 3.0); tl.append(dict(id=sid, card=card, scene=scene, p=p, start=t, dur=d, lead=0, vo=0)); t += d; continue
        vo = wav_dur(os.path.join(vo_dir, sid+'.wav'))
        lead = LEAD_CARD if card else p.get('lead', LEAD)
        d = lead + vo + p.get('tail', TAIL)
        tl.append(dict(id=sid, card=card, scene=scene, p=p, start=t, dur=d, lead=lead, vo=vo)); t += d
    return tl

class S:
    def __init__(s, sh, T): s.__dict__.update(sh); s.T = T; s.lt = T - sh['start']
    def at(s, f): return s.lead + f*s.vo
    def pr(s, f0, f1): return prog(s.lt, s.at(f0), s.at(f1))
    def ep(s, f0, f1): return ease(s.pr(f0, f1))
    @property
    def k(s): return prog(s.lt, 0, s.dur)

# ======================= DRAWING HELPERS =======================
INK = (0.07, 0.07, 0.09, 1)
BEANIE = (0.86, 0.63, 0.20, 1); BEANIE_D = (0.70, 0.48, 0.12, 1)
SCARF = (0.80, 0.17, 0.15, 1); SCARF_D = (0.60, 0.10, 0.10, 1)
TEAL = (0.16, 0.55, 0.60, 1); TEAL_D = (0.10, 0.38, 0.42, 1)
WHITE_SH = (0.90, 0.91, 0.93, 1)
CARD_BG = (0.97, 0.96, 0.93, 0.96); CARD_INK = (0.07, 0.07, 0.09, 1); CARD_RED = (0.78, 0.16, 0.14, 1)
GREEN = (0.30, 0.95, 0.45, 1); AMBER = (1.0, 0.72, 0.18, 1); CYAN = (0.35, 0.85, 1.0, 1); RED = (1.0, 0.25, 0.22, 1)

_img = {}
BG_ALIAS = {}
def img(name):
    name = BG_ALIAS.get(name, name)
    if name not in _img: _img[name] = cairo.ImageSurface.create_from_png(os.path.join(BGDIR, name+'_hd.png'))
    return _img[name]

BGP = {}
BG_STACK = []
def bgimg(ctx, name, z=1.0, cx=0.5, cy=0.5, dx=0.0, dy=0.0, rot=0.0, bright=1.0, alpha=1.0):
    BGP.clear(); BGP.update(name=name, z=z, cx=cx, cy=cy, dx=dx, dy=dy, rot=rot, bright=bright, alpha=alpha)
    if alpha >= 1: BG_STACK.clear()
    BG_STACK.append(dict(BGP))
    im = img(name); sc = max(W/im.get_width(), H/im.get_height())*z
    hw = W/2/sc/im.get_width(); hh = H/2/sc/im.get_height()
    cx = min(max(cx, hw), 1-hw); cy = min(max(cy, hh), 1-hh)
    ctx.save(); ctx.translate(W/2+dx, H/2+dy); ctx.rotate(rot); ctx.scale(sc, sc)
    ctx.translate(-im.get_width()*cx, -im.get_height()*cy)
    ctx.set_source_surface(im, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(alpha); ctx.restore()
    if bright < 1: ctx.set_source_rgba(0, 0, 0.02, 1-bright); ctx.paint()
    elif bright > 1:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_source_rgba(0.35, 0.33, 0.28, (bright-1)); ctx.paint(); ctx.restore()

def _bg_xf(ctx):
    """transform: 1920x1080 frame of the last background image (at z=1) -> current ctx"""
    im = img(BGP['name']); iw, ih = im.get_width(), im.get_height(); sc = max(W/iw, H/ih)*BGP['z']
    hw = W/2/sc/iw; hh = H/2/sc/ih; cx = min(max(BGP['cx'], hw), 1-hw); cy = min(max(BGP['cy'], hh), 1-hh)
    ctx.translate(W/2+BGP['dx'], H/2+BGP['dy']); ctx.rotate(BGP['rot']); ctx.scale(sc, sc); ctx.translate(-iw*cx, -ih*cy); ctx.scale(iw/W, iw/W)

def bg_space(ctx):
    """call inside save/restore: afterwards draw in the background's own 1920x1080 coordinates"""
    _bg_xf(ctx)

def bg_over(ctx, *polys):
    """repaint the last background, clipped to polygons given in its 1920x1080 frame (foreground occluders)"""
    if not BGP: return
    p = dict(BGP); ctx.save(); ctx.save(); _bg_xf(ctx)
    for poly in polys:
        if callable(poly): poly(ctx)
        else:
            ctx.move_to(*poly[0]); [ctx.line_to(*q) for q in poly[1:]]; ctx.close_path()
    ctx.restore(); ctx.clip()
    stack = [dict(q) for q in BG_STACK] or [p]
    for q in stack: bgimg(ctx, q['name'], q['z'], q['cx'], q['cy'], q['dx'], q['dy'], q['rot'], q['bright'], q['alpha'])
    ctx.restore()
    BGP.clear(); BGP.update(p); BG_STACK.clear(); BG_STACK.extend(stack)

def shadow(ctx, x, y, rx, ry, a=0.45):
    """soft contact shadow on the floor"""
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, 0, 0, 0.02, a); g.add_color_stop_rgba(0.6, 0, 0, 0.02, a*0.5); g.add_color_stop_rgba(1, 0, 0, 0.02, 0)
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()

def cam_push(ctx, s, z0=1.0, z1=1.08, cx=W/2, cy=H/2, r0=0.0, r1=0.0, sh=1.2, pan=(0, 0)):
    p = ease(s.k); z = z0+(z1-z0)*p; r = r0+(r1-r0)*p
    sx, sy = shake(s.T, sh)
    ctx.translate(cx+sx+pan[0]*p, cy+sy+pan[1]*p); ctx.scale(z, z); ctx.rotate(r); ctx.translate(-cx, -cy)

def fill(ctx, col): ctx.set_source_rgba(*col); ctx.fill()

def dust(ctx, t, n=50, seed=3, col=(1, 0.95, 0.85), a=0.35, area=(0, 0, W, H), drift=(6, -4)):
    rnd = random.Random(seed)
    x0, y0, w, h = area
    for i in range(n):
        px = x0 + (rnd.uniform(0, w) + t*drift[0]*rnd.uniform(0.5, 1.5)) % w
        py = y0 + (rnd.uniform(0, h) + t*drift[1]*rnd.uniform(0.5, 1.5)) % h
        tw = 0.5+0.5*math.sin(t*rnd.uniform(1, 3)+i)
        ctx.arc(px, py, rnd.uniform(0.8, 2.2), 0, 2*math.pi); ctx.set_source_rgba(*col, a*tw); ctx.fill()

def glow(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, col[0], col[1], col[2], a); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.arc(x, y, r, 0, 2*math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()

def fog(ctx, a, col=(0.55, 0.58, 0.62), t=0.0, seed=1):
    if a <= 0: return
    ctx.set_source_rgba(*col, a*0.8); ctx.paint()
    rnd = random.Random(seed)
    for i in range(14):
        x = (rnd.uniform(-300, W+300) + t*rnd.uniform(20, 60)) % (W+600) - 300; y = rnd.uniform(0, H); r = rnd.uniform(250, 600)
        g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, 0.25*a); g.add_color_stop_rgba(1, *col, 0)
        ctx.arc(x, y, r, 0, 2*math.pi); ctx.set_source(g); ctx.fill()

# ---- ink figures (rig joints; feet at 0,0, body ~460 tall, faces +x) ----
def _head_gear(ctx, hx, hy, kind):
    if kind == 'you':
        ctx.new_path(); ctx.arc(hx+1, hy-6, 33, math.pi*1.02, math.pi*1.98); ctx.close_path(); fill(ctx, BEANIE)
        ctx.save(); ctx.translate(hx+1, hy-8); ctx.rotate(-0.06); ctx.rectangle(-35, -2, 70, 12); fill(ctx, BEANIE_D)
        for i in range(-30, 34, 7):
            ctx.move_to(i, -1); ctx.line_to(i, 9); ctx.set_line_width(1.6); ctx.set_source_rgba(0.55, 0.36, 0.08, 1); ctx.stroke()
        ctx.restore()
    elif kind == 'maya':
        ctx.arc(hx-28, hy-14, 15, 0, 2*math.pi); fill(ctx, INK)   # bun
    elif kind == 'pilot':
        ctx.save(); ctx.translate(hx, hy-20); ctx.rotate(-0.08)
        ctx.move_to(-34, 6); ctx.curve_to(-30, -26, 30, -30, 40, 2); ctx.close_path(); fill(ctx, (0.12, 0.14, 0.22, 1))
        ctx.rectangle(-30, 0, 78, 9); fill(ctx, (0.05, 0.05, 0.07, 1)); ctx.rectangle(-6, -18, 14, 8); fill(ctx, AMBER); ctx.restore()

def ink_fig(ctx, x, y, s, P, face=1, kind='you', wind=0.6, rim=(0.62, 0.80, 1.0, 0.8), skip_far_arm=False):
    if rim:
        ctx.push_group(); _ink_fig(ctx, x+3, y-2, s, P, face, kind, wind, skip_far_arm); m = ctx.pop_group()
        ctx.set_source_rgba(*rim); ctx.mask(m)
    _ink_fig(ctx, x, y, s, P, face, kind, wind, skip_far_arm)

def _ink_fig(ctx, x, y, s, P, face, kind, wind, skip_far_arm):
    t = P['t']; ctx.save(); place(ctx, x, y, s, face, P)
    lF, lN, aF, aN = P['legF'], P['legN'], P['armF'], P['armN']
    far = (0.07, 0.07, 0.09, 0.72); nx, ny = P['neck']
    if kind == 'you':
        w1 = math.sin(t*3.1)*10*wind; w2 = math.sin(t*3.1-1.2)*18*wind
        if wind < 0.1:   # indoors: the tail hangs down the back
            sw = math.sin(t*1.7)*2
            ctx.move_to(nx-4, ny+6); ctx.curve_to(nx-20, ny+30, nx-24+sw, ny+70, nx-22+sw, ny+112); ctx.line_to(nx-6+sw, ny+114)
            ctx.curve_to(nx-6, ny+74, nx-4, ny+36, nx+6, ny+18); ctx.close_path(); fill(ctx, SCARF_D)
        else:
          ctx.move_to(nx-6, ny+8); ctx.curve_to(nx-40, ny+20+w1*0.4, nx-62, ny+30+w1, nx-92, ny+46+w2)
          ctx.line_to(nx-86, ny+64+w2); ctx.curve_to(nx-58, ny+46+w1, nx-34, ny+38, nx-2, ny+26); ctx.close_path(); fill(ctx, SCARF_D)
    stroke_path(ctx, [lF['hip'], lF['knee'], lF['ankle']], 13, far); stroke_path(ctx, [lF['heel'], lF['toe']], 13, far)
    if not skip_far_arm: stroke_path(ctx, [aF['sh'], aF['el'], aF['wr']], 11, far)
    taper(ctx, (nx-1, ny+6), (P['hip'][0], P['hip'][1]+4), 24, 15); fill(ctx, INK)
    if kind == 'maya':   # uniform skirt hint
        hx_, hy_ = P['hip']; ctx.move_to(hx_-16, hy_-30); ctx.line_to(hx_+18, hy_-30); ctx.line_to(hx_+26, hy_+40); ctx.line_to(hx_-24, hy_+40); ctx.close_path(); fill(ctx, (0.10, 0.14, 0.26, 1))
    if kind == 'pilot':
        ctx.move_to(nx-14, ny+6); ctx.line_to(nx+16, ny+6); ctx.line_to(nx+2, ny+30); ctx.close_path(); fill(ctx, WHITE_SH)
    stroke_path(ctx, [lN['hip'], lN['knee'], lN['ankle']], 14, INK); stroke_path(ctx, [lN['heel'], lN['toe']], 14, INK)
    hx, hy = P['head']; ctx.arc(hx, hy, 31, 0, 2*math.pi); fill(ctx, INK)
    _head_gear(ctx, hx, hy, kind)
    if kind == 'you':
        ellipse(ctx, nx+2, ny+6, 26, 11); fill(ctx, SCARF)
        ctx.move_to(nx-12, ny+2); ctx.line_to(nx+16, ny+10); ctx.set_line_width(2); ctx.set_source_rgba(*SCARF_D); ctx.stroke()
    elif kind == 'maya':
        ellipse(ctx, nx+2, ny+6, 20, 9); fill(ctx, TEAL)
        ctx.move_to(nx+4, ny+10); ctx.line_to(nx+22, ny+34); ctx.line_to(nx+8, ny+30); ctx.close_path(); fill(ctx, TEAL_D)
    stroke_path(ctx, [aN['sh'], aN['el'], aN['wr']], 12, INK)
    ctx.restore()

def seated(t=0.0, arm=(0.0, 0.0), reachN=None, reachF=None, slump=0.0, breathe=1.0):
    """Side-view seated pose (faces +x). reach*: (angle_upper, angle_fore) overrides in radians."""
    b = math.sin(t*2.0)*2.0*breathe
    hip = (0, -120)
    def leg(dx):
        knee = (hip[0]+100+dx, hip[1]-4); ankle = (knee[0]+12, -12); r = 0.0
        return dict(hip=hip, knee=knee, ankle=ankle, toe=(ankle[0]+34, ankle[1]), heel=(ankle[0]-10, ankle[1]), rot=r)
    lean = slump*0.5
    neck = (-6 + 30*slump, -275 + b + 40*slump); head = (neck[0]+6+28*slump, neck[1]-38+20*slump)
    sh = (neck[0], neck[1]+22)
    def armd(o, ov):
        if ov: a1, a2 = ov
        else: a1, a2 = 0.25+o, 1.1+o
        el = (sh[0]+78*math.sin(a1), sh[1]+78*math.cos(a1)); wr = (el[0]+70*math.sin(a2), el[1]+70*math.cos(a2))
        return dict(sh=sh, el=el, wr=wr, hand=wr, ang=a2)
    return dict(legN=leg(0), legF=leg(-8), armN=armd(arm[0], reachN), armF=armd(arm[1], reachF), neck=neck, head=head, hip=hip,
                bob=0, lean=0, walk=0, t=t, phase=0)

def walking(t, x0, x1, t0, t1, speed=5.4):
    k = prog(t, t0, t1); x = x0+(x1-x0)*k
    run = 0.5 if t0 <= t < t1 else 0.0
    return x, speed*min(max(t-t0, 0), t1-t0), run

def head_back(ctx, x, y, r, kind='you', t=0.0, tilt=0.0, light=(0.62, 0.80, 1.0, 0.7), shoulders=True):
    """Back of a head + shoulders, seen from behind (cockpit / cabin seats)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt)
    if shoulders:
      ctx.move_to(-r*2.3, r*3.2); ctx.curve_to(-r*2.2, r*1.6, -r*1.2, r*1.1, 0, r*1.1); ctx.curve_to(r*1.2, r*1.1, r*2.2, r*1.6, r*2.3, r*3.2); ctx.close_path()
      fill(ctx, (0.10, 0.14, 0.26, 1) if kind == 'maya' else (0.60, 0.62, 0.68, 1) if kind == 'pilot' else INK)
      ctx.move_to(-r*2.3, r*3.2); ctx.curve_to(-r*2.2, r*1.6, -r*1.2, r*1.1, 0, r*1.1); ctx.set_line_width(3); ctx.set_source_rgba(*light); ctx.stroke()
    ctx.rectangle(-r*0.35, r*0.6, r*0.7, r*0.7); fill(ctx, INK)
    ctx.arc(0, 0, r, 0, 2*math.pi); fill(ctx, INK)
    ctx.arc(-r*0.15, -r*0.1, r*1.02, math.pi*1.1, math.pi*1.6); ctx.set_line_width(3); ctx.set_source_rgba(*light); ctx.stroke()
    if kind == 'you':
        ctx.new_path(); ctx.arc(0, -r*0.15, r*1.06, math.pi*1.0, math.pi*2.0); ctx.close_path(); fill(ctx, BEANIE)
        ctx.rectangle(-r*1.08, -r*0.22, r*2.16, r*0.36); fill(ctx, BEANIE_D)
        for i in range(-10, 11): ctx.move_to(i*r*0.1, -r*0.2); ctx.line_to(i*r*0.1, r*0.12); ctx.set_line_width(1.4); ctx.set_source_rgba(0.55, 0.36, 0.08, 1); ctx.stroke()
        ellipse(ctx, 0, r*1.1, r*0.95, r*0.38); fill(ctx, SCARF)
        w = math.sin(t*2.6)*r*0.06
        ctx.move_to(-r*0.55, r*1.15); ctx.curve_to(-r*0.9, r*1.5, -r*1.0+w, r*1.9, -r*1.15+w, r*2.3); ctx.line_to(-r*0.8+w, r*2.35)
        ctx.curve_to(-r*0.75, r*1.9, -r*0.5, r*1.5, -r*0.2, r*1.3); ctx.close_path(); fill(ctx, SCARF_D)
    elif kind == 'pilot':
        ctx.new_path(); ctx.arc(0, -r*0.3, r*1.08, math.pi*1.05, math.pi*1.95); ctx.close_path(); fill(ctx, (0.12, 0.14, 0.22, 1))
        ctx.rectangle(-r*1.1, -r*0.4, r*2.2, r*0.25); fill(ctx, (0.05, 0.05, 0.07, 1))
        ctx.move_to(-r*0.5, r*1.15); ctx.curve_to(-r*0.2, r*1.35, r*0.2, r*1.35, r*0.5, r*1.15); ctx.set_line_width(r*0.12); ctx.set_source_rgba(0.85, 0.86, 0.9, 1); ctx.stroke()  # collar
        for sx in (-1, 1):
            ctx.save(); ctx.translate(sx*r*1.55, r*1.45); ctx.rotate(sx*0.35); ctx.rectangle(-r*0.32, -r*0.1, r*0.64, r*0.2); fill(ctx, (0.05, 0.05, 0.08, 1))
            for k in range(4): ctx.rectangle(-r*0.18+k*r*0.1, -r*0.08, r*0.04, r*0.16); fill(ctx, AMBER)
            ctx.restore()  # epaulettes
    elif kind == 'maya':
        ctx.arc(0, -r*0.75, r*0.45, 0, 2*math.pi); fill(ctx, INK)
        ellipse(ctx, 0, r*1.1, r*0.8, r*0.3); fill(ctx, TEAL)
    elif kind.startswith('pax'):
        v = int(kind[3:] or 0) % 4
        if v == 1: ctx.arc(0, -r*0.2, r*1.1, math.pi, 2*math.pi); fill(ctx, (0.18, 0.12, 0.08, 1))
        if v == 2: ctx.arc(r*0.2, -r*0.9, r*0.4, 0, 2*math.pi); fill(ctx, (0.12, 0.10, 0.08, 1))
        if v == 3: ctx.new_path(); ctx.arc(0, -r*0.15, r*1.05, math.pi, 2*math.pi); ctx.close_path(); fill(ctx, (0.25, 0.30, 0.45, 1))
    ctx.restore()

# ---- cards, inserts, type ----
def font(ctx, size, bold=True, mono=False):
    ctx.select_font_face('DejaVu Sans Mono' if mono else 'Inter Display', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def ltext(ctx, s_, x, y, size, col, anchor='l', bold=True, mono=False):
    font(ctx, size, bold, mono); e = ctx.text_extents(s_)
    dx = {'l': -e.x_bearing, 'c': -e.width/2-e.x_bearing, 'r': -e.width-e.x_bearing}[anchor]
    ctx.move_to(x+dx, y); ctx.set_source_rgba(*col); ctx.show_text(s_); return e.x_advance

def card(ctx, x, y, w, h, k, dark=False, rot=0.0):
    """White diagram card that slides up; returns True if visible. Draw content after, inside the same transform."""
    if k <= 0: return False
    ctx.translate(x+w/2, y+h/2+(1-ease(k))*40); ctx.rotate(rot*(1-ease(k))); s_ = 0.94+0.06*back(k); ctx.scale(s_, s_); ctx.translate(-w/2, -h/2)
    rrect(ctx, 6, 9, w, h, 20); ctx.set_source_rgba(0, 0, 0, 0.30*k); ctx.fill()
    rrect(ctx, 0, 0, w, h, 20); ctx.set_source_rgba(*((0.08, 0.09, 0.12, 0.92*k) if dark else (*CARD_BG[:3], 0.96*k))); ctx.fill()
    return True

def panel_bg(ctx, s, tone=(0.17, 0.18, 0.22)):
    """Dark cockpit-panel backdrop for insert shots (close-ups)."""
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, tone[0]*1.3, tone[1]*1.3, tone[2]*1.4); g.add_color_stop_rgb(1, tone[0]*0.6, tone[1]*0.6, tone[2]*0.7)
    ctx.set_source(g); ctx.paint()
    ctx.set_line_width(2)
    for yy in range(140, H, 260):  # panel seams + screws
        ctx.move_to(0, yy); ctx.line_to(W, yy); ctx.set_source_rgba(0, 0, 0, 0.5); ctx.stroke()
        ctx.move_to(0, yy+2); ctx.line_to(W, yy+2); ctx.set_source_rgba(1, 1, 1, 0.05); ctx.stroke()
        for xx in range(60, W, 380):
            ctx.arc(xx, yy+30, 6, 0, 2*math.pi); ctx.set_source_rgba(0.3, 0.32, 0.36, 1); ctx.fill()
            ctx.move_to(xx-4, yy+30); ctx.line_to(xx+4, yy+30); ctx.set_source_rgba(0.1, 0.1, 0.12, 1); ctx.stroke()
    rnd = random.Random(5)
    for i in range(36):  # tiny indicator lights in the dark
        x = rnd.uniform(0, W); y = rnd.uniform(0, H); col = rnd.choice([AMBER, GREEN, CYAN, (1, 1, 1, 1)])
        a = 0.35+0.3*math.sin(s.T*rnd.uniform(0.5, 2)+i)
        ctx.rectangle(x, y, 10, 5); ctx.set_source_rgba(col[0], col[1], col[2], a*0.6); ctx.fill()

def screen(ctx, x, y, w, h, glow_col=CYAN):
    rrect(ctx, x-10, y-10, w+20, h+20, 14); ctx.set_source_rgba(0.04, 0.04, 0.05, 1); ctx.fill()
    rrect(ctx, x, y, w, h, 8); g = cairo.LinearGradient(0, y, 0, y+h); g.add_color_stop_rgb(0, 0.03, 0.06, 0.10); g.add_color_stop_rgb(1, 0.01, 0.02, 0.04); ctx.set_source(g); ctx.fill()
    glow(ctx, x+w/2, y+h/2, max(w, h)*0.6, glow_col, 0.06)

def bigword(ctx, s_, x, y, size, col, lt, t0, pop=0.25, box=None, anchor='c'):
    p = prog(lt, t0, t0+pop)
    if p <= 0: return
    font(ctx, size); e = ctx.text_extents(s_); pad = size*0.28
    sc = back(p); ctx.save(); ctx.translate(x, y); ctx.rotate((1-ease(p))*-0.10); ctx.scale(sc, sc)
    ox = 0 if anchor == 'c' else (e.width/2 if anchor == 'l' else -e.width/2)
    if box: rrect(ctx, ox-e.width/2-pad, -size*0.5-pad*0.8, e.width+2*pad, size+pad*1.6, size*0.22); ctx.set_source_rgba(*box); ctx.fill()
    text_paper(ctx, s_, ox, 0, size, col); ctx.restore()

def quote(ctx, s_, x, y, size, k, col=CARD_INK, maxw=1300):
    """Speech-bubble quote card."""
    if k <= 0: return
    font(ctx, size); words = s_.split(); lines = []; cur = ''
    for w_ in words:
        tst = (cur+' '+w_).strip()
        if ctx.text_extents(tst).x_advance > maxw and cur: lines.append(cur); cur = w_
        else: cur = tst
    lines.append(cur)
    lw = max(ctx.text_extents(l).x_advance for l in lines); bw = lw+90; bh = len(lines)*size*1.3+60
    ctx.save()
    if card(ctx, x-bw/2, y-bh/2, bw, bh, k):
        ctx.move_to(bw*0.2, bh-2); ctx.line_to(bw*0.2-10, bh+40); ctx.line_to(bw*0.2+40, bh-2); ctx.close_path(); ctx.set_source_rgba(*CARD_BG[:3], 0.96*k); ctx.fill()
        for i, l in enumerate(lines): ltext(ctx, l, 45, 30+size*1.0+i*size*1.3, size, (*col[:3], k))
    ctx.restore()

def callout(ctx, s_, lt, t0, t1=None, col=(1, 1, 1, 1), size=260, y=H/2):
    """Big altitude callout number that punches in and fades."""
    p = prog(lt, t0, t0+0.2)
    if p <= 0: return
    a = 1.0 if t1 is None else 1-prog(lt, t1, t1+0.25)
    if a <= 0: return
    sc = 1.25-0.25*ease(p)
    ctx.save(); ctx.translate(W/2, y); ctx.scale(sc, sc)
    ctx.push_group(); text_paper(ctx, s_, 0, 0, size, col); ctx.pop_group_to_source(); ctx.paint_with_alpha(a*ease(p)); ctx.restore()

def fmt_alt(a): return f"{int(round(a/10.0)*10):,} ft"

# ======================= SCENES =======================
exec(open(os.path.join(HERE, 'scenes03.py')).read())
exec(open(os.path.join(HERE, 'scenes03b.py')).read())
SCENES = {k[3:]: v for k, v in list(globals().items()) if k.startswith('sc_')}

# ======================= SECTION CARD + HUD =======================
def altimeter(ctx, x, y, r, alt, t):
    ctx.arc(x, y, r+14, 0, 2*math.pi); ctx.set_source_rgba(0.04, 0.04, 0.05, 1); ctx.fill()
    ctx.arc(x, y, r, 0, 2*math.pi); ctx.set_source_rgba(0.10, 0.11, 0.14, 1); ctx.fill()
    for i in range(50):
        a = i/50*2*math.pi - math.pi/2; L = 0.16 if i % 5 == 0 else 0.07
        ctx.move_to(x+math.cos(a)*r*0.92, y+math.sin(a)*r*0.92); ctx.line_to(x+math.cos(a)*r*(0.92-L), y+math.sin(a)*r*(0.92-L))
        ctx.set_line_width(5 if i % 5 == 0 else 2); ctx.set_source_rgba(0.95, 0.95, 0.92, 1); ctx.stroke()
    for i in range(10):
        a = i/10*2*math.pi - math.pi/2; ltext(ctx, str(i), x+math.cos(a)*r*0.62, y+math.sin(a)*r*0.62+r*0.07, r*0.18, (0.95, 0.95, 0.92, 1), 'c')
    for frac, L, wd in (((alt % 1000)/1000, 0.85, 8), (((alt/1000) % 10)/10, 0.55, 14)):
        a = frac*2*math.pi - math.pi/2
        ctx.move_to(x, y); ctx.line_to(x+math.cos(a)*r*L, y+math.sin(a)*r*L); ctx.set_line_width(wd); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(1, 1, 1, 1); ctx.stroke()
    ctx.arc(x, y, r*0.07, 0, 2*math.pi); ctx.set_source_rgba(0.9, 0.3, 0.2, 1); ctx.fill()

def section_card(ctx, s):
    alt_txt, title = s.card[:2]; lt = s.lt
    a = 1 - ease(prog(lt, 1.15, 1.5))
    if a <= 0: return
    ctx.set_source_rgba(0.03, 0.04, 0.08, 0.90*a); ctx.paint()
    p = back(prog(lt, 0.0, 0.32)); ctx.save(); ctx.translate(W/2, H/2-40); ctx.scale(p, p)
    ctx.push_group()
    av = s.card[2] if len(s.card) > 2 else 0
    altimeter(ctx, 0, -120, 170, av + 400*math.sin(lt*0.8)*0, lt)
    text_paper(ctx, alt_txt, 0, 150, 96, c('hivis'))
    text(ctx, title, 0, 250, 60, c('cream'))
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def plane_icon(ctx, x, y, s_, col):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    ctx.move_to(-20, 0); ctx.line_to(20, 0); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*col); ctx.stroke()
    ctx.move_to(-2, 0); ctx.line_to(-10, -16); ctx.line_to(-4, -16); ctx.line_to(8, 0); ctx.close_path(); ctx.fill()
    ctx.move_to(-2, 0); ctx.line_to(-10, 16); ctx.line_to(-4, 16); ctx.line_to(8, 0); ctx.close_path(); ctx.fill()
    ctx.move_to(-18, 0); ctx.line_to(-22, -8); ctx.line_to(-17, -8); ctx.line_to(-13, 0); ctx.close_path(); ctx.fill()
    ctx.restore()

def hud(ctx, alt):
    rrect(ctx, 30, 26, 330, 64, 32); ctx.set_source_rgba(0.03, 0.04, 0.09, 0.72); ctx.fill()
    plane_icon(ctx, 74, 58, 1.0, (*c('hivis')[:3], 1))
    ltext(ctx, fmt_alt(alt), 112, 71, 34, c('cream'))

# ======================= COMPOSITOR =======================
TL = None
TRANS_CYCLE = ['whip_l', 'cut', 'flash', 'cut', 'whip_u', 'cut', 'spin', 'cut', 'cut']
def setup(vo_dir):
    global TL
    TL = plan(vo_dir)
    for i, sh in enumerate(TL):
        nxt = TL[i+1] if i+1 < len(TL) else None
        tr = sh['p'].get('trans')
        sh['trans'] = tr or ('zoom' if (nxt and nxt['card']) else ('flash' if nxt and nxt['scene'] == 'title_card' else TRANS_CYCLE[i % len(TRANS_CYCLE)]))
    return TL

def alt_at(sh, T):
    a0, a1 = ALT.get(sh['id'], (None, None))
    if a0 is None: return None
    k = prog(T-sh['start'], 0, sh['dur']); return a0+(a1-a0)*k

def shot_surface(i, T):
    sh = TL[i]; s = S(sh, T)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); k = cairo.Context(surf)
    k.save(); SCENES[sh['scene']](k, s); k.restore()
    if sh['card']: section_card(k, s)
    a = alt_at(sh, T)
    if a is not None and not sh['p'].get('nohud') and not (sh['card'] and s.lt < 1.5): hud(k, a)
    return surf

TW = 0.26
def frame(T):
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(out)
    idx = max(i for i, sh in enumerate(TL) if sh['start'] <= T) if T >= 0 else 0
    done = False
    for bi in (idx, idx+1):
        if bi <= 0 or bi >= len(TL): continue
        b = TL[bi]['start']; kind = TL[bi-1]['trans']
        if kind != 'cut' and abs(T-b) < TW:
            p = (T-(b-TW))/(2*TW); sa = shot_surface(bi-1, T); sb = shot_surface(bi, T)
            if kind in ('whip_l', 'whip_u'):
                horiz = kind == 'whip_l'; e = ease(p); sp = math.sin(p*math.pi); off = -e*(W if horiz else H)
                for surf, o in ((sa, off), (sb, off+(W if horiz else H))):
                    ctx.save(); ctx.translate(*((o, 0) if horiz else (0, -o))); blur_paint(ctx, surf, 500*sp if horiz else 0, 0 if horiz else 500*sp, n=7); ctx.restore()
            elif kind == 'flash':
                ctx.set_source_surface(sa if p < 0.5 else sb, 0, 0); ctx.paint(); ctx.set_source_rgba(1, 1, 1, max(0, 1-abs(p-0.5)*3.2)); ctx.paint()
            elif kind == 'black':
                ctx.set_source_surface(sa if p < 0.5 else sb, 0, 0); ctx.paint(); ctx.set_source_rgba(0, 0, 0, max(0, 1-abs(p-0.5)*2.2)); ctx.paint()
            elif kind == 'zoom':
                sp = math.sin(p*math.pi)
                if p < 0.5:
                    z = 1+4*ease(p*2)**2; ctx.save(); ctx.translate(W/2, H/2); ctx.scale(z, z); ctx.translate(-W/2, -H/2); blur_paint(ctx, sa, 0, 0, n=6, zoom=0.25*sp); ctx.restore()
                else:
                    z = 1.8-0.8*ease((p-0.5)*2); ctx.save(); ctx.translate(W/2, H/2); ctx.scale(z, z); ctx.translate(-W/2, -H/2); blur_paint(ctx, sb, 0, 0, n=6, zoom=0.25*sp); ctx.restore()
            elif kind == 'spin':
                sp = math.sin(p*math.pi); surf = sa if p < 0.5 else sb
                ctx.save(); ctx.translate(W/2, H/2); ctx.rotate((p-0.5)*1.4); ctx.scale(1+0.5*sp, 1+0.5*sp); ctx.translate(-W/2, -H/2); blur_paint(ctx, surf, 0, 0, n=7, rot=0.35*sp); ctx.restore()
            done = True; break
    if not done:
        ctx.set_source_surface(shot_surface(idx, T), 0, 0); ctx.paint()
    grain(ctx, 0.07); vignette(ctx, 0.38)
    return out

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'plan':
        tl = setup(sys.argv[2]); print(json.dumps([(x['id'], round(x['start'], 2), round(x['dur'], 2), x['trans']) for x in tl]))
        print('TOTAL', round(tl[-1]['start']+tl[-1]['dur'], 2))
    elif mode == 'still':
        setup(sys.argv[4]); frame(float(sys.argv[2])).write_to_png(sys.argv[3])
    elif mode == 'shotstills':
        setup(sys.argv[3]); os.makedirs(sys.argv[2], exist_ok=True); only = set(sys.argv[4:])
        for sh in TL:
            if only and sh['id'] not in only: continue
            frame(sh['start']+sh['dur']*float(sh['p'].get('still', 0.6))).write_to_png(os.path.join(sys.argv[2], sh['id']+'.png'))
    elif mode == 'video':
        out, t0, t1 = sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); setup(sys.argv[5])
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in range(int(round(t0*FPS)), int(round(t1*FPS))):
            p.stdin.write(bytes(frame(f/FPS).get_data()))
        p.stdin.close(); p.wait()
