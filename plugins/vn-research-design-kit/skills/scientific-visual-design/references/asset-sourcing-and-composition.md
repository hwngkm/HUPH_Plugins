# Composing figures from existing illustrations, icons and stock

Method: own layout and message, borrowed objects. Draw the structure (title, steps, arrows, panels, timeline, text) yourself; place licensed objects (organisms, people, organs, icons) into slots; harmonise them; credit them. Licence terms below were checked on 2026-11-24 on the providers' own pages; re-check before a publication decision. Not legal advice.

## 1. Choose the source by intended use

| Source | Licence (typical) | Modify and combine | Credit | Journal CC BY (PLOS, BMC, many OA) | Subscription journal, thesis, poster |
|---|---|---|---|---|---|
| NIH BioArt Source (bioart.niaid.nih.gov) | Per entry: 936 of 964 public domain, 28 CC BY (index 2026-11-24) | Yes; keep accuracy | Suggested line under the image for every entry | Yes | Yes |
| CDC PHIL and cdc.gov | Most items public domain; contractor, state, stock items may be copyrighted | Crop, recolour yes; no change to substance | Credit CDC and photographer, free-availability statement, no-endorsement line, no CDC logo | Yes for PD items | Yes |
| Servier Medical Art / SMART | CC BY 4.0 | Yes; say "adapted" when changed | "Image provided by / adapted from Servier Medical Art (https://smart.servier.com/), licensed under CC BY 4.0" | Yes | Yes |
| Bioicons (bioicons.com) | Per icon: CC0, MIT, BSD, CC BY 3.0/4.0, CC BY-SA | Yes; CC BY needs credit and changes stated | Per icon, name + author + licence | Yes except CC BY-SA (ask) | Yes |
| Health Icons (healthicons.org) | Icons CC0 (LICENSE in repo; some mirrors label MIT) | Yes | Not required; credit for provenance | Yes | Yes |
| PhyloPic, SciDraw, Reactome icons | Per item (CC0, CC BY, some NC) | Yes unless ND | Per item | Only CC0/CC BY items | NC items only non-commercial |
| Wikimedia Commons | Per file (PD, CC BY, CC BY-SA) | Yes unless ND | Per file | PD/CC BY yes; BY-SA ask | Yes |
| Noun Project | Free: CC BY 3.0 with credit; Pro: royalty-free without credit | Free plan: editing tools limited, licence allows adaptation | "Icon name by Creator from Noun Project" | CC BY icons yes | Yes |
| Freepik / Flaticon | Own licence; free users must credit | Combine with own work so the asset is not the main element of a product | "Designed by Freepik" (free plan) | No (cannot relicense as CC BY) | Yes with credit |
| Canva elements | Canva Content License | Only inside an original Canva design; colour change or crop alone counts as standalone use | Not required | No | Inside the Canva design only |
| Shutterstock | Standard or Enhanced licence (terms effective 5 Oct 2026) | Modify allowed; editorial-only content must keep its context | Required only for editorial uses ("Artist/Shutterstock.com") | No without written permission (licence cannot be sublicensed as CC BY) | Yes within licence; Standard print cap 500,000 copies |
| BioRender (free plan) | Basic License | Only inside BioRender | "Created with BioRender.com", watermark | No | Unpublished thesis, posters, teaching only (section 4b) |

Hard stops
- ND (no derivatives) licences: never composite.
- Stock photos of people: Shutterstock forbids depicting a model as suffering from or being treated for an ailment; avoid patient-like scenes from stock.
- Editorial-only stock: never alter or reuse outside a news context.
- Unknown or "found on Google" images: drop them; publishers treat unattributed web images as copyrighted (Annual Reviews figure permission guide).
- Do not feed stock content to AI generators or training (Shutterstock licence forbids it).
- Shutterstock, Freepik and Canva content can never go into a figure that a CC BY journal will publish without written permission; PLOS requires proof the owner agreed to CC BY for third-party content.
- Paid sources: default to free sources; name the paid option and its cost driver only when no free asset fits, and let the user decide.

