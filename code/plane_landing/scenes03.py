# Scenes for ep03 (exec'd inside ep03.py, so all helpers are in scope).

PAX = [  # cabin passenger heads seen from behind: x, y, r, kind, clip_y (seat-back top)
    (210, 455, 50, 'pax1', 560), (470, 415, 33, 'pax2', 470), (640, 385, 22, 'pax3', 420), (735, 365, 15, 'pax0', 392),
    (1700, 455, 50, 'pax2', 560), (1440, 415, 33, 'pax0', 470), (1270, 385, 22, 'pax1', 420), (1170, 365, 15, 'pax3', 392),
    (820, 352, 11, 'pax1', 372), (1090, 352, 11, 'pax2', 372)]

def cabin_pax(ctx, t, lit=0.0, clap=0.0, skip=()):
    for i, (x, y, r, kind, cy) in enumerate(PAX):
        if i in skip: continue
        bob = math.sin(t*1.3+i)*1.5 + (math.sin(t*14+i*1.7)*r*0.12 if clap else 0)
        ctx.save(); ctx.rectangle(0, 0, W, cy); ctx.clip()
        head_back(ctx, x, y+bob, r, kind, t, tilt=math.sin(i)*0.15, light=(0.55, 0.7, 1.0, 0.5+0.3*lit)); ctx.restore()
        if clap > 0:   # raised arms clapping
            ph = math.sin(t*16+i*2.3)
            for sx in (-1, 1):
                hx = x+sx*r*(0.9+0.5*max(0, ph)); hy = y-r*1.6
                stroke_path(ctx, [(x+sx*r*1.3, y+r*1.6), (x+sx*r*1.4, y), (hx, hy)], max(4, r*0.28), INK); ctx.arc(hx, hy, max(3, r*0.2), 0, 2*math.pi); fill(ctx, INK)

def you_seated_back(ctx, t, x=1480, y=640, r=78, look=0.0):
    head_back(ctx, x, y, r, 'you', t, tilt=look)

def call_bell(ctx, x, y, s_, on):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    if on: glow(ctx, 0, 0, 70, (1, 0.6, 0.2), 0.6)
    rrect(ctx, -26, -26, 52, 52, 10); fill(ctx, (0.12, 0.13, 0.16, 1))
    ctx.arc(0, -2, 14, math.pi, 0); ctx.line_to(16, 10); ctx.line_to(-16, 10); ctx.close_path(); fill(ctx, (1, 0.75, 0.3, 1) if on else (0.4, 0.4, 0.45, 1))
    ctx.restore()

