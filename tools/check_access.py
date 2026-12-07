"""Setup and access check. Run FIRST, before any work:  python tools/check_access.py [--spend]
Prints OK / WARN / FAIL for every tool, key, model and website the pipeline needs, with what to do on failure.
Without --spend nothing costs money except one ~5-word Gemini TTS line (about $0.001).
--spend also makes one 1-second ElevenLabs sound effect (~20-40 credits) to prove the key may generate audio.
Full explanations: docs/00-setup-and-access-checklist.md"""
import os, sys, json, shutil, subprocess, importlib, urllib.request, urllib.error, base64, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import envload  # noqa
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SPEND = '--spend' in sys.argv
res = []

def rep(status, name, msg='', fix=''):
    res.append((status, name)); print(f'[{status:4}] {name}: {msg}' + (f'\n         -> {fix}' if fix and status != 'OK' else ''), flush=True)

def http(url, data=None, headers=None, method=None, timeout=30):
    h = {'User-Agent': 'te-pipeline-check/1.0'}; h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        r = urllib.request.urlopen(req, timeout=timeout); return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return 0, str(e).encode()

# 1. local tools ---------------------------------------------------------------------------
rep('OK' if sys.version_info >= (3, 10) else 'FAIL', 'python', sys.version.split()[0], 'Install Python 3.11+')
for mod, pipn in [('numpy', 'numpy'), ('cv2', 'opencv-python'), ('cairo', 'pycairo'), ('PIL', 'pillow'), ('scipy', 'scipy'),
                  ('soundfile', 'soundfile'), ('onnxruntime', 'onnxruntime'), ('faster_whisper', 'faster-whisper')]:
    try: importlib.import_module(mod); rep('OK', f'module {mod}')
    except Exception as e: rep('FAIL', f'module {mod}', str(e)[:80], f'pip install {pipn}')
for exe in ('ffmpeg', 'ffprobe'):
    p = shutil.which(exe)
    rep('OK' if p else 'FAIL', exe, p or 'not found', 'Install ffmpeg (Windows: winget install Gyan.FFmpeg; Ubuntu/WSL: sudo apt install ffmpeg)')
if shutil.which('ffmpeg'):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
    miss = [f for f in ('loudnorm', 'acompressor', 'deesser', 'aresample') if f' {f} ' not in out]
    rep('FAIL' if miss else 'OK', 'ffmpeg filters', 'missing ' + ', '.join(miss) if miss else 'loudnorm/acompressor/deesser ok',
        'Use a full ffmpeg build (gyan.dev "full" or apt ffmpeg)')
    enc = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], capture_output=True, text=True).stdout
    rep('OK' if 'libx264' in enc else 'FAIL', 'ffmpeg libx264', '', 'Use an ffmpeg build with libx264')
fd = os.environ.get('FONT_DIR', '/usr/share/fonts/opentype/inter')
miss = [f for f in ('InterDisplay-Bold.otf', 'InterDisplay-Black.otf', 'InterDisplay-Medium.otf') if not os.path.exists(os.path.join(fd, f))]
rep('FAIL' if miss else 'OK', 'Inter Display fonts', f'{fd}: ' + ('missing ' + ', '.join(miss) if miss else 'found'),
    'Download Inter from https://github.com/rsms/inter/releases, put the InterDisplay-*.otf files in FONT_DIR and also INSTALL them system-wide (cairo looks them up by name "Inter Display")')
for v in ('EP_DIR', 'TE_TMP'):
    p = os.environ.get(v)
    rep('OK' if p and os.path.isdir(p) else 'WARN', f'env {v}', p or 'not set', f'Create a folder and set {v} in .env')
tmp = os.environ.get('TE_TMP') or '.'
try:
    free = shutil.disk_usage(tmp).free/1e9
    rep('OK' if free > 30 else 'WARN', 'free disk for frames', f'{free:.0f} GB in {tmp}', 'An 11-min video at 24 fps is ~16,000 JPEG frames (~10-20 GB). Free space or point TE_TMP elsewhere.')
except Exception as e: rep('WARN', 'free disk', str(e))