## 2. Workflow
1. Message and layout first (`figure-quality-rubric.md` criteria 1 to 4): sketch the reading path, steps, timeline, panels. Mark asset positions as `<rect id="slot-NAME" .../>` in the layout SVG.
2. Find assets with `scripts/asset_library.py search QUERY` (section 4), in this order: public domain (NIH BioArt, CDC PHIL) and CC0 (Health Icons, Bioicons CC0), then CC BY (Servier, Bioicons CC BY, Noun Project free), then the user's own licensed stock if the use allows. Prefer SVG; raster only for photos.
3. Record each asset in `manifest.json`: slot, file, title, author, source URL, licence, modified, recolor.
4. Check: `python3 <skill>/scripts/asset_manifest.py manifest.json --use <use>`; fix every BLOCKED, read every CHECK.
5. Place: `python3 <skill>/scripts/svg_place.py layout.svg manifest.json out.svg` (fits each asset to its slot, prefixes ids, recolours icons to the palette and flattens their gradients).
6. Harmonise (Jambor and Bornhäuser 2024, rule on consistent pictograms): one icon family per figure; icons recoloured to one palette hue; organisms may keep natural neutral colours; similar visual weight and size per role; same stroke style; never mix flat icons with photos in one panel.
7. Credit line on the figure (or in the legend for journals), generated by `asset_manifest.py`; say "adapted" for recoloured or edited CC BY assets.
8. Lint and look: `svg_figure_lint.py`, render to PNG, check at use size, score with the rubric, log lessons.

## 4. Free libraries wired into the skill (`scripts/asset_library.py`)
Checked 2026-11-24. One request at a time; no bulk mirroring.

| Source | Reach | Licence and conditions | Credit the tool writes |
|---|---|---|---|
| NIH NIAID BioArt Source | Offline index `data/bioart_index.json.gz` (964 entries: 936 public domain, 28 CC BY from the Human Reference Atlas; mostly PNG in up to 12 colour variants, a few SVG). Download via bioart.niaid.nih.gov/api. Refresh: `bioart_index.py 1100`. | Each entry carries its own licence; terms allow educational, research and commercial use and ask users to keep illustrations accurate. | "Illustration from NIAID NIH BioArt Source (bioart.niaid.nih.gov/bioart/ID)" below the image; journals: collection, submission date, title, source, URL. |
| Health Icons | npm `@iconify-json/healthicons`, cached on first use. Filled, outline and negative styles. | CC0. | None required; credit line names healthicons.org for provenance. |
| Bioicons | GitHub index, cached on first use. | Per icon: CC0, MIT, BSD, CC BY, CC BY-SA. | Per icon from the manifest. |
| CDC PHIL | No search API. Find a PID with WebSearch "site:phil.cdc.gov TERM" or in a browser, then `phil PID` reads the item page, refuses items not stated public domain, saves the low-res JPG or `--hires` TIFF as PNG. | Public domain items: credit CDC and the photographer, say the image is free on the CDC site, add a no-endorsement line, never use CDC or HHS logos, never alter the substance (crop and recolour are fine). Copyright-protected or third-party items need the provider's permission. | "Source: CDC/PHOTOGRAPHER, Public Health Image Library (PHIL ID), available free at phil.cdc.gov" plus the no-endorsement sentence. |
| Other CDC pages (cdc.gov) | Browser or WebFetch per page. CDC Media Library API returns almost nothing since the site reorganisation; do not rely on it. | Same CDC conditions; most content public domain, but contractor, grantee, state and stock content may be copyrighted: check each item. | "Source: CDC" or "Materials developed by CDC", availability statement, no-endorsement line. |
| Servier Medical Art (SMART) | Never by script: its terms forbid bots and scrapers. `servier QUERY` prints the search link; the user downloads the PNG or the PPTX kit (editable shapes); `add FILE ...` records it. | CC BY 4.0; state changes; no implied endorsement; Servier logos excluded. | "Image provided by (or adapted from) Servier Medical Art (https://smart.servier.com/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)". |

Choosing among them
- Organisms, people, cells, organs in a figure: BioArt first (public domain, consistent flat style, colour variants; pick the grey variant to match a blue palette), then Servier.
- Small pictograms for actions and settings (prevention, care, equipment): Health Icons, recoloured to the palette.
- Real photographs (vector species, lesions, laboratory scenes) for slides or reports: CDC PHIL. PHIL illustrations often carry baked-in labels and grey grounds; crop or prefer BioArt for compositions.
- Molecular and lab equipment detail: Bioicons, then Servier.
- Mixing: keep one illustration family per figure where possible; if BioArt and Servier meet, use the same colour variant family and similar line weight.

## 3. Evidence
- Jambor HK, Bornhäuser M. Ten simple rules for designing graphical abstracts. PLoS Comput Biol. 2024;20(2):e1011789. doi:10.1371/journal.pcbi.1011789 (pictograms of similar appearance; sketch to draft to final).
- Jambor H, et al. 2021 (figure-quality-rubric.md) for colour, labels and accessibility.
- Provider terms: shutterstock.com/license; freepik.com/ai/docs (licenses and attribution); canva.com/help licenses and commercial use; smart.servier.com (Using SMART images); bioart.niaid.nih.gov/terms; phil.cdc.gov item pages; github.com/duerrsimon/bioicons README; github.com/resolvetosavelives/healthicons LICENSE; thenounproject.com legal and pricing; journals.plos.org licenses and copyright; Annual Reviews figure permission guide.
