"""Teaser Short 1 (coded 3D version): edit Blender frame sequences, captions, end card, sound design, mix.
Usage: python3 short1.py ANIM_DIR OUT.mp4
ANIM_DIR holds Blender sequences up/ wide/ down/ edge/ phone/ eyes2/ hands/ sleep/ (720x1280 PNG) and still_room.png."""
import sys, os, re, json, subprocess, wave, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt

ANIM, OUT = sys.argv[1], sys.argv[2]
EP = os.environ['EP_DIR']  # episode working folder (see code/engine_v4/README.md)
VO = f'{EP}/vo_short1'; SFX = f'{EP}/sfx'; MUS = f'{EP}/music/short1_tense_clarinet.mp3'
W, H, FPS, SR = 1080, 1920, 24, 48000
TMP = os.path.join(os.environ.get('TE_TMP', '/tmp/te'), 'short1_build_' + os.path.splitext(os.path.basename(OUT))[0]); os.makedirs(TMP, exist_ok=True)
FONT_B = os.path.join(os.environ.get('FONT_DIR', '/usr/share/fonts/opentype/inter'), 'InterDisplay-Bold.otf')
FONT_M = os.path.join(os.environ.get('FONT_DIR', '/usr/share/fonts/opentype/inter'), 'InterDisplay-Medium.otf')
RED = (220, 30, 30)

# ---------------------------------------------------------------- narration timeline
LINES = [  # take, start (s), sentences with their (start, end) inside the take, from silencedetect
    ('t1v2', 0.10, [("You're hanging from a white cable.", 0.0, 2.05), ("Eighty metres above a dark floor.", 2.10, 4.30), ("Your arms are burning.", 4.69, 6.20),
                  ("Above you, a soft blue light glows on the edge of a cliff.", 6.75, 10.21), ("That light?", 10.77, 11.14), ("It's your phone.", 11.87, 12.53),
                  ("And the cliff is your kitchen counter.", 13.10, 15.03)]),
    ('t2', 15.70, [("And below you, in the dark, two eyes have just opened.", 0.0, 3.59), ("They belong to your cat.", 4.39, 5.40),
                   ("You've fed it every single day for four years.", 6.06, 8.79), ("Tonight, it has no idea who you are.", 9.48, 12.11)]),
    ('t3', 29.00, [("Three hours ago, you were asleep in your own bed.", 0.0, 2.87), ("Now you're two centimetres tall,", 3.42, 5.57),
                   ("and the cat isn't even the thing most likely to kill you.", 5.78, 8.75)]),
]
TOTAL = 41.8

# ---------------------------------------------------------------- shot list: (start, end, kind, args)
SHOTS = [
    (0.00, 4.40, 'seq', dict(d='up', a=1, b=80)),
    (4.40, 6.60, 'seq', dict(d='hands', a=1, b=48)),
    (6.60, 10.60, 'seq', dict(d='edge', a=1, b=60)),
    (10.60, 13.10, 'seq', dict(d='phone', a=1, b=60)),
    (13.10, 15.10, 'seq', dict(d='wide', a=10, b=60)),
    (15.10, 19.80, 'seq', dict(d='down', a=1, b=84, hold=1.2)),
    (19.80, 22.60, 'seq', dict(d='eyes2', a=1, b=67)),
    (22.60, 25.30, 'seq', dict(d='up', a=84, b=30)),                 # pull back (reversed)
    (25.30, 28.10, 'seq', dict(d='eyes2', a=30, b=72)),
    (28.10, 28.90, 'rewind', dict(src=[('eyes2', 72, 1), ('down', 84, 1), ('wide', 60, 1), ('up', 84, 1)])),
    (28.90, 33.30, 'seq', dict(d='sleep', a=1, b=96)),
    (33.30, 35.90, 'still', dict(f='still_room.png', z0=1.00, z1=1.08)),
    (35.90, 38.40, 'seq', dict(d='eyes2', a=40, b=72)),
    (38.40, TOTAL, 'card', dict(bg=('up', 60))),
]

TRANS = {1: 'zoom', 2: 'whip_u', 3: 'zoom', 4: 'whip_l', 5: 'whip_d', 6: 'zoom', 7: 'whip_u', 10: 'flash', 11: 'whip_l', 13: 'black'}
PUNCH = [(35.90, 0.035), (19.0, 0.02)]       # hard-cut punch-ins (time, zoom)
TW = 6                                       # frames each side of a transition

