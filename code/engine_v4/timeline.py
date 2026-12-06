"""Builds the long-video narration timeline: splits each recorded group into script lines with the
whisper word timings, inserts dramatic pauses, writes long/build/vo_master.wav + timeline.json
(line -> start/end in the final video, every word with its final time)."""
import json, os, re, difflib, subprocess
import numpy as np, soundfile as sf
EP = os.environ['EP_DIR']  # episode working folder (see code/engine_v4/README.md)
B = os.path.join(EP, 'long', 'build'); os.makedirs(B, exist_ok=True)
LINES = dict(l.strip().split('|', 1) for l in open(os.path.join(EP, os.environ.get('SCRIPT_LINES', 'script_lines.txt')), encoding='utf-8') if '|' in l)
G = json.load(open(os.path.join(EP, 'vo_long', 'groups.json')))
WD = json.load(open(os.path.join(EP, 'vo_long', 'words.json')))
SR = 48000
LEAD = 0.6            # silence before the first word
GROUP_GAP = 0.55      # extra breath between recorded groups
# extra silence BEFORE a line (dramatic beats)
PAUSE = {'s01': 1.6,   # rewind after the cold open
         's08': 0.5, 's10': 0.3, 's19': 0.9, 's23': 0.6, 's24': 0.3, 's28': 0.5, 's29': 0.4,
         's30': 0.7, 's34': 0.4, 's38': 1.3, 's40': 0.4, 's44': 0.8, 's47b': 0.9, 's47c': 1.1,
         's47d': 0.6, 's48': 0.6, 's50': 0.3, 's54': 0.6, 's55': 0.7, 's57': 1.2, 's59': 0.8,
         's60': 1.0, 's64': 0.6}
TAIL = 4.0
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())

def split_group(g):
    words = WD[g['id']]
    toks, owner = [], []
    for lid in g['lines']:
        for t in re.split(r'[\s\-]+', LINES[lid]):
            n = norm(t)
            if n: toks.append(n); owner.append(lid)
    wt = [norm(w['w']) for w in words]
    sm = difflib.SequenceMatcher(None, toks, wt, autojunk=False)
    m = {}
    for a, b, n in sm.get_matching_blocks():
        for i in range(n): m[a + i] = b + i
    out = []
    for lid in g['lines']:
        idx = [i for i, o in enumerate(owner) if o == lid]
        ws = [m[i] for i in idx if i in m]
        out.append((lid, min(ws), max(ws)))
    # make contiguous: each line owns the words up to the next line's first word
    res = []
    for k, (lid, a, b) in enumerate(out):
        b2 = out[k + 1][1] - 1 if k + 1 < len(out) else len(words) - 1
        res.append((lid, a if k else 0, b2))
    return words, res

segs, t = [], LEAD
for gi, g in enumerate(G):
    audio, sr = sf.read(os.path.join(EP, 'vo_long', 'raw', g['id'] + '_st.wav'), dtype='float32')
    assert sr == SR, sr
    if audio.ndim > 1: audio = audio.mean(1)
    dur = len(audio)/SR
    words, parts = split_group(g)
    for k, (lid, a, b) in enumerate(parts):
        s0 = 0.0 if k == 0 else (words[parts[k-1][2]]['e'] + words[a]['s'])/2
        s1 = dur if k == len(parts) - 1 else (words[b]['e'] + words[parts[k+1][1]]['s'])/2
        t += PAUSE.get(lid, 0.0)
        segs.append(dict(id=lid, group=g['id'], src0=s0, src1=s1, start=t, end=t + (s1 - s0),
                         words=[dict(w=w['w'], s=round(t + w['s'] - s0, 3), e=round(t + w['e'] - s0, 3)) for w in words[a:b+1]]))
        t += s1 - s0
    t += GROUP_GAP
total = t + TAIL
mix = np.zeros(int(total*SR) + SR, np.float32)
for s in segs:
    g = s['group']; audio, _ = sf.read(os.path.join(EP, 'vo_long', 'raw', g + '_st.wav'), dtype='float32')
    if audio.ndim > 1: audio = audio.mean(1)
    a = audio[int(s['src0']*SR):int(s['src1']*SR)].copy()
    f = min(len(a), int(0.012*SR)); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    i = int(s['start']*SR); mix[i:i+len(a)] += a
mix = mix[:int(total*SR)]
sf.write(os.path.join(B, 'vo_master.wav'), mix, SR)
json.dump(dict(total=total, lines=segs), open(os.path.join(B, 'timeline.json'), 'w'), indent=0)
for s in segs: print(f"{s['id']:5s} {s['start']:7.2f} {s['end']:7.2f}  {s['words'][0]['w']} .. {s['words'][-1]['w']}")
print('total', round(total, 2))
