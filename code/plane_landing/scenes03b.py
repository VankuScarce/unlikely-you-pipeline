# v2 scenes (exec'd after scenes03.py, overriding by name): characters sit IN the painted backgrounds.
# Coordinates for people are in the background's own 1920x1080 frame (bg_space), and foreground
# objects (seat backs, headrests) are re-painted from the same image over them (bg_over).

# ---------------- cabin ----------------
HORIZON_CAB = 330.0
SEATS = {   # polygons of seat backs in the cabin painting, near rows have larger floor y
 'R1': ([(1700, 1080), (1703, 620), (1715, 560), (1745, 520), (1800, 500), (1900, 493), (1920, 495), (1920, 1080)], 1040),
 'R2': ([(1455, 1080), (1458, 560), (1475, 470), (1515, 432), (1600, 418), (1800, 418), (1880, 428), (1920, 440), (1920, 1080)], 708),
 'L2': ([(0, 1080), (0, 432), (60, 418), (200, 412), (300, 416), (380, 428), (440, 452), (470, 500), (485, 600), (495, 1080)], 708),
 'R3': ([(1262, 1080), (1265, 500), (1282, 425), (1318, 393), (1400, 381), (1490, 383), (1540, 400), (1560, 1080)], 553),
 'L3': ([(300, 1080), (300, 400), (350, 386), (500, 381), (580, 389), (620, 410), (637, 455), (645, 1080)], 553),
 'R4': ([(1170, 1080), (1172, 420), (1190, 385), (1230, 370), (1290, 370), (1310, 1080)], 502),
 'L4': ([(540, 1080), (545, 395), (570, 375), (650, 368), (720, 375), (745, 400), (750, 1080)], 502),
}
# passengers: (seat, x, y, r, kind, tilt)
PAX2 = [('far', 790, 352, 22, 'pax1', 0.2), ('far', 1085, 350, 22, 'pax2', -0.1), ('far', 860, 345, 16, 'pax0', 0.0), ('far', 1030, 344, 16, 'pax3', 0.3),
        ('L4', 615, 352, 36, 'pax3', 0.25), ('R4', 1240, 350, 36, 'pax1', -0.2),
        ('L3', 420, 362, 50, 'pax0', 0.0), ('L3', 560, 368, 46, 'pax2', 0.35), ('R3', 1345, 362, 48, 'pax2', -0.3),
        ('L2', 150, 392, 62, 'pax2', -0.25), ('L2', 340, 400, 58, 'pax1', 0.1), ('R2', 1560, 400, 60, 'pax3', 0.0), ('R2', 1760, 398, 62, 'pax0', 0.3)]
ORDER = [('far', None), ('L4', 'R4'), ('L3', 'R3'), ('L2', 'R2')]

def floor_h(fy, hor=HORIZON_CAB, k=1.1): return (fy-hor)*k   # standing height in px for feet at fy