def frames(d):
    p = os.path.join(ANIM, d); return sorted(f for f in os.listdir(p) if f.endswith('.png'))

def load(d, i):
    fs = frames(d); i = max(1, min(len(fs), i))
    return Image.open(os.path.join(ANIM, d, fs[i - 1])).convert('RGB')

_cache = {}
def lo(d, i):
    k = (d, i)
    if k not in _cache:
        if len(_cache) > 400: _cache.clear()
        _cache[k] = np.asarray(load(d, i), np.float32)
    return _cache[k]

def sample(d, x):
    """frame at fractional index x (1-based), linear blend of neighbours"""
    i = int(math.floor(x)); t = x - i
    a = lo(d, i)
    if t < 1e-3: return a
    return a*(1 - t) + lo(d, i + 1)*t

def grade(img):
    """720x1280 float -> 1080x1920 uint8: upscale, gentle contrast, vignette, fine grain (no particles)"""
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
    x = np.asarray(im, np.float32)/255.0
    x = np.clip((x - 0.5)*1.06 + 0.5, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W/2)/(W/2))**2*0.8 + ((yy - H/2)/(H/2))**2*0.6)
    x *= (1 - 0.30*np.clip(r - 0.35, 0, 1)**1.5)[..., None]
    x += np.random.default_rng(len(_cache)).normal(0, 0.010, (H, W, 1))
    return (np.clip(x, 0, 1)*255).astype(np.uint8)

VIG = None
def shot_frames(t0, t1, kind, a):
    n = int(round((t1 - t0)*FPS))
    if kind == 'seq':
        d = a['d']; hold = int(round(a.get('hold', 0)*FPS)); m = n - hold
        for k in range(n):
            if k < hold: x = a['a']
            else: x = a['a'] + (a['b'] - a['a'])*((k - hold)/max(1, m - 1))
            yield grade(sample(d, x))
    elif kind == 'rewind':   # fast reversed montage with motion blur and a darkening dip
        srcs = a['src']
        for k in range(n):
            s = srcs[min(len(srcs) - 1, k*len(srcs)//n)]
            u = (k % (n//len(srcs)))/(n//len(srcs))
            x0 = s[1] + (s[2] - s[1])*u
            acc = sum(sample(s[0], max(1, x0 - j*3)) for j in range(4))/4
            g = grade(acc).astype(np.float32)
            g *= 0.55 + 0.45*abs(math.cos(math.pi*k/n))
            g[..., 0] = np.roll(g[..., 0], 6, axis=1); g[..., 2] = np.roll(g[..., 2], -6, axis=1)
            yield np.clip(g, 0, 255).astype(np.uint8)
    elif kind == 'still':
        src = Image.open(os.path.join(ANIM, a['f'])).convert('RGB').resize((W, H), Image.LANCZOS)
        for k in range(n):
            z = a['z0'] + (a['z1'] - a['z0'])*(k/max(1, n - 1))
            cw, ch = W/z, H/z; x0 = (W - cw)/2; y0 = (H - ch)*0.55
            im = src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, 2*int(H/2)), Image.LANCZOS)
            x = np.asarray(im, np.float32)
            yield grade(x)
    elif kind == 'card':
        bg = Image.fromarray(grade(lo(*a['bg']))).filter(ImageFilter.GaussianBlur(28))
        bg = Image.fromarray((np.asarray(bg, np.float32)*0.55).astype(np.uint8))
        for k in range(n):
            yield np.asarray(card(bg, k/FPS))

def wrap(dr, text, font, maxw):
    words = text.split(); lines = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if dr.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def card(bg, t):
    """dark glass card: 'The full story is on my channel' + exact title in regular red"""
    im = bg.copy(); a = min(1.0, t/0.35)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = 90, 640, W - 90, 1290
    glass = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(30))
    glass = Image.fromarray((np.asarray(glass, np.float32)*0.45 + 14).clip(0, 255).astype(np.uint8))
    m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), 36, fill=int(235*a))
    im.paste(glass, (x0, y0), m)
    dr.rounded_rectangle((x0, y0, x1, y1), 36, outline=(255, 255, 255, int(40*a)), width=2)
    f1 = ImageFont.truetype(FONT_M, 46); f2 = ImageFont.truetype(FONT_B, 76)
    dr.text((W/2, y0 + 95), 'Full video on my channel', font=f1, fill=(200, 202, 210, int(255*a)), anchor='mm')
    title = 'What If You Woke Up 2cm Tall?'
    lines = wrap(dr, title, f2, x1 - x0 - 110); yy = y0 + 200
    for ln in lines:
        dr.text((W/2, yy), ln, font=f2, fill=(246, 244, 238, int(255*min(1, max(0, (t - 0.25)/0.35)))), anchor='mm'); yy += 92
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    return im

