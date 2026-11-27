# diagram-design: full rules moved out of SKILL.md

Kit 0.2.4 moved these sections here verbatim so SKILL.md stays short. Links are relative to the skill folder; read the section the task needs.

## 0. First-time setup, style guide gate

**Before generating your first diagram in a new project, verify the style guide has been customized.**

Do not silently ship default-skinned diagrams into a branded project.

First resolve any project `.diagram-design` marker per [`references/profiles.md`](profiles.md); a successfully resolved marker selects its profile and bypasses this gate. That reference owns failures, the protected default, and save behavior.

Open [`references/style-guide.md`](style-guide.md) and check the default tokens. If they are still the shipped defaults (paper `#f5f5f5`, ink `#2d3142`, accent `#bf4520`), **pause and ask the user**:

> *"This is your first diagram in this project and the style guide is still default. Customize now? Options: (a) website URL, (b) installed skill, (c) local folder/design-system, (d) paste tokens, (e) keep default, (f) load saved profile."*

Then branch per the matching section of [`references/onboarding.md`](onboarding.md); for **(f)** follow [`references/profiles.md`](profiles.md).

**Once the style guide has been customized** (or the user explicitly chose default), skip this gate on later runs. A leading profile header names the copied-in active profile. Without a header, any semantic-role value or typography family differing from shipped defaults means **custom-unsaved**: skip the gate and offer to save it as a profile. All-default tokens with no marker/header trigger the gate. After onboarding, offer to save as a named client profile per `references/profiles.md`.

## 5. Design System

**The design system is skinnable.** [`references/style-guide.md`](style-guide.md) is the single source of truth for colors, typography, tokens, and the default palette; this file names semantic roles (`paper`, `ink`, `muted`, `accent`, `link`, ...). To apply a brand, edit `style-guide.md` or run the URL-based flow in [`references/onboarding.md`](onboarding.md).

> When specs below or in type references mention "ink", "accent", "muted", etc., look up the current hex value in `style-guide.md`.

Type-reference snippets write roles as placeholders: `{ink}`, `{ink @ 0.40}` for a role at an opacity, and `{node-name}`, `{sublabel}`, `{eyebrow}`, `{arrow-label}`, `{title}`, `{callout}` for fonts. Resolve every placeholder against `style-guide.md` before emitting.

### Semantic roles (at a glance)

| Role | Purpose |
|---|---|
| `paper`, `paper-2` | Page bg and container bg |
| `ink` | Primary text / stroke |
| `muted`, `soft` | Secondary text, default arrows, sublabels |
| `rule`, `rule-solid` | Hairline borders |
| `accent`, `accent-tint` | 1-2 focal elements per diagram |
| `link` | HTTP/API calls, external arrows |

**Focal rule:** `accent` goes on 1-2 elements max. Everything else is `ink` / `muted` / `soft`. If you're tempted to accent 4 things, you haven't decided what's focal yet.

