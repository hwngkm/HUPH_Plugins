# Story, spec and review for a talk, pitch or short video

Read before building a deck of more than about 5 slides that must tell something (defence, conference talk, pitch, policy brief) or a short explainer video, and when the user asks for "câu chuyện", "kịch bản", "storyboard" or "kịch bản thuyết trình". Skip it for edits to an existing deck (house rule 7) and when the user already gave a script, storyboard or outline: follow theirs.

Sources: the story, spec and review references of heygen-com/hyperframes (Apache-2.0), the frontend-design skill of anthropics/skills (Apache-2.0), and the shot-consistency idea of aicontentskills/ai-video-storyboard-skill (no licence file: idea only). Paraphrased, adapted to research talks; no text copied.

## 1. The one thing

- What the audience must take away, in one sentence in their words (a finding, a decision asked for, a recommendation), not the title of the project.
- One concrete case or number that travels from the opening to the conclusion: one patient path, one district, one dataset row. A talk built as a list of results has no spine.
- Keep facts apart from creative choices. Every number and claim on a slide traces to the source file (Data discipline in SKILL.md, house rule 2). Never derive a claim the source does not make: "40 phút xuống 2 phút" is not "nhanh gấp 20 lần" unless the source says so; an illustrative number is labelled as illustrative.

## 2. Three storylines, then one

Write three storylines that are different talks, not three titles for one: each with its own opening (the first slide or first 5 seconds, exactly), its device (problem then solution, one case followed through, a question answered step by step, before and after) and its beats in one line. Make one of them the bold option. Present the three in words only; the user picks, or says "tự chọn". Then write the chosen one as a slide-by-slide or shot-by-shot list: number, what the audience reads, what the speaker says (one or two sentences), the source of every number on it.

## 3. The spec: numbers instead of adjectives

"Hiện đại, sạch, chuyên nghiệp" leaves every choice to defaults that look the same in every run. Before the first slide, write `SPEC.md` beside the deck and build and check against it:

```text
GOAL:   what the audience knows or decides at the end, one sentence
FRAME:  1600x900 px (or the template's), number of slides or seconds
LOOK:   background, text and one accent as hex (house palette unless the deck has its own);
        heading and body font, weight and px size; where the accent may appear
TEXT:   minimum body size (16 pt on 13.33 in, or the approved deck's); max words per slide
MOTION: none, or the one transition type for the whole deck (Morph or Fade); video: durations in s
SHOTS:  one line per slide or shot: the one message, the one visual, its source file
BANNED: the defaults in 4 plus anything this talk must not become
QA:     the slides or frames to check and what each must show
```

For video, text the viewer must read is at least 2.6% of the frame's short side (28 px at 1080 p) and stays on screen about 0.5 s plus 0.3 s per word (hyperframes spec.md); too many words: cut words, never shrink type.

## 4. Defaults to avoid unless the brief asks for them

Generated design clusters on a few looks: warm cream background with a serif display and a terracotta accent; near-black with one acid-green accent; content chopped into identical rounded cards with the same soft shadow; an all-caps label above every heading; meta lines joined with middle dots or spaced dashes; an arrow appended to every link; numbered markers (01, 02, 03) on content that is not a sequence; every block fading in. Pick each axis for this subject and audience instead. Spend boldness in one place (one memorable figure or number) and keep the rest quiet.

## 5. Review before delivery

- Render every slide (or for video, frames just after each cut, the middle of each scene and the payoff) to PNG and look at them as a contact sheet, also at phone width (360 px) when the deck will be shared as PDF or video.
- Describe each frame in one sentence as a stranger would. A visual you would have to explain is a defect.
- Then the measured checks of SKILL.md (overflow, font size, contrast), and for a deck going to others, an independent review with `phan-bien-doc-lap-slide` in another thread.

## 6. Moving pictures and video

PNG slides are static (Flow A). For motion, use PowerPoint Morph or Fade in Flow B. For a rendered video, HTML-to-video tools render a paused timeline frame by frame, so the same input gives the same video: HyperFrames (Apache-2.0; its CLI sends a usage note to the vendor unless declined, so ask the user first) or Remotion (React; some organisations need a paid company licence: read remotion.dev/docs/license before use). Either way: no unseeded randomness, clocks or network fetches in the composition; check, then preview, and render only after the user approves the preview. Generated video clips (text-to-video models) last a few seconds each: plan shots with one shared look (palette, light, lens, character description) repeated in every prompt, since consistent shots edit together better than mismatched good ones.
