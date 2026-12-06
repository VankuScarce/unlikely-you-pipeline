"""One ElevenLabs sound effect (text-to-SFX). Only when no free CC0 recording fits; listen before keeping it.
Usage: python tools/eleven_sfx.py "DESCRIPTION" SECONDS OUT.mp3"""
import sys, os, json, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import envload  # noqa
text, secs, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
if os.path.exists(out): sys.exit(f'{out} exists, not generating again (credits!)')
key = os.environ.get('ELEVENLABS_API_KEY') or sys.exit('Set ELEVENLABS_API_KEY')
req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation',
                             json.dumps(dict(text=text, duration_seconds=secs, prompt_influence=0.5)).encode(),
                             {'xi-api-key': key, 'Content-Type': 'application/json'})
try:
    data = urllib.request.urlopen(req, timeout=300).read()
except urllib.error.HTTPError as e:
    sys.exit(f'ElevenLabs SFX error {e.code}: {e.read()[:400]!r}')
open(out, 'wb').write(data); print('ok', out, len(data)//1000, 'kB')