def cabin2(ctx, s, lit=0.0, clap=0.0, you=True, look=0.0, maya=None, bells=None):
    """maya: None or (x, feet_y, mode, face) with mode 'back' (walking away) or 'side'"""
    def people(seats):
        ctx.save(); bg_space(ctx)
        for i, (st, x, y, r, kind, tilt) in enumerate(PAX2):
            if st not in seats: continue
            bob = math.sin(s.T*1.3+i)*r*0.02 + (math.sin(s.T*14+i*1.7)*r*0.10 if clap else 0)
            if st == 'far': ctx.save(); ctx.rectangle(0, 0, W, y+r*0.45); ctx.clip()
            head_back(ctx, x, y+bob, r, kind, s.T, tilt=tilt*(1-0.7*min(1, lit+clap)), light=(1.0, 0.80, 0.55, 0.35+0.4*lit))
            if clap > 0:
                ph = math.sin(s.T*16+i*2.3)
                for sx in (-1, 1):
                    hx = x+sx*r*(0.7+0.4*max(0, ph)); hy = y-r*1.9
                    stroke_path(ctx, [(x+sx*r*1.2, y+r*1.4), (x+sx*r*1.35, y-r*0.2), (hx, hy)], max(4, r*0.26), INK); ctx.arc(hx, hy, max(3, r*0.2), 0, 2*math.pi); fill(ctx, INK)
            if st == 'far': ctx.restore()
        if bells:
            for (bx, by, br) in bells: call_bell(ctx, bx, by, br, False)
        ctx.restore()
    def draw_maya(fy_max):
        if not maya: return False
        x, fy, mode, face = maya
        if fy > fy_max: return False
        ctx.save(); bg_space(ctx); h = floor_h(fy)
        shadow(ctx, x, fy, h*0.16, h*0.035, 0.5)
        if mode == 'back': back_fig(ctx, x, fy, h/446, s.T, 'maya', walk=1.0)
        else: ink_fig(ctx, x, fy, h/470, pose(s.T*5.4 if mode == 'walk' else 0, 0.5 if mode == 'walk' else 0, t=s.T), face, 'maya', wind=0, rim=(1.0, 0.80, 0.55, 0.7))
        ctx.restore(); return True
    drawn = False
    for a, b in ORDER:
        fy = SEATS[a][1] if a in SEATS else 470
        if not drawn: drawn = draw_maya(fy)
        people((a, b) if b else (a,))
        polys = [SEATS[k][0] for k in (a, b) if k in SEATS]
        if polys: bg_over(ctx, *polys)
    if not drawn: drawn = draw_maya(1000)
    if you:   # you sit in the nearest right seat, leaning a little into the aisle
        ctx.save(); bg_space(ctx)
        head_back(ctx, 1795, 478+math.sin(s.T*1.1)*2, 94, 'you', s.T, tilt=-0.10+look, light=(0.70, 0.82, 1.0, 0.9))
        glow(ctx, 1760, 400, 200, (1, 0.75, 0.4), 0.06)
        ctx.restore()
        bg_over(ctx, SEATS['R1'][0])
    if not drawn: draw_maya(5000)

def sc_cabin_night(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.03, 1.10, cx=W*0.62, cy=H*0.42, sh=0.8); bgimg(ctx, 'cabin', bright=0.92)
    on = (s.lt % 1.2) < 0.6 and s.lt > s.at(0.55)
    ctx.save(); bg_space(ctx); call_bell(ctx, 965, 300, 0.7, on); ctx.restore()
    cabin2(ctx, s)
    dust(ctx, s.T, 40, a=0.25)
    ctx.restore()
    bigword(ctx, 'Seat 23C', 330, 880, 70, c('cream'), s.lt, s.at(0.03), box=(0.04, 0.05, 0.14, 0.7))
    bigword(ctx, '2 hours in', 330, 980, 52, c('hivis'), s.lt, s.at(0.22))

def sc_cabin_rush(ctx, s):
    lit = ease(prog(s.lt, s.at(0.55), s.at(0.6)))
    k = prog(s.lt, 0.0, s.at(0.5))
    ctx.save(); cam_push(ctx, s, 1.06, 1.12, cx=W*0.55, cy=H*0.45, sh=1.6); bgimg(ctx, 'cabin', bright=0.92+0.35*lit)
    maya = None
    if k < 1:   # she hurries away down the aisle: feet move from near the camera to the far rows
        fy = 1120-560*ease(k); maya = (1010-70*ease(k), fy, 'back', 1)
    cabin2(ctx, s, lit, look=-0.15*ease(k), maya=maya)
    ctx.restore()
    if lit > 0: ctx.set_source_rgba(1, 1, 0.95, 0.25*(1-prog(s.lt, s.at(0.6), s.at(0.75)))); ctx.paint()
    bigword(ctx, 'Too fast', 360, 900, 80, c('hivis'), s.lt, s.at(0.18), box=(0.04, 0.05, 0.14, 0.7))

def sc_cabin_announce(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.16, 1.30, cy=H*0.40, sh=0.8); bgimg(ctx, 'cabin', bright=1.25)
    cabin2(ctx, s, 1.0, you=False); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
    speaker_icon(ctx, 960, 260, 1.2, s.T)
    quote(ctx, '"If there is a pilot on board, please press your call button now."', 960, 600, 64, ease(prog(s.lt, 0.15, 0.5)), maxw=1250)

