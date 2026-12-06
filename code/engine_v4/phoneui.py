"""Phone screen drawn into the phone_glass plate (perspective warp of a cairo UI canvas)."""
import math
import numpy as np, cv2, cairo
import ep03
CW, CH = 1000, 1600
# screen quad in design px (TL, TR, BR, BL); the canvas covers the top ~75% of the screen
QUAD = np.float32([(-330, 560), (1265, 448), (1833, 1300), (-538, 1300)])

def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi/2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    c.arc(x + r, y + h - r, r, math.pi/2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5*math.pi); c.close_path()

def text(c, s, x, y, size, col, anchor='c', bold=True):
    ep03.font(c, size, bold); e = c.text_extents(s)
    dx = {'l': -e.x_bearing, 'c': -e.width/2 - e.x_bearing, 'r': -e.width - e.x_bearing}[anchor]
    c.move_to(x + dx, y); c.set_source_rgba(*col); c.show_text(s); return e

KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '']
def key_xy(i):
    r, cl = divmod(i, 3); return 300 + cl*220, 640 + r*190

def draw(st):
    """st: dict(lit 0..1, mode 'lock'|'face'|'pin'|'msg', dots n, press (key index, k 0..1),
    typed str, msgs [(side, text, alpha)], status str, typing bool, t)"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s)
    lit = st.get('lit', 0.0)
    if lit <= 0.01: return None
    g = cairo.LinearGradient(0, 0, 0, CH)
    g.add_color_stop_rgba(0, 0.05, 0.08, 0.16, lit); g.add_color_stop_rgba(1, 0.02, 0.03, 0.07, lit)
    c.rectangle(0, 0, CW, CH); c.set_source(g); c.fill()
    W_ = (0.94, 0.95, 0.98, lit); DIM = (0.70, 0.74, 0.82, 0.8*lit)
    mode = st.get('mode', 'lock'); t = st.get('t', 0.0)
    if mode in ('lock', 'face'):
        text(c, st.get('clock', '4:58'), 680, 330, 150, W_)
        text(c, 'Saturday, 5 December', 680, 400, 34, DIM, bold=False)
        if mode == 'face':
            sh = st.get('shake', 0.0)*14*math.sin(t*40)
            c.save(); c.translate(680 + sh, 640)
            for a0 in (0, 1, 2, 3):
                c.save(); c.rotate(a0*math.pi/2); c.move_to(-60, -30); c.line_to(-60, -60); c.line_to(-30, -60)
                c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*W_); c.stroke(); c.restore()
            c.arc(-20, -10, 5, 0, 2*math.pi); c.arc(20, -10, 5, 0, 2*math.pi); c.set_source_rgba(*W_); c.fill()
            c.move_to(-22, 22); c.curve_to(-8, 32, 8, 32, 22, 22); c.set_line_width(6); c.stroke()
            c.restore()
            text(c, st.get('face_msg', 'Face not recognised'), 680, 790, 34, DIM, bold=False)
    elif mode == 'pin':
        text(c, 'Enter Passcode', 680, 330, 44, W_, bold=False)
        n = st.get('dots', 0)
        for i in range(6):
            x = 680 + (i - 2.5)*60
            c.arc(x, 420, 13, 0, 2*math.pi)
            if i < n: c.set_source_rgba(*W_); c.fill()
            else: c.set_line_width(3); c.set_source_rgba(*W_); c.stroke()
        pk, pa = st.get('press', (None, 0.0))
        for i, kk in enumerate(KEYS):
            if not kk: continue
            x, y = key_xy(i)
            c.arc(x, y, 78, 0, 2*math.pi)
            a = 0.16 + (0.70*pa if i == pk else 0.0)
            c.set_source_rgba(0.75, 0.80, 0.95, a*lit); c.fill()
            text(c, kk, x, y + 24, 70, W_, bold=False)
    elif mode == 'msg':
        rr(c, 380, 170, 600, 90, 20); c.set_source_rgba(0.12, 0.15, 0.22, lit); c.fill()
        text(c, 'Sam', 680, 230, 40, W_)
        y = 300
        for side, msg, al in st.get('msgs', []):
            if al <= 0: continue
            ep03.font(c, 40, True); e = c.text_extents(msg); bw = min(580, e.x_advance + 64); bh = 90
            x = 960 - bw if side == 'me' else 380
            rr(c, x, y, bw, bh, 40)
            if side == 'me': c.set_source_rgba(0.16, 0.48, 0.96, al*lit)
            else: c.set_source_rgba(0.24, 0.26, 0.32, al*lit)
            c.fill()
            text(c, msg, x + 32, y + 60, 40, (1, 1, 1, al*lit), anchor='l')
            y += bh + 22
        if st.get('status'):
            text(c, st['status'], 960, y + 8, 30, DIM, anchor='r', bold=False); y += 50
        if st.get('typing'):
            rr(c, 380, y + 10, 170, 90, 40); c.set_source_rgba(0.24, 0.26, 0.32, lit); c.fill()
            for i in range(3):
                b = 0.5 + 0.5*math.sin(t*7 - i*0.9)
                c.arc(425 + i*40, y + 55 - 8*b, 11, 0, 2*math.pi); c.set_source_rgba(0.85, 0.87, 0.92, (0.45 + 0.5*b)*lit); c.fill()
        # input field
        rr(c, 380, 1060, 600, 90, 45); c.set_line_width(3); c.set_source_rgba(0.55, 0.6, 0.7, lit); c.stroke()
        typed = st.get('typed', '') or ''
        typed = typed[-22:]
        if typed: text(c, typed, 420, 1120, 38, W_, anchor='l')
        if int(t*2) % 2 == 0 and st.get('cursor', True):
            ep03.font(c, 38, True); xx = 420 + (c.text_extents(typed).x_advance if typed else 0) + 6
            c.rectangle(xx, 1082, 4, 50); c.set_source_rgba(0.3, 0.6, 1.0, lit); c.fill()
    s.flush()
    return np.ndarray((CH, s.get_stride()//4, 4), np.uint8, s.get_data())[:, :CW].astype(np.float32)/255

def fx(state_fn, glow=0.35):
    """pre-effect: warp the UI for state_fn(t) onto the glass"""
    cache = {}
    def f(im, d, t, u, k):
        L = draw(state_fn(t))
        if L is None: return im
        sh, sw = im.shape[:2]
        if sh not in cache:
            src = np.float32([(0, 0), (CW, 0), (CW, CH), (0, CH)])
            cache[sh] = cv2.getPerspectiveTransform(src, QUAD*k)
        Lw = cv2.warpPerspective(L, cache[sh], (sw, sh), flags=cv2.INTER_LINEAR)
        out = im*(1 - Lw[..., 3:4]*0.92) + Lw[..., :3]
        g = cv2.GaussianBlur(cv2.resize(Lw[..., :3], (sw//8, sh//8)), (0, 0), 6)
        return out + cv2.resize(g, (sw, sh))*glow
    return f
