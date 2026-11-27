# Canva branch (moved from SKILL.md §9 in kit 0.6.1)

Use when the user wants a Canva template/design, AI backgrounds, or to keep editing in Canva. The `canva:canva-edit-design` skill describes older tools and understates gaps: follow this section.

**Entry points**
| Goal | How | Result |
|---|---|---|
| Existing Canva template | `create-design` (Vietnamese brief + per-slide outline), poll `get-create-design-async-job` | ~1 min; editable, Vietnamese renders correctly |
| The user's .pptx into Canva | The user drags the file into Canva, then `search-designs` for design_id | Not via API: upload says "Unsupported file format PPTX"; PDF upload yields only a fileId; `import-design-from-url` needs a public link (never push files to public hosts). Manual import ~80% faithful (12/15 slides of v5); fixes below |
| Slidesgo template | The user opens its Canva version in their account, then `search-designs` | untested |
| Brand template | `search-brand-templates` (needs Brand Templates plan) | untested |

**Mandatory after `create-design`** (real failures): read all text with `read-design` and compare with the user's sources before anything else.
- AI invents data and model names (fake chart 0.72/0.71, "mBERT" not in the study) -> delete the whole chart (bars, labels, axes, grid), insert the real figure.
- Vietnamese misspellings ("trực" for "trục"), gibberish ("bể gây"), stock photos with fake text.
- Text box shorter than font size -> overlapping lines: reduce size and spread positions.

**Fixes after PPTX import** (deck v5, 11/2026). Import from the latest approved version. Canva replaces embedded fonts with its own, so PPTX embedding bugs don't carry over, but sizes and numbers do.
- Compare pairwise: LibreOffice render of the PPTX vs `export-design` PDF, slides side by side.
- Fonts: Inter becomes "Inter 18pt" (still full Vietnamese; check with `pdffonts`). Transitions/animations are lost and the API can't set them -> the user picks one (Dissolve/Fade) for all pages in the editor.
- Lost inner padding of text inside shapes -> text touches edges. Fix: `insert_shape` same colour at the old frame, shrink + move the original text-shape inside, then `layer_element` the original to `front` (front, not new-to-back, because the new shape's id is unknown -> whole page in 1 call).
- Long footer touching the left edge: same fix (1920×48 frame same colour, text-shape 1560 wide at left 60), bring the page-number box to front last.
- Image lost circle frame: `replace_shape` with circle path (M0 r A r r 0 1 0 2r r A r r 0 1 0 0 r Z, viewBox 2r×2r).
- No vertical centring: `update_text_anchoring` errors on shapes -> centre horizontally + prepend "\n" via `find_and_replace_text`, adjust size.
- Cramped paragraphs -> `format_text` line_height 1.3-1.4.
- Full `design_content` of 12 pages reaches ~300k chars: let the tool save to file and filter with python (e.g. elements with top > 950 = footer); never read it inline.

**Figures, illustrations, backgrounds**
- The user's figures: crop PNG ≥ 300 dpi from PDF (`pdftoppm -r 300` + PIL crop) -> `create-upload-url` -> `curl -X POST -H "Content-Type: application/octet-stream" --data-binary @fig.png "<uploadUrl>"` -> `mediaId` -> `insert_fill`. Each upload URL is single-use.
- Science Figures: `upload-asset-from-url` with `https://cdn.sciencefigures.org/svg/color/<name>.svg` (name from `/figure/<id>/<name>/`; search `sciencefigures.org/search/<keyword>/`). SVG stays vector on export despite 320px metadata. Always add attribution. Preview candidates: curl SVG (cdn.sciencefigures.org reachable) -> render PNG -> comparison strip; drop off-palette ones (e.g. rainbow neural_network on a green deck).
- Attribution via `add_text` uses Canva's default font (can't change) -> write unaccented English ("Illustration: Science Figures (sciencefigures.org)"); `format_text` 14px, deck's secondary text colour, right-aligned; box 500 wide; ≥ 8px above footer (e.g. top 1004 when footer at 1032).
- Placement: empty band at slide bottom, right edge aligned to content margin (1792); people figures < 200px tall look lost -> prefer wide/round art for low bands.
- Backgrounds: `generate-image` (LANDSCAPE_16_9, state dominant colour + "no text, no people") -> `update_fill` with `locator_id` = page id (whole page) or panel id. Dark mass under the title -> `flip_media` on the page.
- Illustrations on clean backgrounds; over photos they clutter -> switch the panel to a light fill first.

**`edit-design` API** (verified): open a transaction with `read-design` `open_transaction: true`; one `page_index` per call; inspect the returned thumbnail each time.
- Works: delete_element, insert_fill, update_fill, add_text, format_text, position_element, resize_element, flip_media, insert_shape, add_page, update_opacity, find_and_replace_text, layer_element, replace_shape.
- Doesn't: transitions/animation, font family change, `update_text_anchoring` on shapes.
- `resize_element` on shapes (not text) needs both width and height.
- Same edit on many pages (e.g. footer): perfect one page first, then parallel calls per page in the same transaction.
- `add_text` defaults to 16px black in a non-template font -> `format_text` immediately.
- `commit` is permanent: show the user thumbnails and get approval first.

**Export & check**
- `get-export-formats` then `export-design`; curl the URL (export-download.canva.com reachable).
- PDF: inspect all + zoom on figures; `pdffonts` for fonts.
- PPTX (when the user needs PowerPoint): Canva writes names like "Roboto Bold", "Arimo Italics" but embeds fonts (`ppt/fonts/*.fntdata`), so it opens correctly elsewhere; run `pptx_inventory.py` (handles style suffixes). Canva transitions don't carry into PPTX.