def back_fig(ctx, x, y, s_, t, kind='maya', walk=0.0):
    """Standing figure seen from behind, walking away (legs alternate)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    ph = math.sin(t*9)*walk; bob = abs(math.cos(t*9))*6*walk
    ctx.translate(0, -bob)
    for sx, k in ((-1, ph), (1, -ph)):
        stroke_path(ctx, [(sx*14, -215), (sx*16, -110+k*14), (sx*16, -8+k*20)], 14, INK)
    if kind == 'maya':
        ctx.move_to(-30, -240); ctx.line_to(30, -240); ctx.line_to(38, -150); ctx.line_to(-38, -150); ctx.close_path(); fill(ctx, (0.10, 0.14, 0.26, 1))
    taper(ctx, (0, -370), (0, -215), 30, 22); fill(ctx, INK)
    for sx in (-1, 1):
        stroke_path(ctx, [(sx*20, -355), (sx*34, -285-sx*ph*10), (sx*38, -215-sx*ph*14)], 11, INK)
    head_back(ctx, 0, -415, 31, kind, t)
    ctx.restore()

def sc_cabin_night(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.04, 1.12, cy=H*0.45, sh=0.8); bgimg(ctx, 'cabin', bright=0.92)
    cabin_pax(ctx, s.T)
    on = (s.lt % 1.2) < 0.6 and s.lt > s.at(0.55)
    call_bell(ctx, 965, 300, 0.7, on)
    dust(ctx, s.T, 40, a=0.25)
    ctx.restore()
    you_seated_back(ctx, s.T, 1500, 700, 95)
    bigword(ctx, 'Seat 23C', 330, 880, 70, c('cream'), s.lt, s.at(0.03), box=(0.04, 0.05, 0.14, 0.7))
    bigword(ctx, '2 hours in', 330, 980, 52, c('hivis'), s.lt, s.at(0.22))

def sc_cabin_rush(ctx, s):
    lit = ease(prog(s.lt, s.at(0.55), s.at(0.6)))
    ctx.save(); cam_push(ctx, s, 1.10, 1.16, cy=H*0.45, sh=1.6); bgimg(ctx, 'cabin', bright=0.92+0.35*lit)
    cabin_pax(ctx, s.T, lit)
    # Maya hurries away down the aisle (gets smaller)
    k = prog(s.lt, 0.0, s.at(0.5))
    if k < 1:
        x = 940; y = 1180-560*ease(k); sc_ = 1.6-1.25*ease(k)
        back_fig(ctx, x, y, sc_, s.T, 'maya', walk=1.0)
    ctx.restore()
    if lit > 0: ctx.set_source_rgba(1, 1, 0.95, 0.25*(1-prog(s.lt, s.at(0.6), s.at(0.75)))); ctx.paint()
    you_seated_back(ctx, s.T, 1500, 700, 95, look=-0.12*ease(k))
    bigword(ctx, 'Too fast', 360, 900, 80, c('hivis'), s.lt, s.at(0.18), box=(0.04, 0.05, 0.14, 0.7))

def speaker_icon(ctx, x, y, s_, t, col=(1, 1, 1, 1)):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    ctx.move_to(-40, -18); ctx.line_to(-15, -18); ctx.line_to(15, -45); ctx.line_to(15, 45); ctx.line_to(-15, 18); ctx.line_to(-40, 18); ctx.close_path(); fill(ctx, col)
    for i in range(3):
        a = 0.4+0.6*max(0, math.sin(t*6-i))
        ctx.arc(20, 0, 30+i*22, -0.7, 0.7); ctx.set_line_width(7); ctx.set_source_rgba(col[0], col[1], col[2], a); ctx.stroke()
    ctx.restore()

def sc_cabin_announce(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.16, 1.30, cy=H*0.40, sh=0.8); bgimg(ctx, 'cabin', bright=1.25)
    cabin_pax(ctx, s.T, 1.0); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()
    speaker_icon(ctx, 960, 260, 1.2, s.T)
    quote(ctx, '"If there is a pilot on board, please press your call button now."', 960, 600, 64, ease(prog(s.lt, 0.15, 0.5)), maxw=1250)

def sc_cabin_nobody(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, cy=H*0.45, sh=0.6); bgimg(ctx, 'cabin', bright=1.2)
    cabin_pax(ctx, s.T, 1.0)
    for i, (x, y, r, kind, cy) in enumerate(PAX[:8]):   # unlit call buttons above each row
        call_bell(ctx, x, cy-r*3.2, r/60, False)
    ctx.restore()
    n = int(180*ease(s.pr(0.2, 0.5)))
    if s.lt > s.at(0.2):
        ltext(ctx, f'{n}', 1450, 330, 160, c('cream'), 'c'); ltext(ctx, 'people', 1450, 400, 52, c('cream'), 'c')
    if s.lt > s.at(0.62):
        bigword(ctx, '0 pilots', 1450, 560, 110, c('red'), s.lt, s.at(0.62), box=(0.97, 0.96, 0.93, 0.95))

def sc_cabin_look(ctx, s):
    # side close-up: Maya standing in the aisle, you seated, she turns to you
    ctx.save(); cam_push(ctx, s, 1.0, 1.14, cx=W*0.5, cy=H*0.55, sh=0.6)
    bgimg(ctx, 'cabin', z=1.9, cx=0.30, cy=0.52, bright=0.85)
    ctx.set_source_rgba(0.02, 0.03, 0.08, 0.45); ctx.paint()
    # seat block
    rrect(ctx, 260, 560, 360, 520, 60); fill(ctx, (0.13, 0.16, 0.25, 1)); rrect(ctx, 560, 780, 300, 90, 30); fill(ctx, (0.16, 0.19, 0.28, 1))
    rrect(ctx, 300, 600, 40, 420, 18); fill(ctx, (0.18, 0.22, 0.32, 1))
    look = ease(s.pr(0.55, 0.75))
    P = seated(s.T); ink_fig(ctx, 520, 1000, 1.35, P, 1, 'you', wind=0.2)
    x, ph, run = walking(s.lt, 1750, 1180, s.at(0.0), s.at(0.5))
    ink_fig(ctx, x, 1010, 1.45, pose(ph, run, t=s.T), -1, 'maya', wind=0)
    ctx.restore()
    if look > 0.5:
        for sx in (-1,):  # "look" beat: soft spotlight
            glow(ctx, 640, 520, 420, (1, 0.9, 0.7), 0.10*look)

def sc_ext_cruise(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.06, 1.16, cx=W*0.78, cy=H*0.34, sh=0.4, pan=(-30, 0))
    bgimg(ctx, 'exterior')
    # blinking nav/strobe on the painted plane
    if (s.T % 1.1) < 0.08: glow(ctx, 1640, 352, 60, (1, 1, 1), 0.9)
    if (s.T % 1.4) < 0.5: glow(ctx, 1700, 352, 22, (1, 0.2, 0.2), 0.7)
    ctx.restore()
    bigword(ctx, 'Both pilots: down', 560, 760, 84, c('cream'), s.lt, s.at(0.02), box=(0.04, 0.05, 0.14, 0.75))
    bigword(ctx, 'Plane: still flying', 560, 880, 84, c('hivis'), s.lt, s.at(0.16), box=(0.04, 0.05, 0.14, 0.75))

def sc_ext_question(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.16, 1.0, cx=W*0.8, cy=H*0.34, sh=0.4); bgimg(ctx, 'exterior'); ctx.restore()
    ctx.set_source_rgba(0.02, 0.03, 0.08, 0.35*s.ep(0.3, 0.6)); ctx.paint()
    a = 37000*(1-ease(s.pr(0.55, 0.95)))
    if s.lt > s.at(0.40):
        altimeter(ctx, 960, 470, 190, a, s.lt)
        ltext(ctx, fmt_alt(a), 960, 780, 96, c('hivis'), 'c')
    if s.lt > s.at(0.92):
        bigword(ctx, '0 ft?', 960, 900, 80, c('cream'), s.lt, s.at(0.92))

def sc_title_card(ctx, s):
    bgimg(ctx, 'exterior', z=1.25, cx=0.75, cy=0.40, bright=0.55)
    p = back(prog(s.lt, 0.1, 0.5)); ctx.save(); ctx.translate(W/2, H/2); ctx.scale(p, p)
    text_paper(ctx, 'Could you land it?', 0, -40, 150, c('cream'))
    text(ctx, 'zero experience  ·  180 people  ·  one night', 0, 90, 46, c('hivis'))
    ctx.restore()

def sc_galley_walk(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.04, 1.10, sh=0.8, pan=(-40, 0)); bgimg(ctx, 'galley', bright=0.9)
    ctx.restore()
    xm, phm, rm = walking(s.lt, 300, 1180, 0, s.dur*0.8)
    ink_fig(ctx, xm, 1040, 1.6, pose(phm, rm, t=s.T), 1, 'maya', wind=0)
    xy, phy, ry = walking(s.lt, 80, 880, 0.2, s.dur*0.85)
    ink_fig(ctx, xy, 1060, 1.65, pose(phy+1, ry, t=s.T), 1, 'you')
    for i, w_ in enumerate(['awake', 'close', "didn't scream"]):
        bigword(ctx, w_, 1500, 300+i*120, 66, c('cream'), s.lt, s.at(0.12+i*0.13), box=(0.04, 0.05, 0.14, 0.7))

def sc_galley_door(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.25, cx=W*0.48, cy=H*0.45, sh=0.6); bgimg(ctx, 'galley', bright=0.9)
    blink = (s.T % 1.0) < 0.5; glow(ctx, 1420, 115, 80, (1, 0.1, 0.1), 0.35 if blink else 0.12)
    ctx.restore()
    ink_fig(ctx, 1460, 1060, 1.55, pose(0, 0, t=s.T), -1, 'maya', wind=0)
    ink_fig(ctx, 420, 1070, 1.6, pose(0, 0, t=s.T+1), 1, 'you')
    bigword(ctx, 'Her name is Maya', 1460, 180, 54, c('cream'), s.lt, s.at(0.0), box=(0.04, 0.05, 0.14, 0.7))

def keypad(ctx, x, y, s_, lit=-1, green=0.0, red=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    rrect(ctx, -110, -170, 220, 340, 18); fill(ctx, (0.18, 0.19, 0.22, 1)); rrect(ctx, -100, -160, 200, 320, 14); fill(ctx, (0.08, 0.08, 0.10, 1))
    ctx.arc(-50, -125, 12, 0, 2*math.pi); fill(ctx, (0.2, 1, 0.4, 0.3+0.7*green)); ctx.arc(50, -125, 12, 0, 2*math.pi); fill(ctx, (1, 0.3, 0.2, 0.3+0.7*red))
    keys = '123456789*0#'
    for i, kk in enumerate(keys):
        cx_ = -60+(i % 3)*60; cy_ = -70+(i//3)*58
        rrect(ctx, cx_-24, cy_-22, 48, 44, 8); fill(ctx, (0.95, 0.75, 0.3, 1) if i == lit else (0.75, 0.76, 0.78, 1))
        ltext(ctx, kk, cx_, cy_+10, 26, (0.08, 0.08, 0.1, 1), 'c')
    ctx.restore()

def sc_door_card(ctx, s):
    bgimg(ctx, 'galley', z=1.5, cx=0.6, cy=0.35, bright=0.5)
    ctx.save()
    if card(ctx, 160, 140, 1600, 800, ease(prog(s.lt, 0.1, 0.5))):
        ltext(ctx, 'The cockpit door', 70, 110, 70, CARD_INK)
        ltext(ctx, 'bulletproof · locked from the inside', 70, 175, 40, CARD_RED)
        lit = int(s.lt*4) % 12 if s.lt < s.at(0.5) else -1
        keypad(ctx, 330, 480, 1.2, lit=lit)
        steps = [('1', 'type the emergency code', 0.25), ('2', 'a buzzer sounds inside', 0.42), ('3', 'nobody says no...', 0.58), ('4', 'door unlocks after ~30 s', 0.74)]
        for i, (n, t_, f) in enumerate(steps):
            k = ease(s.pr(f, f+0.06))
            if k > 0:
                ctx.save(); ctx.translate(640, 330+i*110); ctx.translate((1-k)*30, 0)
                ctx.arc(0, 0, 34, 0, 2*math.pi); ctx.set_source_rgba(0.95, 0.55, 0.15, k); ctx.fill()
                ltext(ctx, n, 0, 13, 36, (1, 1, 1, k), 'c'); ltext(ctx, t_, 60, 15, 50, (*CARD_INK[:3], k)); ctx.restore()
    ctx.restore()

def ring(ctx, x, y, r, frac, col, w=18):
    ctx.arc(x, y, r, 0, 2*math.pi); ctx.set_line_width(w); ctx.set_source_rgba(1, 1, 1, 0.15); ctx.stroke()
    ctx.arc(x, y, r, -math.pi/2, -math.pi/2+2*math.pi*frac); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(*col); ctx.stroke()

def sc_door_wait(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.35, 1.55, cx=W*0.55, cy=H*0.42, sh=1.0); bgimg(ctx, 'galley', bright=0.85)
    ctx.restore()
    k = s.pr(0.0, 0.62); left = max(0, 30*(1-k)); done = s.lt > s.at(0.62)
    ring(ctx, 960, 470, 200, 1-k if not done else 1.0, (0.2, 1, 0.45, 1) if done else (1, 0.6, 0.2, 1), 22)
    ltext(ctx, ('%d' % math.ceil(left)) if not done else 'click', 960, 505 if not done else 495, 140 if not done else 110, c('cream'), 'c')
    if done:
        glow(ctx, 960, 470, 380, (0.2, 1, 0.45), 0.35*(1-prog(s.lt, s.at(0.62), s.at(0.85))))

FO_POS = (1690, 470); CAPT_POS = (235, 440)
def fo_slumped(ctx, t):
    head_back(ctx, FO_POS[0], FO_POS[1], 58, 'pilot', t, tilt=0.6, light=(1.0, 0.75, 0.4, 0.8))
def pilots_seated(ctx, t, captain=True, fo=True, pull=0.0):
    if fo: fo_slumped(ctx, t)
    if captain:
        x = CAPT_POS[0]-200*ease(pull); y = CAPT_POS[1]+200*ease(pull)
        head_back(ctx, x, y, 58, 'pilot', t, tilt=-0.5+0.3*pull, light=(1.0, 0.75, 0.4, 0.8))

def sc_cockpit_reveal(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.10, cy=H*0.48, sh=0.5); bgimg(ctx, 'cockpit', bright=0.95)
    for i, (x, y) in enumerate([(640, 650), (800, 650), (960, 650), (1120, 650), (1280, 650)]):
        glow(ctx, x, y, 90, (0.3, 0.8, 1), 0.06+0.04*math.sin(s.T*2+i))
    pilots_seated(ctx, s.T)
    ctx.restore()
    bigword(ctx, 'Two pilots', 960, 230, 72, c('cream'), s.lt, s.at(0.72), box=(0.04, 0.05, 0.14, 0.7))
    bigword(ctx, 'not moving', 960, 330, 72, c('red'), s.lt, s.at(0.85), box=(0.04, 0.05, 0.14, 0.7))

def side_seat(ctx, x, y, s_=1.0, col=(0.06, 0.07, 0.10, 1)):
    """Pilot seat in profile (facing +x), seat cushion top at (x, y)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    rrect(ctx, -170, -330, 70, 360, 30); fill(ctx, col)                # back
    rrect(ctx, -170, -400, 80, 90, 26); fill(ctx, (col[0]*1.2, col[1]*1.2, col[2]*1.2, 1))  # headrest
    rrect(ctx, -170, 0, 260, 60, 24); fill(ctx, col)                    # cushion
    ctx.rectangle(-60, 60, 30, 150); fill(ctx, (0.08, 0.08, 0.1, 1)); ctx.rectangle(-160, 200, 260, 20); fill(ctx, (0.08, 0.08, 0.1, 1))
    rrect(ctx, -40, -120, 150, 26, 12); fill(ctx, (0.18, 0.2, 0.28, 1))   # armrest
    ctx.restore()

def side_cockpit_bg(ctx, s, bright=0.45):
    bgimg(ctx, 'cockpit', z=1.6, cx=0.5, cy=0.55, bright=bright)
    ctx.set_source_rgba(0.02, 0.03, 0.07, 0.35); ctx.paint()
    ctx.move_to(1700, 0); ctx.line_to(W, 0); ctx.line_to(W, H); ctx.line_to(1500, H); ctx.close_path(); fill(ctx, (0.05, 0.05, 0.07, 0.9))  # panel edge
    for i in range(6): ctx.rectangle(1760, 200+i*120, 120, 60); fill(ctx, (0.1, 0.5, 0.8, 0.25+0.1*math.sin(s.T+i)))

