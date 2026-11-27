# House palette (default visual identity)

Use when the venue, organisation or deck has no identity of its own. A team design system, when one is set, takes precedence. These are the same values that `scripts/svg_figure_lint.py` checks by default and that architecture-design-kit `diagram-design` uses as its house skin.

## Type
- Be Vietnam Pro for everything (covers the full Vietnamese set); weights 400, 600, 700.
- Monospace only for Latin technical labels (ports, URLs, code): Geist Mono.
- No gradients, no drop shadows, no decorative glyph separators.

## Colour tokens

| Token | Value | Use |
|---|---|---|
| surface | #ffffff | page and slide background |
| surface-alt | #f2f7fb | panels, table stripes |
| tint | #dcebf6 | light fills, highlight bands |
| primary | #0e6ba8 | focal element, 1 to 2 per figure; links |
| navy | #0b2e4f | headings, strong lines, arrows |
| ink | #1c2733 | body text |
| muted | #5a6b7b | secondary text, captions |
| line | #d5e1ec | hairlines, borders |
| accent-warm | #a8510d | the one warm contrast, sparingly |
| blue-light | #9cc3e4 | secondary data series |
| blue-mid | #4f93c9 | tertiary data series |

Contrast on white (WCAG 2.x, computed 2026-11-22): ink 15.14, muted 5.49, primary 5.70, navy 13.83. Data charts follow dataviz for colour order and checks.