def sc_cabin_nobody(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, cy=H*0.45, sh=0.6); bgimg(ctx, 'cabin', bright=1.2)
    cabin2(ctx, s, 1.0)
    ctx.restore()
    n = int(180*ease(s.pr(0.2, 0.5)))
    if s.lt > s.at(0.2):
        ltext(ctx, f'{n}', 1450, 330, 160, c('cream'), 'c'); ltext(ctx, 'people', 1450, 400, 52, c('cream'), 'c')
    if s.lt > s.at(0.62):
        bigword(ctx, '0 pilots', 1450, 560, 110, c('red'), s.lt, s.at(0.62), box=(0.97, 0.96, 0.93, 0.95))

def sc_cabin_look(ctx, s):
    # she walks up the aisle, stops at your row and turns to you
    k = ease(s.pr(0.0, 0.5)); look = ease(s.pr(0.55, 0.75))
    ctx.save(); cam_push(ctx, s, 1.05, 1.22, cx=W*0.78, cy=H*0.45, sh=0.6); bgimg(ctx, 'cabin', bright=1.1)
    fy = 560+440*k
    cabin2(ctx, s, 0.6, look=-0.35*look, maya=(930+190*k, fy, 'walk' if k < 0.98 else 'side', 1))
    ctx.restore()
    if look > 0: glow(ctx, 1500, 520, 420, (1, 0.9, 0.7), 0.10*look)

def sc_applause(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.08, cy=H*0.45, sh=0.6); bgimg(ctx, 'cabin', bright=1.25)
    cabin2(ctx, s, 1.0, clap=1.0 if s.lt > s.at(0.15) else 0, you=False); ctx.restore()
    glow(ctx, 960, 300, 600, (1, 0.9, 0.7), 0.12)

# ---------------- galley ----------------
HORIZON_GAL = 230.0
GAL_RIM = (1.0, 0.76, 0.45, 0.75)
def gal_h(fy): return (fy-HORIZON_GAL)*1.094

def sc_galley_walk(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.04, 1.10, sh=0.8, pan=(-30, 0)); bgimg(ctx, 'galley', bright=0.9)
    ctx.save(); bg_space(ctx)
    km = ease(prog(s.lt, 0, s.dur*0.85)); ky = ease(prog(s.lt, 0.3, s.dur*0.9))
    for (x, fy, kind, walk) in sorted([(860-40*km, 1180-250*km, 'maya', 1.0 if km < 1 else 0), (1150-30*ky, 1320-300*ky, 'you', 1.0 if ky < 1 else 0)], key=lambda q: q[1]):
        h = gal_h(fy); shadow(ctx, x, fy, h*0.15, h*0.03, 0.55)
        back_fig(ctx, x, fy, h/446, s.T+(0 if kind == 'maya' else 0.4), kind, walk=walk)
    ctx.restore(); ctx.restore()
    for i, w_ in enumerate(['awake', 'close', "didn't scream"]):
        bigword(ctx, w_, 1560, 300+i*120, 66, c('cream'), s.lt, s.at(0.12+i*0.13), box=(0.04, 0.05, 0.14, 0.7))

def sc_galley_door(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.15, cx=W*0.5, cy=H*0.45, sh=0.6); bgimg(ctx, 'galley', bright=0.9)
    ctx.save(); bg_space(ctx)
    blink = (s.T % 1.0) < 0.5; glow(ctx, 1175, 115, 80, (1, 0.1, 0.1), 0.35 if blink else 0.12)
    for x, fy, kind, face in ((1160, 975, 'maya', -1), (760, 1000, 'you', 1)):
        h = gal_h(fy); shadow(ctx, x, fy, h*0.17, h*0.03, 0.55)
        ink_fig(ctx, x, fy, h/470, pose(0, 0, t=s.T+(1 if kind == 'you' else 0)), face, kind, wind=0 if kind == 'maya' else 0.04, rim=GAL_RIM)
    ctx.restore(); ctx.restore()
    bigword(ctx, 'Her name is Maya', 1500, 180, 54, c('cream'), s.lt, s.at(0.0), box=(0.04, 0.05, 0.14, 0.7))

# ---------------- cockpit (wider painting with both seats in view) ----------------
BG_ALIAS.update({'cockpit': 'cockpitwide', 'cockpitfog': 'cockpitfogwide'})
CK_SEAT_L = [(265, 560), (262, 420), (285, 395), (330, 385), (470, 385), (515, 395), (530, 420), (530, 530), (560, 545), (600, 620), (615, 1080), (205, 1080), (210, 640), (240, 555)]
CK_SEAT_R = [(1920-x, y) for x, y in CK_SEAT_L]
CK_LIGHT = (1.0, 0.75, 0.45, 0.85)
def ck_mask(ctx): bg_over(ctx, CK_SEAT_L, CK_SEAT_R)

