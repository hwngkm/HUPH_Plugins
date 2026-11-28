---
name: slide-infographic-vi
description: Builds data-dense infographic slides as fixed-frame HTML captured to PNG for PPTX, or edits text/numbers inside an existing PPTX while keeping its layout. Use for pitch decks, thesis-defence or results slides that need tight layout control ("làm slide infographic", "trực quan hoá số liệu trên slide", "sửa số trên slide", "kịch bản hoặc storyboard cho bài trình bày"). Dashboards and exploratory charts go to data-science-analytics; a chart for a slide is laid out here, with chart marks per dataviz.
---

# Vietnamese infographic slides - build and edit

For **data-dense** slides needing pixel-level layout control. Text-heavy decks -> Slides artifact or `pptx` skill. Reply in Vietnamese; keep English technical terms.

**Not for template jobs.** The user asks for an existing template (Slidesgo, SlidesCarnival, Canva...) -> `slide-template-adapter`. Never rebuild a whole deck with Flow A or pptxgenjs instead of a template: conference deck v9 (11/2026) did, lost the footer band, and the user called it "xấu và thô". Flow A is only for single infographic slides inserted into a template deck.

## Step 0 - settle these first
1. **Number source file** (see Data discipline). None -> ask; never fill numbers.
2. **Frame size**: default 1600×900 px (16:9); 1600×1200 (4:3). Fix once per deck.
3. **Flow A or B** (below). Unclear -> ask; they differ completely.
4. **Story first** for a new talk, pitch or video of more than about 5 slides, or when asked for a story, script or storyboard: one thing, three storylines, the user picks, then `SPEC.md` (`references/story-spec.md`). Not for edits.

Repo/folder path: ask if unknown this session, then `device_list_dir` for current file names. Never hardcode paths or file names (they get renamed, suffixed, moved).

## Flow A - new slide (HTML -> PNG -> PPTX)
Default for "tạo slide mới", "trực quan hoá số liệu", "làm infographic". One static HTML (no server) -> capture the exact frame -> paste PNG into PPTX. CSS gives tighter layout/colour/type control than native PowerPoint for card-heavy slides.

**State the trade-off:** PNG is static - no animation, Morph or video, and text is **not editable** in PowerPoint. Real motion needed, or others must edit -> Flow B.

Several slides on one topic: one HTML file with stacked `.stage` blocks, not many files.

## Flow B - edit an existing PPTX
Default for "sửa số liệu", "đổi giá", "cập nhật citation", "sửa chính tả". Read the `pptx` skill's SKILL.md first, or use python-pptx directly. Edit text in place; **keep layout/font/colour** - never rebuild a page to change one number.

Deck with embedded fonts (`ppt/fonts/*.fntdata`): after editing run `kiem_font_nhung.py` (`slide-template-adapter` scripts). Declared names can lie: conference v6-v8 embedded truncated Inter labelled Be Vietnam Pro, missing diacritics.

