# 0. Setup and access checklist (do this FIRST)

Before any creative work, prove that every tool, key, model and website the pipeline needs is working. Run:

```
python tools/check_access.py          # free except one 5-word Gemini TTS line (~$0.001)
python tools/check_access.py --spend  # also makes one 1-second ElevenLabs SFX (~30 credits)
```

It prints `OK`, `WARN` or `FAIL` for each item with what to do. Every `FAIL` must be fixed or worked around (see the "if it fails" column) before you start. Write the final summary into your report.

## 1. Local machine

| Item | Quick test | If it fails |
|---|---|---|
| Python 3.11+ | `python --version` | Install Python 3.11+ (python.org). |
| Python packages | `pip install -r requirements.txt` then the check script | Windows: `pycairo` and `opencv-python` have wheels; if `pycairo` fails, use WSL2 Ubuntu (`sudo apt install python3-cairo`). |
| ffmpeg with libx264, loudnorm, acompressor, deesser | `ffmpeg -hide_banner -filters \| findstr deesser` (Linux: `grep`) | Windows: `winget install Gyan.FFmpeg` (the "full" build). Ubuntu/WSL: `sudo apt install ffmpeg`. |
| Inter Display fonts | check script, item "Inter Display fonts" | Download from https://github.com/rsms/inter/releases. Copy `InterDisplay-Bold/Black/Medium.otf` into `FONT_DIR` **and** install them system-wide (cairo finds "Inter Display" by name). |
| `.env` loaded | `python -c "import sys; sys.path.insert(0,'tools'); import envload, os; print(bool(os.environ.get('GEMINI_API_KEY')))"` | Copy `.env.example` to `.env` and fill it in. `tools/envload.py` loads it; `import envload` at the top of new scripts. |
| Disk space | check script, "free disk for frames" | An 11-minute video is about 16,000 JPEG frames (10-20 GB). Point `TE_TMP` at a disk with 30 GB free. |
| CPU time | none | Rendering is about 0.5 s per frame per process. 4-6 processes: an 11-minute video takes about 30-45 minutes. Render in chunks and resume (`longvid.py frames` skips existing frames). |

**Windows note:** `code/engine_v4/longvid.py` uses `multiprocessing.Pool`. If it crashes on Windows (spawn start method), either run inside WSL2 Ubuntu, or render with one process per terminal using the `t0 t1` range arguments.

## 2. Gemini TTS (narration)

| Item | Quick test | If it fails |
|---|---|---|
| `GEMINI_API_KEY` on a project **with billing** | `python code/everyone_vanished/tools/gemini_tts.py --text "Testing the narrator voice." vo_test/` | 400: model id changed, check https://ai.google.dev/gemini-api/docs/speech-generation. 402: the billing account has no prepaid balance (owner must top up). 403: enable the Generative Language API for that key's project. 429 "per day": free tier (10 requests/day), so turn on billing or use a key from the billed project. |
| Host `generativelanguage.googleapis.com` reachable | same | Network/proxy must allow it. |
| Studio step | `python code/everyone_vanished/tools/studio_voice.py vo_test/test.wav vo_test/test_st.wav` | Needs only ffmpeg + numpy. |

Voice: `Enceladus`, model `gemini-3.8-flash-tts` (not Lite). Plain text only (docs/14).

## 3. ElevenLabs API (music and sound effects)

| Item | Quick test | If it fails |
|---|---|---|
| `ELEVENLABS_API_KEY` | check script, "ElevenLabs account" shows plan + credits left | 401: wrong key. "missing permission": the owner edits the key at elevenlabs.io > Developers > API keys and enables **Music**, **Sound Effects** and **User: read**. |
| Music endpoint | `python tools/eleven_music.py "short soft piano test" 3 test.mp3` (~45 credits) | Same as above (Music permission). The model id is `music_v2_5`; if refused, try without `--model` (default). |
| SFX endpoint | `python tools/check_access.py --spend` | Same as above (Sound Effects permission). |
| Credits | check script prints credits left and reset date | Starter plan: about 43,000 credits/month (resets around the 17th). Follow the budget rule in docs/16. |

## 4. AI painted plates (REQUIRED, never skip)

Every long video needs 26-34 AI-painted background plates. **A video built without AI plates is a failed run**, even if everything else is perfect. The owner rejected the all-code look for new videos.

**Main path: the Gemini image API** (this is how "You're Immortal, But You Have to Go Back to 1 BC" was made). Plain HTTPS with the key in `.env`, no MCP, no login.

| Item | Quick test | If it fails |
|---|---|---|
| Key + models | `python tools/gemini_image.py --test` (free) | No key: put the AI Studio key of the project **with prepaid balance** in `.env` as `GEMINI_API_KEY` (or `GEMINI_IMAGE_KEY` for images only). |
| One real plate | `python tools/gemini_image.py test_plate.png "a quiet kitchen at night, warm lamp light, no people" --size 1K` (~$0.07), then LOOK at it | 402 = prepaid balance empty -> **stop, write it in REPORT.md and tell the owner** (they top up at aistudio.google.com > Billing). 404 = model renamed -> pick the newest `*-flash-image` / `*-pro-image` from `--test`. |
| Style | the test plate looks like `style_refs/plane_*.jpg` (hand-painted 2D feature-film background) | The tool attaches those refs automatically. Never generate plates without them (that gives the rejected anime / photoreal look). |

