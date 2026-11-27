---
name: slide-template-adapter
description: Applies Vietnamese content to a real, finished slide template (.pptx/.potx from Slidesgo, SlidesCarnival, PresentationGO, or a Canva design). Keeps institutional identity, verifies embedded-font Vietnamese glyph coverage, sets Morph/Fade, and blocks regressions against the last approved version. Use for "áp template", "đổ nội dung vào template", Slidesgo/Canva decks.
---

# Slide Template Adapter

Use when the user supplies a template (.pptx/.potx or a Slidesgo link) and wants their content poured in, or wants to build/edit on Canva (§9). Reply in Vietnamese; keep English technical terms. Every figure on a slide needs a source (file/link); none -> `[TBD]`. Legal/policy statements on slides or posters cite the document after `vn-legal-policy-research`.

Related skills:
- `pptx`: READ its SKILL.md before touching files; this skill reuses its scripts (thumbnail.py, add_slide.py, clean.py, office/validate.py, office/soffice.py).
- `scientific-visual-design`: open-license illustration sources, poster rules, attribution format.
- `slide-infographic-vi`: single infographic slides (HTML -> PNG) inserted into the template deck.
- `phan-bien-doc-lap-slide`: checklist run by a separate review thread, never by the building thread.
- The user wants an HTML deck with heavy animation instead of .pptx -> state the trade-off (no editing in PowerPoint) before switching.

