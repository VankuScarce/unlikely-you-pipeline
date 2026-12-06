# engine_v4: the current video engine (from "What If You Woke Up 2cm Tall?", Dec 2026)

This is the newest and best engine. It made the 11:57 video "What If You Woke Up 2cm Tall?" (v3). The look:
**AI-painted 16:9 background plates** (gpt-image-2.5-sunburst) + **depth maps** (Depth Anything V2) for a 2.5D parallax camera
+ the **code-drawn ink "you" figure** (black line figure, mustard beanie, red scarf) composited into the plates with poses,
rim light and contact shadows + **animated plate effects** + **full-screen animated illustration inserts** for facts +
fast transitions, grade, grain and a small dark-glass HUD. Narration-anchored shot list: every shot starts on a word.

It depends on `code/plane_landing/ep03.py` (ink figure `ink_fig`, fonts), `code/characters/rig.py` and `code/pilot/`.

## Files

| File | Reusable? | What it does |
|---|---|---|
| `engine.py` | yes (edit HUD) | Plates + depth loading, `Shot` class (`S(t0, plate, cam, figs, pre, post, tin, a, f)`), `Fig` (ink figure in plate coords with rim light, contact shadow, depth occlusion), 2.5D camera (`cam25d.warp`), half-res depth of field, handheld drift + shake impulses, transitions (cut, whip, flash, zoom, dip, black), grade, grain, the HUD pill (episode-specific: clock + distance; replace with your own running device). Word anchors: `T(line, word, k, off)` = time of a word, `TE(...)` = end of a word. |
| `cam25d.py` | yes | Depth parallax warp, dolly/truck/crane/roll, DOF. It also has a `Dust` class: **never use it** (owner banned floating dust/particle "snowflakes"). |
| `depth.py` | yes | `python depth.py plate.png plate_depth.png` (Depth Anything V2 small ONNX, CPU). Every plate needs `<name>_depth.png`. |
| `fx.py` | yes | Plate effects: `eyes` (glowing eyes with blinks), `glow_pulse`, `sway`, `shimmer`, `wobble`, `drip`, `second_hand`, `windows_off`, `heartbeat`, `frosted`, `darken_over`, `moblur`, `heart_glow`, `neurons`, `swing` (hanging lamp), `billow` (curtains), `flicker`, `steam`, `breathe`, `moon_cloud`. Add new ones in the same pattern. |
| `poses.py` | yes | Pose library for the ink figure: walk, push, shiver, shout, look, cough, eat, reach, drink, crouch, slap, jump, fall, sit_hug, lying, flop, hang, climb, hands_look, stand... Add poses here. |
| `illus2.py` | pattern | Full-screen animated illustration scenes (AI-painted cutaway + coded animation on top: flowing refrigerant, glowing coils, heat shimmer, frost growth, breath, touch grid, sprites keyed from green). Scenes: fridge, coldfloor, touch, bee, mineshaft, catbuilding, faceid, antsugar, creatures. Write new scenes for your topic in the same style. |
| `phoneui.py` | pattern | A phone UI drawn with cairo and perspective-warped onto a painted phone. Example of "real objects, not text boxes". |
| `shots.py` | episode-specific | The whole shot list (~160 shots) anchored to narration words, plus `addfx()` to attach effects to a plate, `IL()/ILT()` for illustration inserts. **Copy and rewrite for a new video.** Read it as the reference for pacing (a new picture every ~4.5 s). |
| `timeline.py` | yes (edit PAUSE) | Splits recorded narration groups into script lines using faster-whisper word times, inserts dramatic pauses (`PAUSE` dict: silence before a line), writes `long/build/vo_master.wav` + `timeline.json`. |
| `mix.py` | episode-specific | Narration + one music cue per section + CC0 SFX + ambience beds, v4 levels. **Copy and rewrite the section/SFX lists.** |
| `longvid.py` | yes | `stills OUT.jpg` (contact sheet, one frame per shot), `frames DIR [t0 t1]` (JPEG frames, resumable, 4 processes), `one T OUT.png`. |
| `assemble.sh` | yes | Frames + mix -> mp4 (x264 crf 20, maxrate 4500k, loudnorm -14 LUFS, AAC `-aac_coder fast`). |
| `thumbs.py`, `thumbs_compose.py` | pattern | Thumbnails rendered from the same plates + figure; text styles (red box with white text, or heavy white with red stroke). |
| `short1.py` | pattern | 9:16 teaser Short assembly: captions, end card, sound design, mix. |
| `plates_examples/prompts_2cm_tall.py` | pattern | The plate prompts of the 2 cm video: a shared style prefix + location kits + one line per plate. |

## Episode folder layout (`EP_DIR`)

```
EP_DIR/
  script_lines.txt          id|text, one narration line per row (o01.., s01..)
  vo_long/groups.json       [{"id": "g00", "lines": ["o01", ...], "plain": "text of those lines"}, ...]
  vo_long/raw/gNN_st.wav    each group voiced by Gemini, after studio_voice.py (48 kHz)
  vo_long/words.json        {"g00": [{"w": "You're", "s": 0.0, "e": 0.24}, ...]}  (faster-whisper word_timestamps)
  long/plates/NAME.png      painted plates (1920x1080 or larger 16:9) + NAME_depth.png
  long/illus/NAME.png       painted cutaways / green-screen sprites for illustration inserts
  long/build/               timeline.json, vo_master.wav, mix.wav (generated)
  long/thumbs/              thumbnails
  sfx/ + sfx/library.json   CC0 sounds with licence info
  music/                    cues (reuse assets/music first)
```

## Build order

```
set EP_DIR, TE_TMP, FONT_DIR, DEPTH_MODEL (see .env.example)
python code/engine_v4/timeline.py                 # -> long/build/timeline.json + vo_master.wav (prints every line's time)
python code/engine_v4/longvid.py stills sheet.jpg # contact sheet: CHECK EVERY TILE against docs/17 before rendering
python code/engine_v4/longvid.py one 42.0 f.png   # single frames while editing shots.py
python code/engine_v4/mix.py                      # -> long/build/mix.wav
python code/engine_v4/longvid.py frames $TE_TMP/long_frames 0 60   # opening preview first
python code/engine_v4/longvid.py frames $TE_TMP/long_frames        # full render (resumable)
bash code/engine_v4/assemble.sh OUT.mp4
```

Performance: ~0.46 s per frame per process (set `cv2.setNumThreads(1)` per process, it is already done; more threads make it crawl).