Cost: flash 2K ~$0.10, pro 2K ~$0.134 per image. A full video is about $3.50-4.50 of images + about $0.50 of TTS. Log every image (the tool writes `gemini_cost_log.csv`).

**Backup path: ElevenLabs Creative MCP** (`gpt-image-2.5-sunburst`, 1K 190 / 2K 275 credits). Only if the Gemini path fails with 402/403. Needs the MCP server in Antigravity (`~/.gemini/config/mcp_config.json`: `{"mcpServers": {"elevencreative": {"serverUrl": "https://api.elevenlabs.io/v1/mcp-creative"}}}`) and the owner clicking **Authenticate** once. Use the same STYLE text as `tools/gemini_image.py` and attach `style_refs/` images as references.

**If BOTH fail: STOP.** Do not build a code-drawn video instead. Write REPORT.md with the exact error of each path and what the owner must do (top up / authenticate), and stop. You may still finish the script and narration before stopping, because those don't need images.

## 5. Depth Anything V2 (2.5D parallax depth maps)

| Item | Quick test | If it fails |
|---|---|---|
| Model file | `python tools/fetch_depth_model.py` then `python code/engine_v4/depth.py some_plate.png some_plate_depth.png` | Needs `huggingface.co` reachable. File: `onnx-community/depth-anything-v2-small`, `onnx/model.onnx` (~99 MB, Apache-2.0). Runs on CPU with `onnxruntime` in about a second per plate. |

## 6. faster-whisper (word timestamps for sync and captions)

| Item | Quick test | If it fails |
|---|---|---|
| Model download | `python -c "from faster_whisper import WhisperModel; WhisperModel('small', compute_type='int8')"` | Needs `huggingface.co` (+ its CDN). Use `small` or `medium` on CPU with `int8`. |

## 7. Free sound and asset libraries

| Library | Quick test | If it fails | Licence |
|---|---|---|---|
| Openverse API | `curl "https://api.openverse.org/v1/audio/?q=rain&license=cc0&page_size=1"` | 429 = anonymous quota used up, wait or use Freesound. | CC0 filter only |
| Freesound | open `https://freesound.org/search/?q=rain&f=license:"Creative Commons 0"` | Optional `FREESOUND_API_KEY` (free, freesound.org/apiv2/apply) for full-quality downloads; without it, use the HQ mp3 previews. | **CC0 or CC BY only. Never NC.** |
| Poly Haven (textures, HDRIs) | `curl https://api.polyhaven.com/assets?t=textures` | Allow api.polyhaven.com + dl.polyhaven.org. | CC0 |
| ambientCG | `curl "https://ambientcg.com/api/v2/full_json?limit=1"` | | CC0 |
| Pixabay sounds/music, YouTube Audio Library, Sonniss GDC | manual download only (browser) | Skip when working alone. | free for commercial use |
| **Do NOT use** | BBC Sound Effects (non-commercial), FreePBR, any CC BY-NC sound | | |

Keep a `library.json` (file, title, creator, licence, source URL) for every sound you use.

## 8. Reusable asset pack (music cues + SFX)

The owner has a pack of 31 Eleven Music cues from earlier videos (with a mood list `music/CUES.md`) and 78 curated CC0 SFX: `thought_experiment_asset_pack.zip`. Unzip it into `assets/` in this repo (git-ignored).

| Item | Quick test | If it fails |
|---|---|---|
| Pack present | `assets/music/CUES.md` exists | Generate only the moods you need with `tools/eleven_music.py` within the budget, and fetch SFX from Openverse/Freesound. |

## 9. n8n upload to YouTube (Private only)

| Item | Quick test | If it fails |
|---|---|---|
| n8n reachable | `curl -s -o /dev/null -w "%{http_code}" https://n8n.cobaltsoft.eu/webhook/unlikelyyou` gives 200 | n8n is down: finish everything and leave the files for the owner. |
| `N8N_UPLOAD_TOKEN` | set in `.env` | Without it you cannot upload. Do not hunt for it; deliver the files and say so. |
| Upload | `python tools/upload_private.py VIDEO.mp4 metadata.json` (chunked, always Private) | First call may return a Google 401: n8n refreshes the token, retry once. Daily upload limit ~10 videos. |

Uploads are **always Private**. Never schedule, publish, set unlisted/public, or call the review/approve/schedule webhooks. The owner publishes.

## 10. What you do NOT need

- Telegram bot, Instagram, TikTok: not part of this job.
- YouTube Studio settings (Shorts "Related video", A/B tests, links in descriptions are locked on this channel anyway).
