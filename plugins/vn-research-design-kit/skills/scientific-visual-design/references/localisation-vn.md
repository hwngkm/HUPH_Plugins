# Localising figures for Vietnamese audiences

Checked 2026-11-24. Re-check laws, administrative units and licence terms before each public release.

## 1. Why localise (evidence)
- Cultural sensitivity has two layers. Surface structure: people, places, objects, language, clothing that the audience recognises. Deep structure: beliefs, habits, environment and history that change how a message is understood. Surface fit raises acceptance; deep fit drives effect (Resnicow et al. 1999).
- Pictogram comprehension falls with low health literacy, limited language proficiency and little schooling, so health pictograms are developed locally and tested on the target audience; Dowse et al. 2023 tested locally developed pictograms with low-literacy adults against the International Organization for Standardization criterion of 66.7% correct comprehension.
- Decoration is not neutral: embellishment tied to the topic can improve long-term recall without hurting accuracy (Bateman et al. 2010); recognisable objects and human-like elements make visualisations more memorable (Borkin et al. 2013). Decoration unrelated to the message only adds load.

## 2. What to change (surface) and what to check (deep)
| Layer | Do | Avoid |
|---|---|---|
| People | Vietnamese people of varied age and sex, everyday clothes (áo cánh, áo phông, polo, blouse y tế), black hair, natural skin tones, dép | everyone in nón lá or áo dài; rural-only or poverty-only scenes; caricature faces |
| Home and objects | chum, vại, bể nước, lọ hoa (bàn thờ), bát nước kê chân chạn, chậu cây cảnh, xe máy, nhà ống | Western suburban houses, bathtubs, lawns as default |
| Environment | tropical rain season, urban alleys (ngõ), markets, ward health stations (trạm y tế phường) | snow, autumn leaves; one region shown as the whole country |
| Words | regional pairs when both audiences read it: bọ gậy (Bắc) / lăng quăng (Nam); "muỗi vằn" next to *Aedes* | untranslated jargon; English-only labels |
| Deep structure | message fits who acts (household, tổ dân phố, cán bộ y tế phường); campaign lines people already know | blaming households; claims without a Bộ Y tế or WHO source |

Every local fact on a figure needs a source like any number: breeding sites, campaign messages, seasons, case counts. No source: [TBD] or leave it out.

## 3. People: sources and licences
Open medical libraries (NIH BioArt, Servier, Health Icons) have no Vietnamese people. Options in order:
1. Kit assets `assets/vn/` (original, CC0): faceless flat people (phụ nữ trung niên, nam giới, người cao tuổi, trẻ em, cán bộ y tế phường) and household breeding sites. Index: `assets/vn/index.json`. Recolour clothes with svg_place `recolor` dict; keep skin and hair.
2. Draw new flat figures the same way (geometry, no tracing): faceless, 160 x 320 canvas, ground at y 300.
3. Pixabay photos of Vietnamese people: free, no attribution, modification allowed; not sold unaltered or as stock; recognisable people not shown in an immoral, offensive or illegal way; no use that misleads or suggests endorsement (pixabay.com/service/license-summary/, /service/terms/). Never show a recognisable person as ill or as a patient.
4. Canva free elements: allowed inside a Canva design; exporting a lightly edited element (recolour or crop only) counts as standalone use. Keep them inside Canva-made products.
5. Own photos: written consent from each recognisable person; for minors, a parent or guardian. Prefer backs, hands, distance.
6. Paid stock (Shutterstock): §4d hard stops apply (no CC BY relicensing, no model shown as ill).

## 4. Maps of Vietnam
Legal (look up again before publishing): Nghị định 18/2020/NĐ-CP on administrative sanctions in surveying and mapping, amended by Nghị định 04/2022/NĐ-CP and Nghị định 228/2026/NĐ-CP (dated 25/6/2026, in force 15/8/2026); consolidated text 72/2026/VBHN-NĐ-BNNMT, dated 20/7/2026 per pbgdpl.cantho.gov.vn and listed on mae.gov.vn; the signed PDF on chinhphu.vn leaves number and date blank (Bộ Nông nghiệp và Môi trường, mae.gov.vn). Điều 11 sanctions publishing or circulating maps that omit or misstate national sovereignty and maps with wrong administrative boundaries; penalties include fines, recall or correction of the product. Read Điều 4 for whether the stated fines are for individuals or organisations before quoting amounts.
Rules for every map in a figure, slide or poster:
- Full national extent, Quần đảo Hoàng Sa and Quần đảo Trường Sa drawn and labelled in Vietnamese. An inset that crops them out is not allowed; zoom to a province with a small full-country locator instead.
- Administrative units as of the data date. From 1/7/2025: 34 provincial units under Nghị quyết 202/2025/QH15 (then 28 tỉnh, 6 thành phố). The count stays 34 but status and names change: Đồng Nai, Quảng Ninh and Bắc Ninh became thành phố trực thuộc trung ương in 2026, so from 20/9/2026 there are 9 thành phố and 25 tỉnh (Nghị quyết 30/2026/QH16, 36/2026/QH16, 39/2026/QH16). Use the unit names valid on the data date; check the dataset release table before each map. Data dated before 1/7/2025 is either re-aggregated to the 34 units (only when the old units nest in the new ones) or drawn on the 63-unit map with that vintage stated. Never mix.
- Boundary source and vintage on the figure (vn_map.py writes it).
- Choropleth: rates, not counts, unless the point is burden; quantile classes for epidemiological rates (Brewer and Pickle 2002), 5 classes, sequential single hue, class labels "X đến dưới Y" in Vietnamese number format, unit and denominator in the legend; mark missing data in grey with a legend entry.
- Faded locator ("bản đồ chìm"): `vn_map.py watermark` at 6 to 12% under text only where contrast still passes; labels of both archipelagos stay legible.
Ward level (cấp xã): `scripts/vn_ward_map.py --province PP`. When the figure is about 1 to 8 wards, zoom (default): draw only the focus wards and their neighbours, name the neighbours, add a km scale bar, and keep context in two small locators (the province with a box around the zoomed area, and the whole country with both archipelagos labelled). Draw the whole province only when the message is the city-wide pattern (`--view city`, or a choropleth of all wards). `list --near CODE` prints neighbours. Hà Nội 126 wards (51 phường, 75 xã, Nghị quyết 1656/NQ-UBTVQH15) and TP.HCM ship, built at about 20 m tolerance; the source itself is coarse (a single Hà Nội ward has about 230 vertices), so boundaries are schematic. Other provinces: `vn_map_build.py --wards PP`. Ward codes before 1/7/2025 are refused. The tool adds "bản đồ minh hoạ, không dùng xác định địa giới".
Tooling: `scripts/vn_map.py` (watermark, highlight with ward marker, choropleth from CSV `code,value`, codes list); data `data/vn_provinces_34.json.gz` and ward files built by `scripts/vn_map_build.py` from ThangLeQuoc/vietnamese-provinces-database (MIT, built from sapnhap.bando.com.vn). For small insets use `--text-scale` so labels render at 15 px or more after placement, `--ward-label none` and label the ward in the layout. `svg_figure_lint.py` errors when a map (id vn-map) lacks either archipelago label.

