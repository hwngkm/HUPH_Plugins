# Design of the 3D map (network3d.html)

Checked 2026-11-24. Library: 3d-force-graph 1.80.1 (Vasco Asturiano, MIT, bundles three.js and d3-force-3d), vendored in `scripts/vendor/` with its licence so the file works offline; for a hosted artifact load the same pinned version from cdn.jsdelivr.net instead of publishing the vendored file.

## Direction
- Idea: a private observatory. Papers are bodies in a dark room; size is attention (chosen metric), colour is family (cluster, year or role), threads are relations, moving particles show the direction of citation.
- Dark-first, not black: surfaces are smoky aubergine graphite (#0d0b11 to #1a1622 radial), never #000. Material Design recommends dark grey surfaces (#121212) over black because shadows and depth stay visible and light text strains less; elevation is shown by lighter surfaces, here glass panels (translucent, blurred, 1 px light border).
- Desaturated jewel tones for clusters (jade #7cd1b8, lapis #8fa6f2, rose quartz #f0a3b8, amethyst #c3a3f0, sand #e3c98f, aqua, coral, sage): saturated colours vibrate on dark surfaces; Material desaturates accents to keep at least 4.5:1 for text. All cluster colours reach 7.5:1 or more on #1a1622.
- Pearl text #ece7f1 (14.6:1) rather than pure white; secondary text #a59fb3 (6.9:1); smallest text #a39cb2 (5.6:1 on the glass panel). Year scale runs from #81759f (4.2:1, older and dimmer) to pearl (newer and brighter), above the 3:1 non-text minimum.
- Type: Cormorant Garamond (high-contrast serif) for the title, the paper name and focused labels; Manrope for interface and numbers with tabular figures. The page loads no web fonts, so opening it sends no request to Google and exposes no viewer IP; it uses these faces only if installed locally, otherwise Georgia and the system sans (Be Vietnam Pro if present). Both faces have a Vietnamese subset if a user installs them.
- Not colour alone: link types differ by curvature (direct citation straight with arrows and flowing particles, co-citation and coupling arced opposite ways, similarity arced more) and are named in the panel with drawn samples.

## Interaction
- Orbit controls: drag to rotate, right drag to pan, wheel to zoom; slow auto-rotation until the first touch (off under prefers-reduced-motion, which also stops particles and camera flights).
- Hover dims everything except the paper and its neighbours; click flies the camera to the paper and opens the drawer (metrics in tiles, percentile bar, TLDR, links, every relation grouped and clickable).
- Labels are HTML, so text stays sharp: input papers, large suggestions, hovered and selected papers; they fade with distance and drop when they would overlap.
- Layouts: network (force simulation started from a seeded 3D spring layout so the map is reproducible) and timeline (x fixed by year). "Toàn cảnh" frames the body of the network and ignores isolated or far outlying papers.
- Keyboard: Space toggles rotation, R frames the view, Esc closes the drawer. Panels become bottom sheets under 900 px.
- WebGL missing: the page says so and points to the 2D `network.html`.

## Sources
- Material Design, Dark theme (m2.material.io/design/color/dark-theme): #121212 surface, desaturation, elevation by lighter surfaces.
- Android Wear OS colour guidance (developer.android.com): saturated colours vibrate on dark backgrounds.
- Datawrapper, background colour of data visualisations (datawrapper.de/blog): backgrounds desaturated and very dark or very bright.
- WCAG 2.2, 1.4.3 contrast minimum 4.5:1 for text and 1.4.11 non-text contrast 3:1.
- 3d-force-graph README and package.json (unpkg.com, cdn.jsdelivr.net): API, MIT licence.