## Hard rules (each one is a real past failure)
1. **"Template" = a real finished template file.** Never build a layout from scratch (pptxgenjs, HTML, blank python-pptx) and call it a template. Can't get the file -> stop, name the blocking layer (§0), ask the user to download it; never recommend "Claude builds it". *v9 self-built: the user called it "xấu và thô".*
2. **Identity elements are invariant.** Whatever the brief or the last approved version carries (organisation/event logos, footer band with the organisation name, sponsor marks): inventory them and carry them onto **every** slide. Confirm whose logo is whose before placing. *v9 lost the footer band.*
3. **Never describe a template you haven't viewed.** Download preview images and look before describing colour/layout. If not viewed, write "described from the website, images not viewed". *Once called a blue template "green".*
4. **Approve direction before building all.** Build 2-3 sample slides on the real template (cover, one big-number slide, one multi-column slide), send images + .pptx, wait for the user's approval.
5. **Declared font names are untrustworthy.** Read the glyphs inside the embedded font (§3b), not just the presence of `.fntdata`. *v6-v8 embedded truncated Inter labelled Be Vietnam Pro; v10 embedded Viga labelled Be Vietnam Pro; both lacked diacritics and broke in the user's PowerPoint.*
6. **Never review your own deck.** Send the final file path to the independent review thread (via the coordinator or the session's messaging tool); label deliveries "chưa qua phản biện độc lập" until the review returns.
7. **No regression vs the approved version**: font size, ratio bars/charts, effects (Morph), contrast, figures. Run §7 comparisons before delivery. *v10 shrank text, dropped the % bars on slide 10, lost Morph, and "CẢM ƠN" vanished into the background.*

## House defaults for academic/conference decks (unless the user says otherwise)
- No "·" separator on slides or in speech; use line breaks or commas.
- Decorative illustrations ≤ ~1/5 of slide area; prefer real figures/data.
- Slide 2 = "Nội dung trình bày" (agenda, sections numbered 01-05).
- Last slide = thanks + the presenter's photo (circle frame) + contact (email; phone only if provided). Ask for the photo if missing. Template credits (if the license requires) go small here.
- Body text ≥ 16pt normalised to a 13.33" frame, i.e. ≥ 12pt real on a 10" frame (Slidesgo/Google Slides). Measure with `do_co_chu.py`; never estimate.
- Transition: Morph with Fade fallback (XML in §6). Morph needs PowerPoint 2019+/M365; older versions fall back to Fade.
- Speech kept outside the file when the user memorises: strip notes from .pptx; write a Claude Doc per slide with keywords, full script, slide-change timestamps, cuttable passages. Pace ~140 syllables/min (adjust to the speaker's pace).
- Never point to sections as "(4)" or "(3.1)" - audiences read them as reference numbers. Write "xem Kết quả 3.1" or drop it.
- Greek/math symbols (κ, χ, ≤): check glyphs in the body font; if missing, set that run to Arial.
- Figures are copied from the approved version and auto-compared with `so_so_lieu.py` (§7). Never change numbers.
- Work on a copy and bump the version (v11 -> v12); never overwrite.
- **Always start from the latest approved version**, including Canva moves and experiments. Ask the version if several exist. *A Canva test (11/2026) ran on v5 while v12 was approved: v5 embedded truncated Inter missing 102/146 Vietnamese letters, body 12pt.*

## 0. Get the template file; state limits first
**Network block: diagnose the right layer before concluding.**
```bash
curl -sS -o /dev/null -w "%{http_code}\n" https://slidesgo.com     # CONNECT 403 = environment proxy blocks
curl -sS "$HTTPS_PROXY/__agentproxy/status"                         # proxy status + allowlist
```
- CONNECT 403 from the proxy = the cloud environment's **allowlist**, not DNS, the user's firewall or Cloudflare. `device_bash` commands share that allowlist.
- Allowlists are **per environment** (Default, Cloud...); enabling "all sites" elsewhere doesn't affect this thread. Read docs topic `environment.network`, then request the domain for the thread's environment. Default already allows `slidesgo.com`, `media.slidesgo.com` (07/11/2026).

**Login: the user downloads.** Slidesgo requires login for .pptx. Never ask for or hold passwords; browsers can't sign in for them. Send 3 steps: open link -> Download -> PowerPoint -> save to a folder already connected to this session. Fetch with `device_stage_files`, or the user drags the file into the thread. Google Slides: File › Download › .pptx.

**Choosing:** find 2-3 on-topic templates, download previews (`media.slidesgo.com`), **view them**, merge into one comparison image for the user, recommend the one closest to the event/organisation identity if one is given; otherwise use the house palette (`scientific-visual-design/references/house-palette.md` in this kit) or the team's own design system if one is set.

**License & fonts:**
- Slidesgo free: **keep the credits slide**. PresentationGO: credit "Template by PresentationGO - www.presentationgo.com"; never distribute the editable file.
- Fonts don't travel with the file: embed properly (§3b). Slidesgo embeds MTX-compressed fonts (glyphs uncheckable) and may include unused fonts (Proxima Nova, Roboto Medium, Amatic SC) that trigger save warnings. Default: re-embed everything.
- Animation in .pptx: simple XML only (§6).

## 1. Intake (one round; decide the rest and report)
Ask together, only what's unclear:
1. Purpose & audience (defence / conference / pitch / class / community talk).
2. Density: **speaker-led** (1 idea/slide, big type, 1-3 bullets) or **reading-first** (self-explanatory, 4-6 bullets or table/grid). Default: presented live -> speaker-led; sent to read -> reading-first.
3. Keep template colours or re-theme (§4).
4. Content: ready / rough notes / topic only. Is there an approved prior version (the floor, rule 7)?
5. Speaking time (minutes allotted) and whether speech goes in notes or a separate doc.

Then: choose template (§0) -> inventory (§2) -> 2-3 samples -> the user approves -> full deck.

## 2. Inventory the template
```bash
S="<pptx skill base dir>/scripts"   # from the Skill tool output; empty: pptx skill missing, render with LibreOffice
cp "<the user's file>" work/template.pptx    # work on a copy
python3 $S/thumbnail.py work/template.pptx work/template-thumbs   # thumbnail grid
python3 $S/slide_text.py work/template.pptx > work/template.md   # text + notes per slide
unzip -l work/template.pptx | grep -c fntdata                     # embedded font count
python3 work/pptx_inventory.py work/template.pptx --install-fonts # script in §8
python3 work/kiem_font_nhung.py work/template.pptx               # what the embedded fonts REALLY are (§3b)
```
`--install-fonts` installs the template's Google Fonts into `~/.fonts` so LibreOffice renders correctly.

Build a **layout table**: which template slide serves title / agenda / section / one big idea / 2 columns / comparison / big number / timeline / process / image + caption / table / quote / closing + credits. Note the icons, illustrations, decorative shapes of each.

Also inventory the **latest approved version**: logos, footer band, identity colours, font sizes (`do_co_chu.py`), transition (`grep -c p159:morph`), ratio bars/charts. This is the floor (rule 7).

## 3. Vietnamese fonts - trust the glyph table, NOT the render
Poppins lacks 88/146 Vietnamese letters, Bebas Neue 92/146, yet **LibreOffice renders look fine** because it substitutes glyphs from another font. In the user's PowerPoint the text mixes fonts with mismatched strokes and baselines. So:
- Decide from the "Glyph" column of `pptx_inventory.py` (counts all 146 letters), never from images.
- Static lists go stale (ui-ux-pro-max data says Lato lacks Vietnamese; Lato now has 146/146). Always run the script.

Pick a substitute with Vietnamese coverage from [`references/vietnamese-fonts.md`](references/vietnamese-fonts.md) (table by character: geometric, grotesk, rounded, display, serif, handwriting) and swap file-wide with the snippet there; it skips `presentation.xml` so `<p:embeddedFontLst>` keeps its real names (see 3b).
Re-run inventory after repacking: 0 "THAY FONT" rows; then §3b (re-embed). Wider/narrower fonts -> overflow check in §7 is mandatory.

### 3b. Embedded fonts: check glyphs inside, then re-embed in full
Past failures:
- v6-v8: embedded file declared "Be Vietnam Pro" was truncated Inter, missing 102/146.
- v10: the old swap ran on every `*.xml` including `presentation.xml`, renaming `<p:embeddedFontLst>` entries: the template's Viga got labelled "Be Vietnam Pro". (The §3 snippet now skips `presentation.xml`.)

Mandatory for every delivery:
```bash
python3 work/kiem_font_nhung.py work/out.pptx      # reads EOT payload: real name, fsType, missing VI letters
python3 work/nhung_lai_font.py work/out.pptx work/out-emb.pptx \
  "Be Vietnam Pro=$HOME/.fonts/BeVietnamPro" "Fira Sans=$HOME/.fonts/FiraSans"
python3 work/kiem_font_nhung.py work/out-emb.pptx  # must: real name = declared, fsType 0/8, thiếu-VI = 0
```
- `nhung_lai_font.py` replaces the whole embedded list: pass **every** family used on slides (last line of `kiem_font_nhung.py`); an omitted family is lost. Needs 4 static TTFs (`<Family>-Regular/Bold/Italic/BoldItalic.ttf`); for variable-only `[wght]` fonts download statics from google/fonts first. Tested 08/11/2026: Be Vietnam Pro 146/146, `validate.py` passes.
- Each family: all 4 styles from full Google Fonts TTFs, `saveSubsetFonts="0"`. Office system fonts (Arial, Calibri...) need no embedding.
- Remove references to unused fonts (hidden template slides/layouts) to avoid PowerPoint save warnings.
- Ship `font-can-cai-vN.zip` (8 TTFs) and a PDF of the final as fallback.
- Tell the user when testing: close older decks first (wrong embedded fonts may be reused), open on a machine without the fonts installed, and if re-saving in PowerPoint enable File › Options › Save › **Embed fonts in the file** › **Embed all characters**.
- A LibreOffice render does **not** replace a real PowerPoint test; say so on delivery.

## 4. Colour & theme
- Keep the template palette by default. Change only on request or when it clashes with the subject (e.g. neon template for a medical defence).
- Deck-wide re-theme: edit `<a:clrScheme>` in `ppt/theme/theme1.xml` (dk1, lt1, dk2, lt2, accent1-6). Theme-coloured shapes follow; hard `srgbClr` shapes need separate edits (grep old hex).
- Ready palettes (theme-factory, Apache 2.0); drop the original DejaVu/FreeSans and pair with §3 Vietnamese fonts:

| Theme | Hex | Suits |
|---|---|---|
| Ocean Depths | #1a2332 #2d8b8b #a8dadc #f1faee | professional, medical |
| Arctic Frost | #d4e4f7 #4a6fa5 #c0c0c0 #fafafa | medical, pharma, clean tech |
| Modern Minimalist | #36454f #708090 #d3d3d3 #ffffff | academic, reports |
| Forest Canopy | #2d4a2b #7d8471 #a4ac86 #faf9f6 | environment, biology |
| Botanical Garden | #4a7c59 #f9a620 #b7472a #f5f3ed | nutrition, food |
| Golden Hour | #f4a900 #c1666b #d4b896 #4a403a | warm, community |
| Sunset Boulevard | #e76f51 #f4a261 #e9c46a #264653 | creative, events |
| Desert Rose | #d4a5a5 #b87d6d #e8d5c4 #5d2e46 | soft, refined |
| Midnight Galaxy | #2b1e3e #4a4e8f #a490c2 #e6e6fa | dramatic, dark |
| Tech Innovation | #0066ff #00ffff #1e1e1e #ffffff | AI, technology |

- One dominant colour + one sharp accent; never split evenly. Never use red/green alone to carry meaning. Text contrast WCAG ≥ 4.5:1 (normal) / ≥ 3:1 (≥ 24pt); check with `contrast()` (§8). Measured: teal #2d8b8b on white = 4.06 (≥ 24pt or shapes only); marigold #f9a620 on cream #f5f3ed = 1.8 (fills/accents only, never text); navy #1a2332 on cream #f1faee = 14.77.

## 5. Pour in content
Follow the `pptx` skill order:
1. **Structure first, content second.** Pick a template slide per content part, duplicate with `add_slide.py`, delete unused samples from `<p:sldIdLst>`, run `clean.py`. Keep credits.
2. Vary layouts - never all title + bullets. Mapping: key figures -> big number / metric cards; comparison -> 2 columns / table; process/method -> timeline / process; results with figures -> large image + caption; open/close -> title / closing.
3. Edit text in `ppt/slides/slideN.xml`. One `<a:p>` per bullet, copy the sibling's `<a:pPr>`, never type "•". With python-pptx set `run.text`, not `text_frame.text`.
4. **Template slots ≠ content items.** 4 slots, 3 items -> delete the whole 4th group (icon + text). More items than slots -> add a slide; never shrink text.
5. Density: speaker-led 1 idea/slide; reading-first max 4-6 bullets or cards; beyond -> split.
6. Images: reuse template illustrations/icons (duplicate the slide holding them). New images per `scientific-visual-design` with correct attribution. Text over photos gets a dark/light overlay for contrast. No web photos of real people.
7. **Identity check** after pouring: every slide carries the identity elements from rule 2. If a template element sits in the same spot, move the decoration, not the identity.
8. **Ratio bars/charts:** keep the approved visual form (comparison % bars, editable native charts). Bars on one slide share one scale (e.g. 0-100). Re-measure bar length ratios on the render.
9. **Template illustrations:** keep small icons; crop/shrink large art to ≤ 1/5 slide.

## 6. Effects: restrained, consistent
| Context | Transition | Entrance | Pace |
|---|---|---|---|
| Academic / defence / conference | Morph + Fade fallback (house default), or Fade | Appear / Fade for emphasis | fast, 0.3-0.5s |
| Pitch / demo | Fade or Push | Fade cards in sequence | medium |
| Storytelling | Morph between same-layout slides | slow Fade | slow |

- One transition type per deck. No fly, spin, bounce, marquee.
- **Morph with Fade fallback** (PowerPoint 2019+/M365 run Morph; older and LibreOffice use Fade). Remove every existing `<p:transition>` (including inside `mc:AlternateContent`), then insert this right after `</p:clrMapOvr>`, or after `</p:cSld>` if there's no clrMapOvr; always before `<p:timing>`:
```xml
<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159"><p:transition spd="slow"><p159:morph option="byObject"/></p:transition></mc:Choice><mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>
```
- Required element order: cSld -> clrMapOvr -> transition -> timing -> extLst.
- Morph looks good when adjacent slides share same-named objects (footer band, logo, title): keep template shape names when duplicating.
- Fade only: `<p:transition spd="med"><p:fade/></p:transition>`, same position.
- A deck that already has Morph+Fade (`p159:morph` in `mc:AlternateContent`) keeps it; replacing with plain Fade is a regression (rule 7).
- Per-object animation (`<p:timing>`) is fragile: only on request, by duplicating a template slide that already has it.
- Check: `for f in work/unpacked/ppt/slides/slide*.xml; do grep -c p159:morph $f; done` -> 1 on every slide.

## 7. Pack, QA, deliver
```bash
(cd work/unpacked && rm -f ../out.pptx && zip -XqrD ../out.pptx .)   # -D: no folder entries
python3 $S/office/validate.py work/out.pptx --original work/template.pptx
python3 work/pptx_inventory.py work/out.pptx            # 0 "THAY FONT"
markitdown work/out.pptx | grep -iE "\bx{3,}\b|lorem|ipsum|TODO|\[insert|click to|your (title|text)|this.*(page|slide).*layout"
python3 $S/office/soffice.py --headless --convert-to pdf --outdir work work/out.pptx
pdftoppm -jpeg -r 110 work/out.pdf work/qa                              # view EVERY image
```
Inspect each image for: overflow/clipped text (especially after font swaps), orphan icons in unused slots, misaligned underlines when titles wrap, dark icons on dark backgrounds, too-narrow text boxes, leftover placeholders, credits present, unsourced figures. Re-render fixed slides (`-f N -l N`).

Tips:
- Pair 2 slides per image to scan the deck, then zoom (`pdftoppm -r 150 -x -y -W -H`) on suspect areas before concluding.
- Text boxes with `lIns/tIns/rIns/bIns="0"` and fonts installed in `~/.fonts` render reliably for overflow checks.
- Fix overflow with position/size (lengthen cards, raise titles, equalise card widths in a row, re-centre arrows), never by changing words or shrinking body text. Stickers covering meaningful text -> move the sticker.
- Sum-check figures: parts add to totals (100%, train/val/test = total, x/y matches %). Mismatch -> report to the user; never fix numbers yourself.

**Compare with the approved version (rule 7):**
```bash
python3 work/so_so_lieu.py ban_duyet.pptx work/out.pptx     # lost/new numbers; charts may store differently (7038 ~ 0,7038)
python3 work/do_co_chu.py ban_duyet.pdf; python3 work/do_co_chu.py work/out.pdf   # real sizes + 13.33" normalised
python3 work/kiem_font_nhung.py work/out.pptx              # §3b
```
- Every numeric difference must be explainable (agenda numbers, email are fine); otherwise report to the user.
- Pages with normalised body median < 16pt: enlarge or split; never below the approved version.
- On images also check: identity on every slide; no "·"; illustrations ≤ 1/5 slide; titles on colour pass contrast (`contrast()`; "CẢM ƠN" once vanished, fixed with a darker identity colour at 7.8:1); no "(4)"/"(3.1)" pointers.

**Deliver:**
- `.pptx` + `.pdf` + `font-can-cai-vN.zip` + one overview image (thumbnail grid). The `.pptx` passes `vn-output-hygiene` (run `<this skill's base dir>/../vn-output-hygiene/scripts/check_ai_chars.py` on the delivered file; must print "clean").
- 3-5 lines: fonts embedded (glyph-checked), font swaps, license/credits to keep, how to test in real PowerPoint (§3b), which PowerPoint runs Morph/Fade.
- Label "chưa qua phản biện độc lập" and send the final path to the review thread (rule 6).
- Separate speech (if requested) as a Claude Doc: per slide keywords, script, timestamps, cuttable passages.

## 8. Helper scripts (bundled in `scripts/`, tested; run, don't re-read)
Before §2, copy this skill's `scripts/` into `work/`: `cp <this skill's base dir>/scripts/*.py work/`. Needs `pip install fonttools pymupdf --break-system-packages`. Output labels are Vietnamese (e.g. "THAY FONT", "thiếu-VI") and are referenced above.
| Script | Does |
|---|---|
| `pptx_inventory.py file [--install-fonts]` | theme colours/fonts, fonts used, layouts, transitions, media, 146-letter Vietnamese glyph check per font. Needs raw.githubusercontent.com for Google Fonts lookup; offline -> GF column "không phải GF", local glyphs decide |
| `kiem_font_nhung.py file` | reads EOT payload of embedded fonts: real name, fsType, glyphs, missing VI letters; flags used-but-not-embedded fonts; exit 1 on failure. MTX-compressed (Slidesgo) -> "KHÔNG KIỂM ĐƯỢC" -> re-embed |
| `nhung_lai_font.py in out "Family=DIR/Prefix" ...` | full re-embed (uncompressed EOT, no subset), replaces the whole list; v8 output was byte-identical to the reviewed v12 |
| `do_co_chu.py deck.pdf [threshold=16]` | real font sizes per page from PDF, footer band excluded, normalised to 13.33" |
| `so_so_lieu.py old.pptx new.pptx [--bo "2025,2026"]` | lost/new numbers in slide text + chart data; exit 1 if any |
| `contrast.py` | `contrast(hex1, hex2)` WCAG ratio; import it |

## 9. Canva branch
When the user wants a Canva template or design, AI backgrounds, or to keep editing in Canva, read [`references/canva-branch.md`](references/canva-branch.md) first (entry points, mandatory text check after `create-design`, fixes after PPTX import, figures and attribution). Key rule: after any AI generation, read every text with `read-design` and compare with the user's sources before anything else; AI invents numbers and model names.
