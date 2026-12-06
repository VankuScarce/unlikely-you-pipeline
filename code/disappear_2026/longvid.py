"""Windows-safe resumable renderer for disappear_2026:
  python longvid.py stills OUT.jpg [first last]
  python longvid.py frames DIR [t0 t1]
  python longvid.py one T OUT.png"""
import bisect, math, os, subprocess, sys, time
from pathlib import Path
import cv2, numpy as np

R = Path(__file__).resolve().parent
sys.path.insert(0, str(R))
from engine import *  # noqa
import shots as SHT

SH = SHT.SH
STARTS = [s.t0 for s in SH]


def shot_index(t):
    return max(0, bisect.bisect_right(STARTS, t) - 1)


def core(t):
    i = shot_index(t)
    sh = SH[i]
    u = clamp((t - sh.t0) / max(sh.t1 - sh.t0, 1e-6))
    if getattr(sh, 'custom', None) == 'rewind':
        dur = sh.t1 - sh.t0
        x = (t - sh.t0) / max(dur, 1e-6)
        src = max(0.05, sh.t0 - (sh.t0 - 0.3) * (x ** 1.6))
        fr, _, _ = core(src)
        sp = 1.6 * (x ** 0.6)
        fr = fr * 0.55 + dir_blur(fr, 30 + 220 * sp, 0) * 0.45
        g = fr.mean(axis=2, keepdims=True)
        fr = g + (fr - g) * (0.55 - 0.3 * x)
        rng = np.random.default_rng(int(t * 100))
        for _ in range(3):
            y = int(rng.uniform(0, H - 32))
            h = int(rng.uniform(6, 30))
            fr[y:y + h] = np.roll(fr[y:y + h], int(rng.uniform(-60, 60)), axis=1) * 1.15
        fr = fr * (1 - ease((x - 0.82) / 0.18))
        return fr, sh, i
    if getattr(sh, 'custom', None) == 'illus':
        import illus_disappear
        fr = illus_disappear.render(sh.scene, t - sh.t0, sh.t1 - sh.t0, getattr(sh, 'cue', None)).astype(np.float32)
        fr = np.clip(fr, 0, 1.25)
    else:
        fr = render_plate_shot(sh, t, u)
    nxt = SH[i + 1] if i + 1 < len(SH) else None
    fr = apply_transitions(fr, sh, nxt, t)
    if getattr(sh, 'tout', None) == 'fadeout' and sh.t1 - t < 2.5:
        fr = fr * ease((sh.t1 - t) / 2.5)
    return fr, sh, i


def hud_alpha(t):
    i = shot_index(t)
    sh = SH[i]
    on = 1.0 if sh.hud else 0.0
    prev = SH[i - 1].hud if i > 0 else False
    if sh.hud and not prev:
        on = ease((t - sh.t0) / 0.35)
    if t < 1.0:
        on *= ease((t - 0.3) / 0.7)
    return on


def frame(t):
    fr, sh, _ = core(t)
    fr = finish(fr, t, sh.grade)
    fr = hud(fr, t, hud_alpha(t))
    return fr


def save(fr, path, q=93):
    cv2.imwrite(path, np.clip(fr * 255 + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])


def render_range(out, n0, n1):
    done = 0
    for n in range(n0, n1):
        p = os.path.join(out, f'{n:06d}.jpg')
        if os.path.exists(p):
            continue
        tmp = os.path.join(out, f'_tmp_{os.getpid()}_{n:06d}.jpg')
        save(frame(n / FPS), tmp)
        os.replace(tmp, p)
        done += 1
        if done % 120 == 0:
            print(f'  pid {os.getpid()}: {n}/{n1} (+{done})', flush=True)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'one':
        t = float(sys.argv[2])
        t0 = time.time()
        fr = frame(t)
        print('sec', round(time.time() - t0, 2))
        save(fr, sys.argv[3])
    elif mode == 'stills':
        out = sys.argv[2]
        a = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        b = int(sys.argv[4]) if len(sys.argv) > 4 else len(SH)
        tiles = []
        for i in range(a, b):
            t_mid = (SH[i].t0 + SH[i].t1) / 2.0
            fr = frame(t_mid)
            sm = np.clip(cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA) * 255, 0, 255).astype(np.uint8)
            lbl = f'{i} {SH[i].name}'
            cv2.putText(sm, lbl, (6, 260), 0, 0.48, (0, 0, 0), 3)
            cv2.putText(sm, lbl, (6, 260), 0, 0.48, (255, 255, 255), 1)
            tiles.append(sm)
            if (i - a + 1) % 8 == 0:
                print(f'stills {i + 1}/{b}', flush=True)
        while len(tiles) % 4:
            tiles.append(np.zeros_like(tiles[0]))
        g = np.vstack([np.hstack(tiles[k:k + 4]) for k in range(0, len(tiles), 4)])
        cv2.imwrite(out, g, [cv2.IMWRITE_JPEG_QUALITY, 86])
        print('wrote', out)
    elif mode == 'worker':
        render_range(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    elif mode == 'frames':
        out = sys.argv[2]
        os.makedirs(out, exist_ok=True)
        t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
        t1 = float(sys.argv[4]) if len(sys.argv) > 4 else TOTAL
        n0, n1 = int(t0 * FPS), int(math.ceil(t1 * FPS))
        workers = int(os.environ.get('TE_WORKERS', '4'))
        if workers <= 1 or (n1 - n0) < 120:
            render_range(out, n0, n1)
        else:
            st = time.time()
            procs = []
            for w in range(workers):
                a = n0 + ((n1 - n0) * w) // workers
                b = n0 + ((n1 - n0) * (w + 1)) // workers
                if a < b:
                    procs.append(subprocess.Popen([sys.executable, __file__, 'worker', out, str(a), str(b)]))
            for p in procs:
                if p.wait() != 0:
                    raise RuntimeError('Worker failed')
            print(f'Rendered frames {n0}..{n1} in {time.time() - st:.1f}s across {workers} workers')