# ---------------------------------------------------------------- captions (phrase chunks, timed by characters inside each sentence)
CAPS = []
for take, t0, sents in LINES:
    if take == 't4': continue          # the end card carries the title
    for text, s, e in sents:
        words = text.split(); chunks = []; cur = []
        for w_ in words:
            cur.append(w_)
            if len(' '.join(cur)) >= 14 or w_.endswith((',', '.', '?')): chunks.append(' '.join(cur)); cur = []
        if cur: chunks.append(' '.join(cur))
        tot = sum(len(c) for c in chunks); tt = t0 + s
        for c in chunks:
            d = (e - s)*len(c)/tot; CAPS.append((tt, tt + d, c)); tt += d
FC = ImageFont.truetype(FONT_B, 74)
def caption(fr, t):
    cur = [c for c in CAPS if c[0] <= t < c[1] + 0.06]
    if not cur: return fr
    a, b, text = cur[-1]
    im = Image.fromarray(fr); dr = ImageDraw.Draw(im)
    pop = min(1.0, (t - a)/0.08)
    f = FC if pop >= 1 else ImageFont.truetype(FONT_B, int(74*(0.9 + 0.1*pop)))
    y = int(H*0.70)
    dr.text((W/2, y), text.upper(), font=f, fill=(250, 248, 240), anchor='mm', stroke_width=7, stroke_fill=(10, 10, 14))
    return np.asarray(im)

# ---------------------------------------------------------------- render video
def _dirblur(img, dx, dy):
    """motion blur along (dx, dy) px, done at quarter size"""
    L = int(max(abs(dx), abs(dy))/4)
    if L < 2: return img
    sm = cv2.resize(img, (W//4, H//4), interpolation=cv2.INTER_AREA)
    k = np.zeros((2*L + 1, 2*L + 1), np.float32)
    cv2.line(k, (L - int(dx/8), L - int(dy/8)), (L + int(dx/8), L + int(dy/8)), 1.0, 1); k /= k.sum()
    sm = cv2.filter2D(sm, -1, k, borderType=cv2.BORDER_REFLECT)
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)

def _shift(img, ox, oy):
    M = np.float32([[1, 0, ox], [0, 1, oy]]); return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_CONSTANT)

def _zoom(img, z, n=1, spread=0.0):
    acc = None
    for j in range(n):
        zz = z*(1 + spread*j/max(1, n - 1))
        M = cv2.getRotationMatrix2D((W/2, H/2), 0, zz); w_ = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        acc = w_.astype(np.float32) if acc is None else acc + w_
    return (acc/n).astype(np.uint8)

