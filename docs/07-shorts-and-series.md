# 7. Shorts (teaser strategy, since 3 Dec 2026)

## Why it changed

The plane video's Shorts got 3,600+ views on day 1 (74% stayed to watch) while the long videos got ~18 impressions. Full-story Part 1-5 splits gave the story away for free. So from now on:

## The strategy

1. **Long video first** (uploaded Private; the owner publishes it).
2. **1-2 teaser Shorts**, published 24-48 h after the long video. Each one (30-60 s, 9:16):
   - sets up the scenario with the strongest images of the opening,
   - **stops before the reveal on a cliffhanger**,
   - ends on a **quiet dark end card** naming the full video by its **exact title**, in white text (not red).
3. **No spoken plug** ("the full story is on my channel...") - the owner called it AI slop. No links either: links in Shorts can't be clicked or copied.
4. Description of the Short: one hook line + `Full video on the channel: <exact title>` + 2-3 hashtags.
5. Captions burned in, timed from faster-whisper word timestamps; music + SFX at the v4 mix levels (docs/03).
6. The Shorts "Related video" link and pinned comments are locked/not in the API on this channel; the owner handles those by hand.

Reference build: `code/engine_v4/short1.py` (teaser Short for "What If You Woke Up 2cm Tall?").

## Teaser-only experiments

The owner also wants teaser Shorts for candidate topics (full script written first, only the opening ~45-60 s animated). Topics that perform become full videos that reuse that opening. Only do this when the owner asks.

## Old approach (do not use)

The Part 1-5 series (`code/everyone_vanished/parts.py`, `code/plane_landing/parts.py`) is kept for reference only.
