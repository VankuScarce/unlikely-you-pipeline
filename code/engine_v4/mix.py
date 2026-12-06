"""Audio for the long video: narration (vo_master.wav) + section music + CC0 SFX, v4 levels
(music ~9 dB under the voice, 6 dB ducking, SFX +6 dB vs the Short v1). Writes long/build/mix.wav."""
import os, sys, subprocess, wave, random
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
sys.argv = sys.argv[:1]
from engine import T, TE, TOTAL, LINE
import shots as S
EP = os.environ['EP_DIR']  # episode working folder (see code/engine_v4/README.md)
SFX = os.path.join(EP, 'sfx'); MS = os.path.join(EP, 'music_samples'); MU = os.path.join(EP, 'music')
SR = 48000; N = int(TOTAL*SR) + SR
def dec(f, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', f] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(float)
def db(v): return 10**(v/20)
def lp(x, f): return sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def norm(x): return x/(np.abs(x).max() + 1e-9)
def rms_db(x): return 20*np.log10(np.sqrt(np.mean(x**2)) + 1e-12)
def lay(buf, x, at, g=0.0, fi=0.02, fo=0.05, dur=None):
    if dur: x = x[:int(dur*SR)]
    x = x.copy(); a = int(fi*SR); b = int(fo*SR)
    if a and len(x) > a: x[:a] *= np.linspace(0, 1, a)
    if b and len(x) > b: x[-b:] *= np.linspace(1, 0, b)
    i = int(at*SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x)); buf[i:j] += x[:j - i]*db(g)
_c = {}
def sfx(name, off=0.0):
    if name not in _c:
        x = dec(os.path.join(SFX, name)); thr = 0.02*np.abs(x).max()
        _c[name] = norm(x[np.argmax(np.abs(x) > thr):]) if np.abs(x).max() > 0 else x
    return _c[name][int(off*SR):]
def loop(x, dur, xf=3.0):
    out = np.zeros(int(dur*SR) + SR); pos = 0; L = len(x); f = int(xf*SR)
    while pos < len(out):
        seg = x.copy()
        if pos > 0: seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        j = min(len(out), pos + L); out[pos:j] += seg[:j - pos]; pos += L - f
    return out[:int(dur*SR)]

vo = dec(os.path.join(EP, 'long', 'build', 'vo_master.wav'))
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo *= db(-20 - rms_db(vo[np.abs(vo) > 0.01]))
mus = np.zeros(N); fx = np.zeros(N); amb = np.zeros(N)

def cue(name):
    p = os.path.join(MS, name) if os.path.exists(os.path.join(MS, name)) else os.path.join(MU, name)
    m = dec(p); return m*db(-20 - rms_db(m))*db(-9)
def section(name, t0, t1, off=0.0, g=0.0, fi=1.0, fo=1.5):
    m = cue(name)[int(off*SR):]
    m = loop(m, t1 - t0 + fo) if len(m) < (t1 - t0 + fo)*SR else m[:int((t1 - t0 + fo)*SR)]
    lay(mus, m, t0, g, fi, fo)