def transition(kind, A, B, p):
    e = p*p*(3 - 2*p); sp = math.sin(p*math.pi)
    if kind in ('whip_l', 'whip_u', 'whip_d'):
        if kind == 'whip_l': v = (-W, 0)
        elif kind == 'whip_u': v = (0, H)
        else: v = (0, -H)
        a = _shift(A, v[0]*e, v[1]*e); b = _shift(B, v[0]*(e - 1), v[1]*(e - 1))
        # A leaves, B enters: they tile the frame, so add them where each one covers
        m = np.zeros((H, W, 1), np.float32)
        if v[0]: m[:, :max(0, min(W, int(W*(1 - e))))] = 1        # A still covers the left part
        elif v[1] > 0: m[max(0, min(H, int(H*e))):] = 1            # moving down: A covers the lower part
        else: m[:max(0, min(H, int(H*(1 - e))))] = 1
        out = (a*m + b*(1 - m)).astype(np.uint8)
        return _dirblur(out, 520*sp if v[0] else 0, 0 if v[0] else 520*sp)
    if kind == 'zoom':
        if p < 0.5: return _zoom(A, 1 + 2.5*(p*2)**2, n=6, spread=0.25*sp)
        return _zoom(B, 1.8 - 0.8*((p - 0.5)*2)*(2 - (p - 0.5)*2), n=6, spread=0.25*sp)
    if kind == 'flash':
        x = (A if p < 0.5 else B).astype(np.float32); w_ = max(0, 1 - abs(p - 0.5)*3.2)
        w_ *= 0.5; return np.clip(x*(1 - w_) + np.array([235, 225, 205], np.float32)*w_, 0, 255).astype(np.uint8)   # soft warm flash, never pure white
    if kind == 'black':
        x = (A if p < 0.5 else B).astype(np.float32); return (x*min(1, abs(p - 0.5)*2.2)).astype(np.uint8)
    return A if p < 0.5 else B

def render_video(path):
    fd = os.path.join(TMP, 'f'); os.makedirs(fd, exist_ok=True)
    starts = []; k = 0
    for si, (t0, t1, kind, a) in enumerate(SHOTS):
        starts.append(k)
        for fr in shot_frames(t0, t1, kind, a):
            cv2.imwrite(os.path.join(fd, f'{k:05d}.jpg'), cv2.cvtColor(np.ascontiguousarray(fr), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95]); k += 1
        print('shot', kind, a.get('d', ''), 'done at frame', k, flush=True)
    NF = k; card0 = starts[-1]
    rd = lambda i: cv2.cvtColor(cv2.imread(os.path.join(fd, f'{min(NF - 1, max(0, i)):05d}.jpg')), cv2.COLOR_BGR2RGB)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for k in range(NF):
        fr = None
        for si, b in enumerate(starts):
            kind = TRANS.get(si)
            if kind and b - TW <= k < b + TW:
                fr = transition(kind, rd(min(k, b - 1)), rd(max(k, b)), (k - (b - TW) + 0.5)/(2*TW)); break
        if fr is None: fr = rd(k)
        t = k/FPS
        for tp, zp in PUNCH:                    # quick punch-in on a hard cut, settles in 0.3 s
            if tp <= t < tp + 0.3:
                fr = _zoom(fr, 1 + zp*(1 - (t - tp)/0.3)**2)
        if k < card0: fr = caption(fr, t)
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
    p.stdin.close(); p.wait(); return NF

