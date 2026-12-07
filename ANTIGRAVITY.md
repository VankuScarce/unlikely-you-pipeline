# Start here (Gemini in Antigravity, or any AI agent)

You are making a complete video for the YouTube channel **Thought Experiment** (@thoughtexperiment2): an animated, narrator-only, second-person "What If" story, about 10-12 minutes, plus a teaser Short, thumbnails and metadata, uploaded as **Private**.

## Read in this order

1. [docs/00-setup-and-access-checklist.md](docs/00-setup-and-access-checklist.md) - run `python tools/check_access.py` and fix every FAIL **before anything else**.
2. [docs/17-owner-rules.md](docs/17-owner-rules.md) - every rule the owner set. It wins over older docs.
3. [docs/16-current-pipeline-v4.md](docs/16-current-pipeline-v4.md) - the step-by-step build and the credit budget.
4. [code/engine_v4/README.md](code/engine_v4/README.md) - the render engine (copy it, rewrite `shots.py`/`mix.py` for your video).
5. [docs/14-gemini-voice.md](docs/14-gemini-voice.md) - narration with Gemini Enceladus + the studio step.
6. [docs/07-shorts-and-series.md](docs/07-shorts-and-series.md) - teaser Shorts.
7. Background when you need it: docs/01 (story craft), docs/04 (SFX sources), docs/05 (character styles; AI plates are required, see docs/00 section 4), docs/13 (what was rejected and why).

## The reference videos (what "good" looks like)

- **"Could You Land a Passenger Plane With Zero Experience?"** - youtu.be/vVQgjJP2uFg. The look the owner loves: painted plates + ink figures that sit properly in the scene, real objects drawn (never text boxes), music that changes per section, radio voices.
- **"What If You Woke Up 2cm Tall?"** (Private) - the newest engine (`code/engine_v4`): 2.5D parallax, animated plate details, full-screen animated illustrations for the facts, HUD running device, cuts every ~4.5 s.

## Working alone

If the owner told you they are away, **do not stop to ask**. Make every decision yourself with these docs, stay inside the budget (docs/16) and the hard limits below, and write everything you decided into `REPORT.md`.

## Hard limits (never, even when working alone)

- Never publish, schedule, or make anything public/unlisted. Upload Private only (`tools/upload_private.py`).
- Never post anywhere else (Instagram, TikTok, comments, emails).
- Never commit `.env`, keys, tokens, or big media (mp4/wav/mp3/png plates) to GitHub.
- Never spend over the ElevenLabs budget in docs/16. Never re-roll generations without a rule-breaking reason.
- Never delete or overwrite files outside your own episode folder.
- Never use the rejected looks/voices listed in docs/17 (B15, C26) or floating dust particles.

## Kickoff prompt

The owner's ready-to-paste prompt is in [docs/18-antigravity-kickoff-prompt.md](docs/18-antigravity-kickoff-prompt.md).