def you_cockpit(ctx, t, x=None, y=None, r=60, look=0.0):
    dy = 0 if y is None else (y-CAPT_POS[1])*0.8
    ctx.save(); bg_space(ctx)
    head_back(ctx, 462, 352+dy+math.sin(t*1.1)*1.5, 74, 'you', t, tilt=0.06+look, light=CK_LIGHT)
    ctx.restore(); ck_mask(ctx)

SHIRT = (0.66, 0.68, 0.74, 1)
def slumped_pilot(ctx, x, y, r, side, t, k=1.0):
    """pilot slumped sideways toward the centre console, seen from behind: shoulder base (x, y),
    side=+1 slumps to the right. k=0 upright, 1 fully slumped."""
    ctx.save()
    # shoulders / torso in a white shirt (level, shifted a little toward the slump)
    ctx.translate(x+side*r*0.5*k, y); ctx.rotate(side*0.25*k)
    ctx.move_to(-r*2.2, r*2.6); ctx.curve_to(-r*2.1, r*0.9, -r*1.2, r*0.2, 0, r*0.2); ctx.curve_to(r*1.2, r*0.2, r*2.1, r*0.9, r*2.2, r*2.6)
    ctx.line_to(r*2.2, r*6); ctx.line_to(-r*2.2, r*6); ctx.close_path(); fill(ctx, SHIRT)
    ctx.move_to(-r*2.2, r*2.6); ctx.curve_to(-r*2.1, r*0.9, -r*1.2, r*0.2, 0, r*0.2); ctx.curve_to(r*1.2, r*0.2, r*2.1, r*0.9, r*2.2, r*2.6)
    ctx.set_line_width(3); ctx.set_source_rgba(*CK_LIGHT); ctx.stroke()
    for sx in (-1, 1):   # epaulettes
        ctx.save(); ctx.translate(sx*r*1.5, r*0.75); ctx.rotate(sx*0.45); ctx.rectangle(-r*0.34, -r*0.1, r*0.68, r*0.2); fill(ctx, (0.05, 0.05, 0.08, 1))
        for i in range(4): ctx.rectangle(-r*0.2+i*r*0.11, -r*0.08, r*0.045, r*0.16); fill(ctx, AMBER)
        ctx.restore()
    # limp arm hanging over the armrest on the slump side
    ctx.move_to(side*r*2.0, r*1.6); ctx.curve_to(side*r*2.5, r*3.0, side*r*2.6, r*4.2, side*r*2.4, r*5.4)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(r*0.62); ctx.set_source_rgba(*SHIRT); ctx.stroke()
    ctx.restore()
    # head lolled over toward the slump side
    hx = x+side*r*1.25*k; hy = y-r*0.55+r*0.45*k
    head_back(ctx, hx, hy+math.sin(t*0.6)*1.0, r*0.92, 'pilot', t, tilt=side*1.0*k, light=CK_LIGHT, shoulders=False)

def fo_slumped(ctx, t):
    ctx.save(); bg_space(ctx)
    slumped_pilot(ctx, 1920-470, 470, 72, -1, t)
    ctx.restore(); ck_mask(ctx)

def pilots_seated(ctx, t, captain=True, fo=True, pull=0.0):
    ctx.save(); bg_space(ctx)
    if fo: slumped_pilot(ctx, 1920-470, 470, 72, -1, t)
    if captain: slumped_pilot(ctx, 470-120*ease(pull), 470+150*ease(pull), 72, 1, t)
    ctx.restore(); ck_mask(ctx)

def sc_coffee_unused(ctx, s): pass