# ---------------------------------------------------------------- sound
def dec(f, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', f] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(float)
def db(v): return 10**(v/20)
def lp(x, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def norm(x): return x/(np.abs(x).max() + 1e-9)
def rms_db(x): return 20*np.log10(np.sqrt(np.mean(x**2)) + 1e-12)
N = int(TOTAL*SR) + SR
def lay(buf, x, at, g=0.0, fi=0.02, fo=0.05, dur=None):
    if dur: x = x[:int(dur*SR)]
    x = x.copy(); a = int(fi*SR); b = int(fo*SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b and len(x) > b: x[-b:] *= np.linspace(1, 0, b)
    i = int(at*SR); j = min(N, i + len(x)); buf[i:j] += x[:j - i]*db(g)
def sfx(name, off=0.0):
    x = dec(os.path.join(SFX, name)); x = x[int(off*SR):]
    thr = 0.02*np.abs(x).max(); x = x[np.argmax(np.abs(x) > thr):] if np.abs(x).max() > 0 else x
    return norm(x)

def render_audio(path):
    vo = np.zeros(N); mus = np.zeros(N); fx = np.zeros(N)
    for take, t0, _ in LINES:
        x = dec(os.path.join(VO, take + '_st.wav')); x *= db(-20 - rms_db(x[np.abs(x) > 0.01]))   # VO speech level about -20 dB rms
        lay(vo, x, t0, 0, 0.005, 0.05)
    # music: tense clarinet cue under the kitchen part, gone for the rewind, back softly for bedroom + card
    m = dec(MUS); m *= db(-20 - rms_db(m)) * db(-9)      # about 15 dB under the voice (plane mix was ~13 dB: ~20% quieter)
    lay(mus, m[:int(28.3*SR)], 0.0, 0, 0.6, 0.5)
    lay(mus, m[int(30*SR):int((30 + TOTAL - 29.2)*SR)], 29.2, -2, 1.2, 2.2)
    # ducking: -4 dB more under speech
    env = np.convolve(np.abs(vo), np.ones(4800)/4800, 'same'); duck = np.where(env > 0.01, db(-6), 1.0)
    duck = np.convolve(duck, np.ones(9600)/9600, 'same'); mus *= duck
    # ambience: fridge hum + room tone in the kitchen, quiet room + clock in the bedroom
    hum = lp(sfx('fridge_hum_1.mp3'), 1200); hum = norm(np.tile(hum, 3))
    lay(fx, hum[:int(28.3*SR)], 0.0, -36, 1.0, 0.4)
    lay(fx, norm(lp(sfx('room_tone_0.mp3'), 4000))[:int(28.3*SR)], 0.0, -40, 1.0, 0.4)
    drip = sfx('water_drip_0.mp3')                         # the far-off dripping tap (the story's running mystery)
    for t in (2.2, 9.4, 16.6, 23.8): lay(fx, lp(drip[:int(1.2*SR)], 2500), t, -34, 0.01, 0.4)
    creak = sfx('rope_creak_0.mp3')
    for t, o in ((0.9, 0.0), (5.6, 3.0), (13.4, 6.0), (23.0, 9.0)): lay(fx, lp(creak[int(o*SR):int((o + 1.6)*SR)], 5000), t, -26, 0.05, 0.3)
    lay(fx, sfx('breath_0.mp3')[:int(2.4*SR)], 4.3, -30, 0.2, 0.5)     # "your arms are burning"
    hb = sfx('heartbeat_3.mp3'); lay(fx, lp(np.tile(hb, 3)[:int(9*SR)], 400), 15.4, -24, 0.8, 1.5)
    lay(fx, lp(sfx('cat_growl_2.mp3'), 900), 18.2, -30, 0.3, 0.6)      # barely there, as the eyes open
    lay(fx, sfx('riser_3.mp3')[:int(4.5*SR)], 23.8, -28, 0.8, 0.1)
    lay(fx, sfx('tape_rewind_0.mp3')[:int(0.85*SR)], 28.05, -20, 0.02, 0.1)
    lay(fx, sfx('reverse_whoosh_0.mp3'), 28.2, -20)
    clock = sfx('clock_tick_0.mp3'); lay(fx, np.tile(clock, 2)[:int(9.4*SR)], 28.95, -34, 0.6, 0.6)
    lay(fx, norm(lp(sfx('room_tone_1.mp3'), 3000))[:int(16*SR)], 28.95, -40, 0.8, 1.5)
    lay(fx, sfx('blanket_2.mp3')[:int(1.8*SR)], 29.6, -32, 0.2, 0.4)
    lay(fx, sfx('whoosh_0.mp3'), 38.25, -26)
    for tb in (4.40, 6.60, 10.60, 13.10, 15.10, 19.80, 22.60, 33.30):   # whooshes on the moving transitions
        lay(fx, sfx(f'whoosh_{int(tb*10) % 4}.mp3')[:int(0.9*SR)], tb - 0.28, -27, 0.02, 0.2)
    fx *= db(6)
    mix = vo + mus + fx
    mix = hp(mix, 30); pk = np.abs(mix).max(); mix *= min(1.0, 0.89/pk)
    st_ = np.stack([mix, mix], 1)
    pcm = (np.clip(st_[:int(TOTAL*SR)], -1, 1)*32767).astype(np.int16)
    with wave.open(path, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
    for nm, b in (('vo', vo), ('music', mus), ('fx', fx)): print(nm, 'rms dB', round(rms_db(b[b != 0]) if np.any(b) else -99, 1))

if __name__ == '__main__':
    what = os.environ.get('ONLY', 'all')
    wav = f'{TMP}/mix.wav'; vid = f'{TMP}/video.mp4'
    if what in ('all', 'audio'): render_audio(wav)
    if what in ('all', 'video'): render_video(vid)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '192k',
                    '-shortest', OUT], check=True)
    print('WROTE', OUT)
