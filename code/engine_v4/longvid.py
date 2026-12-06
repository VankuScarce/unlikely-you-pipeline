"""Renders the long video frames.
  python3 longvid.py stills OUT.jpg [first last]   contact sheet of shot midpoints
  python3 longvid.py frames DIR [t0 t1]           JPEG frames (4 processes), resumable
  python3 longvid.py one T OUT.png                 one frame"""
import sys, os, bisect, math, time
import numpy as np, cv2
from engine import *
import engine as E
import shots as SHT
SH = SHT.SH
STARTS = [s.t0 for s in SH]

def shot_index(t):
    return max(0, bisect.bisect_right(STARTS, t) - 1)

def core(t):
    i = shot_index(t); sh = SH[i]
    u = clamp((t - sh.t0)/max(sh.t1 - sh.t0, 1e-6))
    if getattr(sh, 'custom', None) == 'rewind':
        dur = sh.t1 - sh.t0; x = (t - sh.t0)/dur
        src = sh.t0 - (sh.t0 - 0.3)*x**1.6
        fr, _, _ = core(src)
        sp = 1.6*x**0.6
        fr = fr*0.55 + dir_blur(fr, 30 + 220*sp, 0)*0.45
        g = fr.mean(axis=2, keepdims=True); fr = g + (fr - g)*(0.55 - 0.3*x)
        rng = np.random.default_rng(int(t*100))
        for _ in range(3):   # tracking bands
            y = int(rng.uniform(0, H)); h = int(rng.uniform(6, 30)); fr[y:y + h] = np.roll(fr[y:y + h], int(rng.uniform(-60, 60)), axis=1)*1.15
        fr = fr*(1 - ease((x - 0.82)/0.18))
        return fr, sh, i
    if getattr(sh, 'custom', None) == 'illus':
        import illus2
        fr = illus2.render(sh.scene, t - sh.t0, sh.t1 - sh.t0, sh.cue).astype(np.float32)
        fr = np.clip(fr, 0, 1.3)
    else:
        fr = render_plate_shot(sh, t, u)
    nxt = SH[i + 1] if i + 1 < len(SH) else None
    fr = apply_transitions(fr, sh, nxt, t)
    if getattr(sh, 'tout', None) == 'fadeout' and sh.t1 - t < 2.5: fr = fr*ease((sh.t1 - t)/2.5)
    return fr, sh, i

def hud_alpha(t):
    i = shot_index(t); sh = SH[i]
    on = 1.0 if sh.hud else 0.0
    prev = SH[i - 1].hud if i > 0 else False
    if sh.hud and not prev: on = ease((t - sh.t0)/0.35)
    if t < 1.2: on *= ease((t - 0.4)/0.8)
    return on

def frame(t):
    fr, sh, i = core(t)
    fr = finish(fr, t, sh.grade)
    fr = hud(fr, t, hud_alpha(t))
    return fr

def save(fr, path, q=93):
    cv2.imwrite(path, np.clip(fr*255 + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])

def work(args):
    out, a, b = args
    for n in range(a, b):
        p = os.path.join(out, f'{n:06d}.jpg')
        if os.path.exists(p): continue
        save(frame(n/FPS), p + '.tmp.jpg'); os.replace(p + '.tmp.jpg', p)
    return b - a

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'one':
        t = float(sys.argv[2]); t0 = time.time(); fr = frame(t); print('sec', round(time.time() - t0, 2))
        save(fr, sys.argv[3])
    elif mode == 'stills':
        out = sys.argv[2]; a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else len(SH)
        tiles = []
        from multiprocessing import Pool
        ts = [(SH[i].t0 + SH[i].t1)/2 for i in range(a, b)]
        with Pool(4) as p: frs = p.map(frame, ts)
        for i, fr in zip(range(a, b), frs):
            sm = np.clip(cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA)*255, 0, 255).astype(np.uint8)
            cv2.putText(sm, f'{i} {SH[i].name}', (6, 262), 0, 0.5, (0, 0, 255), 2); cv2.putText(sm, f'{i} {SH[i].name}', (6, 262), 0, 0.5, (255, 255, 255), 1)
            tiles.append(sm)
        while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
        g = np.vstack([np.hstack(tiles[k:k + 4]) for k in range(0, len(tiles), 4)])
        cv2.imwrite(out, g, [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif mode == 'frames':
        out = sys.argv[2]; os.makedirs(out, exist_ok=True)
        t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0; t1 = float(sys.argv[4]) if len(sys.argv) > 4 else TOTAL
        n0, n1 = int(t0*FPS), int(math.ceil(t1*FPS))
        CH = 48; jobs = [(out, a, min(a + CH, n1)) for a in range(n0, n1, CH)]
        # interleave so each process walks forward in time (plate cache stays warm)
        from multiprocessing import Pool
        done = 0; st = time.time()
        with Pool(4) as p:
            for k in p.imap(work, jobs):
                done += k
                if done % (CH*20) < CH: print(f'{done}/{n1 - n0} frames, {time.time() - st:.0f}s', flush=True)
        print('done', n1 - n0, f'{time.time() - st:.0f}s')
