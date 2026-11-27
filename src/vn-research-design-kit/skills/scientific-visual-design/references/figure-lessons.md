# Figure lessons log

Generalisable design lessons learned by comparing our drafts with BioRender templates (viewed, never copied) and with published figures. One dated entry per comparison; keep the 30 most useful, merge duplicates. Do not record icon shapes or layouts specific to one template.

## 2026-11-24 Dengue transmission cycle (v1 to v2)
References viewed (BioRender template pages, free search):
- Dengue Virus Life Cycle (BioRender Disease Mechanisms): https://app.biorender.com/biorender-templates/details/t-652e91ffaa432a0b36bc9caa
- Malaria Transmission Cycle (BioRender Disease Mechanisms): https://app.biorender.com/biorender-templates/details/t-5e629f969501410088a0156b
- Mosquito-Borne Diseases (community template): https://app.biorender.com/biorender-templates/details/t-689f5f1b1104ca3a2ef80b02
Lessons:
1. Number the steps with dark filled badges placed on the path; the reader follows numbers, not hunts arrows.
2. Put each fact next to the step it belongs to; the v1 fact boxes below the loop made the reader match text to arrows.
3. Name the loop in its centre; empty centres read as unfinished.
4. Show context: a tinted ground or boundary for where the process happens, and label entry and exit points.
5. When timing matters, draw a time strip (not to scale, say so) with brackets for windows such as infectiousness.
6. Flat filled shapes with a recognisable feature (Aedes: dark body, white bands) read better than thin outline icons at figure scale; give the nodes similar visual weight.
7. Italicise genus and species names, including inside titles.
8. Arrows and badges in one dark neutral; one identity hue for objects; warning colour only with a word.
9. Header pattern: small category eyebrow, bold title, a thin accent block; keeps a series of figures consistent.
10. Keep to 4 text sizes (here 38, 22, 18, 15 px on a 1600 px canvas); the first v2 had 10 sizes and two 14 px labels, caught by `svg_figure_lint.py`.
Score (figure-quality-rubric.md): v1 11/18 (reading path 1, facts on diagram 0, context 0, accuracy 1 for non-italic Aedes, craft 1); v2 17/18 (context 1: time strip but no host or environment zone). Remaining gaps: no host-cell stage; icons simpler than a professional library.

## 2026-11-24 Dengue v2 to v3: composing with licensed assets
Assets: fever_mosquito (DBCLS TogoTV via Bioicons, CC BY 4.0, unmodified); patient (Marcel Tisch via Bioicons, CC0, recoloured flat); 8 Health Icons (CC0, recoloured).
Lessons:
11. Draw the structure, borrow the objects: a professional organism illustration lifts the whole figure more than any amount of hand-drawn detail.
12. Keep realistic organisms in their natural neutral colours; recolour only pictograms to the palette hue.
13. Flatten gradients when recolouring people and organs; the design system has no gradients.
14. One icon family for all small icons (here Health Icons), same size per role (40 px for bullets, 34 px for minor notes).
15. Put the credit line on the figure itself while drafting; move it to the legend only at journal submission.
Score: v3 18/18 on the rubric; lint clean (asset colours reported separately).

## 2026-11-24 Dengue v3 to v4: NIH BioArt assets
Assets: BioArt 11 Aedes Feeding and BioArt 390 Person Standing (grey variant), both public domain; Health Icons as before.
Lessons:
16. Raster illustrations need their transparent margin trimmed before fitting, or they shrink inside the slot (svg_place.py now trims).
17. A grey variant of a person sits well on a blue palette without recolouring a detailed illustration.
18. CDC PHIL illustrations often include baked-in captions and grey backgrounds; good for slides as photos, weaker as composition parts.
19. Servier cannot be fetched by script (terms forbid bots); plan Servier assets as a manual download step.

## 2026-11-24 Dengue v4 to v5: localised for Vietnam
Assets: Vietnamese woman and 8 household breeding sites drawn new for the kit (assets/vn, CC0); Vietnam map from vn_map.py (34 units, MIT data); trống đồng seal and sóng nước band from vn_patterns.py at opacity 0.07; BioArt Aedes and Health Icons kept.
Lessons:
20. Replace generic or foreign-looking people first; a faceless flat Vietnamese figure in everyday clothes fits better than a detailed figure from another context.
21. Show the local objects the message is about (chum, bể, lọ hoa, bát kê chân chạn, lốp xe, đĩa lót chậu cây, khay tủ lạnh, gáo dừa) in one row of equal circles with two-line labels; each item needs a source.
22. A small map inset needs labels sized for the inset: archipelago labels on two lines, text-scale chosen so they render at 15 px or more, ward named in the layout instead of inside the map.
23. Lint must measure text inside placed assets at rendered size (min of width and height scale); the nominal size inside the asset misleads.
24. Keep motifs out of text zones: a drum seal in the empty header corner and a wave band below the footer add place without competing.
Score: v5 18/18 on the rubric; lint clean. Not yet tested with local users (localisation-vn.md section 6).

## 2026-11-24 Ward maps: zoom to the focus
25. One ward on a whole-city map is a dot; when the figure is about 1 to 8 wards, zoom to them and their neighbours, name the neighbours and add a km scale bar, and move the city and the country into small locators (vn_ward_map.py zoom view, the user's request).
26. Neighbours from independently simplified boundaries need a vertex-to-edge distance test; vertex-to-vertex missed 5 of 8 neighbours of one Hà Nội ward.
27. Place a neighbour's name at the centre of its visible part and skip it if that point falls inside the focus ward.
