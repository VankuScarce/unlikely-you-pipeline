# 17. The owner's rules (complete list, December 2026)

Every rule the owner has set for **Thought Experiment** (@thoughtexperiment2), collected from four finished videos. **This file wins** over older docs (01-15) if they disagree. Each rule has the reason, so you can apply it to cases not listed.

Use it as a checklist: before you render, and again before you deliver, go through every line and write `PASS` / `FIXED` / `N/A` in your report.

## A. Format and story

1. **English**, audience **teens and adults**. Nothing childish, no mascot host, never "made for kids".
2. **"What If" story in the second person** ("You wake up..."), **one narrator, no host on screen**.
3. **Topic:** the owner picks every topic (normally). If the owner already agreed the topic with you, use it as given. Don't change it.
4. **Never reveal the twist** in the title, thumbnail or opening. Hint at it, build a curiosity gap, reveal it about **1/3** of the way in.
5. Structure that works: personal premise + **one on-screen hook device** (a clock, a distance, an altitude counter) + a **running mystery** (the BOOM every few seconds that turns out to be the tap) + a small exact setting. Hook in the first 10-15 s and **prove the title by 0:10**. Twist ~1/3, **peak ~70-75%**, re-hook every 2-3 minutes, silence right before big beats, a callback to the opening, open ending + "the honest part" (what would really happen) + a comment question.
6. Interesting over emotional. Human experience (comforts disappearing, small wins, a mission). Animals/pets only as supporting elements. **Every fact must change a decision "you" make**; fact blocks under ~50 s; no stat dumps.
7. Facts must be real. Mark each as FACT (with a source) or GUESS (phrase as an estimate). Sources go in the description **by name only** (the channel can't add links yet).
8. Length: long video **9-12 minutes** (over 8:00 for mid-roll ads), about 1,600-1,900 words.
9. Call videos by their **title**, never "episode 4".

## B. Visuals (the biggest complaints came from here)

10. **Draw the real thing.** When the narrator talks about something, show that object/place/action as an animated illustration in the video's style (pilots, masks, a fridge's coils, a cat). **Never** text in boxes, labelled shapes, icon diagrams or flow charts. (Owner's biggest complaint about Gemini's plane video.)
11. **Never just still images with camera moves.** The owner called the first 2 cm version "just images = boring". Every shot needs something alive: the character acting, plate effects (blinking eyes, swinging lamp, steam, drips, flicker, breathing, curtains), parallax, transitions. For facts use **full-screen, detailed, animated illustration scenes** (not small items on cards).
12. **New picture every ~4-6 s** in long videos (never hold one framing >10 s), every 2-4 s in Shorts. Cut on narration words.
13. **No floating dust / particle "snowflakes" overlays. Ever.** (`cam25d.Dust` must stay unused.)
14. **No bright white rectangles or big white/cream shapes** (they hurt the eyes on dark scenes). If an on-screen card is unavoidable: dark frosted glass (strong background blur, ~0.8 opacity dark tint, thin light edge) or solid dark grey that contrasts with the background, with light inner text.
15. **Look:** the "plane video" look: hand-painted 2D animated-feature background plates (now made with the Gemini image API + the `style_refs/` plane-video references via `tools/gemini_image.py`; ElevenLabs gpt-image-2.5-sunburst is the backup) + the code-drawn ink figure. **AI plates are required: an all-code video is a failed run.** The owner **rejected**: semi-photoreal / 3D-render cinematic macro looks, Gemini/Nano Banana images made WITHOUT the style refs (anime look), flat-painting "style A", AI image-to-video that "merges and dissolves", and the round-2 character styles G-L and round-3 AI-painted characters.
16. **The "you" character:** default is the **ink figure** (black line figure, mustard beanie, red scarf; `ep03.ink_fig` + `engine_v4/poses.py`). Adult proportions, no hoodie, must not look cheap. Other allowed styles: A-F in docs/05.
17. **Characters must sit in the plates**, never float: right scale for the perspective, behind seats/props where they should be (re-paint the foreground over them), contact shadows, rim light matching the plate's light.
18. **Realistic sizes** for people, cars, buildings, animals.
19. Every narration line has a matching visual at that moment.
20. Avoid ALL CAPS everywhere and identical pop-in text every second.

## C. Voice

