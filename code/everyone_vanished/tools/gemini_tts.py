#!/usr/bin/env python3
"""Voice narration with Google Gemini TTS (the owner's chosen cheaper voice).

Usage:
  python gemini_tts.py GROUPS.json OUT_DIR [--voice Enceladus] [--model gemini-3.8-flash-tts]
  python gemini_tts.py --text "One line to test." OUT_DIR

GROUPS.json is a list of {"id": "...", "plain": "..."} objects (same shape as
vo_v4_groups.json; only the "plain" field is used). One WAV per group is written
to OUT_DIR/<id>.wav (mono, 16-bit, 24 kHz). Existing files are skipped, so a
run that stopped on a rate limit can simply be started again.

Rules (see docs/14-gemini-voice.md):
- Plain text only. Gemini 3.8 Flash TTS reads style instructions OUT LOUD
  ("Say warmly: ..." is spoken), and system instructions are refused.
- The key comes from the GEMINI_API_KEY environment variable. Never commit it.
"""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request, wave

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def synth(text, voice, model, key, max_wait=900):
    body = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    req_url = API.format(model=model)
    waited, delay = 0, 10
    while True:
        req = urllib.request.Request(req_url, json.dumps(body).encode(),
                                     {"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            j = json.load(urllib.request.urlopen(req, timeout=180))
            part = j["candidates"][0]["content"]["parts"][0]["inlineData"]
            return part["mimeType"], base64.b64decode(part["data"])
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")
            if e.code == 429 and "per day" in msg:
                sys.exit("Daily quota used up (free tier = 10 requests/day). Turn on billing or wait.")
            if e.code in (429, 500, 503) and waited < max_wait:
                time.sleep(delay); waited += delay; delay = min(delay * 2, 60)
                continue
            sys.exit(f"Gemini TTS error {e.code}: {msg[:400]}")


def save(mime, data, path):
    if "wav" in mime:  # already a WAV file
        open(path, "wb").write(data)
        return
    rate = 24000  # raw PCM, e.g. "audio/L16;codec=pcm;rate=24000"
    for p in mime.split(";"):
        if p.strip().startswith("rate="):
            rate = int(p.split("=")[1])
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("groups", nargs="?")
    ap.add_argument("out_dir")
    ap.add_argument("--text")
    ap.add_argument("--voice", default="Enceladus")
    ap.add_argument("--model", default="gemini-3.8-flash-tts")
    a = ap.parse_args()
    key = os.environ.get("GEMINI_API_KEY") or sys.exit("Set GEMINI_API_KEY")
    os.makedirs(a.out_dir, exist_ok=True)
    items = [{"id": "test", "plain": a.text}] if a.text else json.load(open(a.groups))
    for it in items:
        out = os.path.join(a.out_dir, f"{it['id']}.wav")
        if os.path.exists(out):
            continue
        mime, data = synth(it["plain"], a.voice, a.model, key)
        save(mime, data, out)
        print("ok", it["id"], len(it["plain"]), "chars", flush=True)


if __name__ == "__main__":
    main()
