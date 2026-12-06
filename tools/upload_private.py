"""Upload a finished video to the Thought Experiment channel as PRIVATE (via the owner's n8n), optionally set its thumbnail.
Usage:
  python tools/upload_private.py VIDEO.mp4 META.json [THUMB.jpg]
META.json: {"title": "...", "description": "...", "tags": "tag one, tag two"}
Needs N8N_UPLOAD_TOKEN (and optional N8N_BASE) in .env. The n8n workflow always sets privacyStatus=private,
madeForKids=false, category 24 (Entertainment). Never schedule or publish: the owner does that.
Writes upload_result.json next to the video with the videoId."""
import sys, os, json, time, uuid, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import envload  # noqa
BASE = os.environ.get('N8N_BASE', 'https://n8n.cobaltsoft.eu').rstrip('/')
TOK = os.environ.get('N8N_UPLOAD_TOKEN') or sys.exit('Set N8N_UPLOAD_TOKEN in .env')
CH = 8*1024*1024

def post(path, data, ctype, timeout=600):
    req = urllib.request.Request(BASE + path, data=data, headers={'Content-Type': ctype, 'x-upload-token': TOK})
    try:
        r = urllib.request.urlopen(req, timeout=timeout); b = r.read()
    except urllib.error.HTTPError as e:
        b = e.read(); print('HTTP', e.code, b[:300])
    try: return json.loads(b or b'{}')
    except Exception: return {'raw': b[:300].decode('utf-8', 'replace')}

def multipart(fields, files):
    bd = uuid.uuid4().hex; out = []
    for k, v in fields.items():
        out += [f'--{bd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()]
    for k, (fn, data, ct) in files.items():
        out += [f'--{bd}\r\nContent-Disposition: form-data; name="{k}"; filename="{fn}"\r\nContent-Type: {ct}\r\n\r\n'.encode(), data, b'\r\n']
    out.append(f'--{bd}--\r\n'.encode()); return b''.join(out), f'multipart/form-data; boundary={bd}'

def main():
    video, meta = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
    thumb = sys.argv[3] if len(sys.argv) > 3 else None
    size = os.path.getsize(video)
    body = json.dumps(dict(title=meta['title'][:100], description=meta.get('description', ''), tags=meta.get('tags', ''), size=size)).encode()
    for attempt in range(2):           # the first call can get a Google 401 while n8n refreshes its token
        r = post('/webhook/unlikelyyou-start', body, 'application/json')
        if r.get('session'): break
        print('start failed', r); time.sleep(5)
    sess = r.get('session') or sys.exit('could not open an upload session')
    res = None
    with open(video, 'rb') as f:
        start = 0
        while start < size:
            data = f.read(CH); end = start + len(data) - 1
            for attempt in range(4):
                b, ct = multipart(dict(session=sess, start=start, end=end, total=size), {'data': ('chunk.bin', data, 'application/octet-stream')})
                res = post('/webhook/unlikelyyou-chunk', b, ct)
                if res.get('status') in (200, 201, 308): break
                print('chunk retry', start, res); time.sleep(5*(attempt + 1))
            else:
                sys.exit(f'chunk at {start} failed: {res}')
            print(f'{end + 1}/{size} bytes', flush=True); start = end + 1
    vid = ((res or {}).get('body') or {}).get('id')
    print('videoId:', vid)
    out = {'videoId': vid, 'privacy': 'private', 'title': meta['title']}
    if vid and thumb:
        b, ct = multipart(dict(videoId=vid), {'thumb': (os.path.basename(thumb), open(thumb, 'rb').read(), 'image/jpeg')})
        out['thumbnail'] = post('/webhook/unlikelyyou-thumb', b, ct)
        print('thumbnail:', out['thumbnail'])
    json.dump(out, open(os.path.splitext(video)[0] + '_upload_result.json', 'w'), indent=1)

if __name__ == '__main__':
    main()