REW0, REW1 = S.REW0, S.REW1
CAT = S.CAT_LAND
section('short1_tense_clarinet.mp3', 0.0, REW0 + 0.1, 0, 0, 0.8, 0.4)
section('5_confused_puzzled.mp3', REW1 - 0.3, T('s09'), 0, -1, 1.5, 2.0)
section('1_wonder_celesta_piano.mp3', T('s09') - 0.5, T('s15'), 0, -1, 1.5, 1.5)
section('3_quirky_adventure.mp3', T('s15') - 0.3, T('s19') + 0.4, 0, -1, 1.0, 0.6)
section('2_thriller_pulse.mp3', T('s20'), TE('s23') + 0.6, 0, 0, 0.3, 1.5)
section('4_confused_detuned.mp3', T('s24') - 0.3, T('s30') - 0.3, 0, -1, 1.2, 1.2)
section('3_quirky_adventure.mp3', T('s30') - 0.2, T('s37', 'now'), 8, -2, 1.0, 1.5)
WATER = 'water_suspense.mp3'; CLIMB = 'climb_build.mp3'; HOPE = 'phone_hope.mp3'
section(WATER, T('s37', 'now') - 0.5, T('s38', None, 0, -1.4), 0, 0, 1.5, 0.3)              # silence before "It's the kitchen tap"
section(WATER, T('s38', 'Every'), T('s44') - 0.2, 22, 0, 2.0, 1.2)
section(CLIMB, T('s44') - 0.2, T('s47b') - 0.25, 62 - (T('s47b') - T('s44')), 0, 1.0, 0.1)  # its end lands on "look down"
section('2_thriller_pulse.mp3', T('s47c', 'paw'), T('s47d', 'Slowly'), 10, 1, 0.2, 2.0)
section(HOPE, T('s47e'), T('s55') - 0.3, 0, -1, 1.5, 1.2)
section('1_wonder_celesta_piano.mp3', T('s55') + 0.5, T('s60') - 0.4, 0, -2, 2.0, 1.5)
section('5_confused_puzzled.mp3', T('s60') - 0.3, TOTAL, 0, -1, 1.5, 3.5)
# ducking under speech
env = np.convolve(np.abs(vo), np.ones(4800)/4800, 'same'); duck = np.where(env > 0.01, db(-6), 1.0)
mus *= np.convolve(duck, np.ones(9600)/9600, 'same')

# ---------------------------------------------------------------- ambience
def bed(name, t0, t1, g, f=4000, fi=1.0, fo=1.0):
    x = norm(lp(sfx(name), f)); x = loop(x, t1 - t0 + fo, 2.0)
    lay(amb, x, t0, g, fi, fo)
bed('fridge_hum_1.mp3', 0.0, REW0, -36, 1200); bed('room_tone_0.mp3', 0.0, REW0, -40)
bed('room_tone_1.mp3', REW1, T('s23'), -40, 3000)
bed('clock_tick_0.mp3', REW1, T('s05'), -38, 6000)
bed('room_tone_0.mp3', T('s23'), T('s48'), -40, 3500)
bed('fridge_hum_1.mp3', T('s30'), T('s34'), -30, 1500)              # behind the fridge: loud hum
bed('fridge_hum_1.mp3', T('s34'), T('s60'), -38, 1200)
bed('room_tone_1.mp3', T('s60'), TOTAL, -42, 3000)
# ---------------------------------------------------------------- the BOOM (the dripping tap, heard from far away until s38)
drip = sfx('water_drip_0.mp3')[:int(1.2*SR)]
def boom(far=True):
    x = np.interp(np.arange(0, len(drip)*2.6)/2.6, np.arange(len(drip)), drip)   # pitched down
    x = lp(x, 500 if far else 1400)
    rng = np.random.default_rng(3); ir = rng.normal(0, 1, int(1.6*SR))*np.exp(-np.linspace(0, 7, int(1.6*SR)))
    x = norm(fftconvolve(x, ir)[:int(2.5*SR)]*0.6 + np.pad(x, (0, int(2.5*SR)))[:int(2.5*SR)])
    return x
BF, BN = boom(True), boom(False)
for b in S.BOOMS: lay(fx, BF, b - 0.03, -14 if b > T('s30') else -18, 0.005, 0.5)
for b in [T('s13', None, 0, -3.0), T('s18', None, 0, -1.5), T('s26', None, 0, -1.0), T('s32', 'Slowly', 0, 0)]:
    lay(fx, BF, b, -26, 0.005, 0.5)                                   # the mystery keeps going in the background
for h in S.TAP_HITS:
    lay(fx, BN, h - 0.02, -12, 0.005, 0.6); lay(fx, drip, h - 0.02, -16, 0.002, 0.3)