# 2. Depth Anything model -----------------------------------------------------------------------
dm = os.environ.get('DEPTH_MODEL', os.path.join(ROOT, 'models', 'depth_anything_v2_small.onnx'))
if not os.path.isabs(dm): dm = os.path.join(ROOT, dm)
if os.path.exists(dm):
    try:
        import onnxruntime as ort; ort.InferenceSession(dm, providers=['CPUExecutionProvider']); rep('OK', 'Depth Anything V2 model', dm)
    except Exception as e: rep('FAIL', 'Depth Anything V2 model', str(e)[:100], 'Delete the file and run python tools/fetch_depth_model.py')
else:
    st, _ = http('https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/config.json')
    rep('FAIL', 'Depth Anything V2 model', f'not downloaded (huggingface.co HTTP {st})', 'python tools/fetch_depth_model.py  (needs huggingface.co reachable)')

# 3. faster-whisper (word timestamps) ---------------------------------------------------------------
st, _ = http('https://huggingface.co/api/models/Systran/faster-whisper-small')
rep('OK' if st == 200 else 'FAIL', 'huggingface.co (whisper models)', f'HTTP {st}', 'Allow huggingface.co and cdn-lfs*.huggingface.co / *.hf.co in your network or proxy')

# 4. Gemini TTS -------------------------------------------------------------------------------------
gk = os.environ.get('GEMINI_API_KEY')
if not gk:
    rep('FAIL', 'GEMINI_API_KEY', 'not set', 'Put the key from aistudio.google.com/apikey (project with billing) in .env')
