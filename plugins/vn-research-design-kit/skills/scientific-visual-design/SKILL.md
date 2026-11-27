---
name: scientific-visual-design
description: "Designs scientific posters, figures and visual abstracts with open-licence biomedical illustrations (NIH BioArt, CDC PHIL, Health Icons, Bioicons, BioRender free plan with a licence gate), SVG composition, and Vietnamese localisation (Vietnamese people and objects, 34-unit Vietnam maps with Hoàng Sa and Trường Sa, choropleths, subtle trống đồng motifs). Use for \"poster khoa học\", \"hình minh hoạ y sinh\", \"visual abstract\", \"BioRender\", \"bản đồ Việt Nam có số liệu\", \"hình minh hoạ người Việt\", \"hoạ tiết nền\". Applying an existing slide template goes to slide-template-adapter; build data charts with dataviz, then place them here."
---

# Scientific Visual Design

Use when the user needs (a) a scientific conference poster, (b) biomedical/scientific illustrations from open-license libraries, (c) choosing and attributing images for slides/posters. Reply in Vietnamese; keep English technical terms. Every figure on a slide/poster needs a source (file or link); none -> [TBD]. Legal/policy statements on slides or posters cite the document after `vn-legal-policy-research`.

Division of labour:
- Applying a .pptx/Slidesgo/Canva template (inventory, Vietnamese fonts, embedding, Morph, QA, Canva branch): `slide-template-adapter`. Not repeated here.
- Data-dense HTML -> PNG infographic slides: `slide-infographic-vi`.
- Reviewing a deck built elsewhere: `phan-bien-doc-lap-slide`.
- Default palette and type when no venue/organisation identity applies: house palette (`references/house-palette.md`), or the team's own design system if one is set.

## 0. State limits up front
- Vietnamese fonts are judged by glyph table (`pptx_inventory.py`, `kiem_font_nhung.py` in `slide-template-adapter/scripts/`), not renders: LibreOffice substitutes glyphs so images look fine even when the font lacks diacritics.
- PPTX animation: simple transitions/entrances via XML only. Complex motion -> HTML slides (loses .pptx editing) or CoDesign animate.
- No self-generated raster art; use Canva generate-image, Figma generate_image, or BioRender (free plan: no publication, watermark, 3 editable figures; §4b). Vector diagrams (cycles, pathways, timelines) are self-drawn as SVG (§4c).
- Science Figures license terms are unclear (§4): fine for slides/posters with credit; for journal papers switch to a clearly licensed source.

## 1. Intake (max one round; decide the rest and report)
- Output: poster / figure / visual abstract / deck illustration.
- Size & orientation: per conference rules (use the conference template if provided).
- Target: .pptx, Canva, Figma, Design artifact. Default: same format the user supplied; none stated -> artifact.
- Source template and its license.

