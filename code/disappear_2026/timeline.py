"""Builds the narration timeline for 'Could You Disappear Completely in 2026?':
splits each recorded group into script lines using faster-whisper word timings,
inserts dramatic pauses, writes long/build/vo_master.wav + timeline.json."""
import difflib, json, os, re, sys
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import envload  # noqa

EP = os.environ['EP_DIR']
B = os.path.join(EP, 'long', 'build')
os.makedirs(B, exist_ok=True)
LINES = dict(
    l.strip().split('|', 1)
    for l in open(os.path.join(EP, os.environ.get('SCRIPT_LINES', 'script_lines.txt')), encoding='utf-8')
    if '|' in l
)
G = json.load(open(os.path.join(EP, 'vo_long', 'groups.json'), encoding='utf-8'))
WD = json.load(open(os.path.join(EP, 'vo_long', 'words.json'), encoding='utf-8'))
SR = 48000
LEAD = 0.55
GROUP_GAP = 0.45

# Extra silence BEFORE key reveals & beats
PAUSE = {
    'o06': 0.45,  # pole camera lens blink
    'o07': 0.50,  # forty seconds later headlights
    's01': 1.55,  # tape rewind Day 14 -> Day 1
    's09': 0.45,  # second mistake
    's12': 0.40,  # county pole-cam reveal
    's14': 0.65,  # four hidden transmitters
    's20': 0.55,  # Day 3 pause
    's21': 1.35,  # 1/3 TWIST: Silence is the loudest signal
    's25': 0.55,  # Worse still, everyone else's phones
    's29': 0.60,  # Day 6 city
    's33': 0.50,  # gait tracking
    's38': 0.65,  # Day 11 cash wall
    's47': 0.70,  # Day 14 callback
    's49': 0.90,  # headlights turn into driveway reveal
    's53': 0.55,  # sister's birthday
    's57': 1.15,  # peak reveal: defeated yourself
    's62': 0.85,  # The honest truth
    's66': 0.80,  # Callback: phone goes dark
    's69': 0.70,  # Final comment question
}
TAIL = 3.8
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())


def split_group(g):
    words = WD[g['id']]
    toks, owner = [], []
    for lid in g['lines']:
        for t in re.split(r'[\s\-]+', LINES[lid]):
            n = norm(t)
            if n:
                toks.append(n)
                owner.append(lid)
    wt = [norm(w['w']) for w in words]
    sm = difflib.SequenceMatcher(None, toks, wt, autojunk=False)
    m = {}
    for a, b, n in sm.get_matching_blocks():
        for i in range(n):
            m[a + i] = b + i
    out = []
    for lid in g['lines']:
        idx = [i for i, o in enumerate(owner) if o == lid]
        ws = [m[i] for i in idx if i in m]
        if not ws:
            raise RuntimeError(f'Alignment failed for {lid} in {g["id"]}')
        out.append((lid, min(ws), max(ws)))
    res = []
    for k, (lid, a, b) in enumerate(out):
        b2 = out[k + 1][1] - 1 if k + 1 < len(out) else len(words) - 1
        res.append((lid, a if k else 0, b2))
    return words, res


segs, t = [], LEAD
for g in G:
    audio, sr = sf.read(os.path.join(EP, 'vo_long', 'raw', g['id'] + '_st.wav'), dtype='float32')
    assert sr == SR, sr
    if audio.ndim > 1:
        audio = audio.mean(1)
    dur = len(audio) / SR
    words, parts = split_group(g)
    for k, (lid, a, b) in enumerate(parts):
        s0 = 0.0 if k == 0 else (words[parts[k - 1][2]]['e'] + words[a]['s']) / 2
        s1 = dur if k == len(parts) - 1 else (words[b]['e'] + words[parts[k + 1][1]]['s']) / 2
        t += PAUSE.get(lid, 0.0)
        segs.append(dict(
            id=lid, group=g['id'], src0=s0, src1=s1, start=t, end=t + (s1 - s0),
            words=[dict(w=w['w'], s=round(t + w['s'] - s0, 3), e=round(t + w['e'] - s0, 3)) for w in words[a:b + 1]],
        ))
        t += s1 - s0
    t += GROUP_GAP

total = t + TAIL
mix = np.zeros(int(total * SR) + SR, np.float32)
for s in segs:
    audio, _ = sf.read(os.path.join(EP, 'vo_long', 'raw', s['group'] + '_st.wav'), dtype='float32')
    if audio.ndim > 1:
        audio = audio.mean(1)
    a = audio[int(s['src0'] * SR):int(s['src1'] * SR)].copy()
    f = min(len(a), int(0.012 * SR))
    if f > 0:
        a[:f] *= np.linspace(0, 1, f)
        a[-f:] *= np.linspace(1, 0, f)
    i = int(s['start'] * SR)
    mix[i:i + len(a)] += a

mix = mix[:int(total * SR)]
sf.write(os.path.join(B, 'vo_master.wav'), mix, SR)
json.dump(dict(total=total, lines=segs), open(os.path.join(B, 'timeline.json'), 'w', encoding='utf-8'), indent=0)
for s in segs:
    print(f"{s['id']:5s} {s['start']:7.2f} {s['end']:7.2f}  {s['words'][0]['w']} .. {s['words'][-1]['w']}")
print(f'TOTAL: {total:.2f}s ({total/60:.2f} min)')
