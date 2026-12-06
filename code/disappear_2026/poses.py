"""Pose library for the ink 'you' figure (ep03 ink_fig joints). Rig units: feet at (0,0), ~520 tall, faces +x,
y down. Every function returns a joint dict P that ep03.ink_fig draws."""
import math, sys
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'characters'))
from rig import pose as rig_pose

def ease(t):
    t = min(max(t, 0.0), 1.0); return t*t*(3 - 2*t)

def ik(a, b, L1, L2, pick='low'):
    dx, dy = b[0] - a[0], b[1] - a[1]; D = max(1e-6, min(math.hypot(dx, dy), L1 + L2 - 1e-3))
    ang = math.atan2(dy, dx); c = (L1*L1 + D*D - L2*L2)/(2*L1*D); c = max(-1, min(1, c))
    sols = [(a[0] + L1*math.cos(ang + s*math.acos(c)), a[1] + L1*math.sin(ang + s*math.acos(c))) for s in (1, -1)]
    if pick == 'low': return max(sols, key=lambda p: p[1])
    if pick == 'high': return min(sols, key=lambda p: p[1])
    if pick == 'fwd': return max(sols, key=lambda p: p[0])
    return min(sols, key=lambda p: p[0])          # 'back'

def arm(sh, wr, pick='low'):
    return dict(sh=sh, el=ik(sh, wr, 78, 70, pick), wr=wr, hand=wr, ang=0)

def leg(hip, ank, pick='fwd', toe_dir=1.0):
    kn = ik(hip, ank, 102, 100, pick)
    return dict(hip=hip, knee=kn, ankle=ank, toe=(ank[0] + 32*toe_dir, ank[1] + 2), heel=(ank[0] - 10*toe_dir, ank[1] - 2), rot=0)

def jit(t, k, f=1.0):
    return math.sin(t*47*f + k*1.7)*math.sin(t*29*f + k*0.6)

def shift_upper(P, dx, dy):
    for k in ('neck', 'head'): P[k] = (P[k][0] + dx, P[k][1] + dy)
    for a in ('armN', 'armF'):
        A = P[a]
        for j in ('sh', 'el', 'wr', 'hand'): A[j] = (A[j][0] + dx, A[j][1] + dy)
    return P

# ------------------------------------------------------------------ standing family
def stand(t, breathe=1.0):
    P = rig_pose(t=t*breathe); P['t'] = t; return P

def still(t):
    P = rig_pose(t=0.0); P['t'] = t; return P

def walk(t, speed=1.0, run=0.5, reach=0.0):
    P = rig_pose(phase=t*5.4*speed, run=run, t=t, reach=reach); P['t'] = t; return P

def push(t, speed=0.55):
    """walking slowly through carpet fibres, arms forward parting them"""
    P = rig_pose(phase=t*5.4*speed, run=0.42, t=t)
    sh = P['armN']['sh']; ph = t*5.4*speed
    P['armN'] = arm(sh, (sh[0] + 110 + 18*math.sin(ph), sh[1] + 40 - 30*math.cos(ph)), 'low')
    P['armF'] = arm(P['armF']['sh'], (sh[0] + 100 - 18*math.sin(ph), sh[1] + 30 + 30*math.cos(ph)), 'low')
    P['lean'] = 0.12; P['t'] = t; return P

def shiver(t, amt=1.0):
    """hugging yourself, hunched, shaking"""
    P = rig_pose(t=0.0); P['t'] = t
    sh = P['armN']['sh']
    P['armN'] = arm(sh, (sh[0] + 30, sh[1] + 62), 'low')
    P['armF'] = arm(P['armF']['sh'], (sh[0] + 22, sh[1] + 50), 'low')
    P['head'] = (P['head'][0] + 8, P['head'][1] + 6); P['lean'] = 0.07
    a = 2.6*amt
    shift_upper(P, a*jit(t, 1), a*0.6*jit(t, 2))
    for L in ('legN', 'legF'):
        k = P[L]['knee']; P[L]['knee'] = (k[0] + 1.5*amt*jit(t, 3), k[1])
    return P

def shout(t):
    P = rig_pose(t=t); P['t'] = t
    hx, hy = P['head']
    P['armN'] = arm(P['armN']['sh'], (hx + 34, hy + 14), 'low')
    P['armF'] = arm(P['armF']['sh'], (hx + 28, hy + 2), 'low')
    P['head'] = (hx - 3, hy - 4); P['lean'] = -0.07 - 0.02*math.sin(t*3)
    return P