def captain_floor(ctx, s, k, grab, t):
    side_cockpit_bg(ctx, s)
    side_seat(ctx, 1500, 760, 1.4)
    # captain slides from the seat to the floor, ends sitting with his back against the seat (faces left)
    P = seated(t, slump=0.5+0.5*k, breathe=0.3)
    cx_ = 1420-120*k; cy_ = 760+280*k
    sh = P['armN']['sh']
    reach = (sh[0]+70+60*grab, sh[1]-60-90*grab)
    P['armN'] = dict(P['armN']); P['armN'].update(el=(sh[0]+60, sh[1]-10-30*grab), wr=reach, hand=reach)
    ink_fig(ctx, cx_, cy_, 1.4, P, -1, 'pilot', wind=0, rim=(1.0, 0.75, 0.4, 0.8))
    # you, leaning in from the left, hand down to him
    Py = pose(0, 0, t=t); Py['lean'] = 0.30*k
    a = Py['armN']; Py['armN'] = dict(a); Py['armN'].update(el=(a['sh'][0]+70, a['sh'][1]+40), wr=(a['sh'][0]+150, a['sh'][1]+60), hand=(a['sh'][0]+150, a['sh'][1]+60))
    ink_fig(ctx, 760+120*k, 1060, 1.4, Py, 1, 'you')

def sc_captain_dont(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.12, cx=W*0.55, cy=H*0.7, sh=1.0)
    captain_floor(ctx, s, s.ep(0.10, 0.40), s.ep(0.45, 0.55)*(1-s.ep(0.93, 1.0)), s.T)
    ctx.restore()
    if s.lt > s.at(0.78):
        ctx.set_source_rgba(0, 0, 0, 0.45*s.ep(0.78, 0.84)); ctx.paint()
    bigword(ctx, '"Don\'t."', 1300, 260, 150, c('cream'), s.lt, s.at(0.80))

def tray(ctx, x, y, s_, lid_col, label):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    rrect(ctx, -170, -90, 340, 180, 20); fill(ctx, (0.85, 0.86, 0.88, 1))
    ellipse(ctx, -40, 0, 95, 60); fill(ctx, (1, 1, 1, 1)); ellipse(ctx, -40, -8, 90, 52); fill(ctx, lid_col)
    rrect(ctx, 80, -55, 60, 110, 10); fill(ctx, (0.7, 0.85, 0.95, 1))
    ctx.restore(); ltext(ctx, label, x, y+150*s_, 40, CARD_INK, 'c')

def sc_meals_card(ctx, s):
    bgimg(ctx, 'cockpit', z=1.3, bright=0.45)
    ctx.save()
    if card(ctx, 260, 170, 1400, 740, ease(prog(s.lt, 0.05, 0.4))):
        ltext(ctx, 'Not the food', 70, 110, 76, CARD_INK)
        tray(ctx, 380, 380, 1.2, (0.85, 0.45, 0.25, 1), 'Captain: meal A')
        tray(ctx, 1000, 380, 1.2, (0.35, 0.6, 0.35, 1), 'First officer: meal B')
        if s.lt > s.at(0.35): ltext(ctx, 'different meals, on purpose', 700, 680, 46, CARD_RED, 'c')
    ctx.restore()

def sc_dont_words(ctx, s):
    bgimg(ctx, 'cockpit', z=1.2, cx=0.5, cy=0.45, bright=0.35)
    for i, w_ in enumerate(["Don't touch?", "Don't panic?", "Don't sit down?"]):
        bigword(ctx, w_, 960, 260+i*150, 90, c('cream'), s.lt, s.at(0.05+i*0.12), box=(0.04, 0.05, 0.14, 0.7))
    if s.lt > s.at(0.78):
        k = s.ep(0.78, 0.86); ctx.set_source_rgba(0, 0, 0, 0.6*k); ctx.paint()
        callout(ctx, '400 ft', s.lt, s.at(0.80), col=c('red'), size=240, y=H*0.55)

def you_cockpit(ctx, t, x=None, y=None, r=60, look=0.0):
    head_back(ctx, CAPT_POS[0] if x is None else x, CAPT_POS[1] if y is None else y, r, 'you', t, tilt=look, light=(1.0, 0.75, 0.4, 0.8))

def sc_cockpit_sit(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.08, cy=H*0.48, sh=0.5); bgimg(ctx, 'cockpit')
    fo_slumped(ctx, s.T)
    y = 800-360*s.ep(0.0, 0.35); you_cockpit(ctx, s.T, y=y)
    ctx.restore()
    bigword(ctx, 'Nothing is wrong with the plane', 960, 230, 64, c('cream'), s.lt, s.at(0.55), box=(0.04, 0.05, 0.14, 0.7))

def ap_panel(ctx, s, x, y, sc_=1.0, hold=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(sc_, sc_)
    rrect(ctx, -620, -120, 1240, 240, 24); fill(ctx, (0.16, 0.17, 0.20, 1))
    items = [('SPD', '%d' % (290+(0 if hold else int(10*math.sin(s.T))))), ('HDG', '%03d' % 274), ('ALT', '37000'), ('V/S', '0')]
    for i, (lab, val) in enumerate(items):
        cx_ = -480+i*250
        ltext(ctx, lab, cx_, -60, 34, (0.85, 0.86, 0.9, 1), 'c')
        rrect(ctx, cx_-100, -40, 200, 80, 10); fill(ctx, (0.03, 0.03, 0.04, 1))
        ltext(ctx, val, cx_, 18, 50, AMBER, 'c', mono=True)
        ctx.arc(cx_, 85, 22, 0, 2*math.pi); fill(ctx, (0.35, 0.36, 0.4, 1))
    ctx.restore()

def sc_ap_insert(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, sh=0.4)
    screen(ctx, 360, 160, 1200, 360)
    # flight mode annunciator
    for i, (m, col) in enumerate([('SPEED', GREEN), ('HDG', GREEN), ('ALT CRZ', GREEN), ('AP1', (1, 1, 1, 1)), ('A/THR', (1, 1, 1, 1))]):
        ltext(ctx, m, 470+i*230, 260, 46, col, 'c', mono=True)
        ctx.move_to(585+i*230, 200); ctx.line_to(585+i*230, 470); ctx.set_line_width(2); ctx.set_source_rgba(1, 1, 1, 0.2); ctx.stroke()
    blink = 0.6+0.4*math.sin(s.T*3)
    rrect(ctx, 1110, 220, 220, 70, 8); ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, blink); ctx.stroke()
    ap_panel(ctx, s, 960, 800, 1.0)
    ctx.restore()
    bigword(ctx, 'Autopilot: ON', 960, 600, 70, c('cream'), s.lt, s.at(0.05), box=(0.04, 0.05, 0.14, 0.8))
    bigword(ctx, "It doesn't need you", 960, 1010, 54, c('hivis'), s.lt, s.at(0.80), box=(0.04, 0.05, 0.14, 0.8))