def maya_standing_back(ctx, x, y, r, t, cup=None, light=(0.55, 0.72, 1.0, 0.75)):
    """Maya standing just behind the seats, seen from behind: torso runs off the bottom, one arm reaching to cup."""
    body = (0.10, 0.14, 0.26, 1)
    ctx.save(); ctx.translate(x, y)
    def sil():
        ctx.move_to(0, r*1.1); ctx.curve_to(-r*1.2, r*1.1, -r*2.1, r*1.6, -r*2.15, r*3.2); ctx.curve_to(-r*2.2, r*5, -r*2.0, r*7, -r*1.9, r*11)
        ctx.line_to(r*1.9, r*11); ctx.curve_to(r*2.0, r*7, r*2.2, r*5, r*2.15, r*3.2); ctx.curve_to(r*2.1, r*1.6, r*1.2, r*1.1, 0, r*1.1); ctx.close_path()
    sil(); fill(ctx, body)
    ctx.move_to(0, r*1.1); ctx.curve_to(-r*1.2, r*1.1, -r*2.1, r*1.6, -r*2.15, r*3.2); ctx.curve_to(-r*2.2, r*5, -r*2.0, r*7, -r*1.9, r*11)
    ctx.set_line_width(3); ctx.set_source_rgba(*light); ctx.stroke()
    ctx.restore()
    if cup:
        sx, sy = x-r*1.7, y+r*2.0
        ctx.move_to(sx, sy); ctx.curve_to(sx-40, sy+120, cup[0]+70, cup[1]+80, cup[0]+30, cup[1]+20)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(r*0.5); ctx.set_source_rgba(*body); ctx.stroke()
        ctx.arc(cup[0]+30, cup[1]+18, r*0.22, 0, 2*math.pi); fill(ctx, (0.80, 0.62, 0.50, 1))   # hand
    head_back(ctx, x, y, r, 'maya', t, tilt=-0.12, light=light, shoulders=False)

def sc_coffee(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, cy=H*0.5, sh=0.4); bgimg(ctx, 'cockpit', bright=0.85)
    fo_slumped(ctx, s.T); you_cockpit(ctx, s.T)
    k = s.ep(0.0, 0.3); x = 2150-950*k
    ctx.save(); bg_space(ctx)
    cup = (x-250, 590) if s.lt > s.at(0.1) else None
    maya_standing_back(ctx, x, 235+math.sin(s.T*1.2)*2, 78, s.T, cup)
    if cup: coffee(ctx, cup[0], cup[1], 0.9*s.ep(0.1, 0.3), s.T)
    ctx.restore(); ctx.restore()
    bigword(ctx, 'nobody drinks it', 640, 160, 64, c('cream'), s.lt, s.at(0.35), box=(0.04, 0.05, 0.14, 0.75))

# ---------------- side view (captain's seat in profile) ----------------
SIDE_ARM = [(640, 572), (700, 565), (1080, 567), (1092, 585), (1088, 618), (1070, 628), (700, 640), (640, 640)]
SIDE_FLOOR = 960
def side_cockpit_bg(ctx, s, bright=0.85, fogged=False):
    bgimg(ctx, 'cockpitsidefog' if fogged else 'cockpitside', bright=bright)

def kneel_pose(t, reach=1.0):
    """kneeling on the back knee, leaning forward, arms reaching forward-down (faces +x)"""
    b = math.sin(t*2.0)*1.5
    hip = (0, -128)
    legN = dict(hip=hip, knee=(78, -150), ankle=(84, -12), toe=(118, -10), heel=(72, -12), rot=0)
    legF = dict(hip=hip, knee=(22, -12), ankle=(-82, -10), toe=(-104, -6), heel=(-74, -10), rot=0)
    neck = (52, -296+b); head = (70, -334+b); sh = (neck[0], neck[1]+22)
    el = (sh[0]+40+20*reach, sh[1]+70); wr = (el[0]+70*reach+20, el[1]+50)
    arm = dict(sh=sh, el=el, wr=wr, hand=wr, ang=1.0)
    armF = dict(sh=sh, el=(el[0]-10, el[1]+5), wr=(wr[0]-20, wr[1]+10), hand=(wr[0]-20, wr[1]+10), ang=1.0)
    return dict(legN=legN, legF=legF, armN=arm, armF=armF, neck=neck, head=head, hip=hip, bob=0, lean=0, walk=0, t=t, phase=0)

