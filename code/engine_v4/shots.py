"""Shot list for 'What If You Woke Up 2cm Tall?' (long). Times come from the narration timeline (T = word anchors).
Coordinates are design px on a 1920x1080 plate. Every shot: plate, camera keys over the shot (u 0..1), figures, effects."""
import math
from engine import *
import cv2
import fx as FX
import phoneui
import poses as PO

def C(z=1.0, cx=0.5, cy=0.5, **kw):
    d = dict(z=z, cx=cx, cy=cy); d.update(kw); return d
def at(x, y, z, **kw):          # camera centred on a design-px point
    return C(z, x/W, y/H, **kw)
def mv(a, b): return [(0.0, a), (1.0, b)]
def lin(a, b, u0=0.0, u1=1.0, e=True):
    return lambda t, u: a + (b - a)*(ease if e else clamp)((u - u0)/max(u1 - u0, 1e-6))
def tlin(a, b, t0, t1, e=True):
    return lambda t, u: a + (b - a)*(ease if e else clamp)((t - t0)/max(t1 - t0, 1e-6))
def walkx(x0, t0, h, face=1, speed=1.0, run=0.5):
    v = 280*speed*(1.25 if run > 0.6 else 1.0)*h*H/520
    return lambda t, u: x0 + face*v*max(0.0, t - t0)
def table(pts):
    def f(y):
        for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
            if y <= y1: return x0 + (x1 - x0)*clamp((y - y0)/(y1 - y0))
        return pts[-1][1]
    return f
CABLE_KUP = table([(0, 1066), (40, 1068), (160, 1079), (340, 1087), (460, 1094), (520, 1095), (640, 1089), (760, 1088), (880, 1090)])
CABLE_MID = table([(0, 780), (120, 785), (300, 781), (420, 780), (480, 785), (540, 792)])

P = lambda f: (lambda t, u: f(t))
SH = []
def S(t0, plate, cam, **kw):
    s = Shot(t0, plate, cam, name=f'{plate}@{t0:.2f}', **kw); SH.append(s); return s

# --------------------------------------------------------------------------- events
BOOMS = [T('s06', 'boom', 0, 0.06), T('s06', 'boom', 1, 0.06), T('s22', 'boom', 0, 0.06), T('s33', 'Boom', 0, 0.06), T('s37', 'boom', 0, 0.06)]
TAP_HITS = [T('s38', 'tap', 0, 0.25), T('s38', 'drop', 0, 0.55), T('s38', 'bomb', 0, 0.2), TE('s38', None, 0, 2.2)]
CAT_LAND = T('s19', 'drops', 0, 0.1)
SWING = [T('s47c', 'hooks', 0, 0.1), T('s47c', 'swings', 0, 0.0), T('s47c', 'slam', 0, 0.05)]
for b in BOOMS: IMPULSES.append((b, 1.0))
IMPULSES += [(CAT_LAND, 1.6), (SWING[0], 0.8), (SWING[1], 1.4), (SWING[2], 2.4)]
for h in TAP_HITS: IMPULSES.append((h, 0.35))

# flop impacts on the phone
FLOP_PIN = [T('s52', 'flop', 0, 0.35)] + [T('s53', 'numbers', 0, 0.0) + i*0.42 for i in range(1)] + \
           [T('s53', 'flops', 0, -0.9) + i*0.36 for i in range(5)]
FLOP_HELP = [T('s53', 'H', 0, 0.02), T('s53', '-E', 0, 0.02), T('s53', '-L', 0, 0.02), T('s53', '-P', 0, 0.02)]
FLOP_REPLY = [T('s58', 'flop', 0, 0.05), T('s58', 'flop', 1, 0.05), T('s58', 'flop', 2, 0.05)] + \
             [T('s58', 'Not', 0, 0.0) + i*0.34 for i in range(8)]
ALL_FLOPS = sorted(FLOP_PIN + FLOP_HELP + FLOP_REPLY)
EVENTS = dict(booms=BOOMS, tap=TAP_HITS, cat_land=CAT_LAND, swing=SWING, flops=ALL_FLOPS)

def flop_pose(events, dur=0.85):
    def f(t, u):
        best = None
        for e in events:
            c0 = e - 0.32*dur
            if c0 <= t < c0 + dur: best = (t - c0)/dur
        if best is None: return PO.stand(t, 0.5)
        return PO.flop(best, t)
    return f

# --------------------------------------------------------------------------- HUD keys (minutes; >1440 = after midnight)
REW0, REW1 = T('o05', 'back'), T('s01')
HUD_TIME += [(0, 1601), (REW0, 1601), (REW1 - 0.2, 1420), (T('s07'), 1424), (T('s14'), 1431), (T('s18'), 1446), (T('s19'), 1452),
             (T('s23'), 1470), (T('s30'), 1505), (T('s33'), 1540), (T('s37'), 1560), (T('s42'), 1570), (T('s44'), 1580),
             (T('s47'), 1590), (T('s47', 'Halfway'), 1601), (T('s47e'), 1612), (T('s48'), 1640), (T('s53'), 1720),
             (T('s55'), 1740), (T('s56', 'asleep', 0) if False else T('s56', 'fall'), 1742), (T('s57', None, 0, -0.6), 1852), (T('s59'), 1855)]
HUD_DIST += [(0, 0.45), (REW0, 0.45), (REW1 - 0.2, 6.0), (T('s14', 'land'), 5.9), (T('s17'), 5.4), (TE('s17'), 5.0), (T('s19'), 4.8),
             (T('s23'), 3.6), (T('s30'), 1.9), (T('s32'), 1.5), (T('s34'), 1.25), (T('s42'), 1.0), (T('s44'), 0.9),
             (T('s47'), 0.9), (T('s47', 'Halfway'), 0.45), (T('s47e'), 0.45), (T('s48', None, 0, 1.0), 0.0)]
HUD_SPIN += [(REW0, REW1 - 0.2), (T('s56', 'fall'), T('s57', None, 0, -0.6))]

# =========================================================================== COLD OPEN (cable, phone, cat)
hang_k = lambda **kw: Fig(lambda t, u: CABLE_KUP(430), 430, 0.12, lambda t, u: PO.hang(t, **kw), rim=RIM_PHONE, ground=False, fists=True)
S(0.0, 'k_up', mv(at(1080, 480, 3.0, a=5), at(1060, 520, 1.55, a=3)), figs=[hang_k(tremble=1.2)], tin='black')
S(T('o01', 'Your'), 'k_up', mv(at(1085, 470, 4.2, a=7), at(1085, 455, 4.6, a=7)), figs=[hang_k(tremble=2.6, kick=0.5)])
S(T('o02'), 'k_up', mv(at(1070, 430, 2.0), at(1060, 110, 2.6, ty=-30)), figs=[hang_k()], f=0.55)
S(T('o02', 'That'), 'k_phone', mv(C(1.15, 0.52, 0.52, dolly=0.0), C(1.6, 0.62, 0.55, dolly=0.35)),
  pre=[FX.glow_pulse((860, 500, 1520, 660), 0.18, 2.0)], a=3.5, f=0.7)