def sidestick(ctx, x, y, s_, tilt=0.0, ptt=0.0, hand=False, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    ellipse(ctx, 0, 40, 160, 50); fill(ctx, (0.08, 0.08, 0.1, 1))
    ellipse(ctx, 0, 30, 120, 36); fill(ctx, (0.04, 0.04, 0.05, 1))   # boot
    ctx.save(); ctx.rotate(tilt)
    ctx.move_to(-45, 20); ctx.curve_to(-60, -150, -70, -300, -40, -380); ctx.curve_to(-10, -420, 50, -410, 60, -360)
    ctx.curve_to(70, -280, 50, -150, 45, 20); ctx.close_path(); fill(ctx, (0.13, 0.13, 0.15, 1))
    ctx.move_to(-30, -360); ctx.curve_to(-20, -390, 30, -390, 45, -360); ctx.set_line_width(4); ctx.set_source_rgba(1, 1, 1, 0.12); ctx.stroke()
    # red AP-disconnect button on top + PTT trigger at the front
    ellipse(ctx, 10, -390, 26, 12); fill(ctx, (0.85, 0.15, 0.12, 1))
    rrect(ctx, 50, -300, 40, 70, 10); fill(ctx, (0.95, 0.75, 0.25, 1) if ptt > 0 else (0.35, 0.35, 0.38, 1))
    if ptt > 0: glow(ctx, 70, -265, 120, (1, 0.75, 0.25), 0.5*ptt)
    ctx.restore()
    if hand:   # ink-line hand wrapping the stick
        ctx.save(); ctx.rotate(tilt)
        stroke_path(ctx, [(-900, 200), (-300, -120), (-40, -260)], 46, INK)
        ellipse(ctx, 0, -260, 62, 46); fill(ctx, INK)
        stroke_path(ctx, [(30, -240), (60, -290)], 16, INK)
        ctx.restore()
    ctx.restore()

def sc_dont_touch(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.05, sh=0.6)
    sidestick(ctx, 380, 900, 1.0)
    # thrust levers
    for i in range(2):
        rrect(ctx, 820+i*130, 420, 80, 520, 16); fill(ctx, (0.06, 0.06, 0.07, 1))
        rrect(ctx, 800+i*130, 470, 120, 90, 16); fill(ctx, (0.2, 0.2, 0.22, 1))
    # big knobs
    for i in range(3):
        ctx.arc(1350+i*190, 520, 70, 0, 2*math.pi); fill(ctx, (0.25, 0.26, 0.3, 1)); ctx.arc(1350+i*190, 520, 50, 0, 2*math.pi); fill(ctx, (0.45, 0.46, 0.5, 1))
        glow(ctx, 1330+i*190, 495, 40, (1, 1, 1), 0.2+0.1*math.sin(s.T*3+i))
    ctx.restore()
    for i, (x, y, f) in enumerate([(380, 520, 0.35), (920, 690, 0.52), (1540, 520, 0.68)]):
        k = s.ep(f, f+0.05)
        if k > 0:
            ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
            ctx.arc(0, 0, 120, 0, 2*math.pi); ctx.set_line_width(18); ctx.set_source_rgba(1, 0.25, 0.22, 0.95); ctx.stroke()
            ctx.move_to(-85, 85); ctx.line_to(85, -85); ctx.stroke(); ctx.restore()
    bigword(ctx, "Don't touch anything", 960, 190, 84, c('cream'), s.lt, s.at(0.12), box=(0.04, 0.05, 0.14, 0.8))

def sc_ptt_insert(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.1, cx=W*0.45, cy=H*0.6, sh=0.4)
    ptt = s.ep(0.55, 0.6)
    sidestick(ctx, 1050, 1060, 1.6, ptt=ptt, hand=True, t=s.T)
    ctx.restore()
    if s.lt > s.at(0.45):
        bigword(ctx, 'Hold = radio', 520, 300, 80, c('hivis'), s.lt, s.at(0.5), box=(0.04, 0.05, 0.14, 0.8))

def waveform(ctx, x, y, w, h, t, amp, col=(1, 1, 1, 1)):
    ctx.move_to(x, y)
    for i in range(0, int(w), 6):
        a = amp*(0.4+0.6*abs(math.sin(i*0.05+t*7)))*math.sin(i*0.31+t*40)*h/2
        ctx.line_to(x+i, y+a)
    ctx.set_line_width(4); ctx.set_source_rgba(*col); ctx.stroke()

def sc_mayday(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.15, 1.25, cx=W*0.25, cy=H*0.55, sh=0.9); bgimg(ctx, 'cockpit', bright=0.85)
    fo_slumped(ctx, s.T)
    you_cockpit(ctx, s.T, look=0.05*math.sin(s.T*3))
    ctx.restore()
    talking = s.at(0.25) < s.lt < s.at(0.85)
    waveform(ctx, 1000, 820, 800, 160, s.T, 1.0 if talking else 0.05, (1, 0.75, 0.3, 0.9))
    for i in range(3):
        bigword(ctx, 'Mayday', 1400, 260+i*130, 92-i*6, c('red') if i < 2 else (1, 0.55, 0.5, 1), s.lt, s.at(0.36+i*0.15), box=(0.97, 0.96, 0.93, 0.95))

def radar(ctx, x, y, r, t, blip=None, lost=False):
    ctx.save(); ctx.arc(x, y, r, 0, 2*math.pi); ctx.clip()
    ctx.set_source_rgba(0.0, 0.08, 0.04, 1); ctx.paint()
    for k in range(1, 5): ctx.arc(x, y, r*k/4, 0, 2*math.pi); ctx.set_line_width(2); ctx.set_source_rgba(0.2, 1, 0.4, 0.25); ctx.stroke()
    a = t*1.6
    for j in range(30):
        aa = a-j*0.02; ctx.move_to(x, y); ctx.line_to(x+math.cos(aa)*r, y+math.sin(aa)*r); ctx.set_line_width(5); ctx.set_source_rgba(0.2, 1, 0.4, 0.3*(1-j/30)); ctx.stroke()
    if blip:
        bx, by = blip; ctx.arc(x+bx*r, y+by*r, 9, 0, 2*math.pi); ctx.set_source_rgba(1, 0.35, 0.3, 1) if lost else ctx.set_source_rgba(0.6, 1, 0.6, 1); ctx.fill()
    ctx.restore()

def sc_tower_answer(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.08, cx=W*0.4, cy=H*0.55, sh=0.4); bgimg(ctx, 'tower')
    glow(ctx, 700, 520, 260, (0.2, 1, 0.4), 0.07+0.03*math.sin(s.T*2)); ctx.restore()
    calm = s.lt > s.at(0.15)
    waveform(ctx, 560, 900, 800, 120, s.T, 0.6 if calm else 0.02, (0.4, 1, 0.6, 0.9))
    if calm: quote(ctx, '"Mayday received. I\'m right here with you."', 1250, 300, 50, s.ep(0.15, 0.3), maxw=1000)

def sc_tower_radar(ctx, s):
    panel_bg(ctx, s, (0.05, 0.08, 0.07))
    ctx.save(); cam_push(ctx, s, 1.0, 1.1, sh=0.3)
    radar(ctx, 680, 560, 400, s.T, blip=(0.35, -0.3), lost=s.lt < s.at(0.4))
    ctx.restore()
    if s.lt < s.at(0.45): bigword(ctx, 'no reply', 1450, 420, 80, c('red'), s.lt, s.at(0.12), box=(0.04, 0.05, 0.14, 0.8))
    else: bigword(ctx, 'MAYDAY', 1450, 420, 90, c('hivis'), s.lt, s.at(0.45), box=(0.04, 0.05, 0.14, 0.8))
    if s.lt > s.at(0.8): bigword(ctx, 'This has happened before', 1400, 640, 52, c('cream'), s.lt, s.at(0.8))

def small_plane(ctx, x, y, s_, col=CARD_INK):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_); ctx.set_source_rgba(*col)
    rrect(ctx, -90, -14, 180, 28, 14); ctx.fill(); rrect(ctx, -20, -70, 30, 140, 8); ctx.fill(); rrect(ctx, -90, -30, 20, 60, 6); ctx.fill()
    ctx.restore()

def airliner(ctx, x, y, s_, col=CARD_INK):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_); ctx.set_source_rgba(*col)
    rrect(ctx, -200, -22, 400, 44, 22); ctx.fill()
    ctx.move_to(-30, 0); ctx.line_to(-90, -150); ctx.line_to(-50, -150); ctx.line_to(60, 0); ctx.close_path(); ctx.fill()
    ctx.move_to(-30, 0); ctx.line_to(-90, 150); ctx.line_to(-50, 150); ctx.line_to(60, 0); ctx.close_path(); ctx.fill()
    ctx.move_to(-170, 0); ctx.line_to(-200, -60); ctx.line_to(-175, -60); ctx.line_to(-140, 0); ctx.close_path(); ctx.fill()
    ctx.move_to(-170, 0); ctx.line_to(-200, 60); ctx.line_to(-175, 60); ctx.line_to(-140, 0); ctx.close_path(); ctx.fill()
    for sy in (-1, 1): rrect(ctx, -40, sy*70-12, 50, 24, 10); ctx.fill()
    ctx.restore()

def sc_darren_card(ctx, s):
    bgimg(ctx, 'tower', z=1.3, bright=0.4)
    ctx.save()
    if card(ctx, 140, 120, 1640, 840, ease(prog(s.lt, 0.05, 0.4))):
        ltext(ctx, 'Florida, 2022', 70, 100, 72, CARD_INK)
        ltext(ctx, 'Darren Harrison · passenger · 0 flying experience', 70, 160, 40, CARD_RED)
        # Florida-ish coastline + flight path
        ctx.save(); ctx.translate(120, 230)
        pts = [(0, 10), (330, 10), (340, 30), (380, 40), (430, 90), (470, 190), (520, 300), (560, 400), (575, 470), (560, 530), (520, 545), (480, 500), (440, 430), (400, 360), (370, 280), (330, 200), (300, 130), (250, 90), (180, 70), (100, 75), (0, 80)]
        ctx.move_to(*pts[0])
        for p_ in pts[1:]: ctx.line_to(*p_)
        ctx.close_path()
        ctx.set_source_rgba(0.85, 0.82, 0.72, 1); ctx.fill()
        k = s.ep(0.15, 0.85)
        ctx.move_to(520, 40)
        px, py = 520, 40
        for i in range(1, int(40*k)+1):
            f = i/40; px = 520+35*f+40*math.sin(f*5); py = 40+370*f
            ctx.line_to(px, py)
        ctx.set_dash([14, 10]); ctx.set_line_width(5); ctx.set_source_rgba(*CARD_RED); ctx.stroke(); ctx.set_dash([])
        small_plane(ctx, px, py, 0.45)
        ctx.arc(555, 410, 12, 0, 2*math.pi); ctx.set_source_rgba(*CARD_INK); ctx.fill(); ltext(ctx, 'Palm Beach', 400, 380, 30, CARD_INK)
        ctx.restore()
        rows = [('pilot collapses', 0.15), ('a controller who is also a flight instructor', 0.45), ('talks him down, using a photo of the cockpit', 0.62)]
        for i, (t_, f) in enumerate(rows):
            k = ease(s.pr(f, f+0.06))
            if k > 0: ltext(ctx, '·  '+t_, 740, 330+i*90, 40, (*CARD_INK[:3], k))
        if s.lt > s.at(0.75):
            # phone with cockpit photo
            ctx.save(); ctx.translate(1300, 600); ctx.rotate(0.08)
            rrect(ctx, -90, -150, 180, 300, 24); ctx.set_source_rgba(*CARD_INK); ctx.fill()
            ctx.rectangle(-75, -125, 150, 240); ctx.set_source_surface(img('cockpit'), 0, 0)
            ctx.save(); ctx.rectangle(-75, -125, 150, 240); ctx.clip(); ctx.translate(-75, -125); ctx.scale(0.12, 0.2); ctx.set_source_surface(img('cockpit'), -350, 0); ctx.paint(); ctx.restore()
            ctx.restore()
    ctx.restore()

def sc_compare_card(ctx, s):
    bgimg(ctx, 'exterior', z=1.2, bright=0.45)
    ctx.save()
    if card(ctx, 160, 140, 1600, 800, ease(prog(s.lt, 0.05, 0.4))):
        ltext(ctx, 'That plane', 260, 120, 56, CARD_INK, 'c'); ltext(ctx, 'Your plane', 1080, 120, 56, CARD_INK, 'c')
        small_plane(ctx, 260, 360, 1.5)
        k = s.ep(0.25, 0.45); airliner(ctx, 1080, 360, 0.55+0.85*k)
        if s.lt > s.at(0.3):
            ltext(ctx, '~4 t', 260, 620, 70, CARD_INK, 'c'); ltext(ctx, '~65 t', 1080, 620, 90, CARD_RED, 'c')
        if s.lt > s.at(0.62):
            ltext(ctx, 'lands at ~250 km/h', 1080, 720, 50, CARD_INK, 'c')
    ctx.restore()