# ---------------------------------------------------------------- opening + rewind
creak = sfx('rope_creak_0.mp3')
for t, o in ((0.9, 0.0), (5.6, 3.0), (13.4, 6.0), (23.0, 9.0), (32.5, 1.5)): lay(fx, lp(creak[int(o*SR):int((o + 1.6)*SR)], 5000), t, -26, 0.05, 0.3)
lay(fx, sfx('breath_0.mp3')[:int(2.4*SR)], T('o01', 'Your', 0, -0.2), -30, 0.2, 0.5)
lay(fx, lp(np.tile(sfx('heartbeat_3.mp3'), 3)[:int(8*SR)], 400), T('o03'), -24, 0.8, 1.5)
lay(fx, lp(sfx('cat_growl_2.mp3'), 900), T('o03', 'opened'), -30, 0.3, 0.6)
lay(fx, sfx('riser_3.mp3')[:int(4.5*SR)], T('o05', 'thing', 0, -3.0), -28, 0.8, 0.1)
lay(fx, sfx('tape_rewind_0.mp3')[:int((REW1 - REW0)*SR)], REW0, -18, 0.02, 0.3)
lay(fx, sfx('reverse_whoosh_0.mp3'), REW1 - 1.2, -22)
# ---------------------------------------------------------------- story SFX
lay(fx, sfx('blanket_2.mp3')[:int(2.0*SR)], T('s01', 'blanket'), -30, 0.2, 0.4)
lay(fx, sfx('blanket_1.mp3')[:int(2.5*SR)], T('s02'), -30, 0.2, 0.4)
lay(fx, hp(sfx('breath_1.mp3')[:int(1.5*SR)], 2000), T('s05', 'whistle'), -34, 0.1, 0.4)
lay(fx, sfx('whoosh_2.mp3')[:int(1.5*SR)], T('s14', 'jump', 0, 0.2), -24, 0.02, 0.3)
lay(fx, lp(sfx('blanket_0.mp3')[:int(0.6*SR)], 800), T('s14', 'land', 0, 0.3), -22, 0.005, 0.2)
lay(fx, sfx('breath_2.mp3')[:int(2.0*SR)], T('s16', 'breath'), -30, 0.1, 0.4)
lay(fx, lp(sfx('breath_3.mp3')[:int(2.5*SR)], 3000), T('s18', 'shaking'), -30, 0.1, 0.4)
lay(fx, lp(BF, 140), CAT - 0.05, -8, 0.005, 0.6)                    # felt, not heard: the floor shakes
lay(fx, lp(sfx('cat_growl_1.mp3'), 1200)[:int(2.5*SR)], T('s20', 'looking'), -26, 0.2, 0.5)
lay(fx, lp(np.tile(sfx('heartbeat_3.mp3'), 4)[:int(7*SR)], 400), T('s22', 'freeze'), -22, 0.5, 1.5)
lay(fx, lp(sfx('heartbeat_0.mp3'), 400)[:int(4*SR)], T('s26', 'heart'), -26, 0.3, 0.6)
for k in range(10): lay(fx, sfx('clock_tick_1.mp3')[:int(0.25*SR)], T('s28', 'real', 1) + k*1.0, -24, 0.002, 0.05)
lay(fx, sfx('cable_rub_0.mp3')[:int(2*SR)], T('s32'), -30, 0.2, 0.4)
lay(fx, lp(sfx('breath_0.mp3', 2.0)[:int(2*SR)], 3000), T('s32', 'Slowly'), -32, 0.3, 0.6)
for k, off in enumerate((0, 1.8)): lay(fx, hp(sfx('blanket_3.mp3', 1.0)[:int(0.5*SR)], 300), T('s36') + off, -34, 0.02, 0.1)
lay(fx, sfx('water_drip_2.mp3')[:int(1.5*SR)], T('s43', 'pull', 0, 0.3), -26, 0.01, 0.3)
lay(fx, sfx('water_drip_1.mp3')[:int(1.5*SR)], T('s43', 'drink'), -28, 0.01, 0.3)
# climbing: cable rubs, then the swing
for c0, c1 in ((T('s47'), T('s47', 'Halfway')), (T('s47e'), T('s48'))):
    t = c0
    while t < c1: lay(fx, lp(sfx('cable_rub_1.mp3', random.Random(int(t)).uniform(0, 3))[:int(0.7*SR)], 4000), t, -30, 0.05, 0.2); t += 0.9
