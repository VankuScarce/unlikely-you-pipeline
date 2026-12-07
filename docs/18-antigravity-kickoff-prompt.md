# 18. Kickoff prompt for Antigravity (paste after you and Gemini agree the topic)

## Before you paste it (owner, 2 minutes)

1. Open the repo folder as the Antigravity **workspace** (File > Open Folder > `unlikely-you-pipeline`). Do NOT attach the folder in the chat box (it is over 20 MB and gets refused); the agent reads the workspace files by itself.
2. In the terminal: `git pull` (gets `tools/gemini_image.py` and `style_refs/`).
3. `.env` in the repo root: `GEMINI_API_KEY=` must be the key of the project **with money on it** (billing account 012FAD..., the same key Claude uses as GEMINI_KEY_2). Plus `ELEVENLABS_API_KEY` and `N8N_UPLOAD_TOKEN`.
4. `assets/` holds the unzipped asset pack (music cues + CC0 SFX). Already done if `assets/music` exists.
5. Set the agent to Turbo / auto-run, then paste the prompt below.

## The prompt

```
The topic we just agreed is final. I'm going to bed now and you are on your own until morning. Do NOT ask me anything and do NOT wait for my permission for anything: decide everything yourself using the rules in the repo, and finish the whole job.

1. Read the repo first: ANTIGRAVITY.md, then docs/00-setup-and-access-checklist.md, docs/17-owner-rules.md (my rules, they win over older docs), docs/16-current-pipeline-v4.md, code/engine_v4/README.md, docs/14-gemini-voice.md, docs/07-shorts-and-series.md.

2. Setup: run `python tools/check_access.py`. Fix every FAIL yourself (install packages, ffmpeg, fonts, the depth model). Then run `python tools/gemini_image.py --test` and make ONE real 1K test plate (docs/00 section 4) and look at it. AI-painted plates are REQUIRED: if the image API fails (402 = no balance) and the ElevenLabs Creative MCP backup also fails, finish only the script and narration, write REPORT.md with the exact errors, and STOP. Never build a code-drawn video instead. Log the final check summary.

3. Budget: read my ElevenLabs credits left from the check. Spend at most min(14000, credits_left - 5000) credits on the whole video. Keep credits_log.md. Gemini TTS retakes are cheap, use them whenever a take isn't perfect.

4. Make the complete video following docs/16 step by step: script (9-12 min, second person, twist at ~1/3, never spoiled in title/thumbnail/opening), Gemini Enceladus narration on gemini-3.8-flash-tts with studio_voice.py on every take, 26-34 AI-painted plates with `python tools/gemini_image.py` (Gemini image API, style refs attached automatically, --pro only for hero shots; log the cost), depth maps, the ink "you" figure placed properly into every plate, animated plate details, full-screen animated illustrations for the facts (real objects, never text boxes or diagrams), a HUD running device, music reused from assets/music by mood (one cue per section, generate only missing moods), real CC0 sound effects, the v4 mix (music ~9 dB under the voice, 6 dB ducking), -14 LUFS, AAC with -aac_coder fast.

5. Check yourself three times against EVERY rule in docs/17, and fix every failure before moving on:
   a) after the shot contact sheet (look at every tile yourself),
   b) after rendering the first 60 seconds with the final mix,
   c) on the finished video, thumbnails and metadata.
   Common failures to look for: static shots longer than ~6 s, text in boxes, white cards, floating dust/particles, a figure that floats or has the wrong scale, music too quiet or covering the voice, a spoiled twist, a childish look.

6. Deliver: the final 16:9 video, 3-4 thumbnails, metadata.md + metadata.json (title, description with chapters and sources by name only, tags), and 1 teaser Short (9:16, 30-60 s, stops before the reveal, quiet dark end card with the exact title in white, no spoken plug).

7. Upload the long video (with your best thumbnail) and the Short as PRIVATE with tools/upload_private.py. Never schedule, publish, or make anything public or unlisted. Don't post anywhere else.

8. Finish with REPORT.md in the episode folder: what you made and where, the Private video ids, the docs/17 checklist with PASS/FIXED/N/A for every rule, ElevenLabs credits and Gemini $ cost (from gemini_cost_log.csv), decisions you made alone, and what you would improve. If you get stuck on one step, find a workaround, note it in the report, and keep going until the video is done.

Never commit .env, keys or big media to GitHub, and never delete files outside your episode folder.
```


## Redo prompt: same video, now with AI plates

Use this when a run already made the script and narration but coded the visuals (e.g. "say yes to everything for 30 days"):

```
Redo the visuals of the video in EPISODE_FOLDER. Keep the script, narration, timeline, music and SFX exactly as they are. First git pull and read docs/00 section 4, docs/16 section 3 and docs/17. Run `python tools/gemini_image.py --test` and one 1K test plate. Then plan the shots again around 26-34 AI-painted plates made with `python tools/gemini_image.py` (style refs automatic, --pro only for hero shots), depth maps, the ink figure placed properly in every plate, animated plate details, full-screen animated illustrations for the facts. Replace every code-drawn background. Make new thumbnails from AI backgrounds (pro 2K). Check against docs/17 three times (contact sheet, first 60 s, final), render, and upload as PRIVATE with tools/upload_private.py. If the image API returns 402, stop and write REPORT.md. Do not ask me anything. Write REPORT.md with the Gemini $ cost at the end.
```