S(T('o02', 'And'), 'kitchen_wide', mv(C(1.6, 0.84, 0.30, tx=-30), C(1.15, 0.70, 0.42, tx=40)),
  figs=[Fig(lambda t, u: 1655, 260, 0.05, lambda t, u: PO.hang(t), rim=RIM_PHONE, ground=False, fists=True)], tin='whip', a=1.5, f=0.4)
S(T('o03'), 'k_down', mv(C(1.05, 0.5, 0.55), at(1093, 840, 2.4, dolly=0.3)),
  pre=[FX.eyes([(1088, 842), (1104, 840)], r=5, base=0.9, pulse=0.3, open_at=T('o03', 'opened', 0, 0.1), gain=1.6)], a=2.0, f=0.1)
S(T('o04'), 'cat_face', mv(C(1.1, 0.5, 0.42), C(1.45, 0.48, 0.32, dolly=0.25)),
  pre=[FX.eyes([(720, 275), (1176, 228)], r=34, base=0.55, pulse=0.2, blinks=[T('o04', 'four', 0, 0.3)])], a=2.5, f=0.65)
S(T('o04', 'Tonight'), 'cat_face', mv(at(950, 255, 2.3), at(950, 250, 2.7)),
  pre=[FX.eyes([(720, 275), (1176, 228)], r=34, base=0.7, pulse=0.25)], a=2.0, f=0.65)
S(T('o05'), 'pillow_top', mv(at(960, 800, 2.2), at(960, 760, 1.6)),
  figs=[Fig(1120, 880, 0.17, lambda t, u: PO.lying(t), rim=RIM_MOON)], tin='dip', a=4.0)
S(T('o05', 'Now'), 'k_up', mv(at(1080, 450, 1.8), C(1.15, 0.52, 0.5)), figs=[hang_k()], a=2.5)
S(T('o05', 'cat', 0, -0.25), 'k_down', mv(at(1093, 840, 1.8), at(1093, 840, 2.2)),
  pre=[FX.eyes([(1088, 842), (1104, 840)], r=5, base=1.0, pulse=0.3, gain=1.6)], a=2.0, f=0.1)
S(T('o05', 'thing'), 'k_up', mv(at(1085, 470, 3.6, a=6), at(1085, 470, 3.9, a=6)), figs=[hang_k(tremble=2.0)])
REWIND = S(REW0, 'k_up', C(1.0), figs=[hang_k()], hud=True)
REWIND.custom = 'rewind'

# =========================================================================== BEDROOM
duvet_fig = lambda: Fig(780, 790, 0.13, lambda t, u: (PO.lying(t) if t < T('s01', "It's") else PO.shiver(t, 1.2) if t < T('s02') else PO.walk(t, 0.8)),
                        rim=RIM_MOON)
S(REW1, 'under_duvet', mv(C(1.2, 0.5, 0.55), C(1.05, 0.52, 0.6)), figs=[Fig(780, 820, 0.17, lambda t, u: PO.lying(t), rim=RIM_MOON)], tin='black', a=3.0)
S(T('s01', 'wake'), 'under_duvet', mv(at(780, 720, 2.2), at(800, 700, 2.4)), figs=[Fig(780, 820, 0.17, lambda t, u: PO.lying(t, 0.3) if t < T('s01', 'wrong') else PO.shiver(t, 1.3), rim=RIM_MOON)], a=4)
S(T('s01', 'blanket'), 'under_duvet', mv(C(1.4, 0.5, 0.36, ty=20), C(1.15, 0.5, 0.40, ty=-10)),
  figs=[Fig(780, 820, 0.17, lambda t, u: PO.shiver(t, 1.0), rim=RIM_MOON)], a=2.0, f=0.3)
S(T('s02'), 'under_duvet', mv(at(900, 700, 1.9), at(1150, 640, 2.4)),
  figs=[Fig(walkx(820, T('s02'), 0.17, speed=0.7), lambda t, u: 810 - 0.07*(t - T('s02'))*60, 0.17, lambda t, u: PO.walk(t, 0.7), rim=RIM_MOON)], a=3)
S(T('s02', 'standing'), 'pillow_top', mv(at(980, 860, 2.6), C(1.1, 0.5, 0.58, ty=30)),
  figs=[Fig(980, 900, 0.16, lambda t, u: PO.look(t, 0.6), rim=RIM_MOON)], tin='flash', a=4)
S(T('s02', 'takes'), 'pillow_top', mv(at(1000, 820, 2.0, tx=-40), at(1000, 830, 2.3, tx=40)),
  figs=[Fig(980, 900, 0.16, lambda t, u: PO.look(t, 0.2), face=lambda t, u: 1 if u < 0.45 else -1, rim=RIM_MOON)], a=4)
S(T('s03'), 'bedroom_giant', mv(C(1.25, 0.32, 0.55, tx=-60), C(1.05, 0.5, 0.5, tx=60)),
  figs=[Fig(452, 632, 0.06, lambda t, u: PO.look(t, 0.5), rim=RIM_MOON)], a=2.0)
S(T('s03', 'Except'), 'bedroom_giant', mv(at(320, 180, 2.0), at(330, 230, 2.4, ty=40)), a=2.0, f=0.5)
S(T('s03', 'floor'), 'bed_edge_down', mv(C(1.3, 0.45, 0.48), C(1.6, 0.55, 0.62, dolly=0.3)),
  figs=[Fig(900, 700, 0.16, lambda t, u: PO.look(t, -0.8), rim=RIM_MOON)], a=3.5)
S(T('s04'), 'nightstand', mv(C(1.15, 0.38, 0.58), C(1.35, 0.36, 0.62, tx=40)),
  figs=[Fig(880, 755, 0.30, lambda t, u: PO.hands_look(t), rim=RIM_LAMP)], tin='whip', a=3)

# =========================================================================== SHOUT, BOOM, THE PLAN
S(T('s05'), 'bed_edge_down', mv(at(900, 600, 2.6), at(900, 600, 2.9)), figs=[Fig(900, 700, 0.16, lambda t, u: PO.shout(t), rim=RIM_MOON)], a=4)
S(T('s05', 'disappears'), 'bedroom_giant', mv(C(1.2, 0.45, 0.55), at(1250, 600, 2.4)), figs=[Fig(452, 632, 0.06, lambda t, u: PO.shout(t), rim=RIM_MOON)], a=2.5, f=0.4)
S(T('s06'), 'hallway', mv(C(1.15, 0.5, 0.45), C(1.6, 0.53, 0.32, dolly=0.3)), a=2.5, f=0.3, grade=dict(ex=0.85))
S(T('s06', 'silence'), 'bed_edge_down', mv(at(900, 600, 2.6), at(890, 600, 2.8)),
  figs=[Fig(900, 700, 0.16, lambda t, u: PO.look(t, 0.3), face=lambda t, u: 1 if u < 0.35 else -1, rim=RIM_MOON)], a=4)
