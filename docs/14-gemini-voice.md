# 14. Gemini narrator voice (cheaper option)

On 30 Nov 2026 the owner picked a **Google Gemini TTS** voice as the cheaper alternative to ElevenLabs Eric. Use it when an episode is made on a budget, or by an agent that has no ElevenLabs access. Eric (docs/02) is still the voice of the videos already published, so ask the owner before mixing the two voices on one channel.

## The standard

- **Voice:** `Enceladus`, the owner's favourite of all 14 Gemini male voices. Runners-up the owner also liked: `Algieba` (smooth, but sounds a bit older) and `Alnilam`.
- **Model:** `gemini-3.8-flash-tts` (the main model). The owner compared main and Lite with Enceladus on 30 Nov 2026 and **picked the main model**. Don't use `gemini-3.8-flash-lite-tts` for final narration.
- **Honest status:** the owner still likes Eric (ElevenLabs) more. Gemini was chosen because it is much cheaper. If a channel starts earning, ask the owner whether to go back to Eric.
- **Text:** **plain text only.** Do not add style directions such as "Say warmly:" or "Read as a narrator:". This model reads them **out loud** as part of the narration, and it refuses system instructions ("Developer instruction is not enabled for this model"). The model already picks up emotion from the words, and that emotion is why the owner chose Gemini.
- **Output:** mono 16-bit WAV at **24 kHz**, so there is no sound above 12 kHz, and the loudness swings about twice as much as Eric's. That is why raw Gemini sounds less "studio microphone" than ElevenLabs. **Always run the studio step below** (step 4).

## Why Gemini

Eric was compared with Inworld TTS-2, Gemini and Cartesia using the same 3 test paragraphs (29-30 Nov 2026). The test files are in the owner's project files under `episodes/ep02_everyone_vanished/voice-compare/round3`-`round6`. Here is what the owner said:
- **Inworld:** "none of the voices sounded good", and less emotion than Eric. Rejected.
- **Cartesia Sonic 3.6:** not chosen. It is also only about 1.5-2x cheaper than Eric.
- **Gemini:** "the expression of emotions is good". The pacing is a bit worse than ElevenLabs, but "it might do the job".

## Price (checked Nov 2026)

| | per minute of narration | 10-minute episode |
|---|---|---|
| Gemini 3.8 Flash TTS | ~$0.014 (promo until 31 Dec 2026), then ~$0.027 | ~$0.15, then ~$0.30 |
| Gemini 3.8 Flash-Lite TTS | ~$0.009, then ~$0.018 | ~$0.10, then ~$0.20 |
| ElevenLabs Eric (eleven_v4) | ~$0.15-0.20 | ~8,800 credits, about $1.50-2 |

The **free tier** allows only **10 requests per day per model**, plus a few per minute. A full episode needs about 14, so billing has to be on for real episodes. The owner's key, `GEMINI_API_KEY`, has billing on.

## How to voice an episode

The steps are the same as docs/02. Only the voicing call changes.

1. Lock the script with the owner first.
2. Test 1-2 short lines:
   `python code/everyone_vanished/tools/gemini_tts.py --text "Nobody anywhere. Every human on Earth is gone." vo_test/`
   Check numbers and names. "3:17" is read correctly as "three seventeen".
3. Voice in section groups of about 400-900 characters (one per story section), using the same `{"id", "plain"}` JSON as `vo_v4_groups.json`:
   `python code/everyone_vanished/tools/gemini_tts.py groups.json vo_raw/ --voice Enceladus`
   The script skips files that already exist and waits out per-minute rate limits, so you can simply re-run it.
4. **Studio step (required).** Run every raw take through the studio chain, which outputs 48 kHz:
   `python code/everyone_vanished/tools/studio_voice.py vo_raw/s01.wav vo_studio/s01.wav`
   It applies a vocal chain (high-pass, a little warmth, an air shelf, gentle 2.5:1 compression, de-essing) and an "air fill" that copies the 6-12 kHz band up into the empty 12-20 kHz band at -18 dB. It is free, instant and needs only ffmpeg and numpy. Use `vo_studio/` instead of `vo_raw/` from here on.
5. Split, normalise and time-stamp exactly as for Eric: `split_v4.py`, `normvo.py` (-22 LUFS), `words.py`.
6. **Fix the pacing in the edit.** Gemini's pauses between sentences are sometimes longer than Eric's. Shorten any silence over about 0.55 s with `tools/cap_pauses.py IN.wav OUT.wav 0.55`. If the whole take is slow, speed it up slightly (ffmpeg `atempo=1.05`), which keeps the pitch.
7. If a take sounds wrong, generate it again. Every take reads a little differently, and a retake costs about a cent.

## Why this studio step (test of 2-3 Dec 2026)

The owner compared 5 versions of the same plane-cockpit narration at equal loudness: raw, vocal chain only, **chain + air fill**, LavaSR AI upscaling + chain, and Resemble Enhance + chain. They found **chain + air fill** and **LavaSR + chain** the best and could not tell them apart, so the simpler one became the standard.
- **Alternative:** `tools/lava_bwe.py IN.wav OUT.wav` rebuilds the 12-24 kHz band with the LavaSR v2 model (Apache-2.0, about 50 MB, a few seconds per episode on CPU). It keeps the original sound below 11 kHz and silences the new top band in the pauses. Run the ffmpeg chain from `studio_voice.py` on its output. It needs torch, vocos, einops, huggingface_hub, librosa, soundfile and pyyaml.
- **Rejected:** Resemble Enhance (slow, about 4x real time on CPU, and it can change the voice's character) and the vocal chain without the top-band fill.

## Limits and gotchas

- Gemini has only **preset voices**. It cannot clone a voice or design one from a description.
- The text in each request is spoken word for word. Nothing that isn't narration may go in it.
- Each run reads a little differently. Voice a whole section in one request so the tone stays consistent.
- Never commit the API key. Read it from the environment.
