# Progress Checkpoint — "Could You Disappear Completely in 2026?"

Hand-off checkpoint prepared for a Cloud **Remote Agent** session (`antigravity.google.com`) or continuing locally on Windows.

---

## 1. Locked Parameters & Constraints
- **Channel:** Thought Experiment (`@thoughtexperiment2`), English, teens & adults, second-person (`"you"`), narrator-only.
- **Exact Title:** `Could You Disappear Completely in 2026?`
- **Upload Guardrail (Latest Owner Instruction):** **Do NOT upload anything.** Deliver finished long video (`16:9`), 3–4 thumbnails, `metadata.md` + `metadata.json`, 1 teaser Short (`9:16`), and `REPORT.md`.
- **ElevenLabs Budget:** Account had `29,421` credits (`creator` plan, resets `2026-12-25`). Local session spent `4,331` credits voicing Eric (`eleven_v4`) because the old Gemini billing key hit `HTTP 402`. **`25,090` credits remain**; keep remaining episode spend strictly within **`<= 9,600` credits** (so total episode spend stays under `14,000`). See `episodes/disappear_2026/credits_log.md`.

---

## 2. What Is Already Done & Committed
1. **Story & Script (Locked & Fact-Checked):**
   - `episodes/disappear_2026/outline.md` (1/3 twist: silence + strangers' BLE mesh; 75% peak: Day 14 USPS MICT / Informed Delivery birthday card scan; section music mood plan; 11 `FACT`s with source names + `GUESS` log).
   - `episodes/disappear_2026/script_lines.txt` (77 lines `o01`–`o08` + `s01`–`s69`, `1,645` spoken words, `9,805` chars).
   - `episodes/disappear_2026/vo_long/groups.json` (16 groups `g00`–`g15`).
2. **Engine v4 Code & Generators (`code/disappear_2026/`):**
   - `make_plates.py`: generates all 28 upgraded 1920×1080 painterly code-drawn plates (run if Creative MCP is unavailable, OR replace with `gpt-image-2.5-sunburst` / Gemini image plates if MCP/billing is attached — do NOT regenerate plates you already have).
   - `depth.py`, `cam25d.py`, `engine.py` (custom `DAY N · HH:MM` + `N PINGS` frosted-glass pill HUD), `fx.py` (rain streaks, IR LED blink, headlight sweep, window rain), `poses.py` (`walk_limp`, `coat_collar`, `drop_item`, `count_cash`), `illus_disappear.py` (4 full-screen animated fact illustrations: `tpms_car`, `ble_mesh`, `biometrics_scan`, `mail_scan`).
   - `timeline.py`: builds `long/build/vo_master.wav` + `timeline.json` from `vo_long/raw/gNN_st.wav` + `vo_long/words.json`.
   - `longvid.py`: Windows-safe resumable frame/stills renderer (`stills`, `frames`, `one`).
   - `shots.py`: initial 87-shot draft anchored to `timeline.json` (needs pacing split before Gate A — see Section 3!).

---

## 3. What Remains (Next Steps in Cloud / Local)

1. **Environment & Access Check:**
   - Install `requirements.txt` + `ffmpeg` (full build with `deesser`, `loudnorm`, `acompressor`, `libx264`) + `Inter Display` fonts + Depth Anything V2 ONNX (`python tools/fetch_depth_model.py`). Run `python tools/check_access.py`.
2. **Narration Audio (Note on `.gitignore`d `.wav` files):**
   - Local Windows PC already holds the studio-chained Eric `.wav` takes (`episodes/disappear_2026/vo_long/raw/g00_st.wav`..`g15_st.wav`), `words.json`, and `vo_master.wav` (not pushed to GitHub per repo rules).
   - **In a fresh Cloud Remote Agent:** either attach/upload the local `vo_long/raw/` folder, **OR** with the owner's new **`GEMINI_API_KEY`** (linked to billing account `012FAD-76D97F-F02374`), voice `vo_long/groups.json` on **Gemini `gemini-3.8-flash-tts` (`Enceladus`)** (~$0.30, per `docs/14-gemini-voice.md`), run `studio_voice.py` on every take, extract `faster-whisper` word timestamps (`device='cpu', compute_type='int8'`, passing 16 kHz numpy arrays if PyAV raises `metadata_errors`), and run `code/disappear_2026/timeline.py`.
3. **Plates & Depth Maps:**
   - If ElevenLabs Creative MCP (`gpt-image-2.5-sunburst`) is authenticated and budget allows (~5,500–7,500 credits), you may paint plates into `long/plates/`; otherwise run `python code/disappear_2026/make_plates.py` (0 credits) + `depth.py` over every plate to produce `*_depth.png`.
   - Visually inspect stills of all 4 `illus_disappear.py` scenes (`tpms_car`, `ble_mesh`, `biometrics_scan`, `mail_scan`) and brighten/detail if needed.
4. **Tighten `code/disappear_2026/shots.py` Before Gate A:**
   - Current draft has **87 shots (7.38 s avg, max 15.03 s)** — violates `docs/17` rule 12 (`~4–6 s` avg, never hold one framing >10 s). Split every shot over ~6 s (especially `s15`, `s24`, `s32`, `s58`, `s59`, `s61`, `s63`, `s65`, `s69`) into ~135–155 tighter 3–5 s cuts anchored to words inside those lines!
5. **Gate A — Contact Sheets:**
   - Render `longvid.py stills` across ALL shots and inspect every tile visually; fix any scale/grounding/static/white-box issues.
6. **Sound Design & `mix.py`:**
   - Reuse existing CC0 music/SFX or fetch CC0 sounds via Openverse/Freesound (`sfx/library.json`), optionally generate up to 3 missing ElevenLabs music cues (`<= 2,250` credits via `tools/eleven_music.py`, one take each). Mix to v4 levels (~9 dB under voice RMS, 6 dB ducking, silence drops before reveals, verify with `ebur128`).
7. **Gate B — 60s Preview:**
   - Render `0..60s`, assemble (`libx264 crf 20 maxrate 4500k`, `loudnorm I=-14 TP=-1.5`, `48 kHz aac -aac_coder fast`), inspect extracted stills + `ebur128` + `freezedetect`.
8. **Gate C — Full 16:9 Render:**
   - Render all frames, assemble `Could_You_Disappear_Completely_in_2026.mp4` (`<500 MB`), verify `ffprobe`, `ebur128`, `freezedetect`, and inspect 12 stills across the full video.
9. **Packaging & `REPORT.md`:**
   - Render 4 twist-free 1280×720 thumbnails (`thumbs.py` / `thumbs_compose.py`, inspect all 4), write `metadata.md` + `metadata.json` (sources by name only, chapters, 3 hashtags, AI disclosure), render 1 `9:16` Teaser Short (cold open `o01`–`o08` stopping before rewind/reveal, faster-whisper captions, quiet dark end card with exact title in white, zero spoken plug), and finish with `episodes/disappear_2026/REPORT.md` (`docs/17` rules 1–47 checklist).
   - **Do NOT upload anything.**