S(T('s06', 'boom', 1, -0.6), 'hallway', mv(C(1.6, 0.53, 0.32), C(1.75, 0.53, 0.30)), a=2.5, f=0.3, grade=dict(ex=0.85))
S(T('s07'), 'k_phone', mv(C(1.05, 0.5, 0.5), C(1.3, 0.6, 0.52, dolly=0.25)), pre=[FX.glow_pulse((860, 500, 1520, 660), 0.18, 2.0)], tin='whip', a=3, f=0.7)
S(T('s07', 'that'), 'hallway', mv(C(1.0, 0.5, 0.5, dolly=-0.2), C(1.25, 0.52, 0.40, dolly=0.2)), a=2.0, f=0.3)
S(T('s07', 'Could'), 'bed_edge_down', mv(C(1.4, 0.5, 0.55), C(1.7, 0.48, 0.58)), figs=[Fig(900, 700, 0.16, lambda t, u: PO.stand(t), rim=RIM_MOON)], a=3)
S(T('s08'), 'pillow_top', mv(at(980, 830, 2.4, tx=-50), at(980, 830, 2.8, tx=50)), figs=[Fig(980, 900, 0.16, lambda t, u: PO.hands_look(t), rim=RIM_MOON)], tin='dip', a=4)
S(T('s08', 'world'), 'bedroom_giant', mv(at(452, 600, 2.0), C(1.05, 0.5, 0.5)), figs=[Fig(452, 632, 0.06, lambda t, u: PO.stand(t), rim=RIM_MOON)], a=2.0)

# =========================================================================== WEIGHT + THE DROP
S(T('s09'), 'pillow_top', mv(at(980, 840, 2.2), at(980, 820, 2.5)),
  figs=[Fig(980, lambda t, u: 880 - 120*max(0, math.sin((t - T('s09'))*2.2))**2, 0.16,
            lambda t, u: PO.jump(clamp(((t - T('s09'))*2.2/math.pi) % 1.0)), rim=RIM_MOON)], a=4)
S(T('s10'), 'bed_edge_down', mv(at(800, 560, 2.3), at(1050, 680, 2.0, dolly=0.2)),
  figs=[Fig(walkx(760, T('s10'), 0.16, speed=0.8), lambda t, u: 563 + 0.44*(walkx(760, T('s10'), 0.16, speed=0.8)(t, u) - 600), 0.16, lambda t, u: PO.walk(t, 0.8), rim=RIM_MOON)], a=3.5)
S(T('s11'), 'bed_edge_down', mv(at(1150, 720, 1.9, dolly=0.0), at(1300, 860, 2.6, dolly=-0.6)),
  figs=[Fig(1060, 765, 0.16, lambda t, u: PO.look(t, -1.0), rim=RIM_MOON)], a=4)
S(T('s11', 'Every'), 'bed_side', mv(C(1.3, 0.35, 0.25, ty=-40), C(1.15, 0.38, 0.45, ty=40)), a=2.0, f=0.3)
S(T('s12'), 'bed_side', mv(C(1.1, 0.4, 0.5), C(1.2, 0.42, 0.55)),
  figs=[Fig(1120, tlin(-60, 360, T('s12', 'Air'), T('s13'), e=False), 0.15, lambda t, u: PO.fall(t), rim=RIM_MOON, wind=1.0, ground=False, alpha=lambda t, u: 1.0 if t > T('s12', 'Air') else 0.0)], a=2.5, f=0.5)
S(T('s12', 'tiny'), 'bed_side', mv(C(1.6, 0.58, 0.20), C(1.7, 0.58, 0.32)),
  figs=[Fig(1120, tlin(-60, 360, T('s12', 'Air'), T('s13'), e=False), 0.15, lambda t, u: PO.fall(t), rim=RIM_MOON, wind=1.0, ground=False)], a=3, f=0.5)
S(T('s14'), 'bed_edge_down', mv(at(1080, 680, 2.4), at(1200, 800, 2.2)),
  figs=[Fig(lambda t, u: 1060 + 220*clamp((t - T('s14', 'jump'))/1.0), lambda t, u: 765 - 120*math.sin(math.pi*clamp((t - T('s14', 'jump'))/1.0)) + 700*clamp((t - T('s14', 'jump') - 0.6)/0.8)**2, 0.16,
            lambda t, u: PO.jump(clamp((t - T('s14', 'jump', 0, -0.9))/1.4)), rim=RIM_MOON, ground=False)], a=4)
S(T('s14', 'drift'), 'bed_side', [(0, C(1.6, 0.45, 0.25)), (1, C(1.35, 0.45, 0.72))],
  figs=[Fig(lambda t, u: 860 + 40*math.sin(t*1.2), tlin(80, 880, T('s14', 'drift'), T('s14', 'land', 0, 0.35), e=False), 0.15,
            lambda t, u: PO.fall(t) if t < T('s14', 'land', 0, 0.35) else PO.crouch(t, 0.6), rim=RIM_MOON, wind=1.0)], a=3)
S(T('s14', 'Nothing'), 'bed_side', mv(at(860, 820, 2.6), at(860, 800, 2.9)),
  figs=[Fig(860, 880, 0.15, lambda t, u: PO.crouch(t, max(0, 0.6 - (t - T('s14', 'Nothing'))*0.8)) if t < T('s14', 'Nothing') + 0.75 else PO.hands_look(t), rim=RIM_MOON)], a=4)

# =========================================================================== CARPET
S(T('s15'), 'carpet_forest', mv(C(1.15, 0.38, 0.62, tx=-40), C(1.25, 0.52, 0.62, tx=60)),
  pre=[FX.sway(250, 1000, 4, 1.0)], figs=[Fig(walkx(560, T('s15'), 0.17, speed=0.55), 880, 0.17, lambda t, u: PO.push(t), rim=RIM_MOON)], a=3.5)
S(T('s16'), 'carpet_forest', mv(at(900, 760, 2.2), at(930, 760, 2.5)),
  pre=[FX.sway(250, 1000, 4, 1.0)], figs=[Fig(930, 880, 0.17, lambda t, u: PO.cough(t) if t > T('s16', 'breath') else PO.push(t), rim=RIM_MOON)], a=4)
S(T('s17'), 'carpet_things', [(0, C(1.6, 0.30, 0.66)), (0.33, C(1.6, 0.30, 0.66)), (0.45, C(1.5, 0.32, 0.55)), (0.7, C(1.5, 0.32, 0.55)), (0.8, C(1.4, 0.72, 0.46)), (1, C(1.35, 0.74, 0.46))],
  figs=[Fig(walkx(180, T('s17'), 0.30, speed=0.6), 1000, 0.30, lambda t, u: PO.walk(t, 0.6), rim=RIM_MOON)], a=3)
S(T('s18'), 'radiator', mv(C(1.1, 0.4, 0.6), C(1.35, 0.35, 0.72, dolly=0.3)),
  figs=[Fig(560, 940, 0.19, lambda t, u: PO.shiver(t, 1.4), rim=RIM_MOON)], a=3)
S(T('s18', 'strange'), 'radiator', mv(at(560, 840, 2.4), at(560, 830, 2.7)), figs=[Fig(560, 940, 0.19, lambda t, u: PO.shiver(t, 1.8), rim=RIM_MOON)], a=4)
S(T('s18', 'heating'), 'radiator', mv(C(1.2, 0.62, 0.45), at(1760, 180, 2.3)), a=2.0, f=0.6)

# =========================================================================== THE CAT
S(T('s19'), 'carpet_forest', mv(at(930, 760, 2.0), at(930, 760, 2.2)),
  pre=[FX.sway(250, 1000, 6, 1.6)], figs=[Fig(930, 880, 0.17, lambda t, u: PO.look(t, 0.6) if t > CAT_LAND else PO.stand(t), face=-1, rim=RIM_MOON)], a=4)