def sc_tower_captain(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.08, 1.0, cx=W*0.5, cy=H*0.5, sh=0.4); bgimg(ctx, 'tower', bright=0.8); ctx.restore()
    # training captain (ink figure with headset) at the desk
    sc_ = 2.1; fx, fy = 1500, 1250
    ink_fig(ctx, fx, fy, sc_, pose(0, 0, t=s.T), -1, 'pilot', wind=0, rim=(0.5, 1.0, 0.6, 0.8))
    hx, hy = fx+8*sc_, fy-422*sc_
    ctx.arc(hx, hy, 36*sc_, math.pi*1.05, math.pi*1.95); ctx.set_line_width(9); ctx.set_source_rgba(0.85, 0.85, 0.9, 1); ctx.stroke()
    ctx.arc(hx-34*sc_, hy, 14*sc_, 0, 2*math.pi); fill(ctx, (0.85, 0.85, 0.9, 1))
    stroke_path(ctx, [(hx-34*sc_, hy+10*sc_), (hx-50*sc_, hy+40*sc_), (hx-60*sc_, hy+44*sc_)], 6, (0.85, 0.85, 0.9, 1))
    waveform(ctx, 200, 960, 700, 100, s.T, 0.6, (0.4, 1, 0.6, 0.8))
    if s.lt > s.at(0.72): quote(ctx, '"Good. We\'re going to do this together."', 760, 300, 56, s.ep(0.72, 0.8), maxw=1000)
    else: bigword(ctx, 'training captain', 760, 300, 60, c('cream'), s.lt, s.at(0.08), box=(0.04, 0.05, 0.14, 0.8))

def sc_stomach_drop(ctx, s):
    dy = 120*s.ep(0.3, 0.6)
    ctx.save(); cam_push(ctx, s, 1.2, 1.3, cx=W*0.3, cy=H*0.5, sh=1.0); ctx.translate(0, dy)
    bgimg(ctx, 'cockpit', bright=0.75); you_cockpit(ctx, s.T); ctx.restore()
    bigword(ctx, 'the plan', 1300, 300, 110, c('hivis'), s.lt, s.at(0.25), box=(0.04, 0.05, 0.14, 0.8))

def sc_fog_aerial(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.12, cy=H*0.65, sh=0.3, pan=(-40, 0)); bgimg(ctx, 'fogaerial'); ctx.restore()
    fog(ctx, 0.12, t=s.T)
    bigword(ctx, 'Fog', 960, 330, 160, c('cream'), s.lt, s.at(0.0))
    bigword(ctx, 'every airport you can reach', 960, 470, 56, c('cream'), s.lt, s.at(0.25), box=(0.04, 0.05, 0.14, 0.7))

def sc_fog_reveal(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.18, cy=H*0.55, sh=0.3); bgimg(ctx, 'fogrunway'); ctx.restore()
    fog(ctx, 0.35*s.ep(0.2, 0.9), t=s.T)
    bigword(ctx, 'It lands itself', 960, 300, 110, c('cream'), s.lt, s.at(0.28), box=(0.04, 0.05, 0.14, 0.75))
    bigword(ctx, 'on a runway you will never see', 960, 450, 58, c('hivis'), s.lt, s.at(0.62), box=(0.04, 0.05, 0.14, 0.75))

def sc_autoland_word(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.1, sh=0.3); bgimg(ctx, 'fogrunway', bright=0.55); ctx.restore()
    bigword(ctx, 'Sounds insane', 960, 330, 80, c('cream'), s.lt, s.at(0.0), box=(0.04, 0.05, 0.14, 0.75))
    bigword(ctx, 'AUTOLAND', 960, 560, 190, c('hivis'), s.lt, s.at(0.72))

def sc_beam_card(ctx, s):
    bgimg(ctx, 'fogrunway', z=1.2, bright=0.4)
    ctx.save()
    if card(ctx, 120, 120, 1680, 840, ease(prog(s.lt, 0.05, 0.35))):
        ltext(ctx, 'How a plane lands in fog', 70, 100, 62, CARD_INK)
        gy = 640
        ctx.rectangle(60, gy, 1560, 8); ctx.set_source_rgba(*CARD_INK); ctx.fill()
        ctx.rectangle(1050, gy-6, 500, 14); ctx.set_source_rgba(0.3, 0.3, 0.33, 1); ctx.fill()
        for i in range(10): ctx.rectangle(1070+i*48, gy-1, 24, 4); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
        k = s.ep(0.12, 0.45)
        # glide-slope beam (3 degree wedge exaggerated)
        ctx.move_to(1100, gy); ctx.line_to(1100-1000*k, gy-330*k); ctx.line_to(1100-1000*k, gy-230*k); ctx.close_path(); ctx.set_source_rgba(0.95, 0.55, 0.15, 0.35); ctx.fill()
        ctx.move_to(1100, gy); ctx.line_to(1100-1000*k, gy-280*k); ctx.set_dash([12, 8]); ctx.set_line_width(4); ctx.set_source_rgba(0.95, 0.55, 0.15, 1); ctx.stroke(); ctx.set_dash([])
        # fog band
        g = cairo.LinearGradient(0, gy-260, 0, gy); g.add_color_stop_rgba(0, 0.6, 0.62, 0.66, 0); g.add_color_stop_rgba(1, 0.6, 0.62, 0.66, 0.65)
        ctx.rectangle(60, gy-260, 1560, 260); ctx.set_source(g); ctx.fill()
        f = s.ep(0.45, 0.95); px = 160+900*f; py = gy-280+280*f*0.9
        ctx.save(); ctx.translate(px, py); ctx.rotate(0.16); airliner(ctx, 0, 0, 0.32); ctx.restore()
        ltext(ctx, 'radio beam', 300, gy-330, 40, CARD_RED)
        ltext(ctx, 'fog: you see almost nothing', 80, gy+80, 40, CARD_INK)
        if s.lt > s.at(0.7): ltext(ctx, 'used by airlines on foggy days', 900, gy+150, 44, CARD_RED)
    ctx.restore()

def sc_same_level(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.05, sh=0.3); bgimg(ctx, 'fogrunway', z=1.1, bright=0.5); ctx.restore()
    fog(ctx, 0.3, t=s.T)
    ink_fig(ctx, 640, 960, 1.5, pose(0, 0, t=s.T), 1, 'you')
    ink_fig(ctx, 1280, 960, 1.5, pose(0, 0, t=s.T+0.7), -1, 'pilot', wind=0)
    k = s.ep(0.55, 0.7)
    ctx.move_to(520, 420); ctx.line_to(520+880*k, 420); ctx.set_line_width(8); ctx.set_dash([20, 14]); ctx.set_source_rgba(1, 0.6, 0.2, 1); ctx.stroke(); ctx.set_dash([])
    bigword(ctx, 'same level', 960, 330, 80, c('hivis'), s.lt, s.at(0.72), box=(0.04, 0.05, 0.14, 0.75))

def sc_three_jobs(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.08, cy=H*0.5, sh=0.4); bgimg(ctx, 'cockpit', bright=0.6)
    you_cockpit(ctx, s.T); ctx.restore()
    ctx.save()
    if card(ctx, 1080, 200, 700, 560, ease(prog(s.lt, s.at(0.25), s.at(0.35)))):
        ltext(ctx, "It won't set itself up", 40, 80, 40, CARD_RED)
        for i, (t_, f) in enumerate([('where to go', 0.45), ('how fast', 0.55), ('when to get ready', 0.65)]):
            k = ease(s.pr(f, f+0.05))
            if k > 0:
                rrect(ctx, 40, 140+i*110, 56, 56, 10); ctx.set_line_width(5); ctx.set_source_rgba(*CARD_INK[:3], k); ctx.stroke()
                ltext(ctx, t_, 120, 182+i*110, 46, (*CARD_INK[:3], k))
        if s.lt > s.at(0.88): ltext(ctx, '= you', 40, 520, 64, CARD_RED)
    ctx.restore()

def knob(ctx, x, y, r, rot, pulled=0.0, label=None):
    ctx.save(); ctx.translate(x, y)
    ctx.arc(0, 0, r*1.35, 0, 2*math.pi); fill(ctx, (0.06, 0.06, 0.07, 1))
    s_ = 1+0.12*pulled; ctx.scale(s_, s_)
    ctx.arc(4, 8, r, 0, 2*math.pi); fill(ctx, (0, 0, 0, 0.5))
    ctx.arc(0, 0, r, 0, 2*math.pi); fill(ctx, (0.28, 0.29, 0.33, 1))
    for i in range(24):
        a = rot+i/24*2*math.pi; ctx.move_to(math.cos(a)*r*0.82, math.sin(a)*r*0.82); ctx.line_to(math.cos(a)*r, math.sin(a)*r)
        ctx.set_line_width(4); ctx.set_source_rgba(0.12, 0.12, 0.14, 1); ctx.stroke()
    ctx.arc(0, 0, r*0.75, 0, 2*math.pi); fill(ctx, (0.38, 0.39, 0.43, 1))
    ctx.move_to(math.cos(rot)*r*0.2, math.sin(rot)*r*0.2); ctx.line_to(math.cos(rot)*r*0.7, math.sin(rot)*r*0.7); ctx.set_line_width(7); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.stroke()
    ctx.restore()
    if label: ltext(ctx, label, x, y-r*1.35-24, 40, (0.9, 0.9, 0.92, 1), 'c')

