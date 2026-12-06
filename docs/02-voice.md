# 2. Narrator voice

> **Update Dec 2026:** The default narrator is now Gemini Enceladus with the studio step (docs/14). This ElevenLabs Eric doc is only for when the owner asks for Eric.

## The standard

- **Voice:** ElevenLabs **"Eric"**, voice id `GllazL0Pu8NnMBPkxbGQ`.
- **Model:** `eleven_v4`.
- **Text:** **plain text, no audio tags.** No `[whispers]`, `[nervous]`, `[pause]`, `[dramatically]` etc. The owner tried a heavily tagged version and called it "way too much". Plain v4 text gives the right amount of emotion (the level of the pilot).
- Write numbers the way they should be spoken when the model might misread them ("seven-oh-two" rather than "7:02" if a test line reads it wrong).

## How the VO is generated (do it once)

1. **Lock the script first.** No voice generation until the owner has approved the script text. Every re-take costs credits.
2. **Test on 1-2 short lines** (one calm, one tense) before voicing anything long. Check pronunciation of names, numbers and odd words.
3. **Voice in section groups**, not line by line: about 14 takes of 400-900 characters each (one per story section). Longer takes keep a consistent tone and cost the same per character. `code/everyone_vanished/tools/vo_v4_groups.json` shows how "Everyone Vanished" was grouped (use the `plain` field; the `text` field is the rejected tagged version).
4. **Split each group into per-shot files** with `tools/split_v4.py`: it transcribes the take with faster-whisper (word timestamps), aligns the words to the script lines and cuts `vo/<shot_id>.wav` at the silences between lines.
5. **Normalise every line** with `tools/normvo.py SRC DST`: highpass 70 Hz, level-match to -22 LUFS, light compression, limiter.
6. Run `tools/words.py` to save word timestamps (`words.json`), used later for Shorts captions.

The renderer times every shot from the length of its VO file, so the picture always fits the voice.

## Free placeholder voice for drafts

Before spending credits, render the whole episode with a free local voice to check timing and pacing: `code/everyone_vanished/scratch_vo.py` (Kokoro, `am_michael`). Use these for timing drafts only. The published voice is Eric. Chatterbox was tested on 26 Nov 2026 against Eric and **rejected by the owner** (wrong tone, weak emotion, poor pacing), so it is not a candidate for final narration.

## Cheaper option: chosen 30 Nov 2026

The owner tested Inworld TTS-2 (rejected, "none of the voices sounded good"), Cartesia Sonic 3.6 (not chosen) and Google Gemini 3.8 Flash TTS against Eric. **Gemini, voice `Enceladus`, is the chosen cheaper voice**, at about 6-10x cheaper than Eric. How to use it: [docs/14-gemini-voice.md](14-gemini-voice.md). Rejected: Chatterbox (26 Nov), Inworld (29 Nov). Hume Octave shut down on 13 Nov 2026.

## Contenders checked 26 Nov 2026 (Artificial Analysis blind Speech Arena, Elo / $ per 1M characters)

| Model | Elo | $/1M chars | Notes |
|---|---|---|---|
| Eleven v4 / v4 Turbo (ours) | 1340 / 1342 | 80 / 40 | #1, statistically tied |
| StepAudio 3 TTS (StepFun) | 1310 | 14 | closest challenger |
| Qwen-Audio-3.1-TTS-Plus (Alibaba) | 1300 | 19 | |
| Simba 3.5 | 1296 | 6.6 | cheapest near the top |
| Cartesia Sonic 3.6 | 1295 | 49 | built for real-time agents |
| Google Gemini 3.8 Flash TTS | 1287 | 16.5 | promptable style; Flash-Lite 1264 at $11 |
| Fish Audio Drama 3 | 1278 | 15 | best open-weights model (self-host free) |
| Hume Octave 2 | n/a in top 12 | ~88 | can be directed emotionally by prompt |
| Kokoro 82M | 1060 | ~0 | free drafts only |

Arena Elo measures naturalness in short clips, not emotion over 10 minutes. Before switching, voice the same 3 test paragraphs (calm, tense, reveal) on 3-4 candidates and do a blind A/B with the owner.