S(CAT_LAND - 0.15, 'cat_landed', mv(C(1.3, 0.48, 0.70), C(1.1, 0.48, 0.6)),
  pre=[FX.eyes([(972, 30), (1099, 87)], r=12, base=0.5, pulse=0.2)], tin='flash', a=2.5, f=0.6)
S(T('s20', 'looking'), 'cat_face', mv(C(1.05, 0.5, 0.4), C(1.4, 0.5, 0.3, dolly=0.2)),
  pre=[FX.eyes([(720, 275), (1176, 228)], r=34, base=0.7, pulse=0.25)], a=2.5, f=0.65)
S(T('s21'), 'cat_landed', mv(C(1.15, 0.4, 0.75), C(1.25, 0.38, 0.78)),
  pre=[FX.eyes([(972, 30), (1099, 87)], r=12, base=0.5)], figs=[Fig(420, 1030, 0.20, lambda t, u: PO.look(t, 1.0), rim=RIM_MOON)], a=3)
S(T('s21', 'cats'), 'cat_face', mv(at(720, 280, 2.6), at(720, 280, 3.1)), pre=[FX.eyes([(720, 275), (1176, 228)], r=34, base=0.9, pulse=0.3)], a=1.5, f=0.65)
S(T('s22'), 'cat_landed', mv(C(1.1, 0.4, 0.7), at(360, 900, 2.0)),
  pre=[FX.eyes([(972, 30), (1099, 87)], r=12, base=0.6)], figs=[Fig(420, 1030, 0.20, lambda t, u: PO.still(t) if t > T('s22', 'freeze') else PO.look(t, 1.0), rim=RIM_MOON)], a=3)
S(T('s22', 'stares'), 'cat_face', mv(C(1.2, 0.5, 0.35), C(1.6, 0.5, 0.30)), pre=[FX.eyes([(720, 275), (1176, 228)], r=34, base=0.8, pulse=0.15)], a=2.0, f=0.65)
S(T('s22', 'ears'), 'cat_leaving', mv(C(1.3, 0.25, 0.4), C(1.05, 0.35, 0.45, dolly=0.2)), a=2.0, f=0.6)
S(T('s23'), 'hallway', mv(C(1.4, 0.40, 0.72, tx=-40), C(1.6, 0.42, 0.74, tx=40)),
  figs=[Fig(lambda t, u: min(walkx(560, T('s23'), 0.16, speed=0.9)(t, u), 760), 940, 0.16,
            lambda t, u: PO.walk(t, 0.9) if walkx(560, T('s23'), 0.09, speed=0.9)(t, u) < 760 else PO.shiver(t, 1.6), rim=RIM_MOON)], a=3)
S(T('s23', 'finally'), 'hallway', mv(at(760, 860, 2.6), at(760, 860, 2.9)), figs=[Fig(760, 940, 0.16, lambda t, u: PO.shiver(t, 1.8), rim=RIM_MOON)], a=5)

# =========================================================================== THE TWIST: COLD
S(T('s24'), 'teapot', mv(C(1.1, 0.42, 0.5), C(1.25, 0.45, 0.55)), pre=[FX.shimmer((1020, 0, 1500, 330), 2.5)], hud=False, tin='dip', a=2.5, f=0.7)
S(T('s24', 'When'), 'teapot', mv(C(1.25, 0.5, 0.6), at(1270, 760, 2.4)), hud=False, a=3.0, f=0.75)
S(T('s25', 'Standing'), 'snow_street', mv(C(1.15, 0.45, 0.55), C(1.3, 0.48, 0.6, dolly=0.2)),
  figs=[Fig(880, 900, 0.29, lambda t, u: PO.shiver(t, 1.6), rim=(0.75, 0.85, 1.0, 0.8), wind=1.0)], hud=False, tin='whip', a=2.5)
S(T('s26'), 'shrew', mv(C(1.15, 0.42, 0.45), C(1.35, 0.36, 0.45, dolly=0.2)), hud=False, tin='whip', a=2.5, f=0.65)
S(T('s26', 'heart'), 'shrew', mv(at(680, 470, 2.2), at(690, 470, 2.4)), pre=[FX.heart_glow((575, 560), 55, T('s26', 'heart'))], post=[FX.heartbeat(T('s26', 'heart'), 140, 0.02)], hud=False, a=3, f=0.65)
S(T('s26', 'few', 1), 'shrew', mv(C(1.3, 0.4, 0.45), C(1.1, 0.45, 0.5)), post=[FX.darken_over(T('s26', 'starve'), T('s27'), 0.55)], hud=False, a=2.5)
S(T('s27'), 'shrew', mv(C(1.3, 0.6, 0.58), C(1.6, 0.68, 0.6)),
  figs=[Fig(1350, 730, 0.17, lambda t, u: PO.shiver(t, 1.2), rim=RIM_MOON)], hud=False, a=3)
S(T('s28'), 'bed_side', C(1.3, 0.42, 0.5), tin='cut', a=2, f=0.3)
S(T('s28', 'dark'), 'hallway', C(1.5, 0.5, 0.38), a=2, f=0.3, grade=dict(ex=0.8))
S(T('s28', 'cat'), 'cat_face', C(1.6, 0.5, 0.3), pre=[FX.eyes([(720, 275), (1176, 228)], r=34, base=0.8)], a=2, f=0.65)
S(T('s28', 'none'), 'hallway', mv(at(760, 860, 2.4), at(760, 860, 2.6)), figs=[Fig(760, 940, 0.16, lambda t, u: PO.shiver(t, 1.5), rim=RIM_MOON)], a=5)
S(T('s28', 'real', 1), 'clock', mv(C(1.1, 0.6, 0.45), at(1397, 360, 2.0, dolly=0.2)),
  pre=[FX.second_hand((1397, 360), 175)], figs=[Fig(820, 650, 0.14, lambda t, u: PO.look(t, 1.0), rim=RIM_LAMP)], tin='zoom', a=2.5, f=0.75)
S(T('s28', 'You', 1), 'clock', mv(at(1397, 360, 2.0), at(1397, 360, 2.6)), pre=[FX.second_hand((1397, 360), 175)], a=2.0)
S(T('s29'), 'hallway', mv(C(1.5, 0.45, 0.62), C(1.6, 0.5, 0.6)),
  figs=[Fig(walkx(700, T('s29'), 0.16, speed=1.0), 940, 0.16, lambda t, u: PO.walk(t, 1.0), rim=RIM_MOON)], a=3)
S(T('s29', 'heat'), 'fridge_back', C(1.3, 0.6, 0.45), pre=[FX.shimmer((800, 0, 1400, 650), 2.0)], tin='flash', a=2.0)
S(T('s29', 'food'), 'crumb', C(1.3, 0.55, 0.45), tin='flash', a=2.0)
S(T('s29', 'water'), 'tap', C(1.2, 0.5, 0.35), tin='flash', a=2.0)

