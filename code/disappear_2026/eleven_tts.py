"""Generate narration with ElevenLabs Eric (eleven_v4) fallback when Gemini TTS hits 402,
apply broadcast studio chain to 48 kHz mono WAV, and extract faster-whisper word timestamps.
Resumable: skips already-generated group MP3s/WAVs so it never spends credits twice."""
import json, os, re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import envload  # noqa

EP = Path(os.environ.get('EP_DIR', ROOT / 'episodes' / 'disappear_2026'))
RAW_EL = EP / 'vo_long' / 'raw_el'
RAW_ST = EP / 'vo_long' / 'raw'
RAW_EL.mkdir(parents=True, exist_ok=True)
RAW_ST.mkdir(parents=True, exist_ok=True)

VOICE_ID = 'GllazL0Pu8NnMBPkxbGQ'  # Eric | Trusted Guide
MODEL_ID = 'eleven_v4'
CHAIN = (
    'aresample=48000:resampler=soxr,highpass=f=70:p=2,lowshelf=f=120:g=1.5,'
    'highshelf=f=10000:g=2.0,acompressor=threshold=-24dB:ratio=2.2:attack=8:release=150:'
    'makeup=2.5dB:knee=4,deesser=i=0.22:m=0.5:f=0.55'
)


def credits_left(ek):
    req = urllib.request.Request('https://api.elevenlabs.io/v1/user/subscription', headers={'xi-api-key': ek})
    j = json.load(urllib.request.urlopen(req, timeout=20))
    return j['character_limit'] - j['character_count']


def synth_el(text, out_mp3, ek):
    if out_mp3.exists() and out_mp3.stat().st_size > 10_000:
        return False
    body = json.dumps({
        'text': text,
        'model_id': MODEL_ID,
        'voice_settings': {'stability': 0.50, 'similarity_boost': 0.75},
    }).encode()
    url = f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_192'
    req = urllib.request.Request(url, body, {'xi-api-key': ek, 'Content-Type': 'application/json'})
    data = urllib.request.urlopen(req, timeout=120).read()
    out_mp3.write_bytes(data)
    return True


def studio_wav(inp_mp3, out_wav):
    if out_wav.exists() and out_wav.stat().st_size > 20_000:
        return
    subprocess.run(
        ['ffmpeg', '-v', 'error', '-y', '-i', str(inp_mp3), '-ac', '1', '-af', CHAIN,
         '-ar', '48000', '-c:a', 'pcm_s16le', str(out_wav)],
        check=True,
    )


def main():
    ek = os.environ['ELEVENLABS_API_KEY']
    groups = json.load(open(EP / 'vo_long' / 'groups.json', encoding='utf-8'))
    before = credits_left(ek)
    print(f'Credits before batch: {before:,}', flush=True)

    spent_chars = 0
    for g in groups:
        gid = g['id']
        mp3 = RAW_EL / f'{gid}.mp3'
        wav = RAW_ST / f'{gid}_st.wav'
        did = synth_el(g['plain'], mp3, ek)
        if did:
            spent_chars += len(g['plain'])
        studio_wav(mp3, wav)
        print(f'ok {gid} ({len(g["plain"])} chars, new={did})', flush=True)

    time.sleep(3)
    after = credits_left(ek)
    print(f'Total chars generated: {spent_chars} | Credits after: {after:,} | Delta: {before - after:,}', flush=True)

    # Whisper word timestamps (pass 16k float32 array to avoid PyAV metadata_errors incompatibility)
    from faster_whisper import WhisperModel
    import soundfile as sf
    from scipy.signal import resample_poly
    wm = WhisperModel('small', device='cpu', compute_type='int8')
    words_out = {}
    total_dur = 0.0
    for g in groups:
        gid = g['id']
        wav = str(RAW_ST / f'{gid}_st.wav')
        x, sr = sf.read(wav, dtype='float32')
        if x.ndim > 1:
            x = x.mean(1)
        dur = len(x) / sr
        x16 = resample_poly(x, 1, 3).astype('float32') if sr == 48000 else x.astype('float32')
        segs, _ = wm.transcribe(x16, language='en', word_timestamps=True)
        ws = []
        for seg in segs:
            for w in (seg.words or []):
                ws.append({'w': w.word.strip(), 's': round(float(w.start), 3), 'e': round(float(w.end), 3)})
        words_out[gid] = ws
        total_dur += dur
        print(f'aligned {gid}: {len(ws)} words, {dur:.2f}s | {ws[0]["w"]} .. {ws[-1]["w"]}', flush=True)

    (EP / 'vo_long' / 'words.json').write_text(json.dumps(words_out, indent=1), encoding='utf-8')
    print(f'Raw voiced duration: {total_dur:.2f}s ({total_dur/60:.2f} min)', flush=True)


if __name__ == '__main__':
    main()
