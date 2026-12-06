# Thought Experiment: video pipeline handbook

This repo explains how we make videos for the YouTube channel **Thought Experiment** (@thoughtexperiment2, renamed from "The Unlikely You"): animated, narrator-only "What If" stories where **you** are the main character.

**AI agents (Gemini in Antigravity, Claude, ...): start with [ANTIGRAVITY.md](ANTIGRAVITY.md).** It gives the reading order, the hard limits, and the kickoff prompt.

> No API keys, tokens or passwords are stored here. Put them in `.env` (git-ignored, template `.env.example`).

## Newest docs (Dec 2026) - these win over the older ones

| Doc | What it covers |
|-----|----------------|
| [docs/00-setup-and-access-checklist.md](docs/00-setup-and-access-checklist.md) | Every tool, key, model and website, with a test command and what to do if it fails. `python tools/check_access.py` |
| [docs/16-current-pipeline-v4.md](docs/16-current-pipeline-v4.md) | **The current step-by-step build**, topic to Private upload, with the credit budget |
| [docs/17-owner-rules.md](docs/17-owner-rules.md) | **Every rule the owner set**, as a checklist |
| [docs/18-antigravity-kickoff-prompt.md](docs/18-antigravity-kickoff-prompt.md) | Ready-to-paste prompt for an overnight solo run |
| [code/engine_v4/README.md](code/engine_v4/README.md) | The current render engine (painted plates + depth parallax + ink figure + effects + illustrations) |
| [docs/14-gemini-voice.md](docs/14-gemini-voice.md) | Default narrator: Gemini Enceladus + studio step |
| [docs/07-shorts-and-series.md](docs/07-shorts-and-series.md) | Teaser Shorts strategy |

## Older docs (background; each starts with an update note)

| # | Doc | What it covers |
|---|-----|----------------|
| 1 | [docs/01-format-and-story.md](docs/01-format-and-story.md) | Format rules, story structure, what the owner likes and dislikes |
| 2 | [docs/02-voice.md](docs/02-voice.md) | Narrator voice, model, settings, how VO is generated and split |
| 3 | [docs/03-music.md](docs/03-music.md) | One Eleven Music cue per story section, mixing levels |
| 4 | [docs/04-sound-effects.md](docs/04-sound-effects.md) | Real CC0 sound sources, placement, the full mix recipe |
| 5 | [docs/05-visual-style.md](docs/05-visual-style.md) | The "dynamic style" look, renderer architecture, six character styles |
| 6 | [docs/06-thumbnails-titles.md](docs/06-thumbnails-titles.md) | Titles, thumbnails, descriptions, never spoil the twist |
| 7 | [docs/07-shorts-and-series.md](docs/07-shorts-and-series.md) | Part 1-5 series cut from each long video |
| 8 | [docs/08-upload-and-approval.md](docs/08-upload-and-approval.md) | n8n upload endpoints, Telegram approval, cross-posting |
| 9 | [docs/09-new-episode-workflow.md](docs/09-new-episode-workflow.md) | **Step-by-step checklist for a new topic** |
| 10 | [docs/10-elevenlabs-credit-budget.md](docs/10-elevenlabs-credit-budget.md) | Credit costs per episode and rules to save credits |
| 11 | [docs/11-upgrade-goals.md](docs/11-upgrade-goals.md) | **What must be better next time** (sound effects, visuals) |
| 12 | [docs/12-youtube-policy.md](docs/12-youtube-policy.md) | Monetisation and AI-content rules we design around |
| 13 | [docs/13-history-and-lessons.md](docs/13-history-and-lessons.md) | What we tried, what got rejected and why |
| 14 | [docs/14-gemini-voice.md](docs/14-gemini-voice.md) | Cheaper narrator: Gemini TTS voice Enceladus, script, prices, gotchas |
| 15 | [docs/15-future-video-ideas.md](docs/15-future-video-ideas.md) | Future video ideas and shortlist |

## Repo layout

```
ANTIGRAVITY.md        start here (agents)
tools/                check_access.py, envload.py (.env loader), eleven_music.py, eleven_sfx.py,
                      fetch_depth_model.py, upload_private.py (n8n, Private only)
code/
  engine_v4/          CURRENT engine (from "What If You Woke Up 2cm Tall?")
  plane_landing/      "Could You Land a Passenger Plane...?" renderer; ep03.py has the ink figure used by engine_v4
  characters/         rig.py + the six character styles
  pilot/              shared drawing helpers (style.py, dynamic_test.py camera/kinetic type)
  everyone_vanished/  older code-drawn renderer + tools/ (gemini_tts.py, studio_voice.py, lava_bwe.py, cap_pauses.py, ...)
  branding/, sfx/     thumbnails/banner renderers, Openverse CC0 fetcher
episodes/, templates/, samples/
assets/               (git-ignored) unzip the owner's asset pack here: music cues + CC0 SFX
models/               (git-ignored) Depth Anything V2 ONNX
```

Big media (videos, voice, plates, music) is not in this repo.

## Status (6 Dec 2026)

- Channel **Thought Experiment** (@thoughtexperiment2), custom thumbnails work; outside links in descriptions, Shorts "Related video" and A/B thumbnail tests are still locked.
- Released: "Everyone Vanished Except You" (30 Nov), "Could You Land a Passenger Plane With Zero Experience?" (2 Dec). "What If You Woke Up 2cm Tall?" is uploaded Private (release date open).
- Voice: Gemini Enceladus. Images/music: ElevenLabs Starter plan (~43k credits/month).