# =========================================================================== KITCHEN: HEAT + FOOD
S(T('s30'), 'kitchen_wide', mv(C(1.1, 0.4, 0.55), C(1.3, 0.25, 0.62, dolly=0.2)),
  figs=[Fig(walkx(330, T('s30'), 0.08), 1020, 0.08, lambda t, u: PO.walk(t), rim=RIM_WARM)], tin='black', a=2.0)
S(T('s30', 'warmth'), 'fridge_back', mv(C(1.05, 0.5, 0.5), C(1.3, 0.62, 0.42, dolly=0.25)),
  pre=[FX.shimmer((800, 0, 1400, 650), 2.0), FX.glow_pulse((780, 0, 1420, 700), 0.08, 1.0, 0.55)], a=2.5, f=0.5)
S(T('s32'), 'fridge_back', mv(C(1.2, 0.45, 0.6), C(1.4, 0.55, 0.62)),
  figs=[Fig(walkx(780, T('s32'), 0.20, speed=0.8), 725, 0.20, lambda t, u: PO.walk(t, 0.8), rim=RIM_WARM)], pre=[FX.shimmer((800, 0, 1400, 650), 2.0)], a=3)
S(T('s32', 'Slowly'), 'fridge_back', mv(at(1100, 640, 2.6), at(1100, 640, 2.9)),
  figs=[Fig(1100, 725, 0.20, lambda t, u: PO.sit_hug(t, max(0.0, 1.4 - (t - T('s32', 'Slowly'))*0.6)), rim=RIM_WARM)], pre=[FX.shimmer((800, 0, 1400, 650), 2.0)], a=4)
S(T('s33'), 'fridge_back', mv(at(1100, 640, 2.2), at(1100, 640, 2.4)), figs=[Fig(1100, 725, 0.20, lambda t, u: PO.stand(t) if t > T('s33', 'stay') else PO.sit_hug(t, 0), rim=RIM_WARM)], a=3.5)
S(T('s33', 'And'), 'fridge_back', mv(at(1100, 620, 2.4), at(1100, 610, 2.8)), figs=[Fig(1100, 725, 0.20, lambda t, u: PO.look(t, 0.2), face=-1, rim=RIM_WARM)], a=4)
S(T('s34'), 'crumb', mv(C(1.1, 0.5, 0.45), C(1.3, 0.48, 0.48, dolly=0.3)),
  figs=[Fig(walkx(160, T('s34'), 0.36, speed=0.6), 680, 0.36, lambda t, u: PO.walk(t, 0.6), rim=RIM_WARM)], a=2.5)
S(T('s35'), 'toast', mv(C(1.1, 0.35, 0.5), C(1.35, 0.25, 0.55, dolly=0.2)), hud=False, tin='flash', grade=dict(ex=1.0, sat=0.85), a=2.5, f=0.75)
S(T('s35', 'Present'), 'crumb', mv(at(700, 470, 1.7), at(700, 470, 1.9)), figs=[Fig(560, 680, 0.36, lambda t, u: PO.look(t, 0.6), rim=RIM_WARM)], a=2.5)
S(T('s36'), 'crumb', mv(at(640, 520, 1.9), at(640, 520, 2.1)), figs=[Fig(560, 680, 0.36, lambda t, u: PO.eat(t), rim=RIM_WARM)], a=3)
S(T('s36', 'start'), 'crumb', mv(at(560, 500, 2.0), at(560, 500, 2.2)), figs=[Fig(560, 680, 0.36, lambda t, u: PO.stretch(t), rim=RIM_WARM)], a=3)

# =========================================================================== WATER
S(T('s37'), 'crumb', mv(at(600, 520, 1.6), at(600, 520, 1.75)), figs=[Fig(560, 680, 0.36, lambda t, u: PO.stand(t) if t < T('s37', 'One') else PO.look(t, 0.3), face=lambda t, u: 1 if t < T('s37', 'One') else -1, rim=RIM_WARM)], a=3)
S(T('s37', 'now'), 'kitchen_wide', mv(C(1.05, 0.5, 0.5), C(1.6, 0.8, 0.28, dolly=0.3)), a=2.0, f=0.4)
S(T('s38'), 'tap', mv(C(1.2, 0.5, 0.40), C(1.45, 0.52, 0.45, dolly=0.25)), pre=[FX.drip((970, 205), 1020, TAP_HITS)], a=2.5, f=0.6)
S(T('s38', 'Every'), 'tap', mv(at(970, 330, 2.0), at(970, 600, 1.6)), pre=[FX.drip((970, 205), 1020, TAP_HITS)], a=2.5, f=0.6)
S(T('s39'), 'tap', mv(at(970, 260, 2.5), at(970, 250, 2.8)), pre=[FX.drip((970, 205), 1020, TAP_HITS)], a=3, f=0.6)
S(T('s39', 'Tiny'), 'floor_drop', mv(C(1.1, 0.35, 0.55), C(1.25, 0.32, 0.6)),
  figs=[Fig(600, 780, 0.22, lambda t, u: PO.cough(t), rim=RIM_MOON)], a=2.5)
ANT_WOB = FX.wobble((660, 420), 300, 170, [T('s40', 'sticky', 0, 0.1), T('s40', 'pulls', 0, 0.1), T('s41', 'soaked', 0, 0.1), T('s41', 'clinging', 0, 0.1), T('s41', 'trap', 0, 0.05)], amp=4.5)
S(T('s40'), 'ant_drop', mv(C(1.15, 0.3, 0.45), C(1.5, 0.3, 0.42, dolly=0.25)), pre=[ANT_WOB], hud=False, tin='whip', a=2.5, f=0.7)
S(T('s40', 'sticky'), 'ant_drop', mv(at(470, 330, 2.2), at(470, 330, 2.5)), pre=[ANT_WOB], hud=False, a=3, f=0.75)
S(T('s41'), 'ant_drop', mv(at(560, 370, 2.0), at(570, 370, 2.3)), pre=[ANT_WOB], hud=False, a=3, f=0.75)
S(T('s41', 'insect'), 'ant_drop', mv(at(560, 370, 2.6), at(560, 370, 2.9)), pre=[ANT_WOB], hud=False, a=3, f=0.75)
S(T('s42'), 'tap', mv(C(1.0, 0.5, 0.55), C(1.15, 0.5, 0.7)), pre=[FX.drip((970, 205), 1020, [T('s42', None, 0, 1.0)])], a=2, f=0.5)
S(T('s42', 'floor', 0, -0.35), 'floor_drop', mv(C(1.1, 0.6, 0.55), C(1.35, 0.68, 0.6, dolly=0.3)),
  pre=[FX.wobble((1460, 640), 165, 130, [T('s42', 'wobbles', 0, 0.1)])],
  figs=[Fig(walkx(900, T('s42', 'floor', 0, -0.35), 0.30, speed=0.6), 700, 0.30, lambda t, u: PO.walk(t, 0.6) if walkx(900, T('s42', 'floor', 0, -0.35), 0.30, speed=0.6)(t, u) < 1180 else PO.reach(t, 1.0), rim=RIM_MOON)], a=2.5)