else:
    body = {"contents": [{"parts": [{"text": "Testing the narrator voice."}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Enceladus"}}}}}
    st, b = http('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent',
                 json.dumps(body).encode(), {'Content-Type': 'application/json', 'x-goog-api-key': gk}, timeout=120)
    if st == 200:
        try:
            d = json.loads(b)['candidates'][0]['content']['parts'][0]['inlineData']
            n = len(base64.b64decode(d['data'])); rep('OK', 'Gemini TTS gemini-3.8-flash-tts / Enceladus', f'{n//1000} kB audio, {d["mimeType"]}')
        except Exception as e: rep('FAIL', 'Gemini TTS', f'odd answer {str(e)[:80]}', 'Re-run; if it repeats, read the raw answer')
    else:
        msg = b.decode('utf-8', 'replace')[:200]
        fix = {400: 'Key invalid or model name changed: check ai.google.dev/gemini-api/docs/speech-generation for the current TTS model id',
               402: 'Billing account has no balance: the owner must top up the prepaid balance (this key\'s project)',
               403: 'API not enabled for this key/project, or key restricted: enable Generative Language API',
               429: 'Quota: free tier is 10 requests/day. Turn on billing for the key\'s project or wait until tomorrow'}.get(st, 'Check the key and that generativelanguage.googleapis.com is reachable')
        rep('FAIL', 'Gemini TTS', f'HTTP {st} {msg}', fix)

# 4b. Gemini images (painted plates) ---------------------------------------------------------------
ik = os.environ.get('GEMINI_IMAGE_KEY') or gk
if ik:
    st, b = http('https://generativelanguage.googleapis.com/v1beta/models?pageSize=300', headers={'x-goog-api-key': ik})
    names = [m['name'][7:] for m in json.loads(b).get('models', [])] if st == 200 else []
    ok = 'gemini-3.1-flash-image' in names and 'gemini-3-pro-image' in names
    rep('OK' if ok else 'FAIL', 'Gemini image models (plates)', f'HTTP {st}, image models: {[n for n in names if "image" in n]}',
        'Plates are REQUIRED. If the TTS check above says 402 the same balance pays for images: owner must top up. Do NOT fall back to a coded look; see docs/00 section 4')
    refs = [f for f in os.listdir(os.path.join(ROOT, 'style_refs')) if f.endswith('.jpg')] if os.path.isdir(os.path.join(ROOT, 'style_refs')) else []
    rep('OK' if refs else 'FAIL', 'style_refs/ (plane-video look)', f'{len(refs)} refs', 'git pull the repo; style_refs/*.jpg must exist')

# 5. ElevenLabs ------------------------------------------------------------------------------------
ek = os.environ.get('ELEVENLABS_API_KEY')
if not ek:
    rep('FAIL', 'ELEVENLABS_API_KEY', 'not set', 'Owner: elevenlabs.io > Developers > API keys; allow Music, Sound Effects, User read; put in .env')
else:
    st, b = http('https://api.elevenlabs.io/v1/user/subscription', headers={'xi-api-key': ek})
    if st == 200:
        d = json.loads(b); left = d.get('character_limit', 0) - d.get('character_count', 0)
        reset = d.get('next_character_count_reset_unix')
        rep('OK', 'ElevenLabs account', f"plan {d.get('tier')}, {left:,} credits left" + (f", resets {time.strftime('%Y-%m-%d', time.gmtime(reset))}" if reset else ''))
        os.environ['_EL_CREDITS_LEFT'] = str(left)
    else:
        st2, _ = http('https://api.elevenlabs.io/v1/models', headers={'xi-api-key': ek})
        rep('WARN' if st2 == 200 else 'FAIL', 'ElevenLabs account', f'subscription HTTP {st} (key works: {st2 == 200})',
            'Give the key the "User: read" permission so credits can be checked; if 401 on both, the key is wrong')
    if SPEND:
        st, b = http('https://api.elevenlabs.io/v1/sound-generation', json.dumps(dict(text='single soft wooden knock', duration_seconds=1.0)).encode(),
                     {'xi-api-key': ek, 'Content-Type': 'application/json'}, timeout=120)
        rep('OK' if st == 200 else 'FAIL', 'ElevenLabs sound effects API', f'HTTP {st} {"" if st == 200 else b[:150]!r}',
            'Key needs the Sound Effects permission (and Music for tools/eleven_music.py)')
    else:
        rep('WARN', 'ElevenLabs music/SFX permission', 'not tested (run with --spend, ~30 credits)', 'Optional')
print('\nImages (painted plates) come from the ElevenLabs CREATIVE MCP server (OAuth, not the API key):'
      '\n  check in Antigravity that the MCP server "elevencreative" (https://api.elevenlabs.io/v1/mcp-creative) is connected'
      '\n  and that its tool creative_generate_image exists. See docs/00 step 6.')

# 6. Free asset libraries ---------------------------------------------------------------------------
for name, url, fix in [
    ('Openverse API (CC0 sounds)', 'https://api.openverse.org/v1/audio/?q=rain&license=cc0&page_size=1', 'Allow api.openverse.org; anonymous quota is small, wait an hour if 429'),
    ('Freesound site', 'https://freesound.org/search/?q=rain&f=license:%22Creative+Commons+0%22', 'Allow freesound.org and cdn.freesound.org'),
    ('Poly Haven API', 'https://api.polyhaven.com/assets?t=textures', 'Allow api.polyhaven.com and dl.polyhaven.org'),
    ('ambientCG API', 'https://ambientcg.com/api/v2/full_json?limit=1', 'Allow ambientcg.com'),
]:
    st, _ = http(url); rep('OK' if st == 200 else 'WARN', name, f'HTTP {st}', fix)
fk = os.environ.get('FREESOUND_API_KEY')
if fk:
    st, _ = http(f'https://freesound.org/apiv2/search/text/?query=rain&filter=license:%22Creative%20Commons%200%22&token={fk}')
    rep('OK' if st == 200 else 'FAIL', 'Freesound API key', f'HTTP {st}', 'Get a free key at freesound.org/apiv2/apply')
else:
    rep('WARN', 'FREESOUND_API_KEY', 'not set (HQ previews still work without it)', 'Optional: freesound.org/apiv2/apply')

# 7. n8n upload ---------------------------------------------------------------------------------------
base = os.environ.get('N8N_BASE', 'https://n8n.cobaltsoft.eu')
st, _ = http(base + '/webhook/unlikelyyou')
rep('OK' if st == 200 else 'FAIL', 'n8n reachable', f'{base} HTTP {st}', 'n8n is down or blocked; you can still finish the video and leave the upload to the owner')
rep('OK' if os.environ.get('N8N_UPLOAD_TOKEN') else 'WARN', 'N8N_UPLOAD_TOKEN', 'set' if os.environ.get('N8N_UPLOAD_TOKEN') else 'not set',
    'Without it you cannot upload; deliver the finished files and say so in the report')

bad = [n for s, n in res if s == 'FAIL']
print('\nSUMMARY:', 'all required checks passed' if not bad else 'FAILED: ' + '; '.join(bad))
sys.exit(1 if bad else 0)