def look(t, up=0.0, turn=0.0):
    """head tilts up (+) / down (-)"""
    P = rig_pose(t=t); P['t'] = t
    nx, ny = P['neck']
    P['head'] = (nx + 2 - 10*up + 8*max(0, -up), ny - 38 + 4*abs(up))
    P['lean'] = -0.05*up
    return P

def cough(t):
    P = rig_pose(t=t); P['t'] = t
    c = max(0.0, math.sin(t*7.0))**6
    hx, hy = P['head']
    P['armN'] = arm(P['armN']['sh'], (hx + 26, hy + 22), 'low')
    P['lean'] = 0.05 + 0.16*c; P['head'] = (hx + 6*c, hy + 6*c)
    return P

def hands_look(t):
    """looking at your own hands"""
    P = rig_pose(t=t); P['t'] = t
    sh = P['armN']['sh']
    P['armN'] = arm(sh, (sh[0] + 78, sh[1] + 18 + 4*math.sin(t*1.3)), 'low')
    P['armF'] = arm(P['armF']['sh'], (sh[0] + 70, sh[1] + 30), 'low')
    P['head'] = (P['head'][0] + 8, P['head'][1] + 8)
    return P

def stretch(t):
    P = rig_pose(t=t); P['t'] = t
    sh = P['armN']['sh']; k = 0.5 + 0.5*math.sin(t*1.4)
    P['armN'] = arm(sh, (sh[0] + 60 + 30*k, sh[1] - 120 - 10*k), 'back')
    P['armF'] = arm(P['armF']['sh'], (sh[0] + 40 + 20*k, sh[1] - 130), 'back')
    return P

def eat(t):
    P = rig_pose(t=t); P['t'] = t
    sh = P['armN']['sh']; hx, hy = P['head']
    k = 0.5 - 0.5*math.cos(t*2*math.pi/1.7); k = ease(k)
    rest = (sh[0] + 70, sh[1] + 70); mouth = (hx + 30, hy + 20)
    P['armN'] = arm(sh, (rest[0] + (mouth[0] - rest[0])*k, rest[1] + (mouth[1] - rest[1])*k), 'low')
    P['armF'] = arm(P['armF']['sh'], (sh[0] + 66, sh[1] + 60), 'low')
    chew = 2.5*math.sin(t*14)*k
    P['head'] = (hx + 4, hy + 4 + chew)
    return P

def reach(t, k=1.0, pull=0.0):
    """near arm pushed forward into something; pull>0 stretches the body back"""
    P = rig_pose(t=t); P['t'] = t
    sh = P['armN']['sh']
    P['armN'] = arm(sh, (sh[0] + 60 + 80*k - 20*pull, sh[1] + 70 - 10*k), 'low')
    P['lean'] = 0.08*k - 0.16*pull
    return P

def drink(t):
    """kneeling, cupped hands to the mouth"""
    P = crouch(t, 0.75)
    hx, hy = P['head']
    k = ease(0.5 - 0.5*math.cos(t*2*math.pi/2.4))
    P['armN'] = arm(P['armN']['sh'], (hx + 40 - 6*k, hy + 60 - 36*k), 'low')
    P['armF'] = arm(P['armF']['sh'], (hx + 34 - 6*k, hy + 64 - 36*k), 'low')
    P['head'] = (hx + 2, hy + 6*k)
    return P

def crouch(t, c=1.0, arms_back=0.0):
    hip = (2 - 30*c, -215 + 95*c)
    P = rig_pose(t=t); P['t'] = t
    P['legN'] = leg(hip, (12, -12), 'fwd'); P['legF'] = leg(hip, (-8, -12), 'fwd')
    P['hip'] = hip
    dy = 95*c; dx = -30*c + 22*c
    shift_upper(P, dx + 20*c, dy)
    sh = P['armN']['sh']
    if arms_back:
        P['armN'] = arm(sh, (sh[0] - 60*arms_back, sh[1] + 120), 'back')
        P['armF'] = arm(P['armF']['sh'], (sh[0] - 70*arms_back, sh[1] + 115), 'back')
    P['lean'] = 0.0
    return P

def slap(t, period=0.7):
    """crouched, slapping the glass with the near hand"""
    P = crouch(t, 0.55)
    sh = P['armN']['sh']; k = max(0.0, math.sin(t*2*math.pi/period))
    P['armN'] = arm(sh, (sh[0] + 90, sh[1] + 30 + 150*k*k), 'high')
    return P