S(T('s43'), 'floor_drop', mv(at(1300, 560, 1.8), at(1320, 560, 2.0)),
  pre=[FX.wobble((1460, 640), 165, 130, [T('s43', 'push', 0, 0.3), T('s43', 'pull', 0, 0.2), T('s43', 'lets', 0, 0.1)], amp=9)],
  figs=[Fig(1200, 700, 0.30, lambda t, u: PO.reach(t, 1.0, pull=(0.0 if t < T('s43', 'pull') else min(1.0, (t - T('s43', 'pull'))*1.5) if t < T('s43', 'lets', 0, 0.2) else 0.0)), rim=RIM_MOON)], a=3)
S(T('s43', 'drink'), 'floor_drop', mv(at(1250, 580, 2.2), at(1250, 580, 2.4)),
  pre=[FX.wobble((1460, 640), 165, 130, [])], figs=[Fig(1200, 700, 0.30, lambda t, u: PO.drink(t), rim=RIM_MOON)], a=3.5)

# =========================================================================== THE CLIMB (peak)
S(T('s44'), 'kitchen_wide', mv(C(1.3, 0.3, 0.72), C(1.15, 0.6, 0.35, dolly=0.2)),
  figs=[Fig(1500, 1010, 0.08, lambda t, u: PO.look(t, 1.0), rim=RIM_MOON)], tin='dip', a=2.0)
S(T('s44', 'For'), 'k_up', mv(C(1.5, 0.55, 0.85, ty=40), C(1.05, 0.5, 0.45, ty=-40)), a=2.0, f=0.5)
S(T('s45'), 'socket', mv(C(1.1, 0.6, 0.4), C(1.4, 0.73, 0.5, dolly=0.25)), figs=[Fig(1250, 800, 0.10, lambda t, u: PO.look(t, 1.0), rim=RIM_WARM)], a=2.5)
S(T('s45', 'white'), 'cable_mid', mv(C(1.6, 0.41, 0.62), C(1.4, 0.41, 0.2)), a=2.0, f=0.6)
CL0 = T('s47')
climb_mid = lambda v, y0, t0, ld=0.0: Fig(lambda t, u: CABLE_MID(y0 - v*0.21*H/520*(t - t0)), lambda t, u: y0 - v*0.21*H/520*(t - t0), 0.21,
                                          lambda t, u: PO.climb(v*(t - t0), t, ld), rim=RIM_MOON, ground=False, fists=True)
S(CL0, 'cable_mid', C(1.6), figs=[climb_mid(110, 700, CL0)], tin='whip', a=3).follow = (0, 60, 60)
S(T('s47', 'feet'), 'cable_mid', C(2.6), figs=[climb_mid(110, 560, T('s47', 'feet'))], a=4).follow = (0, 0, -20)
S(T('s47', 'Instead'), 'k_up', [(0, C(1.25, 0.55, 0.55)), (1, C(1.35, 0.55, 0.42))],
  figs=[Fig(lambda t, u: CABLE_KUP(650 - 18*(t - T('s47', 'Instead'))), lambda t, u: 650 - 18*(t - T('s47', 'Instead')), 0.13,
            lambda t, u: PO.climb(130*(t - T('s47', 'Instead')), t), rim=RIM_PHONE, ground=False, fists=True)], a=2.5)
S(T('s47', 'Halfway'), 'k_up', mv(at(1085, 470, 4.0, a=7), at(1085, 465, 4.4, a=7)), figs=[hang_k(tremble=2.4, kick=0.4)])
S(T('s47', 'look'), 'k_down', mv(C(1.05, 0.5, 0.5), C(1.3, 0.55, 0.65, dolly=0.3)), a=2.0, f=0.1)
S(T('s47b'), 'k_down', mv(at(1093, 840, 1.8), at(1093, 840, 3.0, dolly=0.3)),
  pre=[FX.eyes([(1088, 842), (1104, 840)], r=5, base=1.0, pulse=0.35, gain=1.8)], a=2.0, f=0.1)
S(T('s47b', 'exactly'), 'k_up', mv(at(1080, 480, 3.0, a=5), at(1060, 520, 2.2, a=3)), figs=[hang_k(tremble=1.2)])
S(T('s47c'), 'cat_face', [(0, C(1.2, 0.5, 0.62, ty=80)), (1, C(1.35, 0.5, 0.30, ty=-60))],
  pre=[FX.eyes([(720, 275), (1176, 228)], r=34, base=0.8, pulse=0.2)], a=2.0, f=0.65)
S(T('s47c', 'paw'), 'paw', mv(C(1.05, 0.4, 0.45), C(1.35, 0.30, 0.30, dolly=0.3)), pre=[FX.eyes([(469, 707), (696, 619)], r=16, base=0.7)], a=2.5, f=0.7)
SWG = lambda t, u: (math.sin((t - SWING[1])*5.2)*math.exp(-max(0, t - SWING[1])*0.9) if t > SWING[1] else 0.0)
S(T('s47c', 'swings', 0, -0.5), 'k_up', [(0, C(1.3, 0.55, 0.45)), (1, C(1.3, 0.55, 0.45))],
  figs=[Fig(lambda t, u: CABLE_KUP(430), 430, 0.12, lambda t, u: PO.hang(t, kick=2.0, tremble=2.0, sway=2.0), rim=RIM_PHONE, ground=False, fists=True)],
  post=[lambda fr, t, u: whip(cv2.warpAffine(fr, cv2.getRotationMatrix2D((W/2, H*0.2), 5*SWG(t, u), 1.08), (W, H), borderMode=cv2.BORDER_REFLECT), min(0.45, abs(SWG(t, u))*0.5), 1 if SWG(t, u) > 0 else -1)], a=2.5)
S(T('s47c', 'You'), 'k_up', mv(at(1085, 470, 4.0, a=7), at(1085, 470, 4.2, a=7)), figs=[hang_k(tremble=3.0, kick=1.5)], tin='flash')
S(T('s47d'), 'cat_landed', C(1.25, 0.4, 0.75), figs=[Fig(420, 1030, 0.20, lambda t, u: PO.still(t), rim=RIM_MOON)],
  pre=[FX.eyes([(972, 30), (1099, 87)], r=12, base=0.5)], tin='dip', grade=dict(ex=0.8, sat=0.4), a=3)
S(T('s47d', 'stop'), 'k_up', mv(at(1085, 470, 2.8), at(1085, 470, 3.1)), figs=[hang_k(tremble=0.8, still_=True)], a=4)
S(T('s47d', 'paw'), 'paw', mv(C(1.2, 0.3, 0.35), C(1.25, 0.3, 0.35)), pre=[FX.eyes([(469, 707), (696, 619)], r=16, base=0.6)], a=2.5, f=0.7)
S(T('s47d', 'Nothing'), 'k_up', mv(at(1085, 470, 3.6), at(1085, 470, 3.7)), figs=[hang_k(tremble=1.4, still_=True)], a=5)
S(T('s47d', 'Slowly'), 'cat_wash', mv(C(1.15, 0.5, 0.55), C(1.4, 0.45, 0.58, dolly=0.25)), a=2.5, f=0.5)
CL1 = T('s47e')
S(CL1, 'cable_mid', C(1.8), figs=[climb_mid(70, 640, CL1)], a=3).follow = (0, 80, 80)