def ink_hand(ctx, x, y, s_=1.0, ang=1.9, sleeve=True):
    """Ink-line hand at (x, y); the arm runs off-screen in direction ang (radians, 0 = right, pi/2 = down)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_); ctx.rotate(ang)
    ctx.push_group()
    stroke_path(ctx, [(0, 0), (380, 30), (1100, 0)], 40, INK)
    ellipse(ctx, -6, 0, 46, 36); fill(ctx, INK)
    for k in (-1, 1): stroke_path(ctx, [(-30, k*20), (-62, k*30)], 14, INK)
    m = ctx.pop_group()
    ctx.save(); ctx.translate(-5, -6); ctx.set_source_rgba(0.75, 0.88, 1.0, 0.95); ctx.mask(m); ctx.restore()
    ctx.set_source(m); ctx.paint()
    ctx.restore()

def sc_alt_knob(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, sh=0.4)
    rrect(ctx, 360, 260, 520, 150, 12); fill(ctx, (0.03, 0.03, 0.04, 1))
    k = s.ep(0.25, 0.62); val = 37000-27000*k
    ltext(ctx, '%05d' % (int(val/100)*100), 620, 365, 96, AMBER, 'c', mono=True)
    ltext(ctx, 'ALT', 620, 230, 44, (0.9, 0.9, 0.92, 1), 'c')
    pulled = s.ep(0.82, 0.88)
    knob(ctx, 1240, 560, 150, -k*9.0, pulled)
    ctx.restore()
    ink_hand(ctx, 1300+30*pulled, 600+20*pulled, 0.9, 0.9)
    if pulled > 0.5: bigword(ctx, 'PULL', 1240, 860, 90, c('hivis'), s.lt, s.at(0.84), box=(0.04, 0.05, 0.14, 0.8))

def sc_ext_descend(ctx, s):
    rot = 0.06*s.ep(0.0, 0.2)
    ctx.save(); cam_push(ctx, s, 1.15, 1.25, cx=W*0.8, cy=H*0.34, sh=0.6, pan=(0, -40))
    ctx.translate(1600, 350); ctx.rotate(rot); ctx.translate(-1600, -350)
    bgimg(ctx, 'exterior'); ctx.restore()
    if s.lt > s.at(0.5):
        ctx.set_source_rgba(0.6, 0.35, 0.2, 0.08); ctx.paint()
        bigword(ctx, '180 stomachs', 640, 820, 80, c('cream'), s.lt, s.at(0.72), box=(0.04, 0.05, 0.14, 0.75))
    bigword(ctx, 'sliding downhill', 640, 700, 70, c('hivis'), s.lt, s.at(0.35), box=(0.04, 0.05, 0.14, 0.75))

def sc_turbulence(ctx, s):
    sh = 14 if s.at(0.0) < s.lt < s.at(0.55) else 3
    ctx.save(); cam_push(ctx, s, 1.12, 1.16, cy=H*0.5, sh=sh); bgimg(ctx, 'cockpit', bright=0.85)
    you_cockpit(ctx, s.T, y=CAPT_POS[1]+sh*math.sin(s.T*20)); ctx.restore()
    bigword(ctx, 'grab the stick?', 1300, 300, 80, c('cream'), s.lt, s.at(0.25), box=(0.04, 0.05, 0.14, 0.75))
    bigword(ctx, 'no.', 1300, 440, 110, c('red'), s.lt, s.at(0.42))
    if s.lt > s.at(0.8): bigword(ctx, 'sit on your hands', 1300, 600, 60, c('hivis'), s.lt, s.at(0.8), box=(0.04, 0.05, 0.14, 0.75))

def sc_fms_insert(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, sh=0.4)
    screen(ctx, 420, 120, 1080, 420, GREEN)
    ltext(ctx, 'RADIO NAV', 960, 200, 50, (1, 1, 1, 1), 'c', mono=True)
    target = '110.30'; n = int(len(target)*s.ep(0.35, 0.75))
    ltext(ctx, 'ILS  ' + target[:n] + ('_' if (s.T % 0.6) < 0.3 else ' '), 960, 330, 80, CYAN, 'c', mono=True)
    if s.lt > s.at(0.8): ltext(ctx, 'CHECKED x2', 960, 460, 56, GREEN, 'c', mono=True)
    keys = '1234567890.'
    for i, kk in enumerate(keys):
        x = 560+(i % 6)*160; y = 680+(i//6)*130
        lit = n > 0 and kk == target[min(n, len(target))-1] and (s.T % 0.4) < 0.2
        rrect(ctx, x-60, y-50, 120, 100, 14); fill(ctx, (0.95, 0.75, 0.3, 1) if lit else (0.25, 0.26, 0.3, 1))
        ltext(ctx, kk, x, y+18, 52, (1, 1, 1, 1), 'c')
    ctx.restore()

def coffee(ctx, x, y, s_, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    ctx.move_to(-40, -50); ctx.line_to(40, -50); ctx.line_to(30, 50); ctx.line_to(-30, 50); ctx.close_path(); fill(ctx, (0.95, 0.95, 0.93, 1))
    ctx.arc(48, 0, 18, -1.3, 1.3); ctx.set_line_width(8); ctx.set_source_rgba(0.95, 0.95, 0.93, 1); ctx.stroke()
    for i in range(3):
        ph = (t*0.7+i/3) % 1
        ctx.move_to(-15+i*15, -60-ph*120); ctx.curve_to(-30+i*15, -90-ph*120, 0+i*15, -110-ph*120, -15+i*15, -140-ph*120)
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.5*(1-ph)); ctx.stroke()
    ctx.restore()

def sc_coffee(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, cy=H*0.5, sh=0.4); bgimg(ctx, 'cockpit', bright=0.85)
    you_cockpit(ctx, s.T)
    x = 1900-500*s.ep(0.0, 0.3)
    head_back(ctx, x, 560, 66, 'maya', s.T, tilt=-0.1)
    coffee(ctx, x-240, 760, 0.9*s.ep(0.1, 0.3) if s.lt > s.at(0.1) else 0.001, s.T)
    ctx.restore()
    bigword(ctx, 'nobody drinks it', 960, 230, 64, c('cream'), s.lt, s.at(0.35), box=(0.04, 0.05, 0.14, 0.75))

def wing(ctx, x, y, s_, flap=0.0, slat=0.0, col=CARD_INK):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    ctx.move_to(-300, 0); ctx.curve_to(-280, -55, -100, -70, 150, -30); ctx.line_to(300, -8); ctx.curve_to(100, 10, -200, 20, -300, 0); ctx.close_path()
    ctx.set_source_rgba(*col); ctx.fill()
    if flap > 0:
        ctx.save(); ctx.translate(290, -4); ctx.rotate(0.45*flap); ctx.translate(40*flap, 10*flap)
        ctx.move_to(-20, -10); ctx.curve_to(40, -16, 120, -6, 160, 10); ctx.curve_to(100, 20, 20, 16, -20, 10); ctx.close_path(); ctx.set_source_rgba(*CARD_RED); ctx.fill(); ctx.restore()
    ctx.restore()

def sc_wing_card(ctx, s):
    bgimg(ctx, 'exterior', z=1.2, bright=0.45)
    ctx.save()
    if card(ctx, 160, 140, 1600, 800, ease(prog(s.lt, 0.05, 0.35))):
        ltext(ctx, 'Changing shape', 70, 100, 66, CARD_INK)
        ltext(ctx, 'cruise: thin and fast', 70, 240, 44, CARD_INK); wing(ctx, 470, 380, 1.0)
        k = s.ep(0.55, 0.85)
        ltext(ctx, 'landing: bigger wing, flies slower', 860, 240, 44, CARD_RED if k > 0 else CARD_INK); wing(ctx, 1150, 380, 1.0, flap=k)
        if s.lt > s.at(0.6):
            for i in range(4):
                yy = 560+i*36; ctx.move_to(900, yy); ctx.line_to(1350, yy); ctx.set_line_width(3); ctx.set_source_rgba(0.3, 0.5, 0.9, 0.5); ctx.stroke()
            ltext(ctx, 'more lift at low speed', 900, 760, 40, CARD_INK)
    ctx.restore()

FLAP_POS = ['0', '1', '2', '3', 'FULL']
def flaps_lever(ctx, x, y, pos, s_=1.0, warn=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    rrect(ctx, -70, -360, 140, 720, 30); fill(ctx, (0.05, 0.05, 0.06, 1))
    for i, lab in enumerate(FLAP_POS):
        yy = -300+i*150; ctx.move_to(70, yy); ctx.line_to(120, yy); ctx.set_line_width(5); ctx.set_source_rgba(0.9, 0.9, 0.9, 1); ctx.stroke()
        ltext(ctx, lab, 140, yy+14, 44, (0.95, 0.95, 0.95, 1))
    ly = -300+pos*150
    stroke_path(ctx, [(0, ly), (-180, ly)], 26, (0.55, 0.56, 0.6, 1))
    rrect(ctx, -300, ly-50, 140, 100, 22); fill(ctx, (0.92, 0.92, 0.94, 1))
    rrect(ctx, -300, ly-50, 140, 26, 10); fill(ctx, (1, 1, 1, 1))
    ltext(ctx, 'FLAPS', 0, -400, 44, (0.95, 0.95, 0.95, 1), 'c')
    ctx.restore()

def sc_flaps_insert(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, sh=0.4)
    pos = s.ep(0.55, 0.65)
    flaps_lever(ctx, 1000, 560, pos)
    ctx.restore()
    ink_hand(ctx, 770, 260+150*pos, 0.8, 2.2)
    bigword(ctx, 'one notch at a time', 520, 900, 60, c('hivis'), s.lt, s.at(0.72), box=(0.04, 0.05, 0.14, 0.8))

def sc_overspeed(ctx, s):
    alarm = s.lt > s.at(0.22)
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.12, sh=6 if alarm else 0.5)
    pos = 1+s.ep(0.1, 0.18)
    flaps_lever(ctx, 760, 560, pos)
    screen(ctx, 1100, 260, 640, 330, RED if alarm else CYAN)
    if alarm and (s.T % 0.5) < 0.32:
        ltext(ctx, 'OVERSPEED', 1420, 400, 74, RED, 'c', mono=True); ltext(ctx, 'FLAPS 2', 1420, 500, 60, AMBER, 'c', mono=True)
    ctx.restore()
    ink_hand(ctx, 530, 260+150*pos, 0.8, 2.2)
    if alarm and (s.T % 0.5) < 0.25: ctx.set_source_rgba(1, 0.05, 0.05, 0.16); ctx.paint()
    if s.lt > s.at(0.78):
        ctx.set_source_rgba(0, 0, 0, 0.55*s.ep(0.78, 0.84)); ctx.paint()
        waveform(ctx, 560, 860, 800, 80, s.T, 0.0, (0.4, 1, 0.6, 0.9))
        bigword(ctx, 'silence', 960, 760, 70, c('cream'), s.lt, s.at(0.82))

def sc_flaps_back(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.06, 1.0, sh=0.5)
    pos = 2-s.ep(0.25, 0.35)
    flaps_lever(ctx, 760, 560, pos)
    screen(ctx, 1100, 260, 640, 330, CYAN if pos < 1.5 else RED)
    ltext(ctx, 'FLAPS 1', 1420, 450, 70, GREEN if pos < 1.5 else AMBER, 'c', mono=True)
    ctx.restore()
    ink_hand(ctx, 530, 260+150*pos, 0.8, 2.2)
    quote(ctx, '"That\'s okay. Put it back one notch."', 1300, 840, 50, s.ep(0.0, 0.12), maxw=900)
    if s.lt > s.at(0.85): bigword(ctx, 'your heart doesn\'t', 520, 160, 60, c('hivis'), s.lt, s.at(0.85), box=(0.04, 0.05, 0.14, 0.8))

def gear_lever(ctx, x, y, down, s_=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
    rrect(ctx, -90, -340, 180, 680, 30); fill(ctx, (0.05, 0.05, 0.06, 1))
    ltext(ctx, 'UP', 0, -370, 44, (1, 1, 1, 1), 'c'); ltext(ctx, 'DOWN', 0, 400, 44, (1, 1, 1, 1), 'c')
    ly = -220+440*down
    stroke_path(ctx, [(0, 0), (0, ly)], 26, (0.55, 0.56, 0.6, 1))
    ctx.arc(0, ly, 80, 0, 2*math.pi); fill(ctx, (0.92, 0.92, 0.94, 1))     # wheel-shaped knob
    ctx.arc(0, ly, 50, 0, 2*math.pi); fill(ctx, (0.75, 0.76, 0.8, 1)); ctx.arc(0, ly, 18, 0, 2*math.pi); fill(ctx, (0.5, 0.5, 0.55, 1))
    ctx.restore()

def sc_gear_insert(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.08, sh=1.0 if s.at(0.55) < s.lt < s.at(0.75) else 0.4)
    down = s.ep(0.45, 0.55)
    gear_lever(ctx, 640, 540, down)
    for i in range(3):
        on = s.lt > s.at(0.8+i*0.04)
        rrect(ctx, 1150+i*200, 420, 150, 150, 20); fill(ctx, (0.04, 0.04, 0.05, 1))
        rrect(ctx, 1165+i*200, 435, 120, 120, 14); fill(ctx, (0.25, 1, 0.4, 1) if on else (0.1, 0.2, 0.12, 1))
        if on: glow(ctx, 1225+i*200, 495, 160, (0.25, 1, 0.4), 0.35)
        ltext(ctx, ['NOSE', 'LEFT', 'RIGHT'][i], 1225+i*200, 620, 32, (0.9, 0.9, 0.9, 1), 'c')
    ctx.restore()
    ink_hand(ctx, 640+60, 540-220+440*down, 0.75, 0.5)
    if s.lt > s.at(0.82): bigword(ctx, 'down and locked', 1420, 800, 64, (0.4, 1, 0.5, 1), s.lt, s.at(0.86), box=(0.04, 0.05, 0.14, 0.8))

def sc_appr_insert(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, sh=0.4)
    on1 = s.lt > s.at(0.3); on2 = s.lt > s.at(0.6)
    for i, (lab, on) in enumerate([('APPR', on1), ('AUTO BRK', on2)]):
        x = 620+i*680
        rrect(ctx, x-180, 380, 360, 220, 24); fill(ctx, (0.18, 0.19, 0.22, 1))
        rrect(ctx, x-150, 410, 300, 160, 16); fill(ctx, (0.08, 0.08, 0.1, 1))
        ltext(ctx, lab, x, 470, 52, (1, 1, 1, 1), 'c')
        rrect(ctx, x-90, 500, 180, 30, 8); fill(ctx, (0.25, 1, 0.4, 1) if on else (0.1, 0.2, 0.12, 1))
        if on: glow(ctx, x, 515, 160, (0.25, 1, 0.4), 0.3)
    ctx.restore()
    if s.lt > s.at(0.82):
        bigword(ctx, 'The plane sees the runway', 960, 790, 60, c('cream'), s.lt, s.at(0.8), box=(0.04, 0.05, 0.14, 0.8))
        bigword(ctx, 'You can\'t', 960, 900, 70, c('red'), s.lt, s.at(0.92), box=(0.04, 0.05, 0.14, 0.8))

def windshield_fog(ctx, a, t):
    """Cross-fade to the painted fog cockpit (same framing)."""
    if a > 0: bgimg(ctx, 'cockpitfog', alpha=a)

def sc_into_fog(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.10, cy=H*0.45, sh=0.8); bgimg(ctx, 'cockpit', bright=0.85)
    windshield_fog(ctx, s.ep(0.05, 0.5), s.T)
    you_cockpit(ctx, s.T); ctx.restore()
    for i, w_ in enumerate(['No ground', 'No lights', 'No horizon']):
        bigword(ctx, w_, 1300, 700+i*100, 60, c('cream'), s.lt, s.at(0.55+i*0.1), box=(0.04, 0.05, 0.14, 0.75))

def sc_callout_fog(ctx, s):
    bgimg(ctx, 'cockpitfog', z=1.25, cy=0.35, bright=0.8)
    fog(ctx, 0.3, (0.55, 0.57, 0.6), s.T)
    callout(ctx, '1,000', s.lt, s.at(0.82), size=300)
    if s.lt < s.at(0.8): bigword(ctx, 'the plane calls out the height', 960, 520, 60, c('cream'), s.lt, s.at(0.4), box=(0.04, 0.05, 0.14, 0.75))

def sc_speed_fog(ctx, s):
    bgimg(ctx, 'fogrunway', z=1.5+0.2*s.k, cy=0.7, bright=0.6)
    fog(ctx, 0.75, (0.55, 0.57, 0.6), s.T*3)
    callout(ctx, '500', s.lt, s.at(0.0), t1=s.at(0.3), size=300)
    if s.lt > s.at(0.55):
        bigword(ctx, '70 m every second', 960, 540, 100, c('hivis'), s.lt, s.at(0.6), box=(0.04, 0.05, 0.14, 0.8))
    for i in range(10):   # streaking fog
        y = (i*137 + s.T*900) % H; ctx.move_to(0, y); ctx.line_to(W, y+40); ctx.set_line_width(2); ctx.set_source_rgba(1, 1, 1, 0.06); ctx.stroke()

def heartbeat_vignette(ctx, t, a):
    b = max(0, math.sin(t*7.5))**8
    g = cairo.RadialGradient(W/2, H/2, H*0.3, W/2, H/2, H*0.9); g.add_color_stop_rgba(0, 0.5, 0, 0, 0); g.add_color_stop_rgba(1, 0.5, 0, 0, a*(0.4+0.5*b))
    ctx.set_source(g); ctx.paint()

def sc_hand_stick(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.15, cx=W*0.5, cy=H*0.6, sh=1.5)
    pullk = 0.10*s.ep(0.55, 0.95)
    sidestick(ctx, 1000, 1060, 1.6, tilt=-pullk, hand=True, t=s.T)
    ctx.restore()
    heartbeat_vignette(ctx, s.T, 0.8)
    bigword(ctx, 'pull?', 1450, 330, 120, c('cream'), s.lt, s.at(0.72))

def sc_dont_flash(ctx, s):
    if s.lt < s.at(0.25):
        bgimg(ctx, 'cockpitfog', z=1.25, cy=0.35, bright=0.8); fog(ctx, 0.3, (0.55, 0.57, 0.6), s.T)
        callout(ctx, '400', s.lt, s.at(0.0), size=300); return
    # flashback: the captain on the cockpit floor, desaturated
    ctx.save(); cam_push(ctx, s, 1.15, 1.3, cx=W*0.62, cy=H*0.72, sh=0.6); captain_floor(ctx, s, 1.0, 1.0, s.T); ctx.restore()
    ctx.save(); ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); ctx.set_source_rgba(0.5, 0.5, 0.5, 0.8); ctx.paint(); ctx.restore()
    ctx.set_source_rgba(0.2, 0.2, 0.22, 0.35); ctx.paint()
    bigword(ctx, '"Don\'t."', 960, 520, 200, c('cream'), s.lt, s.at(0.82))

def sc_disconnect_card(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.05, sh=0.4)
    f = s.ep(0.25, 0.4); tilt = -0.25*f
    sidestick(ctx, 520, 1000, 1.2, tilt=tilt, hand=True, t=s.T)
    off = s.lt > s.at(0.42)
    screen(ctx, 1000, 220, 760, 360, RED if off else GREEN)
    if not off: ltext(ctx, 'AP1  ON', 1380, 420, 90, GREEN, 'c', mono=True)
    elif (s.T % 0.5) < 0.3: ltext(ctx, 'AP OFF', 1380, 420, 110, RED, 'c', mono=True)
    ctx.restore()
    if s.lt > s.at(0.15): bigword(ctx, 'push or pull hard', 1380, 720, 60, c('cream'), s.lt, s.at(0.15), box=(0.04, 0.05, 0.14, 0.8))
    if s.lt > s.at(0.55): bigword(ctx, 'it gives you control', 1380, 840, 60, c('hivis'), s.lt, s.at(0.55), box=(0.04, 0.05, 0.14, 0.8))
    if off and (s.T % 0.5) < 0.25: ctx.set_source_rgba(1, 0.05, 0.05, 0.12); ctx.paint()

def sc_hands_knees(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, cx=W*0.45, cy=H*0.6, sh=0.8)
    side_cockpit_bg(ctx, s, 0.4); fog(ctx, 0.25, (0.55, 0.57, 0.6), s.T)
    side_seat(ctx, 760, 760, 1.5)
    k = s.ep(0.15, 0.35)
    P = seated(s.T, breathe=0.3)
    up = (-0.9, -0.3); down = (0.6, 1.4)
    P['armN'] = dict(P['armN']); sh = P['armN']['sh']
    a1 = up[0]+(down[0]-up[0])*k; a2 = up[1]+(down[1]-up[1])*k
    el = (sh[0]+78*math.sin(a1+math.pi/2*0)+40, sh[1]+60); wr = (P['legN']['knee'][0]-10, P['legN']['knee'][1]-10)
    el = (sh[0]+(60 if k > 0.5 else 110), sh[1]+(70 if k > 0.5 else -20)); wr = (wr[0]*k+(sh[0]+150)*(1-k), wr[1]*k+(sh[1]-80)*(1-k))
    P['armN'].update(el=el, wr=wr, hand=wr); P['armF'] = P['armN']
    ink_fig(ctx, 760, 760+160*1.5*0+0, 1.5, P, 1, 'you', wind=0.1)
    ctx.restore()
    callout(ctx, '200', s.lt, s.at(0.62), t1=s.at(0.8), size=200, y=230)
    callout(ctx, '100', s.lt, s.at(0.82), size=200, y=230)

def thrust_levers(ctx, x, y, back_=0.0):
    ctx.save(); ctx.translate(x, y)
    rrect(ctx, -300, -360, 600, 720, 30); fill(ctx, (0.05, 0.05, 0.06, 1))
    for lab, yy in (('CLB', -220), ('IDLE', 230)): ltext(ctx, lab, -330, yy+14, 40, (1, 1, 1, 1), 'r')
    ly = -220+450*back_
    for sx in (-1, 1):
        stroke_path(ctx, [(sx*90, 300), (sx*90, ly)], 30, (0.55, 0.56, 0.6, 1))
        rrect(ctx, sx*90-75, ly-50, 150, 100, 26); fill(ctx, (0.18, 0.18, 0.2, 1))
    ctx.restore()

def sc_retard(ctx, s):
    if s.lt < s.at(0.38):
        bgimg(ctx, 'fogrunway', z=1.3, cy=0.7, bright=0.6); fog(ctx, 0.6, (0.55, 0.57, 0.6), s.T*3)
        for i, n in enumerate(['50', '30', '20']): callout(ctx, n, s.lt, s.at(i*0.11), t1=s.at(i*0.11+0.1), size=280)
        return
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.05, sh=1.2)
    thrust_levers(ctx, 760, 560, 0.0)
    ctx.restore()
    for i in range(2): bigword(ctx, 'RETARD', 1450, 380+i*170, 120, c('hivis'), s.lt, s.at(0.42+i*0.1), box=(0.04, 0.05, 0.14, 0.85))
    if s.lt > s.at(0.72): bigword(ctx, '= levers to idle', 1450, 760, 54, c('cream'), s.lt, s.at(0.72))

def sc_flare(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.05, sh=1.2)
    b = s.ep(0.05, 0.35); thrust_levers(ctx, 960, 560, b)
    ctx.restore()
    ink_hand(ctx, 960+40, 560-220+450*b+10, 0.8, 1.2)
    if s.lt > s.at(0.82):
        ctx.set_source_rgba(0, 0, 0, s.ep(0.82, 1.0)); ctx.paint()

def sc_touchdown(ctx, s):
    hit1 = s.at(0.0); hit2 = s.at(0.2)
    sh = 26*math.exp(-max(0, s.lt-hit1)*4)+18*math.exp(-max(0, s.lt-hit2)*4) if s.lt > hit1 else 0
    ctx.save(); cam_push(ctx, s, 1.15, 1.0, cy=H*0.6, sh=sh+1); bgimg(ctx, 'fogrunway'); ctx.restore()
    fog(ctx, 0.45, (0.55, 0.57, 0.6), s.T*3)
    if s.lt > hit1 and s.lt < hit1+0.15: ctx.set_source_rgba(1, 1, 1, 0.35); ctx.paint()
    bigword(ctx, 'BANG', 600, 330, 140, c('cream'), s.lt, hit1+0.05)
    if s.lt > s.at(0.6): bigword(ctx, 'brakes', 1350, 750, 90, c('hivis'), s.lt, s.at(0.62), box=(0.04, 0.05, 0.14, 0.8))

def sc_groundspeed(ctx, s):
    panel_bg(ctx, s)
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, sh=1.0*(1-s.k))
    screen(ctx, 460, 220, 1000, 520, GREEN)
    ltext(ctx, 'GROUND SPEED', 960, 330, 56, (1, 1, 1, 1), 'c', mono=True)
    seq = [(0.45, 120), (0.6, 80), (0.75, 40), (0.88, 0)]
    v = 140
    for f, val in seq:
        if s.lt > s.at(f): v = val
    ltext(ctx, '%d' % v, 960, 600, 220, GREEN if v else (1, 1, 1, 1), 'c', mono=True)
    ctx.restore()

def sc_fire_trucks(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.06, cy=H*0.55, sh=0.3); bgimg(ctx, 'fogrunway'); ctx.restore()
    fog(ctx, 0.35, (0.55, 0.57, 0.6), s.T)
    k = s.ep(0.05, 0.8)
    for i, (x0, x1) in enumerate([(1150, 1450), (1250, 1700)]):
        kk = max(0, k-i*0.2)/(1-i*0.2) if k > i*0.2 else 0
        x = x0+(x1-x0)*kk; y = 420+260*kk; r = 20+90*kk
        for dx in (-r*0.6, r*0.6): glow(ctx, x+dx, y, r, (1, 0.85, 0.3), 0.6)
        if (s.T*3+i) % 1 < 0.5: glow(ctx, x, y-r*0.9, r*0.9, (1, 0.25, 0.15), 0.5)
    if s.lt > s.at(0.6): glow(ctx, 960, 900, 300, (1, 1, 0.9), 0.25*s.ep(0.6, 0.9))
    bigword(ctx, 'dead on the centre line', 700, 220, 64, c('cream'), s.lt, s.at(0.65), box=(0.04, 0.05, 0.14, 0.75))

def sc_applause(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.08, cy=H*0.45, sh=0.6); bgimg(ctx, 'cabin', bright=1.25)
    cabin_pax(ctx, s.T, 1.0, clap=1.0 if s.lt > s.at(0.15) else 0); ctx.restore()
    glow(ctx, 960, 300, 600, (1, 0.9, 0.7), 0.12)

def sc_poll_card(ctx, s):
    bgimg(ctx, 'cabin', z=1.2, bright=0.4)
    ctx.save()
    if card(ctx, 160, 130, 1600, 820, ease(prog(s.lt, 0.05, 0.35))):
        ltext(ctx, '"I could land a passenger plane"', 70, 100, 58, CARD_INK)
        ltext(ctx, 'with help from the tower · YouGov poll, 2023', 70, 160, 36, CARD_RED)
        for i, (lab, frac, f) in enumerate([('all Americans', 0.32, 0.15), ('men', 0.46, 0.42)]):
            k = s.ep(f, f+0.12); y = 290+i*200
            ltext(ctx, lab, 70, y+60, 46, CARD_INK)
            rrect(ctx, 420, y, 1000, 90, 14); ctx.set_source_rgba(0.85, 0.84, 0.8, 1); ctx.fill()
            rrect(ctx, 420, y, max(30, 1000*frac*k), 90, 14); ctx.set_source_rgba(*(CARD_RED if i else (0.95, 0.55, 0.15, 1))); ctx.fill()
            if k > 0.9: ltext(ctx, ['32%', '46%'][i], 440+1000*frac, y+62, 44, CARD_INK)
        if s.lt > s.at(0.8): ltext(ctx, 'pilots: 😂'.replace('😂', 'very funny'), 70, 740, 52, CARD_INK)
    ctx.restore()

def sc_reality_card(ctx, s):
    bgimg(ctx, 'fogrunway', z=1.2, bright=0.4)
    ctx.save()
    if card(ctx, 160, 140, 1600, 800, ease(prog(s.lt, 0.05, 0.35))):
        ltext(ctx, 'By hand, zero training:', 70, 110, 60, CARD_INK)
        ltext(ctx, 'very likely a crash', 70, 200, 78, CARD_RED)
        ltext(ctx, 'experts\' view, even in clear weather', 70, 260, 34, (0.4, 0.4, 0.42, 1))
        k = s.ep(0.6, 0.9)
        ltext(ctx, 'the last 2 minutes', 70, 420, 50, CARD_INK)
        for i in range(8):
            if k*8 > i:
                rrect(ctx, 70+i*110, 480, 90, 90, 12); ctx.set_source_rgba(0.95, 0.55, 0.15, 1); ctx.fill()
                ltext(ctx, 'yr', 115+i*110, 540, 30, (1, 1, 1, 1), 'c')
        if k > 0.5: ltext(ctx, '= years of training', 70, 650, 50, CARD_INK)
    ctx.restore()

def sc_calm_cockpit(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.08, cy=H*0.5, sh=0.3); bgimg(ctx, 'cockpit')
    windshield_fog(ctx, 0.6, s.T)
    you_cockpit(ctx, s.T); ctx.restore()
    for i, (w_, f) in enumerate([('You listened', 0.25), ('kept still', 0.42), ('trusted it', 0.62)]):
        bigword(ctx, w_, 1300, 300+i*130, 72, c('cream') if i < 2 else c('hivis'), s.lt, s.at(f), box=(0.04, 0.05, 0.14, 0.75))

def sc_hardest_skill(ctx, s):
    bgimg(ctx, 'fogrunway', z=1.1+0.1*s.k, bright=0.45)
    bigword(ctx, 'the hardest skill of all', 960, 540, 100, c('cream'), s.lt, s.at(0.2))

def sc_outro_question(ctx, s):
    ctx.save(); cam_push(ctx, s, 1.0, 1.15, cx=W*0.5, cy=H*0.6, sh=0.8)
    panel_bg(ctx, s); sidestick(ctx, 1000, 1060, 1.6, hand=s.lt < s.at(0.85), t=s.T)
    ctx.restore()
    heartbeat_vignette(ctx, s.T, 0.5*(1-s.ep(0.8, 1.0)))
    bigword(ctx, '400 ft · blind', 960, 200, 70, c('cream'), s.lt, s.at(0.05), box=(0.04, 0.05, 0.14, 0.8))
    bigword(ctx, 'Would you have let go?', 960, 330, 96, c('hivis'), s.lt, s.at(0.55), box=(0.04, 0.05, 0.14, 0.85))
    if s.lt > s.at(0.9):
        bigword(ctx, 'Tell me in the comments', 960, 470, 56, c('cream'), s.lt, s.at(0.9))