def jump(u):
    """u 0..1: crouch (0-.45), launch (.45-.6), airborne arms up (.6-1). Feet stay at origin: move y in the path."""
    if u < 0.45:
        return crouch(u, ease(u/0.45), arms_back=ease(u/0.45))
    k = ease((u - 0.45)/0.25)
    P = crouch(u, 1 - k); P['t'] = u
    sh = P['armN']['sh']
    P['armN'] = arm(sh, (sh[0] + 40, sh[1] - 130*k), 'back')
    P['armF'] = arm(P['armF']['sh'], (sh[0] + 20, sh[1] - 120*k), 'back')
    return P

def fall(t, flap=1.0):
    """drifting down: arms up and out like a parachute, legs dangling"""
    P = rig_pose(t=0.0); P['t'] = t
    sh = P['armN']['sh']; w = math.sin(t*5.5)*flap
    P['armN'] = arm(sh, (sh[0] + 80 + 10*w, sh[1] - 110 + 8*w), 'low')
    P['armF'] = arm(P['armF']['sh'], (sh[0] - 70 - 10*w, sh[1] - 112 - 8*w), 'low')
    hip = P['hip']
    P['legN'] = leg(hip, (20 + 14*math.sin(t*3.1), -8), 'fwd')
    P['legF'] = leg(hip, (-24 + 12*math.sin(t*2.7 + 1), 6), 'fwd')
    P['lean'] = 0.05*math.sin(t*1.7); P['head'] = (P['head'][0] - 2, P['head'][1] - 2)
    return P

def sit_hug(t, amt=1.0):
    """sitting on the floor, hugging the knees (feet at origin = seat contact)"""
    P = rig_pose(t=t); P['t'] = t
    hip = (-60, -20)
    P['legN'] = leg(hip, (60, -10), 'high'); P['legF'] = leg(hip, (50, -6), 'high')
    P['hip'] = hip
    neck = (-46 + 10, -180); P['neck'] = neck; P['head'] = (neck[0] + 14, neck[1] - 34)
    sh = (neck[0], neck[1] + 22)
    kn = P['legN']['knee']
    P['armN'] = arm(sh, (kn[0] + 10, kn[1] + 10), 'low'); P['armF'] = arm(sh, (kn[0] + 4, kn[1] + 16), 'low')
    a = 2.2*amt
    shift_upper(P, a*jit(t, 1), a*0.5*jit(t, 2))
    P['lean'] = 0.0; P['bob'] = 0
    return P

def lying(t, breathe=1.0):
    P = rig_pose(t=0.0)
    br = 2.2*math.sin(t*1.7)*breathe
    for k in ('neck', 'head'): P[k] = (P[k][0] + br, P[k][1])
    for a in ('armN', 'armF'):
        A = P[a]; A['sh'] = (A['sh'][0] + br, A['sh'][1])
    sh = P['armN']['sh']; P['armN'] = arm(sh, (30, -250), 'low')
    hip = P['hip']; P['legN'] = leg(hip, (72, -34), 'fwd')
    P['lean'] = -math.pi/2; P['bob'] = 0; P['t'] = t
    return P

def flop(c, t=0.0):
    """belly-flop cycle, c 0..1: tip forward (0-.32), lie on the glass (.32-.62), push back up (.62-1)"""
    if c < 0.32:   k = (c/0.32)**2                 # gravity: accelerate
    elif c < 0.62: k = 1.0
    else:          k = 1 - ease((c - 0.62)/0.38)
    P = rig_pose(t=0.0); P['t'] = t
    sh = P['armN']['sh']
    up = min(1.0, k*1.4)
    P['armN'] = arm(sh, (sh[0] + 40 + 30*up, sh[1] - 140*up + 60*(1 - up)), 'back')
    P['armF'] = arm(P['armF']['sh'], (sh[0] + 20 + 30*up, sh[1] - 130*up + 70*(1 - up)), 'back')
    P['lean'] = k*math.pi/2*0.985
    squash = 1.0 if 0.32 <= c < 0.40 else 0.0
    P['bob'] = -4*squash
    return P