# =========================================================================== THE PHONE
S(T('s48'), 'k_phone', mv(C(1.25, 0.38, 0.62), C(1.45, 0.5, 0.58, dolly=0.3)),
  pre=[FX.glow_pulse((860, 500, 1520, 660), 0.18, 2.0)],
  figs=[Fig(lambda t, u: 420 + 300*ease((t - T('s48', 'there'))/3.0), 740, 0.12, lambda t, u: PO.crouch(t, 0.8) if t < T('s48', 'there') else PO.walk(t, 0.8), rim=RIM_PHONE)], tin='flash', a=2.5)

def ui_state(t):
    st = dict(t=t, lit=0.0)
    if t < T('s49', 'tap', 0): return st
    if t < T('s51'):
        st.update(lit=0.0); return st
    if t < T('s52'):
        k = clamp((t - T('s51'))/0.3)
        st.update(lit=0.85*k, mode='face', shake=clamp(1 - abs(t - T('s51', 'help', 0, 0.3))*2) if False else 0.6, clock='4:58'); return st
    if t < T('s53', 'Then'):
        n = sum(1 for e in FLOP_PIN if t >= e)
        last = max([e for e in FLOP_PIN if t >= e], default=-9)
        st.update(lit=0.9, mode='pin', dots=n, press=([1, 7, 4, 0, 9, 2][min(n, 6) - 1] if n else None, clamp(1 - (t - last)/0.4)))
        return st
    msgs = []
    word = 'HELP'
    n = sum(1 for e in FLOP_HELP if t >= e)
    sent = t >= T('s54')
    st.update(lit=0.9, mode='msg')
    if not sent:
        st['typed'] = word[:n]
    else:
        msgs.append(('me', 'HELP', 1.0))
        st['status'] = 'Delivered' if t < T('s57', 'Red') else 'Read 6:52'
        st['typed'] = ''
        if T('s55') <= t < T('s57'): st['lit'] = max(0.25, 0.9 - (t - T('s55'))*0.3)
        if t >= T('s57', 'three'): st['typing'] = t < T('s57', 'LOL', 0, -0.1)
        if t >= T('s57', 'LOL', 0, -0.1):
            st['status'] = None; msgs.append(('them', 'lol what?', 1.0))
        reply = 'NOT A JOKE. KITCHEN. DON\'T STEP.'
        nr = sum(1 for e in FLOP_REPLY if t >= e)
        if t < T('s59'):
            if t >= T('s58'): st['typed'] = reply[:int(len(reply)*nr/len(FLOP_REPLY))]
        else:
            msgs.append(('me', 'NOT A JOKE. KITCHEN.', 1.0)); msgs.append(('me', "DON'T STEP.", 1.0))
            st['typing'] = t < T('s59', 'on', 0, -0.1)
            if t >= T('s59', 'on', 0, -0.1): msgs.append(('them', 'on my way', 1.0))
    st['msgs'] = msgs
    return st

UI = phoneui.fx(ui_state)
GL = lambda pose, x=820, y=820, h=0.30: Fig(x, y, h, pose, rim=RIM_PHONE)
S(T('s49'), 'phone_glass', mv(C(1.1, 0.45, 0.6), C(1.3, 0.45, 0.65)), pre=[UI],
  figs=[GL(lambda t, u: PO.walk(t, 0.8) if t < T('s49', 'tap') else PO.slap(t))], tin='whip', a=2.0, f=0.6)
S(T('s49', 'Harder'), 'phone_glass', mv(at(820, 640, 2.0), at(820, 640, 2.2)), pre=[UI], figs=[GL(lambda t, u: PO.slap(t, 0.45))], a=3)
S(T('s50', 'whole', 0, -0.3), 'phone_glass', mv(at(820, 640, 2.0), at(820, 640, 2.3)), pre=[UI], figs=[GL(lambda t, u: PO.hands_look(t))], a=3)
S(T('s52'), 'phone_glass', mv(C(1.15, 0.45, 0.62), C(1.25, 0.47, 0.64)), pre=[UI], figs=[GL(flop_pose(FLOP_PIN))], a=2.0)
S(T('s52', 'Somewhere'), 'phone_glass', mv(at(900, 700, 1.8), at(900, 700, 2.0)), pre=[UI], figs=[GL(flop_pose(FLOP_PIN))], a=2.5)
S(T('s53', 'Then'), 'phone_glass', mv(C(1.15, 0.45, 0.6), C(1.3, 0.47, 0.62)), pre=[UI], figs=[GL(flop_pose(FLOP_HELP), 1050, 900, 0.32)], a=2.0)
S(T('s53', 'one', 0), 'phone_glass', mv(at(1050, 760, 1.8), at(1050, 760, 2.0)), pre=[UI], figs=[GL(flop_pose(FLOP_HELP), 1050, 900, 0.32)], a=2.5)
S(T('s54'), 'phone_glass', mv(C(1.25, 0.47, 0.6), C(1.35, 0.47, 0.6)), pre=[UI], figs=[GL(lambda t, u: PO.stand(t), 1050, 900, 0.32)], a=2.0)
S(T('s55'), 'night_city', mv(C(1.1, 0.5, 0.5), C(1.25, 0.55, 0.45)), pre=[FX.windows_off(T('s55', 'Everyone', 0, -0.5), TE('s55', None, -1, 0.6))], hud=False, tin='dip', a=1.5, f=0.4)
S(T('s56'), 'k_phone', mv(C(1.3, 0.48, 0.58), at(1450, 640, 2.4, dolly=0.2)),
  pre=[FX.glow_pulse((860, 500, 1520, 660), 0.10, 1.0)],
  figs=[Fig(lambda t, u: 1480 if t > T('s56', 'curl') else 1360, 705, 0.12, lambda t, u: PO.walk(t, 0.6) if t < T('s56', 'curl') else (PO.sit_hug(t, 0.0) if t < T('s56', 'fall') else PO.lying(t)), rim=RIM_PHONE)],
  post=[FX.darken_over(T('s56', 'fall'), TE('s56'), 0.6)], a=3)
S(T('s57'), 'phone_glass', mv(C(1.2, 0.47, 0.6), C(1.3, 0.47, 0.6)), pre=[UI], figs=[GL(lambda t, u: PO.lying(t) if t < T('s57', 'lights', 0, 0.4) else PO.stand(t), 1050, 900, 0.32)], tin='black', a=2.0)
S(T('s58'), 'phone_glass', mv(C(1.15, 0.45, 0.62), C(1.3, 0.47, 0.62)), pre=[UI], figs=[GL(flop_pose(FLOP_REPLY, 0.62), 1050, 900, 0.32)], a=2.0)
S(T('s59'), 'phone_glass', mv(C(1.25, 0.47, 0.58), C(1.4, 0.47, 0.56)), pre=[UI], figs=[GL(lambda t, u: PO.look(t, 0.0), 1050, 900, 0.32)], a=2.0)