## Design tokens
One deck = one fixed token set. Deck already has `slide-*.html` -> **copy its `<style>` verbatim** from the closest file and change content only. New deck: use the house palette (`scientific-visual-design/references/house-palette.md` in this kit: Be Vietnam Pro, `primary` #0e6ba8, `navy` #0b2e4f, no gradients/shadows) unless the deck has its own identity. The "pitch" tokens below are for pitch decks that already use them.

Frame:
```css
.stage { width:1600px; height:900px; overflow:hidden; }
```
No scroll, no overflow. **Check overflow before capture**: render your own static file in Playwright/Chromium and screenshot `.stage` (local file you wrote, never an external URL).

Pitch-deck fonts:
| Role | Font | Var |
|---|---|---|
| Titles | Plus Jakarta Sans 700/800 | `--display` |
| Body | Inter 400-700 | `--sans` |
| Numbers / technical labels / citations | JetBrains Mono 500-800 | `--mono` |

Always `font-variant-numeric: tabular-nums` on numbers.

**Vietnamese:** stacked tone + hat marks need looser `line-height` (titles ≥ 1.15, body ≥ 1.5); ALL-CAPS titles clip diacritics - verify on the captured image, not CSS. Load fonts with the Vietnamese subset.

Semantic number colours (by meaning, never decoration; also pair with a word/icon, never hue alone):
| Meaning | Bg | Border | Text | Value |
|---|---|---|---|---|
| Good / meets threshold | `#ecfdf5` | `#a7f3d0` | `#047857` | `#059669` |
| Warning / near threshold | `#fffbeb` | `#fde68a` | `#b45309` | `#d97706` |
| Fails | `#fff1f2` | `#fecdd3` | `#be123c` | `#e11d48` |
| Neutral / info | `#f0f9ff` | `#bae6fd` | `#0369a1` | `#0284c7` |

Reusable blocks:
- **Card/panel**: white, border `#cbd5e1`, radius 12-18px. Pitch decks may add `box-shadow: 0 10px 25px -3px rgba(15,23,42,.06), 0 4px 10px -2px rgba(15,23,42,.04)`; design-system decks use no shadow.
- **Conclusion/CTA banner**: pitch decks only, primary-colour gradient dark -> light, white text; **max 1 per slide**. Design-system decks: solid `navy` with `on-dark` text.
- **Eyebrow label**: mono (or `label` style), uppercase, `letter-spacing: 0.12em`, primary-colour dot `::before`.
- **Browser-frame mockup**: rounded frame with address bar + 3 macOS dots, for product UI.
- **Video placeholder**: near full-bleed frame (e.g. 1360×700 in 1600×900), dark ground, round play button + fake scrubber. Caption says it is an EMPTY slide to replace with real video, with how (PowerPoint: Insert -> Video -> This device, match frame size/position, delete placeholder).

"Effects" here = visual depth via border/colour/semantic colour + numbers readable in 5 seconds - NOT CSS animation. `transition`/`:hover` only matter if the HTML is presented live in a browser.

No-header/footer mode (the user wants visuals over text): drop the standard header (big eyebrow + h1 + sub) and big citation footer; use one small top-left tag (mono, caps, one line, coloured dot) and, if sourcing is needed, one tiny centred bottom caption (~10.5px, light). No solid bars. Spend the space on mockups, floating before/after cards, numbered process diagrams, semantic gauges/bars. No long text blocks.

Content style: big number cards over paragraphs; ≤ ~4 headline numbers per column; one conclusion block at the end of comparison-heavy slides; source in every slide's footer.

## Data discipline - non-negotiable
1. **One canonical source file per deck.** Read it before writing/editing ANY number. Never take numbers from an older draft that differs. Unsure which is canonical -> ask.
2. **Three kinds of numbers, labelled:**
   - *Verified* (official report, PMC/DOI, benchmark actually run, direct observation) - short citation beside the number or in the footer.
   - *Internal unverified estimate* (unit economics, gross margin, self-computed) - MUST carry "ước tính nội bộ, chưa kiểm chứng" beside the number.
   - *Mockup* (no real screenshot) - built only from observed content, labelled mockup.
3. **Each number gets exactly its own source/year.** Never merge two survey years or two sources under one citation - this happened and is hard to spot once rendered.
4. **Legal/policy statements** (regulations, standards, reimbursement, data rules) cite the document and article after `vn-legal-policy-research`.
5. **Design targets are not measured KPIs.** No logs/measurements -> "mục tiêu thiết kế" or "chưa có dữ liệu đo".
6. **Suspect number outside your scope -> STOP and report its location**; never guess-fix.
7. **When done, list all changes per page** for the user to check by eye.
8. **Never git commit/push/open PRs on your own** - report edited file paths.

## Real product screenshots
1. Real capture: request computer-use access (`computer_request_access`), capture, save PNG. No access -> state the limit; ask the user to send a screenshot or accept a mockup. **NEVER** fetch external URLs with curl/wget/requests/Playwright as a substitute.
2. Mockup: use the browser pane (`preview_start`/`navigate`/`read_page`/screenshot) to **view** the screens, record observed content/layout/colour in a notes file inside the deck folder (to skip re-surveying next time), then build the browser frame with the tokens - no invented numbers/content.
3. Always add one small caption saying mockup vs real screenshot.

## Capture (Flow A)
- Capture exactly `.stage`; no browser chrome; one slide per image.
- Name `slide-<topic>.png` or `slide-<n>-<topic>.png`, next to the source `.html`.
- Then ask whether to paste into the main PPTX or deliver loose images.

## Checklist before reporting done
- [ ] No overflow (checked on the rendered image, not CSS)?
- [ ] Vietnamese diacritics intact in titles?
- [ ] Every number re-checked against the source file?
- [ ] Internal estimates labelled? Mockups labelled?
- [ ] Colour/font tokens match the rest of the deck?
- [ ] Per-page change list given?
- [ ] HTML and PPTX pass `vn-output-hygiene` (run `<this skill's base dir>/../vn-output-hygiene/scripts/check_ai_chars.py` on the delivered file; must print "clean")?
- [ ] Identity elements of the approved version/brief (logos, footer band) on every slide?
- [ ] House rules: no "·", illustrations ≤ 1/5 slide, body ≥ 16pt normalised to 13.33"?
- [ ] No regression vs the approved version (font size, ratio bars, Morph, numbers)?
- [ ] Labelled "chưa phản biện độc lập" and final sent to the review thread (`phan-bien-doc-lap-slide`); never self-review?