21. **Gemini TTS, voice `Enceladus`, model `gemini-3.8-flash-tts`** (main model, not Lite). Plain text only: style directions get **read aloud**; system instructions are refused. Control pacing with punctuation.
22. **Every take goes through `studio_voice.py`** (vocal chain + air fill to 48 kHz) before splitting/timing.
23. Voice in section-sized groups (400-900 characters). Check every take against the script (faster-whisper) and re-take any with a wrong word or glitch. Shorten pauses over ~0.55 s (`cap_pauses.py`) unless the pause is a deliberate dramatic beat.
24. The first seconds must not sound "AI": if the opening take sounds flat or robotic, re-take it (cheap).
25. Secondary voices (radio, a phone call): a different Gemini voice (e.g. Kore female, Alnilam male) with a radio filter (bandpass 420-2900 Hz, compression, soft clip, static, squelch tail).
26. Never offer Chatterbox, Inworld, Cartesia (rejected). ElevenLabs Eric is the older voice; don't use it unless the owner asks.

## D. Music

27. **Real music, clearly audible, mood changes with every story section** (one cue per section). No synthesized "AI" beds.
28. **Levels (v4 mix, the current default):** music about **9 dB under the voice** (RMS), **6 dB ducking** under speech, comes up in pauses; SFX loud and present (overall music RMS ~11 dB and SFX ~15 dB below the narration). The owner asked three times for louder music + SFX on the 2 cm Short, but **the voice must always stay clear**.
29. Reuse cues from `assets/music/` first (mood list `assets/music/CUES.md`). Generate new Eleven Music cues only for missing moods: one generation per cue, no re-rolls.
30. Drop music to silence right before key reveals; swell into section changes.

## E. Sound effects

31. **Real recorded CC0 / free sounds** (Freesound CC0, Openverse CC0, the asset pack). Never sine-wave/numpy "beeps and whooshes". ElevenLabs SFX only when nothing real fits.
32. Frame-exact on the action, layered (base + detail + room tone), an ambience bed in every scene, a real whoosh on whip transitions, impacts on hits. Don't repeat the same sample audibly within a minute.
33. Licences: CC0 or CC BY (credit it) only. **Never** BBC Sound Effects or any NC licence. Keep `library.json`.

## F. Mix and export

34. Final: **-14 LUFS integrated**, true peak ≤ -1.5 dB, 48 kHz stereo. Encode AAC with **`-aac_coder fast`** (the default coder made clicks).
35. 1920x1080, 24 fps, x264. Keep files under ~500 MB (crf 20, maxrate 4500k).

## G. Thumbnails and title

36. Short title (the owner shortened "What If You Woke Up 2 Centimetres Tall Inside Your Own Apartment?" to "What If You Woke Up 2cm Tall?"). Second person, under ~50 characters.
37. Make **3-4 thumbnail options**. Text: 2-4 words, **white text in one red rounded box** (like "NO PILOTS / LEFT") or **regular red** text (not lightened). Centre the text where possible (one axis only if it would cover something) and **never cover the main subject** (the cat, the face).
38. Grown-up illustrated style. **Not** horror/too dramatic, **not** Disney/Pixar big-eyed panic faces (attracts children), not realistic. Bright, clear, one focal point, readable at phone size. Never show the twist.

## H. Shorts

39. **No 5-part full-story splits any more.** After the long video: **1-2 teaser Shorts** (30-60 s, 9:16) that set up the scenario and **stop before the reveal on a cliffhanger**.
40. Shorts CTA: links can't be clicked in Shorts. **No spoken "full story is on my channel" plug** (the owner called it AI slop). End on a quiet dark end card that names the full video by its **exact title** in white text (not red). Put "Full video on the channel: <exact title>" in the Short's description.
41. Shorts captions: burned-in, timed from word timestamps, readable, not covering faces.

## I. Upload and safety

42. Upload **Private only** (via `tools/upload_private.py`). Never schedule, publish, or make unlisted/public. The owner sets the release time (planned slots: Mon/Wed/Fri 19:00 Sofia).
43. Made for kids = **No**. Category Entertainment. No "altered or synthetic" label for animated fiction (only for realistic depictions of real people/events).
44. Description: 2-3 line hook (no spoiler), chapters, comment question, sources by name, 3 hashtags, "Animated fiction. Narration and some visuals made with AI tools."
45. Never commit API keys, tokens or the `.env` file. Never post anything publicly anywhere else.

## J. Budget

46. ElevenLabs is on the **Starter plan (~43,000 credits/month, resets ~17th)**. Image plates: 2K 275 credits, 1K 190 credits. Music ~15 credits/second. Read the credits left first (`tools/check_access.py`) and stay inside the budget in docs/16.
47. Gemini TTS is cheap (a 10-minute video ~$0.30); retakes are fine.
48. **Gemini first, ElevenLabs only where it is clearly better** (owner, 7 Dec 2026): images = Gemini image API, narration and every character voice = Gemini TTS, ElevenLabs only for music cues and sound effects that no free library has. Ask the owner before spending more than 2,000 ElevenLabs credits in one run. Table in docs/16 "Which tool does what".
