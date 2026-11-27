# Figure quality rubric (self-drawn SVG and BioRender drafts)

Score each criterion 0 (absent), 1 (partly), 2 (done). Ship at 14/18 or more with no 0 on criteria 1, 2, 7, 8. Score the draft and one reference figure (section 4c) side by side, then fix the lowest items first.

| # | Criterion | 2 points when | Evidence |
|---|---|---|---|
| 1 | One message | Title states the process; one main loop or path; a reader can retell it in one sentence | Rougier 2014 rule 1 (know your message) |
| 2 | Reading path | Numbered step badges on the path, arrows in one direction, entry and exit labelled; no crossing arrows | Jambor 2021 (guide the eye, clear arrows); BioRender Disease Mechanisms templates (observed) |
| 3 | Facts on the diagram | Key numbers sit next to the step they describe (direct labels), not in a separate block the eye must match | Jambor 2021 (direct labelling); observed |
| 4 | Context | Where it happens is visible: compartment, boundary or tinted zone; time shown as a strip when timing matters | Observed (tissue or cell ground, membrane line); Midway 2020 |
| 5 | Visual hierarchy | At most 4 text sizes; title, step labels, body, source; nodes have similar visual weight | Rougier 2014; Midway 2020 |
| 6 | Colour | One identity hue plus one dark neutral for arrows and badges; warning colour only with a word; passes colour-blind check; text contrast at least 4.5:1 | Wong 2011 (colour blindness); design system tokens |
| 7 | Accuracy and source | Every number traceable to the source line; species names italic; units written; "not to scale" stated where relevant | Jambor 2021; nomenclature convention |
| 8 | Legibility at use size | Smallest text at least 15 px on a 1600 px canvas (about 9 pt when the figure is 16 cm wide); Vietnamese diacritics render; nothing clipped | Rougier 2014 |
| 9 | Clean craft | Consistent stroke weights (2 to 3.5 px), aligned to a grid, white space between groups, no stray marks; borrowed icons from one family, recoloured, similar size per role | Observed; design system; Jambor and Bornhäuser 2024 |

References (all checked with verify_refs.py on 2026-11-24)
- Rougier NP, Droettboom M, Bourne PE. Ten simple rules for better figures. PLoS Comput Biol. 2014;10(9):e1003833. doi:10.1371/journal.pcbi.1003833
- Jambor H, Antonietti A, Alicea B, et al. Creating clear and informative image-based figures for scientific publications. PLoS Biol. 2021;19(3):e3001161. doi:10.1371/journal.pbio.3001161
- Wong B. Points of view: Color blindness. Nat Methods. 2011;8(6):441. doi:10.1038/nmeth.1618
- Jambor HK, Bornhäuser M. Ten simple rules for designing graphical abstracts. PLoS Comput Biol. 2024;20(2):e1011789. doi:10.1371/journal.pcbi.1011789
- Midway SR. Principles of effective data visualization. Patterns. 2020;1(9):100141. doi:10.1016/j.patter.2020.100141
