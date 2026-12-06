"""One Eleven Music cue (instrumental) via the ElevenLabs REST API. Costs about 15 credits per second.
ONE generation per cue, no re-rolls. Ask the owner before any batch over 2,000 credits.
Usage: python tools/eleven_music.py "PROMPT" SECONDS OUT.mp3 [--model music_v2_5]"""
import sys, os, json, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import envload  # noqa
args = [a for a in sys.argv[1:] if not a.startswith('--')]
model = 'music_v2_5'
if '--model' in sys.argv: model = sys.argv[sys.argv.index('--model') + 1]; args.remove(model)
prompt, secs, out = args[0], float(args[1]), args[2]
if os.path.exists(out): sys.exit(f'{out} exists, not generating again (credits!)')
key = os.environ.get('ELEVENLABS_API_KEY') or sys.exit('Set ELEVENLABS_API_KEY')
body = dict(prompt=prompt + ' Instrumental, no vocals, cinematic underscore for narration, leaves room for a voice.',
            music_length_ms=int(secs*1000), model_id=model, force_instrumental=True)
print(f'~{int(secs*15)} credits')
req = urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192', json.dumps(body).encode(),
                             {'xi-api-key': key, 'Content-Type': 'application/json'})
try:
    data = urllib.request.urlopen(req, timeout=600).read()
except urllib.error.HTTPError as e:
    sys.exit(f'ElevenLabs music error {e.code}: {e.read()[:400]!r}')
open(out, 'wb').write(data); print('ok', out, len(data)//1000, 'kB')