def captain_floor(ctx, s, k, grab, t):
    side_cockpit_bg(ctx, s, 0.9)
    sc_ = 2.15
    ctx.save(); bg_space(ctx)
    # you kneel beside him (faces left), behind him from the camera's view
    kx = 1700
    shadow(ctx, kx-40, SIDE_FLOOR+18, 190, 20, 0.5)
    Py = kneel_pose(t, 0.6+0.4*k)
    ink_fig(ctx, kx, SIDE_FLOOR+14, 2.0, Py, -1, 'you', wind=0.0, rim=(0.6, 0.75, 1.0, 0.8))
    # captain: slumped in the seat, then lowered to the floor, back against the seat cushion (faces right)
    P = seated(t, slump=0.35+0.3*k, breathe=0.3)
    if k > 0:
        hp = P['hip']; e = ease(k)
        for key in ('legN', 'legF'):
            L = dict(P[key]); kn = L['knee']; an = L['ankle']
            L['knee'] = (kn[0]+30*e, kn[1]-40*e); L['ankle'] = (an[0]+120*e, an[1]-100*e)
            L['toe'] = (L['ankle'][0]+30, L['ankle'][1]-20*e); L['heel'] = (L['ankle'][0]-8, L['ankle'][1]); P[key] = L
    cx_ = 800+470*ease(k); cy_ = SIDE_FLOOR+int(120*sc_*ease(k))
    sh = P['armN']['sh']
    reach = (sh[0]+110+60*grab, sh[1]-30-120*grab)
    P['armN'] = dict(P['armN']); P['armN'].update(el=(sh[0]+70, sh[1]+20-50*grab), wr=reach, hand=reach)
    shadow(ctx, cx_+120, SIDE_FLOOR+16, 300, 24, 0.5*ease(k))
    ink_fig(ctx, cx_, cy_, sc_, P, 1, 'pilot', wind=0, rim=CK_LIGHT)
    ctx.restore()
    if k < 0.35: bg_over(ctx, SIDE_ARM)

def sc_captain_dont(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.10, cx=W*0.6, cy=H*0.62, sh=1.0)
    captain_floor(ctx, s, s.ep(0.10, 0.40), s.ep(0.45, 0.55)*(1-s.ep(0.93, 1.0)), s.T)
    ctx.restore()
    if s.lt > s.at(0.78):
        ctx.set_source_rgba(0, 0, 0, 0.45*s.ep(0.78, 0.84)); ctx.paint()
    bigword(ctx, '"Don\'t."', 1300, 200, 150, c('cream'), s.lt, s.at(0.80))

def sc_hands_knees(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, cx=W*0.5, cy=H*0.55, sh=0.8)
    side_cockpit_bg(ctx, s, 0.9, fogged=True)
    ctx.save(); bg_space(ctx)
    k = s.ep(0.15, 0.35)
    P = seated(s.T, breathe=0.3)
    up = (-0.9, -0.3)
    P['armN'] = dict(P['armN']); sh = P['armN']['sh']
    kn = P['legN']['knee']
    wr = ((kn[0]-10)*k+(sh[0]+150)*(1-k), (kn[1]-10)*k+(sh[1]-80)*(1-k))
    el = (sh[0]+(60 if k > 0.5 else 110), sh[1]+(70 if k > 0.5 else -20))
    P['armN'].update(el=el, wr=wr, hand=wr); P['armF'] = P['armN']
    ink_fig(ctx, 800, SIDE_FLOOR, 2.2, P, 1, 'you', wind=0.02, rim=(0.75, 0.8, 0.9, 0.8))
    ctx.restore(); bg_over(ctx, SIDE_ARM)
    ctx.restore()
    callout(ctx, '200', s.lt, s.at(0.62), t1=s.at(0.8), size=200, y=230)
    callout(ctx, '100', s.lt, s.at(0.82), size=200, y=230)

# ---------------- tower: training captain seated in the controller's chair, seen from behind ----------------
TOWER_CHAIR = [(880, 1000), (858, 800), (880, 650), (905, 595), (945, 565), (1100, 550), (1185, 548), (1197, 570), (1180, 700), (1170, 850), (1160, 960), (1120, 1000)]
TOWER_LIGHT = (0.5, 1.0, 0.65, 0.75)
def headset_back(ctx, x, y, r, tilt=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt)
    ctx.arc(0, -r*0.05, r*1.08, math.pi*1.08, math.pi*1.92); ctx.set_line_width(r*0.16); ctx.set_source_rgba(0.08, 0.08, 0.1, 1); ctx.stroke()
    ctx.arc(0, -r*0.05, r*1.08, math.pi*1.25, math.pi*1.55); ctx.set_line_width(2.5); ctx.set_source_rgba(*TOWER_LIGHT); ctx.stroke()
    for sx in (-1, 1):
        ellipse(ctx, sx*r*1.02, r*0.12, r*0.24, r*0.36); fill(ctx, (0.07, 0.07, 0.09, 1))
    ctx.move_to(r*1.15, r*0.3); ctx.curve_to(r*1.35, r*0.55, r*1.2, r*0.8, r*0.95, r*0.85); ctx.set_line_width(r*0.07); ctx.set_source_rgba(0.1, 0.1, 0.12, 1); ctx.stroke()
    ctx.restore()

