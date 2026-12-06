"""Plane landing video: VO stem, score (one Eleven Music cue per section), CC0 sound design.
Usage: python3 sound03.py VO_DIR VONORM_DIR SFX_LIB MUSIC_DIR OUT_DIR"""
import sys, os, json, re, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ep03

SR = 48000
VO_DIR, VON, LIB, MUS, OUT = sys.argv[1:6]
META = json.load(open(os.path.join(LIB, 'library.json')))
WORDS = json.load(open(os.path.join(VO_DIR, 'words.json')))
TL = ep03.setup(VO_DIR); BY = {sh['id']: sh for sh in TL}
TOTAL = TL[-1]['start']+TL[-1]['dur']; N = int(TOTAL*SR)+SR
os.makedirs(OUT, exist_ok=True)

def dec(f, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', f] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(float)

def lufs(f):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.search(r'I:\s+(-?[\d.]+)', o[o.rindex('Summary'):]).group(1))

def db(v): return 10**(v/20)
def lp(x, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)

CACHE = {}
def S(tag, k=0, max_s=None, off=0.0, trim=True):
    """Library sound tag variant k -> mono, leading silence trimmed, peak normalised."""
    vs = META.get(tag) or []
    if not vs: print('  missing', tag); return None
    f = os.path.join(LIB, vs[k % len(vs)]['file']); key = (f, max_s, off, trim)
    if key in CACHE: return CACHE[key].copy()
    x = dec(f)
    if len(x) == 0: return None
    if trim: thr = 0.02*np.abs(x).max(); x = x[np.argmax(np.abs(x) > thr):]
    x = x[int(off*SR):]
    if max_s: x = x[:int(max_s*SR)]
    fd = min(len(x)//4, int(0.08*SR))
    if fd > 0: x[-fd:] *= np.linspace(1, 0, fd)
    x = x/(np.abs(x).max()+1e-9); CACHE[key] = x
    return x.copy()

class Mix:
    def __init__(s): s.buf = np.zeros(N)
    def add(s, x, at, g=0.0, peak=False):
        if x is None: return
        if peak:
            env = np.convolve(np.abs(x), np.ones(480)/480, 'same'); at -= np.argmax(env)/SR
        i = int(at*SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(N, i+len(x))
        if j > i: s.buf[i:j] += x[:j-i]*db(g)
    def bed(s, x, t0, t1, g, fade=0.8):
        if x is None or t1 <= t0: return
        L = int((t1-t0)*SR); out = np.zeros(L); xf = int(0.5*SR); pos = 0
        if len(x) < 4*xf: x = np.tile(x, int(4*xf/len(x))+2)
        while pos < L:
            seg = x.copy(); seg[:xf] *= np.linspace(0, 1, xf); seg[-xf:] *= np.linspace(1, 0, xf)
            e = min(L, pos+len(seg)); out[pos:e] += seg[:e-pos]; pos += len(seg)-xf
        f = min(int(fade*SR), L//2); out[:f] *= np.linspace(0, 1, f); out[-f:] *= np.linspace(1, 0, f)
        s.add(out, t0, g)

def vo0(sid): sh = BY[sid]; return sh['start']+sh['lead']
def st(sid): return BY[sid]['start']
def en(sid): sh = BY[sid]; return sh['start']+sh['dur']
def w(sid, word, n=0, end=False):
    """absolute time of the n-th word in line sid starting with `word`"""
    hits = [x for x in WORDS[sid]['words'] if re.sub(r'[^a-z0-9]', '', x[0].lower()).startswith(word.lower())]
    if not hits: print('  word not found', sid, word); return vo0(sid)
    h = hits[min(n, len(hits)-1)]; return vo0(sid)+(h[2] if end else h[1])

# ---------------- VO ----------------
vo = Mix()
for sh in TL:
    if sh['vo'] > 0: vo.add(dec(os.path.join(VON, sh['id']+'.wav')), vo0(sh['id']))

# ---------------- MUSIC ----------------
SEC = [('p01', 's01'), ('p02', 's08'), ('p03', 's16'), ('p04', 's26'), ('p05', 's33'), ('p06', 's38'),
       ('p07', 's44'), ('p08', 's51'), ('p09', 's53'), ('p10', 's57')]
GAIN = {'p01': 2.5, 'p02': 0, 'p03': 1, 'p04': 0, 'p05': 0, 'p06': 3, 'p07': 1, 'p08': 1, 'p09': 1, 'p10': 0}
mus = Mix(); sections = {}
for i, (cue, sid) in enumerate(SEC):
    f = os.path.join(MUS, cue+'.mp3'); x = dec(f); x *= db(-23-lufs(f)+GAIN[cue])
    t0 = st(sid); t1 = st(SEC[i+1][1]) if i+1 < len(SEC) else TOTAL
    sections[cue] = (t0, t1)
    if cue == 'p01':   # shift so the cue's big swell lands on the title card
        env = np.convolve(np.abs(x), np.ones(SR//2)/(SR//2), 'same'); pk = (int(50*SR)+np.argmax(env[int(50*SR):]))/SR
        s0 = st('title')+0.3-pk
        if s0 < 0: x = x[int(-s0*SR):]; s0 = 0.0
        end, fi, fo = en('title')+0.2, 1.5, 0.8; print('p01 peak', pk)
    elif cue == 'p08': s0, end, fi, fo = st('s53')-len(x)/SR, st('s53'), 1.0, 0.05   # end-aligned: dead silence at touchdown
    elif cue == 'p10': s0, end, fi, fo = t0-0.4, TOTAL, 2.0, 4.0
    else: s0, end, fi, fo = t0-0.4, t1+1.2, 1.0, 2.0
    if cue == 'p07': end = st('s51')+2.5; fo = 3.0   # fog cue fades under the final crescendo
    d = min(len(x)/SR, end-s0); x = x[:int(d*SR)].copy()
    a = int(fi*SR); b = int(min(fo, d/2)*SR)
    x[:a] *= np.linspace(0, 1, a)**2; x[-b:] *= np.linspace(1, 0, b)**1.5
    mus.add(x, s0)
    print(cue, sid, 'start', round(s0, 1), 'len', round(d, 1), 'section', round(t1-t0, 1))
if cue == 'p01' or True:  # title hit alignment check
    pass
# drop-outs on reveal beats (music fades to near silence, then back)
def dip(t0, t1, depth=-18, ramp=0.35):
    i0, i1 = int(t0*SR), int(t1*SR); r = int(ramp*SR); g = np.ones(i1-i0+2*r)
    g[:r] = np.linspace(1, db(depth), r); g[r:-r] = db(depth); g[-r:] = np.linspace(db(depth), 1, r)
    a = max(0, i0-r); mus.buf[a:a+len(g)] *= g[:len(mus.buf[a:a+len(g)])]
dip(w('s11', 'then')-0.2, w('s11', 'click', end=True)+0.6, -14)          # thirty seconds... click
dip(w('s13', 'dont')-0.5, w('s13', 'then')-0.1, -20)                     # "Don't."
dip(vo0('s21')-0.3, w('s21', 'then')-0.1, -24)                           # Silence.
dip(w('s28', 'on')-0.3, en('s28'), -10)                                  # a runway you will never see
dip(w('s40', 'and', 1)-0.1, en('s40'), -16)                              # three long seconds of nothing
dip(w('s48', 'dont')-0.6, en('s48'), -22)                                # "Don't." flashback
dip(w('s52', 'and', 1)-0.2, st('s53'), -30, 0.25)                        # "And then..." hard silence

# ---------------- SOUND DESIGN ----------------
fx = Mix()
def shots(a, b):
    ids = [sh['id'] for sh in TL]; return ids[ids.index(a):ids.index(b)+1]
# ambience beds (tag, variant, gain, lowpass)
cabin = S('cabin_amb', 0); cockpit = lp(S('cabin_amb', 3), 900); hum = S('control_room', 1)
jet = S('jet_high', 0); wind = S('wind_high', 1); tower = S('control_room', 4)
def norm(x): return x/(np.abs(x).max()+1e-9)
cockpit = norm(cockpit)
fx.bed(cabin, -0.3, en('s05')+0.3, -27)
fx.bed(norm(lp(jet, 3000)), st('s06')-0.2, en('s07')+0.2, -24)
fx.bed(wind, st('s06')-0.2, en('s07')+0.2, -32)
fx.bed(cabin, st('s08')-0.2, en('s11'), -30)
fx.bed(cockpit, st('s12')-0.3, st('s53')+0.5, -27)
fx.bed(hum, st('s12'), st('s53'), -38)
for a, b in (('s21', 's22'), ('s25', 's25')):
    fx.bed(tower, st(a)-0.2, en(b)+0.2, -30)
fx.bed(wind, st('s27')-0.2, en('s28'), -30)
fx.bed(norm(lp(S('wind_high', 0), 1500)), st('s44')-0.5, st('s53'), -30)
fx.bed(S('heartbeat', 0), vo0('s45'), w('s50', '200')+0.5, -30)
fx.bed(S('heartbeat', 0), st('s47'), en('s47'), -24)
fx.bed(norm(lp(S('cabin_amb', 4), 2500)), st('s53'), en('s56'), -30)
fx.bed(hum, st('s57'), TOTAL, -42)

# transitions: whooshes around non-cut boundaries, impact on section cards
for i, sh in enumerate(TL):
    if i > 0 and TL[i-1]['trans'] not in ('cut', 'black'):
        fx.add(S('whoosh', i, 1.2), sh['start']+0.04, -19, peak=True)
    if sh['card']:
        fx.add(S('impact', 2+i % 3, 2.5), sh['start']+0.05, -13)
fx.add(S('impact', 1, 4.0), st('title')+0.05, -9); fx.add(S('riser', 0, 3.0), st('title')-2.9, -18)

def chimes(t0, n, gap, g):
    for j in range(n): fx.add(S('call_chime', 0, 2.2), t0+j*gap, g-j*0.5)
chimes(w('s01', 'call'), 5, 2.4, -16)
fx.add(S('footsteps', 1, 3.0), w('s02', 'walks'), -20)
fx.add(S('button', 3, 0.3), w('s02', 'snap'), -12)
fx.add(S('call_chime', 1, 2.0), st('s03')+0.05, -15)
fx.add(S('footsteps', 3, 3.5), w('s05', 'walks'), -22)
fx.add(S('footsteps', 2, 4.0), w('s09', 'walks'), -22)
fx.add(S('keypad', 2, 2.4), w('s10', 'type'), -16)
fx.add(S('riser', 1, 4.3), st('s16')-3.9, -22)
fx.add(S('buzzer', 1, 1.2), w('s10', 'buzzer'), -20)
fx.bed(S('clock_tick', 1), st('s10')+0.5*BY['s10']['dur'], w('s11', 'click'), -24, fade=0.3)
fx.add(S('lock_click', 0), w('s11', 'click'), -8, peak=True)
fx.add(S('thud', 1), w('s13', 'pull')+0.4, -14, peak=True)
fx.add(S('sub_drop', 4, 3.0), w('s13', 'dont'), -12)
fx.add(S('impact', 3, 3.0), w('s15', '400'), -16)
fx.add(S('button', 2), w('s19', 'hold'), -14)
for sid, word in (('s19', 'youre'), ('s20', 'mayday'), ('s21', 'calm'), ('s25', 'theres'), ('s33', 'the'), ('s36', 'the'), ('s41', 'thats')):
    t = w(sid, word); fx.add(S('radio_squelch', 0), t-0.25, -18); fx.add(S('radio_static', 0, 0.9), t-0.3, -30)
fx.add(S('sub_drop', 0, 3.0), w('s26', 'stomach')+0.4, -10)
fx.add(S('impact', 0, 3.5), w('s28', 'never')+0.3, -14)
for j in range(4): fx.add(S('knob', 2), w('s33', 'turn')+0.15*j, -20)
fx.add(S('lever', 4), w('s33', 'pull'), -12)
fx.add(S('whoosh', 3, 2.0), w('s34', 'sliding'), -22)
for j, t in enumerate([0.0, 0.5, 0.8, 1.5, 2.1]):
    fx.add(S('thud', 1), w('s35', 'turbulence')+0.3+t, -16-2*(j % 2))
fx.bed(S('rattle', 0) if META.get('rattle') else None, w('s35', 'turbulence'), w('s35', 'shrugs'), -24, fade=0.3)
fx.add(S('cloth', 0, 1.5) if META.get('cloth') else None, w('s35', 'sit'), -22)
for j in range(8): fx.add(S('button', 4), w('s36', 'digit')+0.33*j, -20-(j % 2))
fx.add(S('coffee', 1, 3.5), w('s37', 'coffee'), -24)
fx.add(S('lever', 0), w('s39', 'notch'), -12); fx.add(S('hydraulic', 1, 3.0), w('s39', 'notch')+0.2, -24)
fx.add(S('lever', 0), w('s40', 'second'), -12)
al = S('alarm', 1, 4.0); a0 = w('s40', 'alarm'); a1 = w('s41', 'stops')
fx.bed(al, a0, a1, -15, fade=0.05)
fx.add(S('lever', 0), w('s41', 'put'), -12)
fx.add(S('lever', 2), w('s42', 'push'), -10)
fx.add(S('hydraulic', 4, 4.0), w('s42', 'rumble'), -16)
fx.add(S('gear_clunk', 3, 3.0), w('s42', 'thump'), -8, peak=True)
for j in range(3): fx.add(S('button', 1, 0.4), w('s42', 'three')+0.25*j, -22)
fx.add(S('button', 2), w('s43', 'press'), -14); fx.add(S('button', 2), w('s43', 'set'), -16)
fx.add(S('whoosh', 4, 2.5), st('s44')+0.6, -18)
fx.add(S('sub_drop', 4, 3.0), w('s48', 'dont'), -10)
fx.add(S('cloth', 1, 1.5) if META.get('cloth') else None, w('s50', 'let'), -22)
fx.add(S('lever', 2), w('s52', 'pull'), -10)
# touchdown
td = w('s53', 'bang')
fx.add(S('impact', 0, 3.0), td, -4, peak=True); fx.add(S('thud', 1), td, -4, peak=True)
fx.add(S('tire_screech', 1, 1.6), td+0.05, -16)
fx.add(S('thud', 1), w('s53', 'another'), -8, peak=True)
fx.bed(S('rattle', 1) if META.get('rattle') else None, w('s53', 'everything'), w('s53', 'brakes')+1.0, -20, fade=0.2)
rev = norm(lp(S('jet_high', 0), 2200))
fx.bed(rev, w('s53', 'brakes'), en('s54')-1.0, -18, fade=2.5)
fx.add(S('siren', 4, 12.0), vo0('s55'), -30)
ap = sum(lp(S('applause', k, 7.0)[:int(7*SR)], 1800) for k in (0, 2, 4)) if all(len(S('applause', k, 7.0)) >= 7*SR for k in (0, 2, 4)) else lp(S('applause', 2), 1800)
fx.add(norm(ap), w('s56', 'clapping')-0.5, -18)
for sid in ('s57', 's58'): fx.add(S('paper', 0, 0.8) if META.get('paper') else None, st(sid)+0.4, -24)

def wr(p, x):
    pcm = (np.clip(x[:int(TOTAL*SR)], -1, 1)*32767).astype(np.int16)
    with wave.open(p, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
wr(os.path.join(OUT, 'vo.wav'), vo.buf); wr(os.path.join(OUT, 'score.wav'), mus.buf); wr(os.path.join(OUT, 'sfx.wav'), fx.buf)
json.dump({k: list(v) for k, v in sections.items()}, open(os.path.join(OUT, 'sections.json'), 'w'))
print('TOTAL', round(TOTAL, 2), 'sfx peak', round(np.abs(fx.buf).max(), 3), 'mus peak', round(np.abs(mus.buf).max(), 3))