**Node treatments** (focal, backend/API/step, store/state, external/cloud, input/user, optional/async, security/boundary): fill and stroke per [style-guide.md § Node type -> treatment](style-guide.md#node-type--treatment).

**Typography (house skin, the default):** Be Vietnam Pro for the H1 title, node names (600) and italic callouts; Geist Mono only for Latin technical sublabels (ports, URLs, field types); Vietnamese eyebrows and arrow labels in Be Vietnam Pro, never uppercase-tracked. Every visual value comes from style-guide.md; the upstream skin (Instrument Serif, Geist, coral) is used only when a user asks for it. Sizes, weights, and the font `<link>`: [style-guide.md § Typography](style-guide.md#typography); per-preset type ramp: [output-spec.md](output-spec.md). When the user asks for offline output, system fonts, or no Google Fonts, follow [style-guide.md § Font source](style-guide.md#font-source).

**Non-Latin labels**, extend the family: [Korean](style-guide.md#korean-labels), [Chinese](style-guide.md#traditional-chinese-labels), [Cyrillic](style-guide.md#cyrillic-labels).

**Mono is for technical content only**, never as a blanket "dev" font, and never JetBrains Mono.

## 6. Core SVG Primitives

Universal building blocks. Type-specialized primitives (lifeline, activation bar, region) live in the relevant type reference linked in the guide. Optional primitives:

- Editorial callouts -> [primitive-annotation.md](primitive-annotation.md)
- Hand-drawn variant -> [primitive-sketchy.md](primitive-sketchy.md)
- Icon set (laptop, server, DB, K8s, Docker, AWS, ...) -> [primitive-icons.md](primitive-icons.md). Browse the gallery at [`assets/icons.html`](../assets/icons.html).
- Terminal / CLI-window variant -> [primitive-terminal.md](primitive-terminal.md)
- Optional explanatory motion -> [animation.md](animation.md)

Exact markup (background, dotted paper, markers, node box, arrow label, legend) and the long form of each connector rule: [`references/primitives-core.md`](primitives-core.md). The static templates (`template.html`, `template-dark.html`, `template-full.html`) already define the background and the `arrow`, `arrow-accent`, and `arrow-link` markers; `template-motion.html` defines only its own prefixed marker, so add the others from primitives-core.md when a motion diagram needs them.

- **Arrows:** `muted` by default, `accent` for the headline path, `link` for HTTP/API and external calls, dashed `5,4` for optional, passive, return, or async. Draw arrows before boxes so lines sit behind nodes.
- **Node box:** an opaque paper mask rect, then the styled box at `rx=6`, a rectangular type tag at `rx=2` (not a pill), the name in Geist 600, and a Geist Mono sublabel.

### Mandatory connector rules

Non-negotiable, and §9 checks each one. Full text and edge cases: [primitives-core.md § Mandatory connector rules](primitives-core.md#mandatory-connector-rules).

1. **Orthogonal only.** Connectors between off-axis nodes are rounded right-angle elbows at `r=8` (`r=6` minimum in tight layouts); a straight `<line>` only when both ends share x or y. Diagonals fail.
2. **Label gap.** Every arrow label (14 characters max, centered on its segment) sits on an opaque mask with a visible 6 to 10px gap from its stroke, beside vertical segments, never on the line.
3. **No overlaps.** No shared or stacked strokes: offset parallel routes by 12px or more, and use the bridge/hop at a single crossing.
4. **Fan attach points.** Connectors on one box edge each get their own point at `L * k / (N + 1)`, 12px or more apart (8px on very small boxes).
5. **No transit behind a non-endpoint box.** Reroute. Only when the box is geometrically unavoidable: dashed stroke (`4,3`), label at the visible end, no marker on the intervening box.
6. **Mask before node.** A label mask must not overlap a node drawn after it; badge masks fully inside a node and masks over earlier zones are fine. From the installed skill directory, verify with `python3 scripts/verify_geometry.py <file>`.

## 9. Pre-Output Checklist (Taste Gate)

Run before producing any diagram.

**Type fit:**

- [ ] If behavior matters, did I choose one semantic pattern before the visual type and load `semantic-patterns.md`?
- [ ] Right visual type for the layout? (§3 visual-type guide)
- [ ] Stated type, pattern, size preset, and planned cuts before drawing, confirmed, or assumptions noted? (§3)
- [ ] Would a table / paragraph do the same job? (If yes, don't draw.)
- [ ] Loaded the matching type reference linked in the visual-type guide?
- [ ] If this is an import, the `diagram-import` checks (four dials, fidelity ledger) are done?

**Remove test:**

- [ ] Can I remove any node? (Would a reader still understand?)
- [ ] Can I merge any two nodes? (Do they always travel together?)
- [ ] Can I remove any arrow? (Is the relationship obvious from layout?)
- [ ] Can I remove any label? (Does color or shape already signal it?)

**Signal:**

- [ ] Accent used on 2 elements or fewer? If more, which actually deserve focal status?
- [ ] Legend covers every type used, and nothing extra?
- [ ] Within the type's complexity budget (§7)?

**Technical:**

- [ ] From the installed skill directory, did `python3 scripts/self_check.py <file>` pass? It covers the accessible-SVG contract (`role="img"`, `aria-labelledby`, `<title>` first, filled and prefixed `<title>` / `<desc>` IDs), single-file safety, document completeness, content inside the viewBox, and motion basics.
- [ ] All six §6 connector rules hold? From the installed skill directory, run `python3 scripts/verify_geometry.py <file>`, then check the rest on the render-and-look PNG (§10).
- [ ] Arrows drawn before boxes, every arrow label on an opaque `fill="{paper}"` rect, legend as a horizontal bottom strip with ~60px of extra `viewBox`, no vertical `writing-mode` text?
- [ ] **`min-width` equals the viewBox width, and the SVG sits in a local `overflow-x: auto` wrapper? (Otherwise a phone scrolls the whole page, or an `overflow: hidden` ancestor clips the diagram with no scrollbar at all. See [output-spec.md](output-spec.md).)**
- [ ] Node origins, dimensions, gaps, padding on the 4px grid; type sizes on the role ramp?
- [ ] If animated, does the complete static/no-JS frame work, does reduced motion hide/disable playback, and is the controller copied verbatim from `assets/template-motion.html`? (verify-motion.py exists only in the upstream repository and is not shipped here.)

**Typography:**

- [ ] Names, title and italic callouts in Be Vietnam Pro (house skin); ports, commands and URLs in Geist Mono; annotation callouts in *italic* ([primitive-annotation.md](primitive-annotation.md)); no JetBrains Mono anywhere?
- [ ] Brand match uses exact public families/weights, verified via `getComputedStyle`; fallbacks disclosed?

## 10. Templates & Variants

Every diagram ships in three variants (see `assets/`):

Only the 5 `assets/template*.html` files carry the house skin. The `example-*.html` files keep the upstream skin (Instrument Serif, Geist, coral `#bf4520`): copy their layout and geometry only, then take every colour and font from `references/style-guide.md` and the templates. Scripts named in the references that are not in `scripts/` (verify-*.py, lint-*.py and similar, about 40 names) exist only in the upstream repository cathrynlavery/diagram-design; here run `scripts/self_check.py` and `scripts/verify_geometry.py`. self_check.py is expected to flag the two gallery pages `assets/index.html` and `assets/icons.html`, which are not diagrams.

| Variant | File pattern | When to use |
|---|---|---|
| **Minimal light** (default) | `assets/template.html`, `example-<type>.html` | Screenshot-ready. Diagram + title. Warm paper. |
| **Minimal dark** | `assets/template-dark.html`, `example-<type>-dark.html` | Dark mode sites, slides, high-contrast posts. |
| **Full editorial** | `assets/template-full.html`, `example-<type>-full.html` | Long-form posts where the diagram is the hero. |
| **Consultant special** (quadrant only) | `example-quadrant-consultant.html` | BCG/McKinsey-style 2×2 scenario matrix. See [type-quadrant.md](type-quadrant.md#consultant-special-22-scenario-matrix). |

**Sketchy variant** (optional, applied to any of the above): a hand-drawn stroke filter for essays, not technical docs. See [primitive-sketchy.md](primitive-sketchy.md).

**Terminal variant** (optional, replaces any of the above): CLI-window chrome for dev-tool posts. Start from `assets/template-terminal.html` and follow [primitive-terminal.md](primitive-terminal.md); examples are named `example-<type>-terminal.html`. Not brand-tokenized, so skip it for onboarded output.

**Animation** (optional presentation layer), see [animation.md](animation.md). Modes are `none` (default), `reveal`, `step`, and `loop`; motion never changes the static meaning or raises the complexity budget.

### To create a new diagram

1. Copy the variant closest to what you want (`assets/template.html` for minimal, `assets/template-full.html` for cards, `assets/template-motion.html` only when motion is requested).
2. If behavior is load-bearing, choose a semantic pattern; then load the matching type reference linked in the visual-type guide.
3. Replace the eyebrow, h1, and SVG body. Replace `[diagram-slug]` with the file slug and fill `<title>` / `<desc>`.
4. If motion is requested, load `animation.md`; otherwise keep mode `none` and no script.
5. Render and look. From this skill's directory, run `python3 scripts/export_png.py <file> <scratch-dir>/preview.png 1` into a temporary folder (scale `1`, so the preview is judged at real size), not beside the deliverable: this preview is not an export. Open the PNG and look for these defects: clipped or overlapping text; a label that sits away from its own connector; a connector crossing a box it does not attach to, or ending in empty space; stacked or converging connectors; uneven gaps between peers; a dense cluster beside an empty band; content cut at the viewBox edge; text too small to read at 100%. Name at least one defect, or say for each item why it does not apply; anything you would have to explain apologetically is a defect. Fix by restructuring before nudging coordinates: change the flow direction, regroup, shorten labels, merge parallel edges. Re-render after fixes, at most twice; when the image is ambiguous about geometry, trust `scripts/verify_geometry.py` over your eyes. If Playwright or its browser is missing, skip the step and write "automated checks passed; not visually reviewed" in your report.
6. Run the §9 taste gate.

## 12. Output

Always produce a single self-contained `.html` file:

- Embedded CSS (no external except Google Fonts)
- Inline SVG (no external images)
- Static by default; minimal inline JavaScript only for explicit animation controls/state

Renders correctly in any modern browser. Motion-enabled output must render its complete meaning without JavaScript; under `prefers-reduced-motion: reduce` it shows the complete static frame and hides/disables playback controls.

### Accessible SVG contract

Every diagram is an accessible figure by default (long form: [primitives-core.md § Accessible SVG contract](primitives-core.md#accessible-svg-contract)):

1. `<svg>` carries `role="img"` and `aria-labelledby` naming its `<title>` and `<desc>`.
2. `<title>` is the first child of `<svg>`, before `<defs>`.
3. IDs are `<slug>-title` / `<slug>-desc`, the slug matching the file (`loop`, `loop-dark`, `loop-full`); never bare `title` / `desc`.
4. `<title>` is the subject's short name, roughly the page `<h1>`, 60 characters or fewer.
5. `<desc>` is one sentence about the content, not the geometry.
6. Decorative-only SVG, such as the glyphs in `assets/icons.html`, carries `aria-hidden="true"` instead.

### Exporting to PNG / SVG

When the user asks to export, save, rasterize, or convert a generated diagram to `.png` or `.svg`, load [`references/export.md`](export.md) and follow the procedure there. Run the packaged helpers `scripts/export_svg.py` and `scripts/export_png.py`; the reference owns their arguments and availability checks. Both formats deliver the diagram only (the `<svg>` node), editorial wrappers like cards and headers are dropped by design. Export is **manual**, never produce export files unprompted. The scratch preview from the render-and-look step (§10) is not an export: it stays in a temporary folder.

For an imported diagram, pixel dimensions come from the `viewBox` times the scale factor, so the size is set during import, not export. For any diagram that needs an exact frame (an OG card or a slide image), see [`export.md` § Sizing the export](export.md).

