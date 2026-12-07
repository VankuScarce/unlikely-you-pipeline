# 16. Current pipeline (v4, December 2026): topic to Private upload

This is the newest, best way we make a long video, from "Could You Land a Passenger Plane With Zero Experience?" (the owner loved it) and "What If You Woke Up 2cm Tall?" (v3, the most advanced build). It replaces docs/09 where they differ. Rules: [17-owner-rules.md](17-owner-rules.md). Engine: [code/engine_v4/README.md](../code/engine_v4/README.md).

Before step 1, pass [00-setup-and-access-checklist.md](00-setup-and-access-checklist.md).

## Which tool does what (owner rule, Dec 2026)

| Job | Use | Why |
|---|---|---|
| Every image (plates, cutaways, thumbnail backgrounds) | Gemini image API, `tools/gemini_image.py` (flash 2K, `--pro` for hero shots) | Cheap, matches the plane-video look with the style refs |
| Narrator | Gemini TTS `gemini-3.8-flash-tts`, voice **Enceladus**, plain text, then `studio_voice.py` | Owner's default voice |
| Second characters | Another Gemini voice (e.g. **Algieba** for a friend, **Kore** for a radio/female voice) | Same quality, cents per line |
| Music | Reuse library cues first; **Eleven Music** only for a missing mood | ElevenLabs is clearly better here |
| Sound effects | Free libraries first (Openverse/Freesound CC0, the owner's downloads from the **free ElevenLabs sound library** - check its licence text first); ElevenLabs SFX generation only when nothing free fits | Saves credits |

**Never use ElevenLabs for images or voice.** Ask the owner before spending more than 2,000 ElevenLabs credits in one run.

## Budget (decide before spending anything)

Images are paid from the **Gemini prepaid balance** (about $4-4.50 per video: 26-34 plates + 6-8 illustration cutaways + 3-4 thumbnail backgrounds; flash 2K ~$0.10, pro 2K ~$0.134 for hero shots only). Narration is Gemini TTS (~$0.50). ElevenLabs credits are only for missing music moods and rare SFX: budget **min(14,000, credits_left - 5,000)**. AI plates are required (docs/00 section 4); never replace them with a code-drawn look.

| Item | Typical | Credits |
|---|---|---|
| Painted plates (Gemini image API, not credits) | 26-34, flash 2K, pro 2K for 4-6 hero shots | ~$3.50 |
| Illustration cutaways / sprites (Gemini) | 6-8 | ~$0.80 |
| Thumbnail backgrounds (Gemini pro 2K) | 3-4 | ~$0.50 |
| New music cues | only missing moods, 0-4 x 40-60 s at ~15/s | 0-3,000 |
| ElevenLabs SFX | only if no CC0 sound fits | 0-500 |

Keep a running `credits_log.md` (item, credits or $, total). Never re-roll an image just because it's "a bit off": fix it in code (crop, relight, paint over) unless it breaks a rule.

## 1. Story (no cost)

1. Write a **one-page outline**: premise, hook device (what the HUD shows), running mystery, twist (~1/3), peak (~70-75%), ending + honest part, 8-11 sections with a mood each (that's also the music plan), and where the teaser Short stops.
2. Research facts; label FACT (with source name) / GUESS.
3. Write the script as `script_lines.txt`, one line per row: `o01|...` for the cold open, `s01|...` for the rest. ~1,600-1,900 words. Short spoken sentences. Every fact changes a decision.
4. Self-check against docs/17 A (4-9). Fix and lock it.

## 2. Voice (Gemini, a few cents)

5. Test one line: `python code/everyone_vanished/tools/gemini_tts.py --text "..." vo_test/`.
6. `vo_long/groups.json`: 15-20 groups of consecutive lines, 400-900 characters each, `{"id": "g00", "lines": [...], "plain": "..."}`. Voice: `python code/everyone_vanished/tools/gemini_tts.py vo_long/groups.json vo_long/raw_gemini/ --voice Enceladus`.
7. Studio step on every take: `studio_voice.py raw_gemini/g00.wav raw/g00_st.wav`.
8. Word timings with faster-whisper (`word_timestamps=True`) into `vo_long/words.json` (`{"g00": [{"w","s","e"}, ...]}`). Compare each take's words with the script; re-take any group with a wrong/missing word or a glitch.
9. `python code/engine_v4/timeline.py` (set the `PAUSE` dict for dramatic beats: 0.6-1.6 s before reveals) -> `long/build/timeline.json`, `vo_master.wav`.

## 3. Plates and illustrations (credits)

10. **Plan the shots first** (on paper, from the timeline): ~150-180 shots for 11 minutes, each anchored to a word. Group them by location: most videos need **8-12 locations x 2-4 camera views** = 26-34 plates. Plates are reused across shots with different camera framings, figures and effects.
11. Write `plates/prompts.py` like `code/engine_v4/plates_examples/prompts_2cm_tall.py`: one **shared style prefix** (hand-painted 2D animated feature film background art, detailed, soft painterly shading, cinematic lighting, "No people, no characters, no text", wide horizontal composition) + **location kits** (same furniture/colours in every view of a room, so plates match) + one line per plate. Leave **open floor/space where the figure will stand**.
12. Generate every plate with **`python tools/gemini_image.py long/plates/NAME.png "PROMPT" [--pro]`** (Gemini image API, plane-video style refs attached automatically; `--pro` only for hero shots). Look at each plate; re-roll only if it breaks a rule. If it fails with 402, stop and report (docs/00 section 4). Backup only: ElevenLabs Creative MCP `gpt-image-2.5-sunburst`. Never fall back to a code-drawn look.
13. Depth maps: `python code/engine_v4/depth.py long/plates/NAME.png long/plates/NAME_depth.png` for every plate.
14. Fact scenes: paint **full-frame cutaways** (e.g. "cutaway of a fridge showing the coils behind it") and **sprites on flat green** (an ant carrying sugar, a mouse) for keying, into `long/illus/`. Animate them in code (`illus2.py` pattern: flows, glows, shimmer, frost, breath, sprite motion, camera push).
15. Animals or other characters that must move: paint them as separate green-screen sprites, or into the plate and animate parts in code (eyes glow/blink, tail sway, breathing), never as dissolving AI video.

## 4. Shot list and look (no cost)

16. Copy `code/engine_v4/` into your episode code folder. Rewrite `shots.py` (keep the helpers at the top), the HUD in `engine.py` (your own running device), `mix.py` sections and SFX, `thumbs.py`.
17. Per shot: plate, camera keys (push-in, truck, crane, roll, dolly; focus + aperture for depth of field), ink figure(s) with a pose from `poses.py` (add poses you need), plate effects from `fx.py` (add new ones), transition (`cut`, `whip`, `flash`, `zoom`, `dip`, `black`). Shake impulses on impacts.
18. `python code/engine_v4/longvid.py stills sheet.jpg` -> **look at every tile** (you can view images). Check: figure scale and grounding (contact shadow, behind props), nothing static, no text boxes, no white rectangles, no dust, matches the line spoken. Fix and repeat until clean.

## 5. Sound (free first)

19. Unzip the asset pack into `assets/` if present. Music: pick one cue per section by mood from `assets/music/CUES.md`; generate only missing moods with `tools/eleven_music.py` (one take each).
20. SFX: search Openverse/Freesound (CC0), download, listen-check by measuring (no clipping, peak/RMS sane, trim silence), log in `sfx/library.json`. Layer and place frame-exact in `mix.py`; ambience bed per scene; whoosh on every whip; impacts on hits; radio filter for any secondary voice.
21. `python code/engine_v4/mix.py` -> `long/build/mix.wav`. Measure: voice RMS vs music RMS during speech should be ~9 dB (+6 dB ducking), music audible in pauses. Use `ffmpeg -i mix.wav -af ebur128 -f null -` for loudness.

## 6. Preview, then full render

22. Render the **first 60 seconds** with the final mix (`longvid.py frames DIR 0 60`, then `assemble.sh` on those frames). Watch the frames at a few points (extract stills with ffmpeg) and self-review against docs/17. Fix before the full render.
23. Full render (resumable), `assemble.sh`, then check: duration matches the timeline, -14 LUFS, true peak ≤ -1.5 dB, no frozen stretches (`ffmpeg -vf freezedetect`), file < 500 MB.

## 7. Packaging

24. Thumbnails: 3-4 options (`thumbs.py` / `thumbs_compose.py` patterns), rules docs/17 G. Paint a dedicated thumbnail background if needed (bright, one focal point).
25. `metadata.md` + `metadata.json` (title, description, tags) per docs/17 I-44.
26. Teaser Short 1 (and optionally 2): 30-60 s, 9:16 (render the opening shots again at 1080x1920 or place the 16:9 frame over a blurred copy), captions, cliffhanger before the reveal, quiet dark end card with the exact long-video title in white. Same v4 mix levels. Its own description line "Full video on the channel: <exact title>".

## 8. Upload (Private only) and report

27. `python tools/upload_private.py final.mp4 metadata.json thumbs/BEST.jpg` (long video). Upload Shorts the same way (Private), no thumbnail. Never schedule or publish.
28. Write `REPORT.md` in the episode folder: what you made, file paths, YouTube video ids (Private), the rules checklist (docs/17, every line PASS/FIXED/N/A), credits spent, Gemini cost, what you would improve, and anything you could not do and why.