# =========================================================================== THE HONEST PART
S(T('s60'), 'dawn_kitchen', mv(at(760, 620, 1.9), C(1.05, 0.5, 0.5)), figs=[Fig(760, 680, 0.10, lambda t, u: PO.sit_hug(t, 0.0), rim=RIM_DAWN)], hud=False, tin='slowblack', a=2.0)
NEUR = FX.neurons((1010, 292), T('s61', 'brain'), T('s61', 'into'), T('s61', 'sand', 0, 0.2), T('s61', 'lose'), T('s61', 'them', 0, 0.3))
S(T('s61'), 'sand', mv(C(1.1, 0.5, 0.4), C(1.6, 0.52, 0.3, dolly=0.3)), pre=[NEUR], hud=False, tin='dip', a=2.5, f=0.7)
S(T('s61', 'cells'), 'sand', mv(at(1008, 300, 2.4), at(1008, 300, 2.8)), pre=[NEUR], hud=False, a=3, f=0.75)
S(T('s62'), 'kitchen_wide', mv(C(1.2, 0.5, 0.45), C(1.3, 0.5, 0.45)), post=[FX.frosted(0.12)], hud=False, a=1.0)
S(T('s62', 'voice'), 'bedroom_giant', mv(C(1.2, 0.3, 0.6), at(452, 600, 2.2)), figs=[Fig(452, 632, 0.06, lambda t, u: PO.shout(t), rim=RIM_MOON)], hud=False, a=2.0)
S(T('s64'), 'dawn_kitchen', mv(at(760, 600, 2.0), at(800, 600, 1.7)), figs=[Fig(760, 680, 0.10, lambda t, u: PO.stand(t), rim=RIM_DAWN)], hud=False, tin='dip', a=2.5)
S(T('s64', 'fall'), 'bed_side', C(1.3, 0.42, 0.5), hud=False, a=2, f=0.3)
S(T('s64', 'cat'), 'cat_wash', C(1.3, 0.47, 0.57), hud=False, a=2)
S(T('s64', 'cold'), 'snow_street', C(1.2, 0.45, 0.6), hud=False, a=2)
S(T('s64', 'hunger'), 'crumb', C(1.3, 0.55, 0.45), hud=False, a=2)
S(T('s64', 'thirst'), 'floor_drop', C(1.4, 0.72, 0.55), hud=False, a=2)
S(T('s64', 'So'), 'dawn_kitchen', mv(at(760, 610, 2.4), C(1.0, 0.5, 0.5)), figs=[Fig(760, 680, 0.10, lambda t, u: PO.look(t, 0.3), rim=RIM_DAWN)], hud=False, a=2.5)

# =========================================================================== ANIMATED ILLUSTRATIONS (full-screen painted cutaways, illus2.py)
def IL(t0, scene, cue=None, tin='dip'):
    sh = S(t0, 'illus_' + scene, C(1.0, 0.5, 0.5), hud=False, tin=tin)
    sh.custom, sh.scene = 'illus', scene
    sh.cue = {k: v - t0 for k, v in (cue or {}).items()}
    return sh
def ILT(t0, scene, cue=None, tin='dip'):
    sh = IL(t0, scene, None, tin); sh.cue = {k: (tuple(x - t0 for x in v) if isinstance(v, tuple) else v - t0) for k, v in (cue or {}).items()}; return sh
IL(T('s09', 'tenth', 0, -0.1), 'bee', tin='whip').cue = {'buzz': (0.5, 1.7)}
IL(T('s13'), 'mineshaft', dict(drop=T('s13', 'drop'), bottom=T('s13', 'bottom', 0, 0.15), shock=T('s13', 'shock'), walk=T('s13', 'walk'), you=T('s13', "You're")))
ILT(T('s20', 'To'), 'catbuilding', dict(building=T('s20', 'building', 0, 0.3), look=T('s20', 'looking'), blink=(T('s20', 'heavy'),)), tin='flash')
IL(T('s25'), 'coldfloor')
IL(T('s31'), 'fridge')
IL(T('s50'), 'touch', dict(lift=T('s50', 'ignores', 0, 0.2)))
IL(T('s51'), 'faceid', dict(looking=T('s51', 'looking'), bigger=T('s51', 'bigger'), fail=T('s51', 'yours', 0, 0.15)))
IL(T('s46'), 'antsugar', dict(crouch=T('s46', 'weight'), lift=T('s46', 'strong', 0, -1.3), ant=T('s46', 'That', 0, -0.3)), tin='whip')
IL(T('s63'), 'creatures', dict(you=T('s63', 'looks', 0, -0.3), wide=T('s63', 'life', 0, -0.2)), tin='whip')

# --------------------------------------------------------------------------- v3: living details on the remaining still plates
def addfx(plate, *fx, t0=None, t1=None):
    n = 0
    for sh in SH:
        if sh.plate == plate and (t0 is None or sh.t0 >= t0 - 0.01) and (t1 is None or sh.t0 < t1):
            sh.pre = list(sh.pre) + list(fx); n += 1
    assert n, plate
addfx('bedroom_giant', FX.billow((1380, 100, 1475, 720), 4.0, 0.8), FX.billow((1635, 100, 1745, 720), 4.0, 0.7), FX.moon_cloud((1380, 0, 1920, 1080), T('s03', 'Except', 0, 1.2), 1.4, 0.18))
addfx('hallway', FX.glow_pulse((1120, 260, 1220, 330), 0.25, 2.2, 0.55), FX.swing((900, 40, 1000, 175), (950, 40), 0.6, 0.9, hits=BOOMS, hit_amp=5.0, decay=0.9),
      FX.moon_cloud((500, 600, 1920, 1080), T('s06', 'silence', 0, 0.5), 1.8, 0.2))
addfx('radiator', FX.billow((480, 0, 720, 760), 3.5, 0.7), FX.billow((1720, 0, 1880, 760), 3.5, 0.9))
addfx('cat_leaving', FX.swing((620, 20, 840, 370), (760, 360), 5.0, 2.4, feather=24))
addfx('teapot', FX.steam((1122, 425), 520, 46, 0.6, seed=1), FX.steam((1140, 430), 380, 30, 0.25, seed=4),
      FX.steam((1360, 724), 160, 14, 0.45, t_on=T('s24', 'When'), life=3.0, seed=2), FX.flicker((200, 300), 26, amt=0.28))
addfx('shrew', FX.breathe((470, 500), 200, 0.025, 2.6))
addfx('toast', FX.steam((238, 432), 300, 30, 0.30, seed=3))
addfx('kitchen_wide', FX.swing((1630, 50, 1810, 640), (1700, 50), 0.35, 1.1))
addfx('k_up', FX.swing((1020, 0, 1180, 900), (1100, 0), 0.35, 1.0), t0=T('s44', 'For'), t1=T('s45'))
addfx('cable_mid', FX.swing((700, 0, 860, 760), (780, 0), 0.5, 1.2), t0=T('s45', 'white'), t1=T('s46'))
addfx('k_down', FX.eyes([(1088, 842), (1104, 840)], r=5, base=0.9, pulse=0.3, gain=1.6, blinks=[T('s47', 'look', 0, 1.2)]), t0=T('s47', 'look'), t1=T('s47b'))
addfx('cat_wash', FX.swing((980, 430, 1150, 610), (1060, 610), 3.0, 3.4, feather=20), FX.swing((760, 620, 890, 760), (875, 690), 5.0, 1.4, phase=1.0), FX.billow((130, 0, 270, 560), 3.0, 0.8))
SH.sort(key=lambda s: s.t0)
END = TOTAL
for i, s in enumerate(SH):
    s.t1 = SH[i + 1].t0 if i + 1 < len(SH) else END
SH[-1].tout = 'fadeout'