# ------------------------------------------------------------------ cable family (origin = cable point at shoulder height)
def hang(t, kick=1.0, tremble=1.0, sway=1.0, still_=False):
    """origin = upper fist on the cable; body hangs below and faces +x"""
    if still_: kick, sway = 0.0, 0.15
    tr = 1.6*tremble
    rnd = lambda k, f: math.sin(t*f + k*1.7)*math.sin(t*f*0.37 + k)
    G1 = (0.0, 0.0); G2 = (0.0, 46.0)
    sh = (-21 + tr*rnd(1, 21), 128 + tr*rnd(2, 19))
    neck = (sh[0], sh[1] - 24); head = (neck[0] + 7, neck[1] - 36)
    hip = (-14 + 3*math.sin(t*1.3)*sway, neck[1] + 168)
    ankN = (6 + 3*math.sin(t*0.9)*sway, 452)
    legN = leg(hip, ankN, 'back'); legN['toe'] = (ankN[0] + 30, ankN[1] + 6)
    k = kick*(math.sin(t*1.9)*0.6 + math.sin(t*3.3)*0.25)
    ankF = (-30 + 22*k, 468 - 6*abs(k))
    legF = leg(hip, ankF, 'back'); legF['toe'] = (ankF[0] + 14, ankF[1] + 30)
    lean = sway*(0.055*math.sin(t*1.15) + 0.018*math.sin(t*2.7 + 1))
    return dict(legN=legN, legF=legF, armN=arm(sh, G1, 'back'), armF=arm(sh, G2, 'back'),
                neck=neck, head=head, hip=hip, bob=0, lean=lean, t=t, grips=(G1, G2))

def climb(p, t, look_down=0.0):
    """climbing a vertical cable; p = rig units climbed (160 per hand cycle). origin = cable point at shoulder height."""
    D = 160.0; f = (p/D) % 1.0
    def hand(off):
        ph = (f + off) % 1.0
        if ph < 0.75: return -150 + 120*(ph/0.75)
        return -30 - 120*ease((ph - 0.75)/0.25)
    def foot(off):
        ph = (f + off) % 1.0
        if ph < 0.7: return 300 + 80*(ph/0.7)
        return 380 - 80*ease((ph - 0.7)/0.3)
    sh = (-24, 0.0); neck = (-24, -24)
    head = (neck[0] + 7 - 4*look_down, neck[1] - 36 + 10*look_down)
    hip = (-26 + 4*math.sin(t*2.1), 152)
    G1 = (0, hand(0.0)); G2 = (2, hand(0.5))
    a1 = foot(0.25); a2 = foot(0.75)
    legN = leg(hip, (2, a1), 'fwd'); legF = leg(hip, (-2, a2), 'fwd')
    return dict(legN=legN, legF=legF, armN=arm(sh, G1, 'back'), armF=arm(sh, G2, 'back'),
                neck=neck, head=head, hip=hip, bob=0, lean=0.03*math.sin(t*1.3), t=t, grips=(G1, G2))


# ------------------------------------------------------------------ disappear_2026 poses
def walk_limp(t, speed=0.82):
    """asymmetric stride from pebble under left heel"""
    ph = t * 5.0 * speed
    P = rig_pose(phase=ph + 0.35 * math.sin(ph), run=0.30, t=t)
    P['lean'] = 0.07 + 0.06 * max(0.0, math.sin(ph))
    P['head'] = (P['head'][0] + 6, P['head'][1] + 8 + 5 * max(0.0, math.sin(ph)))
    P['t'] = t
    return P


def coat_collar(t, speed=0.88):
    """walking through drizzle with one hand tucked up near scarf/collar"""
    P = rig_pose(phase=t * 5.2 * speed, run=0.35, t=t)
    hx, hy = P['head']
    P['armN'] = arm(P['armN']['sh'], (hx + 16, hy + 36), 'low')
    P['lean'] = 0.05
    P['t'] = t
    return P


def drop_item(u, t=0.0):
    """reaching forward to drop phone or birthday letter at u ~ 0.45..0.7"""
    P = rig_pose(t=t)
    k = ease(min(1.0, u / 0.55)) if u < 0.65 else ease((1.0 - u) / 0.35)
    sh = P['armN']['sh']
    P['armN'] = arm(sh, (sh[0] + 65 + 75 * k, sh[1] + 55 - 35 * k), 'low')
    P['lean'] = 0.08 * k
    P['t'] = t
    return P


def count_cash(t):
    """holding hands slightly forward at counter level"""
    P = rig_pose(t=t)
    sh = P['armN']['sh']
    k = 0.5 + 0.5 * math.sin(t * 3.8)
    P['armN'] = arm(sh, (sh[0] + 92, sh[1] + 38 - 10 * k), 'low')
    P['armF'] = arm(P['armF']['sh'], (sh[0] + 82, sh[1] + 46 + 8 * k), 'low')
    P['lean'] = 0.04
    P['t'] = t
    return P