## 5. Background motifs
- Use one motif family per piece, at opacity 0.04 to 0.10, in corners, bands or seals, never behind body text or data marks (lint errors above 0.12).
- `scripts/vn_patterns.py`: trống đồng (concentric rings, sawtooth band, dotted ring, 14-ray star; corner or seal), song-nuoc (waves), may (cloud scrolls), sen (lotus), ca-ro (lattice). Drawn as simple geometry, not traced from artefacts.
- Match motif to topic and audience: water waves for water-borne or vector topics, lotus or cloud for calm public-facing pieces, drum for national or heritage framing. Skip motifs in journal figures; keep them for posters, slides, leaflets.
- Never use the national emblem, flag, Party symbols or currency as decoration. Do not label a generic motif as belonging to a specific ethnic group; if a real ethnic textile is used, credit the source and community.

## 6. Test with local users
Before print or wide release, show each pictogram or figure to 5 to 10 people like the audience: ask what it shows (open question), then what they should do. Count correct answers; redesign items under 66.7% (ISO criterion as applied by Dowse et al. 2023). With 5 to 10 testers this is a screen, not a formal ISO test. Record results in the lessons log.

## 7. Dengue example: household breeding sites (sources)
- Bể nước, chum, vại, lu, khạp, giếng; lọ hoa, bát nước kê chạn, lốp xe, vỏ dừa: Bệnh viện A Lưới (Thừa Thiên Huế), "Phòng bệnh sốt xuất huyết", 2017, bvaluoi.thuathienhue.gov.vn.
- Lu, khạp, lọ hoa, phế thải, gáo dừa (miền Nam), chậu cây cảnh: PGS.TS. Trần Như Dương, Viện Vệ sinh dịch tễ Trung ương, via VietTimes (viettimes.vn, post357031).
- Khay nước dưới tủ lạnh và máy lọc nước, bình hoa, đĩa lót chậu cây: Báo Hà Tĩnh (baohatinh.vn, post317109).
- "Mỗi tuần dành 10 phút diệt bọ gậy, lăng quăng": Bộ Y tế via SGGP (sggp.org.vn, post641119); also in a Bộ Y tế letter to Hà Nội, 12/2023, via VTC News.
- Message "Không có lăng quăng, bọ gậy, không có sốt xuất huyết": provincial communication materials (for example Báo Hà Tĩnh).

## References
1. Resnicow K, Baranowski T, Ahluwalia JS, Braithwaite RL. Cultural sensitivity in public health: defined and demystified. Ethn Dis. 1999;9(1):10-21. PMID: 10355471.
2. Dowse R, Okeyo S, Sikhondze S, Khumalo N. Pharmaceutical indication pictograms for low literacy viewers: health literacy and comprehension. Health SA Gesondheid. 2023;28:2192. doi:10.4102/hsag.v28i0.2192.
3. Bateman S, Mandryk RL, Gutwin C, Genest A, McDine D, Brooks C. Useful junk? The effects of visual embellishment on comprehension and memorability of charts. In: Proc CHI 2010. ACM; 2010. p. 2573-82. doi:10.1145/1753326.1753716.
4. Borkin MA, Vo AA, Bylinskii Z, Isola P, Sunkavalli S, Oliva A, et al. What makes a visualization memorable? IEEE Trans Vis Comput Graph. 2013;19(12):2306-15. doi:10.1109/TVCG.2013.234.
5. Brewer CA, Pickle L. Evaluation of methods for classifying epidemiological data on choropleth maps in series. Ann Assoc Am Geogr. 2002;92(4):662-81. doi:10.1111/1467-8306.00310.
