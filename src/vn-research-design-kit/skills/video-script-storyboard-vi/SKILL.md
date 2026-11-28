---
name: video-script-storyboard-vi
description: Writes video scripts and storyboards and plans the render - short explainers, health-communication clips, research or pitch videos, recorded talks - with voiceover, shot list, on-screen text, SRT captions, prompts for generated clips and an HTML-to-video or ffmpeg render. Use for "kịch bản video", "storyboard", "lời dẫn", "phụ đề", "dựng video giới thiệu nghiên cứu", "video truyền thông sức khoẻ". Live slide decks go to slide-infographic-vi; rewriting a finished script so it sounds human goes to humanizer-vi.
---

# Video script and storyboard

Reply in Vietnamese unless the video is in another language; keep English technical terms. The user owns the message; this skill drafts, checks and renders.

Sources of the method: the story, spec and review references of heygen-com/hyperframes (Apache-2.0), the shot-consistency idea of aicontentskills/ai-video-storyboard-skill (no licence file: idea only), the render docs of remotion-dev/skills. Paraphrased; no text copied.

## 0. Scope first (house rule 7)
- Edit to an existing script or video (one line, one shot, the captions): change only that, re-run the checks on what changed, stop.
- The user gave a script, storyboard or reference video: follow it; skip steps 2 and 3.
- New video: all steps. Before starting, say it takes several rounds (storylines, script, check, preview) and offer to stop after the script.

## 1. Brief (one message, short answers accepted)
Audience and where they watch (Facebook, Zalo, YouTube, conference screen, clinic waiting room); length in seconds; aspect (16:9, 9:16, 1:1); language and voice (recorded by a person, text-to-speech, none); the one action or idea asked of the viewer; the facts that must be said, each with its source file; brand or template; who appears on camera.
No source for a number -> ask; never fill it (house rule 1).

## 2. The one thing and three storylines
Write the one thing in the viewer's words and the one concrete case that carries it (one patient, one household, one dataset row). Then three storylines that are different films (own opening, device, form; one of them bold), each in four lines: name, the first 3 seconds exactly, the beats in one line, why it fits this audience. The user picks, or says "tự chọn". Detail and examples: `../slide-infographic-vi/references/story-spec.md` (sections 1, 2, 4).

## 3. Script and storyboard
Write `storyboard.json` (format in `scripts/storyboard.py --help`): per shot the seconds, the visual (what is on screen, concretely), the voiceover, the on-screen text with its px size, the sources of any number. Write `SPEC.md` beside it (look as hex and px, motion, banned defaults; template in story-spec.md section 3).
- Time a read-aloud of the first 20 to 30 seconds of voiceover and set `wps` from it; do not guess a speech rate.
- Facts apart from creative choices: every on-screen claim traces to its source; never derive a claim the source does not make; illustrative numbers are labelled.
- Health content: advice must match the cited guideline; no promise of cure; anything that advertises a product, drug, food supplement or medical service is checked against current Vietnamese rules with `vn-legal-policy-research` before publishing (house rule 2).
- People on camera, patients, minors, real records: written consent and personal-data rules looked up live; blur or replace what consent does not cover.
- Then: `python3 <this skill's base dir>/scripts/storyboard.py check storyboard.json` must print "clean". Too many words: cut words, never shrink type or speed up the voice.

## 4. Pictures and clips
- Prefer the user's footage, their own charts (`scientific-visual-design`), screen recordings, and licensed stock; record each asset's source and licence in `assets.csv`.
- Generated clips (text-to-video) run a few seconds each: write one shared look line (palette, light, lens, setting, character description) and repeat it in every shot prompt; consistent shots edit together better than mismatched good ones. Inspect each clip before building on it. Generated images or video that show real-looking people or events are labelled as AI-generated where the platform or law requires (look up live); never generate a real, identifiable person without their consent.

## 5. Build and render
Pick by the job and say why:
| Job | Tool |
|---|---|
| Slides with voiceover, simple cuts | ffmpeg: one PNG per shot (render with Playwright, as in slide-infographic-vi Flow A), `-loop 1 -t <seconds>` per shot, concat, add audio, burn or attach captions |
| Animated text, charts, motion graphics | HTML-to-video: HyperFrames (Apache-2.0; its CLI sends a usage note to the vendor unless declined: ask first) or Remotion (React; some organisations need a paid company licence: read remotion.dev/docs/license first) |
| Talking head with cards over it | the user's footage plus overlays in either tool |
Rules for any HTML-to-video composition: nothing random without a seed, no clocks, no network fetches while rendering; every visible change is a function of time, so a re-render gives the same file. Captions: `storyboard.py srt storyboard.json --out captions.srt`, then check the cue times against the real audio.
Render a short preview first; render the delivery file only after the user approves the preview or asked for no stops.

## 6. Review before delivery
- Frames just after each cut, the middle of each shot and the last frame, as a contact sheet; also at phone width (360 px) for social video. Describe each frame in one sentence as a stranger would; a visual that needs explaining is a defect.
- Sound: you cannot hear it; check with ffprobe that the audio stream exists and its length matches the video, and say the user must listen.
- Numbers on screen against their sources (`claim-verification` for cited studies); `vn-output-hygiene` on the script and captions text.
- A video going to the public gets an independent review in another thread (the checks of `phan-bien-doc-lap-slide` adapted to frames).

## Deliver
Video file (or preview link), `storyboard.json`, `SPEC.md`, `captions.srt`, `assets.csv` with licences, and a short list of what was not checked (sound quality, real-device playback, platform rules looked up or [TBD]).