lay(fx, lp(np.tile(sfx('heartbeat_3.mp3'), 3)[:int(6*SR)], 400), T('s47b') - 0.6, -20, 0.3, 1.0)
lay(fx, sfx('riser_1.mp3')[:int(3*SR)], T('s47c') - 3.2, -26, 0.5, 0.05)
lay(fx, lp(sfx('cat_growl_3.mp3'), 1500)[:int(2.5*SR)], T('s47c', 'paw'), -22, 0.1, 0.4)
lay(fx, sfx('rope_creak_2.mp3')[:int(2.5*SR)], S.SWING[0], -18, 0.02, 0.4)
lay(fx, sfx('whoosh_1.mp3'), S.SWING[1] - 0.1, -16, 0.01, 0.3)
lay(fx, sfx('rope_creak_1.mp3')[:int(3*SR)], S.SWING[1], -18, 0.02, 0.5)
lay(fx, BN, S.SWING[2] - 0.02, -10, 0.002, 0.6)
lay(fx, lp(np.tile(sfx('heartbeat_3.mp3'), 4)[:int(8*SR)], 400), T('s47d', 'stop'), -22, 0.5, 1.5)
# the phone
for e in S.ALL_FLOPS: lay(fx, lp(sfx('blanket_0.mp3')[:int(0.35*SR)], 1500), e - 0.02, -24, 0.002, 0.1)
for k in (0, 1, 2): lay(fx, hp(sfx('blanket_3.mp3')[:int(0.2*SR)], 1500), T('s49', 'tap') + k*0.35, -30, 0.002, 0.05)
lay(fx, hp(sfx('whoosh_3.mp3')[:int(0.8*SR)], 1500), T('s54', 'Send', 0, 0.3), -22, 0.01, 0.2)
lay(fx, lp(np.tile(sfx('clock_tick_2.mp3'), 4)[:int(9*SR)], 5000), T('s55'), -34, 1.0, 1.5)
# ---------------------------------------------------------------- v2: animated illustration scenes
ILS = {sh.scene: sh for sh in S.SH if getattr(sh, 'custom', None) == 'illus'}
def span(name): sh = ILS[name]; return sh.t0, sh.t1, sh.cue
t0, t1, cu = span('bee')
lay(fx, hp(sfx('bee_buzz_1.mp3', 3.0)[:int(1.4*SR)], 150), t0 + 0.45, -24, 0.08, 0.3)
lay(fx, hp(sfx('bee_buzz_0.mp3')[:int(0.8*SR)], 150), t0 + 2.6, -32, 0.05, 0.3)
t0, t1, cu = span('mineshaft')
x = norm(lp(sfx('mine_wind_1.mp3'), 2500)); lay(amb, loop(x, t1 - t0 + 1.0, 2.0), t0, -32, 1.0, 1.0)
lay(fx, lp(sfx('whoosh_2.mp3')[:int(1.5*SR)], 2500), t0 + cu['drop'] + 0.2, -32, 0.3, 0.6)
lay(fx, lp(sfx('soft_thud_0.mp3'), 2500), t0 + cu['bottom'] - 0.03, -20, 0.003, 0.2)
lay(fx, sfx('mouse_squeak_0.mp3'), t0 + cu['shock'] + 0.15, -30, 0.01, 0.2)
for k in range(8): lay(fx, hp(sfx('blanket_3.mp3', 0.3*k)[:int(0.12*SR)], 1800), t0 + cu['walk'] + k*0.2, -40, 0.005, 0.04)
t0, t1, cu = span('catbuilding')
x = norm(lp(sfx('city_night_0.mp3'), 5000)); lay(amb, loop(x, t1 - t0 + 1.0, 1.5), t0, -30, 0.4, 1.0)
t0, t1, cu = span('coldfloor')
x = norm(lp(sfx('mine_wind_0.mp3'), 1800)); lay(amb, loop(x, t1 - t0 + 0.6, 1.5), t0, -36, 0.5, 0.6)
t0, t1, cu = span('fridge')
x = norm(lp(sfx('electric_hum_1.mp3'), 900)); lay(amb, loop(x, t1 - t0 + 0.5, 1.5), t0, -36, 0.8, 0.5)
t0, t1, cu = span('touch')
lay(fx, hp(sfx('soft_thud_1.mp3'), 1200), t0 + 1.78, -30, 0.002, 0.15)
x = norm(hp(sfx('electric_hum_0.mp3'), 400)); lay(fx, loop(x, cu['lift'] - 1.6 + 0.3, 1.0), t0 + 1.6, -38, 0.3, 0.3)
t0, t1, cu = span('faceid')
lay(fx, lp(sfx('scan_beep_1.mp3'), 4000), t0 + 0.2, -34, 0.02, 0.3)
x = norm(lp(sfx('scan_beep_0.mp3'), 3000)); lay(fx, loop(x, cu['fail'] - 0.5, 1.0), t0 + 0.5, -40, 0.4, 0.3)
# ---------------------------------------------------------------- v3 scenes
t0, t1, cu = span('antsugar')
for k in range(6): lay(fx, hp(sfx('blanket_3.mp3', 0.25*k)[:int(0.12*SR)], 1800), t0 + 0.2 + k*0.42, -38, 0.005, 0.04)
lay(fx, lp(sfx('soft_thud_1.mp3'), 3000), t0 + cu['crouch'] + 0.3, -32, 0.002, 0.15)
lay(fx, lp(sfx('breath_2.mp3')[:int(1.2*SR)], 3500), t0 + cu['lift'], -30, 0.05, 0.3)
for k in range(14): lay(fx, hp(sfx('clock_tick_3.mp3', 0.1*k)[:int(0.05*SR)], 3000), t0 + cu['ant'] + 0.6 + k*0.27, -44, 0.002, 0.02)
t0, t1, cu = span('creatures')
x = norm(lp(sfx('crickets_0.mp3'), 6000)); lay(amb, loop(x, t1 - t0 + 0.8, 1.5), t0, -32, 0.4, 0.8)
TP = [sh for sh in S.SH if sh.plate == 'teapot']
x = norm(lp(hp(sfx('steam_hiss_0.mp3'), 500), 6000)); lay(amb, loop(x, TP[-1].t1 - TP[0].t0 + 0.5, 1.0), TP[0].t0, -40, 0.4, 0.5)
# whooshes on the moving transitions
for s in S.SH:
    if s.tin == 'whip': lay(fx, sfx(f'whoosh_{int(s.t0*10) % 4}.mp3')[:int(0.9*SR)], s.t0 - 0.25, -26, 0.02, 0.2)
    if s.tin in ('flash', 'zoom'): lay(fx, sfx('reverse_whoosh_1.mp3')[:int(0.8*SR)], s.t0 - 0.6, -30, 0.05, 0.05)
fx *= db(6); amb *= db(6)
mix = vo + mus + fx + amb
mix = hp(mix, 30); pk = np.abs(mix).max(); mix *= min(1.0, 0.89/pk)
pcm = (np.clip(np.stack([mix, mix], 1)[:int(TOTAL*SR)], -1, 1)*32767).astype(np.int16)
out = os.path.join(EP, 'long', 'build', 'mix.wav')
with wave.open(out, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
for nm, b in (('vo', vo), ('music', mus), ('fx', fx), ('amb', amb)): print(nm, 'rms dB', round(rms_db(b[np.abs(b) > 1e-4]), 1))
print('WROTE', out)