def sc_tower_captain(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.08, 1.0, cx=W*0.5, cy=H*0.5, sh=0.4); bgimg(ctx, 'tower', bright=0.8)
    ctx.save(); bg_space(ctx)
    talk = 0.04*math.sin(s.T*2.2)*(1 if s.lt > s.at(0.55) else 0.3)
    hx, hy = 1042, 468+math.sin(s.T*0.9)*1.5
    glow(ctx, 1000, 380, 260, (0.3, 0.9, 0.5), 0.10)
    head_back(ctx, hx, hy, 66, 'pax0', s.T, tilt=-0.10+talk, light=TOWER_LIGHT)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.10+talk)
    ctx.new_path(); ctx.arc(0, -66*0.15, 66*1.03, math.pi*1.02, math.pi*1.98); ctx.close_path(); fill(ctx, (0.20, 0.20, 0.22, 1))   # dark hair
    ctx.restore()
    headset_back(ctx, hx, hy, 66, -0.10+talk)
    ctx.restore(); bg_over(ctx, TOWER_CHAIR)
    ctx.restore()
    waveform(ctx, 200, 960, 700, 100, s.T, 0.6, (0.4, 1, 0.6, 0.8))
    if s.lt > s.at(0.72): quote(ctx, '"Good. We\'re going to do this together."', 760, 300, 56, s.ep(0.72, 0.8), maxw=1000)
    else: bigword(ctx, 'training captain', 760, 300, 60, c('cream'), s.lt, s.at(0.08), box=(0.04, 0.05, 0.14, 0.8))

# ---------------- runway: you and a captain side by side, true scale on the threshold stripes ----------------
RW_HOR = 470.0
def rw_fig(ctx, x, fy, P, face, kind, rim):
    sc_ = (fy-RW_HOR)*0.4/460
    # wet-tarmac reflection: mirrored, faded
    ctx.push_group(); ctx.translate(0, 2*fy); ctx.scale(1, -1); ink_fig(ctx, x, fy, sc_, P, face, kind, wind=0.05, rim=None); m = ctx.pop_group()
    g = cairo.LinearGradient(0, fy, 0, fy+120*sc_*4); g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.save(); ctx.set_source(m); ctx.mask(g); ctx.restore()
    shadow(ctx, x, fy+2, 70*sc_*2, 10*sc_*2, 0.55)
    ink_fig(ctx, x, fy, sc_, P, face, kind, wind=0.05, rim=rim)
    return sc_

def sc_same_level(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.05, cy=H*0.85, sh=0.3); bgimg(ctx, 'fogrunway', z=1.5, cx=0.5, cy=0.78, bright=0.55)
    ctx.save(); bg_space(ctx)
    rim = (0.85, 0.88, 0.95, 0.7)
    fy = 1010
    sc_ = rw_fig(ctx, 880, fy, pose(0, 0, t=s.T), 1, 'you', rim)
    rw_fig(ctx, 1045, fy+4, pose(0, 0, t=s.T+0.7), -1, 'pilot', rim)
    k = s.ep(0.55, 0.7)
    hy = fy-470*sc_
    if k > 0:
        ctx.move_to(820, hy); ctx.line_to(820+290*k, hy); ctx.set_line_width(4); ctx.set_dash([12, 9]); ctx.set_source_rgba(1, 0.6, 0.2, 1); ctx.stroke(); ctx.set_dash([])
    ctx.restore(); ctx.restore()
    fog(ctx, 0.22, t=s.T)
    bigword(ctx, 'same level', 960, 330, 80, c('hivis'), s.lt, s.at(0.72), box=(0.04, 0.05, 0.14, 0.75))
