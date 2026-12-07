"""AI painted plates with the Gemini image API (the way the last videos were made).

  python tools/gemini_image.py --test                        # free check: key works + image models listed
  python tools/gemini_image.py OUT.png "scene prompt" [--pro] [--size 1K|2K] [--ar 16:9] [--ref a.jpg ...]

- Key: GEMINI_IMAGE_KEY from .env if set, else GEMINI_API_KEY (must be on a project WITH prepaid balance).
- Model: gemini-3.1-flash-image (~$0.10 per 2K image) by default; --pro = gemini-3-pro-image (~$0.134) for
  hero shots (cold open, twist, thumbnails). If a model id 404s, run --test and pick the newest *-image model.
- Style: style_refs/plane_*.jpg are attached automatically (pass --ref to use your own instead) and the
  STYLE text below is put in front of your prompt. Keep both: they are what makes Gemini paint the plane-video
  look instead of the rejected anime / photoreal look.
- Exit code 1 on any failure, with the HTTP status. 402 = prepaid balance empty -> STOP and report (docs/00 s4).
- Appends one line per image to ./gemini_cost_log.csv (date, file, model, size, est USD).
"""
import os, sys, io, json, glob, base64, time, argparse, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import envload  # noqa
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FLASH, PRO = 'gemini-3.1-flash-image', 'gemini-3-pro-image'
PRICE = {(FLASH, '1K'): 0.067, (FLASH, '2K'): 0.101, (PRO, '1K'): 0.134, (PRO, '2K'): 0.134}
STYLE = ("Use the attached images ONLY as the art-style reference: match exactly their hand-painted 2D animated feature film "
         "background style, clean detailed painterly rendering, soft shading, cinematic lighting and depth. Do not copy their "
         "content or their colours. No text, no readable letters, no logos. Grown-up, not childish. Wide 16:9 composition. Paint: ")
KEY = os.environ.get('GEMINI_IMAGE_KEY') or os.environ.get('GEMINI_API_KEY')
API = 'https://generativelanguage.googleapis.com/v1beta/models'

def call(url, body=None, timeout=300):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    try:
        r = urllib.request.urlopen(req, timeout=timeout); return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:600]

def main():
    if not KEY: sys.exit('FAIL: no GEMINI_IMAGE_KEY / GEMINI_API_KEY in .env')
    if '--test' in sys.argv:
        st, j = call(f'{API}?pageSize=300', timeout=30)
        if st != 200: sys.exit(f'FAIL HTTP {st}: {j}')
        ims = [m['name'][7:] for m in j.get('models', []) if 'image' in m['name']]
        print('OK key works. Image models:', ', '.join(ims)); return
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('prompt')
    ap.add_argument('--pro', action='store_true'); ap.add_argument('--size', default='2K'); ap.add_argument('--ar', default='16:9')
    ap.add_argument('--ref', nargs='*'); ap.add_argument('--model'); ap.add_argument('--raw', action='store_true', help='no STYLE prefix')
    a = ap.parse_args()
    model = a.model or (PRO if a.pro else FLASH)
    refs = a.ref if a.ref is not None else sorted(glob.glob(os.path.join(ROOT, 'style_refs', 'plane_*.jpg')))[:3]
    parts = []
    for r in refs:
        im = Image.open(r).convert('RGB'); im.thumbnail((1280, 1280)); b = io.BytesIO(); im.save(b, 'JPEG', quality=90)
        parts.append({'inline_data': {'mime_type': 'image/jpeg', 'data': base64.b64encode(b.getvalue()).decode()}})
    parts.append({'text': (a.prompt if a.raw else STYLE + a.prompt)})
    body = {'contents': [{'parts': parts}], 'generationConfig': {'responseModalities': ['IMAGE'],
            'imageConfig': {'aspectRatio': a.ar, 'imageSize': a.size}}}
    for attempt in range(3):
        st, j = call(f'{API}/{model}:generateContent', body)
        if st in (429, 500, 503) and attempt < 2: time.sleep(20 * (attempt + 1)); continue
        break
    if st != 200:
        hint = {402: 'PREPAID BALANCE EMPTY - stop and report, the owner must top up (do NOT switch to a coded look)',
                403: 'key/project not allowed - check the key', 404: f'model {model} not found - run --test'}.get(st, '')
        sys.exit(f'FAIL HTTP {st} {hint}\n{j}')
    for p in j['candidates'][0]['content'].get('parts', []):
        d = p.get('inlineData') or p.get('inline_data')
        if d:
            os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            Image.open(io.BytesIO(base64.b64decode(d['data']))).convert('RGB').save(a.out)
            usd = PRICE.get((model, a.size), 0.15)
            with open('gemini_cost_log.csv', 'a') as f: f.write(f'{time.strftime("%Y-%m-%d %H:%M")},{a.out},{model},{a.size},{usd}\n')
            print('ok', a.out, f'~${usd}'); return
    sys.exit('FAIL no image in answer (prompt blocked?): ' + json.dumps(j)[:600])

if __name__ == '__main__':
    main()