## 2. Poster rules
Source: Davies NA, Deutz NE, Delzenne N, Lobo DN. Presentation and publication skills: How to prepare a scientific poster. Clin Nutr ESPEN. 2024;63:457-461. https://www.sciencedirect.com/science/article/pii/S240545772400202X
- Core: concise, clear, uncluttered, legible.
- Title accurate, catchy, short; content matches the submitted abstract.
- Body ≥ 18-20 pt; title readable from ~5 m; references ≥ 12 pt. Sans-serif with full Vietnamese.
- Avoid pure black on pure white and garish combinations; dark grey on light, or light on dark. Never red/green alone for meaning (colour blindness).
- Few, high-quality figures (ideally ≥ 600 dpi), one consistent palette; table titles above, figure legends below, self-explanatory.
- Rule of thirds: key result at an intersection; the top-third band ≈ eye level. Asymmetric L-layouts are more memorable than symmetric ones. Column reading flow: top-left -> bottom-left -> top-right.
- No full methods; a QR code to the e-version/paper/supplement. Contact email.
- Layout inspiration (view only, no license): Better Posters Gallery (https://sites.google.com/view/postergallery), Yale Poster Gallery (https://guides.library.yale.edu/academic-poster-resources/poster-gallery). F1000Research posters (https://f1000research.com/browse/posters) are CC-BY 4.0 with DOI -> reusable with citation.

## 3. Choosing and placing illustrations
- Decorative art ≤ ~1/5 of slide area (house rule); prefer real figures/data.
- Preview candidates before choosing: download SVG, render PNG, merge a comparison strip; drop off-palette images (e.g. rainbow neural network on a green deck).
- Place on clean grounds; over photos it clutters. Low empty bands (< 200px) suit wide or circular art; standing figures look lost.
- No web photos of real people.
- Inserting into Canva (upload, `insert_fill`, attribution line): `slide-template-adapter` §9.

## 4. Sources & licenses
| Source | Format | License | Use |
|---|---|---|---|
| BioRender (connector, free Basic plan) | figures in BioRender only | Basic License: non-profit academic and personal use, watermark kept, no publication | Posters, unpublished thesis, teaching and meeting slides; see §4b |
| Science Figures (sciencefigures.org) | optimised SVG, PNG 256/512/1024, editor | figure pages state no license/author; License link points to opendesign.fyi (Open Design License), terms unclear | Academic slides/posters with credit "Science Figures (sciencefigures.org)"; for papers prefer clearly licensed sources or re-verify. Search `sciencefigures.org/search/<keyword>/` or `/category/<field>/`; SVG direct `https://cdn.sciencefigures.org/svg/color/<name>.svg` (name from `/figure/<id>/<name>/`) |
| Bioicons (bioicons.com) | SVG | per icon: CC0, MIT, CC-BY-SA, BSD | Read each icon's license |
| SciDraw | SVG | CC-BY | Credit |
| PhyloPic | SVG/PNG | per image (CC0, CC BY...) | Credit author + license |
| UMCES IAN Media Library | vector/photo | CC BY-SA 4.0 | Derived product must be SA too |
| NIGMS Image Gallery | photo/illustration/video | CC BY-NC-SA 3.0 | Non-commercial, share-alike only |
| F1000Research posters/slides | PDF / PPTX | CC-BY 4.0, DOI | Full citation |

## 4b. BioRender (free Basic plan only)
Use the BioRender free plan only. Never start a trial, upgrade, buy AI credits or suggest a paid path as the default; when a use needs a paid plan, say so and offer a free-licensed alternative from §4. Full limits and the use-case table with sources: `references/biorender-free-plan.md` (checked 2026-11-24; re-check the live pages if a decision depends on it).

Gate before any BioRender step:
1. Use case allowed on free? Allowed: unpublished thesis, academic poster, internal meetings, academic presentations, teaching slides, assignments, grant application, personal non-profit posts. Not allowed: journal article or cover, published thesis, preprint, textbook, organisation or company website, anything commercial. If not allowed, stop and switch to Bioicons, SciDraw, PhyloPic, Science Figures (check its terms) or self-drawn SVG.
2. Figure stays inside BioRender. Icons may not be taken out into Canva, PowerPoint drawings or Figma; insert the whole exported BioRender figure as one image.
3. Watermark and credit. Exports carry the watermark (standard resolution); keep it uncropped and uncovered. Add "Created with BioRender.com" next to the figure. Plan the layout around a standard-resolution image (no large-format print from it).

MCP tools (connector "BioRender"):
- `search-biorender`: free to use, no figure slot spent. Search templates first (`sources: ["templates"]`), with a topic query such as "dengue virus life cycle"; give `analytics.searchSessionId` any stable id for the task. Return titles and links; the user opens and customises the template in BioRender. Tested 2026-11-24: "dengue virus mosquito transmission" returned 2 templates.
- `custom-figure-create-session`, then poll `custom-figure-get-preview-job`, then `custom-figure-get-session`: generation spends the one-time AI credits, and `get-session` with default `includeImages` auto-saves the preview as a figure, which uses one of the 3 editable slots and can push an older figure into preview-only. Therefore:
  - Ask the user before every generation, stating: credits are limited and do not renew, one editable slot will be used, which current figure may become read-only.
  - Prefer a template (`canvasContext: {type: "template", templateId}`) over a blank prompt; write one precise prompt (structures, labels in English or Vietnamese as needed, layout, palette from the deck) so one attempt is enough.
  - To check status without saving, call `custom-figure-get-session` with `includeImages: false`.
  - Stop on `failed` or `content_moderation_error`; report, do not retry automatically.
- Not for numerical charts (error bars, exact data): use matplotlib, the `dataviz` skill or a Data artifact.
- No exported file comes back through the MCP: the user exports PNG/JPG from the BioRender editor, then the deck or poster workflow inserts it (`slide-template-adapter` §9 for Canva).

Citation line for the figure legend or credits slide: "Created with BioRender.com". For a template adapted by the user: "Adapted from [template title], BioRender template library. Created with BioRender.com."

## 4c. Self-drawn figures and the BioRender comparison loop (free)
Default when BioRender's free licence does not fit or credits must be saved: draw the figure as SVG (palette and font from the active design system), render with `rsvg-convert`, look at the PNG, fix, deliver SVG + PNG. No watermark and no licence limit, so these figures can go into papers.

Loop for every new figure (costs no BioRender credit or slot):
1. Draft v1 from the verified facts (`claim-verification`; every number has a source line on the figure).
2. Find 2 or 3 references: `search-biorender` with `sources: ["templates"]` on the topic and on the figure type (for example "dengue", "transmission cycle", "viral life cycle"). Open the template pages in a browser to see the preview; BioRender Disease Mechanisms templates are the strongest references. Published figures in the target journal are also valid references.
3. Score v1 and one reference with `references/figure-quality-rubric.md` (9 criteria, 0 to 2). Write the gaps as actions.
4. Revise. Learn principles only: reading path, step numbering, direct labels, context grounds, time strips, hierarchy, colour discipline. Never trace, redraw or approximate a BioRender icon or a template's specific composition (Basic License and copyright); our shapes are our own.
5. Run `python3 <this skill's base dir>/scripts/svg_figure_lint.py figure.svg` (title and desc, font floor and number of sizes, palette, contrast, AI glyphs, italic genus names, source line, overflow, Vietnam map labels, motif opacity). Fix every ERROR.
6. Record 1 to 3 new, generalisable lessons with date, references and scores in `references/figure-lessons.md`, and read that file before the next figure. Lessons persist only when the plugin is rebuilt and reinstalled; say so when adding them.

## 4d. Compose from existing illustrations (draw the structure, borrow the objects)
Use when a self-drawn figure looks rough: keep our own layout, steps, text and timeline; take organisms, people, organs and icons from licensed libraries. Full licence matrix, hard stops and workflow: `references/asset-sourcing-and-composition.md` (checked 2026-11-24).
1. Layout SVG with placeholder slots `<rect id="slot-NAME" .../>`.
2. Source in this order with `asset_library.py` (§4e): public domain (NIH BioArt, CDC PHIL) and CC0 (Health Icons, Bioicons CC0), then CC BY (Servier SMART by manual download, Bioicons CC BY, Noun Project free), then stock the user already licensed.
3. `manifest.json` per figure (slot, file, title, author, source, licence, modified, recolor); `scripts/asset_manifest.py manifest.json --use <use>` blocks licences that do not fit the use (for example Shutterstock, Freepik or Canva in a CC BY journal) and prints the credit line.
4. `scripts/svg_place.py layout.svg manifest.json out.svg` fits, recolours and namespaces the assets.
5. Harmonise: one icon family, recoloured to the palette; organisms keep natural neutral colours; same size per role; never redraw or trace a copyrighted or BioRender asset.
6. Credit line on the figure, then `svg_figure_lint.py`, render, rubric score, lessons log.
Shutterstock and other paid stock: allowed in slides, posters and subscription publications within the licence, never as CC BY content without written permission, never for scenes showing a model as ill. Default to free sources and tell the user when only a paid asset fits.

## 4e. Free asset libraries (search, fetch, credit)
`python3 <this skill's base dir>/scripts/asset_library.py` reaches the free libraries and writes each asset into `DIR/assets/` with a manifest entry (licence, author, source page, ready-made credit):
- `search "aedes mosquito"` searches NIH BioArt (offline index of 964 entries, mostly public domain), Health Icons (CC0) and Bioicons together.
- `fetch bioart 11 --variant grey --out DIR`; `fetch healthicons virus --out DIR`; `fetch bioicons Animals/DBCLS/fever_mosquito --out DIR`.
- `phil PID --out DIR [--hires]`: CDC PHIL item, found first with WebSearch "site:phil.cdc.gov TERM"; refuses items not stated public domain.
- `servier QUERY`: Servier Medical Art terms forbid bots, so the tool only prints the search link; the user downloads, then `add FILE --title ... --author "Servier Medical Art" --source URL --license CC-BY-4.0 --out DIR`.
CDC items carry extra conditions (credit CDC and photographer, free-availability statement, no-endorsement line, no CDC logo, no change to the substance); `asset_manifest.py` adds the no-endorsement sentence to the credit line. Source choice and per-library terms: `references/asset-sourcing-and-composition.md` section 4. Refresh the BioArt index occasionally with `scripts/bioart_index.py 1100`.

Attribution template (credits slide or figure footer):
"Third party graphical elements were incorporated into Figure X from [source] under [license]." For CC BY-SA add: "Figure X is released under CC BY-SA."

Warning: never mix CC BY-SA/NC art into a product released under another license without telling the user.

## 4f. Localise for Vietnamese audiences (people, places, maps, motifs)
Default for any figure, poster or slide aimed at people in Vietnam. Rules, evidence and sources: `references/localisation-vn.md` (checked 2026-11-24).
1. Surface fit: Vietnamese people (varied age and sex, everyday clothes, no stereotype costume), local objects and settings (chum, vại, bể nước, lọ hoa, bát kê chân chạn, nhà ống, xe máy), tropical climate; regional word pairs such as bọ gậy (lăng quăng). Deep fit: who acts and with what message; local facts carry a source.
2. People: kit assets `assets/vn/` (original, CC0, faceless flat; index.json), then Pixabay or own consented photos; never show a recognisable person as ill. Open medical libraries have no Vietnamese people.
3. Maps: `scripts/vn_map.py watermark|highlight|choropleth` on 34-unit boundaries (from 1/7/2025, Nghị quyết 202/2025/QH15). Always the full extent with Quần đảo Hoàng Sa and Quần đảo Trường Sa labelled; state boundary source and vintage; data dated before 1/7/2025 is re-aggregated or drawn on the 63-unit map with its vintage. Choropleth: rates, 5 quantile classes, Vietnamese number format. Sanctions: Nghị định 18/2020/NĐ-CP as amended (consolidated text 72/2026/VBHN-NĐ-BNNMT, 20/7/2026 per pbgdpl.cantho.gov.vn; the signed chinhphu.vn PDF leaves the date blank), looked up again before publishing. `--text-scale` defaults to 1.7, which keeps a standalone map at the 15 px lint floor; for an inset set it so size times figure scale stays at 15 px or more, add `--ward-label none`, and run `svg_figure_lint.py`. `--labels` drops names that would overlap and lists them; label those in a callout or an inset. Ward maps: `scripts/vn_ward_map.py`; for 1 to 8 wards zoom to them and their neighbours (default) with province and national locators, never a whole-city map with a tiny dot.
4. Motifs: `scripts/vn_patterns.py` (trống đồng, sóng nước, mây, sen, ca rô) at opacity 0.04 to 0.10, corners or bands only, one family per piece, none in journal figures; no emblem, flag or Party symbol.
5. Lint: `svg_figure_lint.py` errors on a map without both archipelago labels and on motif opacity above 0.12, and measures text inside placed assets at rendered size.
6. Test pictograms with 5 to 10 local people; redesign items under 66.7% correct.

## 5. QA before delivery
- Render every page and view it: overflow, overlap, grid misalignment, broken Vietnamese diacritics (font verdict by glyph table, §0).
- grep leftover placeholders: lorem, ipsum, xxxx, "this slide layout".
- Contrast: no reliance on red/green; text on photos has a dark/light overlay.
- Poster: type sizes meet §2; images ≥ 600 dpi for print.
- Credits: template + each third-party image under the right license.
- Numbers: each has a source; none -> [TBD].
- Text passes `vn-output-hygiene` (run `<this skill's base dir>/../vn-output-hygiene/scripts/check_ai_chars.py` on the delivered file; must print "clean").
