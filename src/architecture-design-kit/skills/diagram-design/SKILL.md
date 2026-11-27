---
name: diagram-design
description: "Draws static diagrams and editorial charts as HTML, SVG or PNG in the house style: architecture and IT current-state, flowcharts, sequence, state, ER and schema, swimlane, timeline, Gantt, org chart, tree, Venn, pyramid, quadrant, Sankey, fishbone, Wardley, user journey, service blueprint, deployment and similar. Use for \"vẽ sơ đồ\", \"flowchart\", \"vẽ PRISMA flow\". Converting an existing draw.io, Mermaid, Excalidraw or PlantUML file goes to diagram-import; an interactive click-through flow goes to architecture-diagram; charts of study results go to dataviz; BPMN process modelling goes to ba-project-management."
license: MIT
metadata:
  version: "2.6"
---

> Kit output rules (architecture-design-kit, apply before the upstream instructions below): reply in the user's language, default Vietnamese, keeping English technical terms; for a Vietnamese reader set `lang="vi"` and translate visible UI text (buttons, hints, panel labels, legends); no AI-typical glyphs in text or labels (em/en dash, arrows, middle dot, ellipsis glyph, emoji; this includes HTML entities such as &rarr; &larr; &ndash; &mdash; &hellip;); every number has a source or [TBD]; Vietnamese law and policy is looked up live, never from memory.


# Diagram Design

Create diagrams as self-contained HTML files with inline SVG and an editorial design system.

51 visual types. Semantic patterns describe behavior; type references describe layout.

---

## 0. Style gate

Resolve a project `.diagram-design` marker per [`references/profiles.md`](references/profiles.md) first. If `references/style-guide.md` still holds upstream defaults (paper `#f5f5f5`, accent `#bf4520`), ask once: website URL, installed skill, local design system, pasted tokens, keep default, or saved profile; then follow [`references/onboarding.md`](references/onboarding.md). The house skin is already applied in this kit, so the gate normally passes. Long form: [full-rules.md § 0](references/full-rules.md).

---

## 1. Philosophy

**The highest-quality move is usually deletion.**

Applied to schematics:

- Every node represents a distinct idea. Two nodes that always travel together are one node.
- Every connection carries information. If the relationship is obvious from layout, remove the line.
- The accent (house skin: primary blue `#0e6ba8`; upstream skin: coral) is **editorial, not a flag.** 1-2 focal nodes per diagram. Using it on 5 nodes erases the signal.
- The schematic isn't done when everything is added. It's done when nothing can be removed.

**Target density: 4/10.** Enough to be technically complete. Not so dense it needs a guide. Above 9 nodes, it's probably two diagrams.

---

## 2. When to Use

Use for any of the 51 visual types (§3) when a reader will learn more from a visual than from prose, a table, or a bulleted list.

**Don't use for:**

- Quick unicode diagrams to a separate plain-text tool such as wiretext. This skill doesn't ship one.
- Lists of things to table or bullets.
- Attribute-only before/after to table; topology changes to Architecture delta.
- One-shape "diagrams" to just write the sentence.

Before drawing, ask: *Would the reader learn more from this than from a well-written paragraph?* If no, don't draw.

---

## 3. Selection: semantic pattern, then visual type

When behavior, state, enforcement, or risk carries the meaning, first load [`references/semantic-patterns.md`](references/semantic-patterns.md) and choose one primary pattern. Then choose the nearest visual type for layout. If no pattern matches, choose the type directly.

| Behavioral trigger | Semantic pattern, nearest type |
|---|---|
| Fan-in, queue depth, finite capacity, bottleneck | **Fan-in queue / bottleneck**, nearest type: Data flow |
| Repeated Question / Input / Governance / Output slots across stages | **Stage framework with semantic slots**, nearest type: Process |
| Conversation or loose input becomes a structured durable artifact | **Unstructured input to structured artifact**, nearest type: Data flow |
| Two rule traces need pass/fail/skipped/not-reached and first divergence | **Paired policy-evaluation traces**, nearest type: Flowchart |
| Trust boundaries plus permitted/forbidden ingress or deploy paths | **Secure paved road**, nearest type: Architecture |
| Controls grouped by where they are enforced | **Governance / control catalog**, nearest type: Layer stack |
| Defenses compensate for prior gaps and residual risk propagates | **Compensating security layers**, nearest type: Layer stack |
| Hierarchical, ID-addressable decomposition needing per-block I/O, constraints, and a code link | **Traceable block decomposition**, nearest type: Tree |
| One subject progresses through phases, waits, retries, cancellation, and terminal outcomes | **Lifecycle phase map**, nearest type: State Machine |

The pattern owns semantic primitives and its tighter budget; the type owns layout grammar. Use [`references/animation.md`](references/animation.md) only when motion is requested or materially clarifies ordered change; static remains the default.

### Visual types

Pick the visual type from [`references/visual-types.md`](references/visual-types.md) (51 rows: what the reader must see, the type, its reference). Common picks: Architecture, Flowchart, Sequence, State machine, ER, Swimlane, Timeline, Tree, Layer stack, Data flow, Process, Deployment. Charts of study results (bar, line, scatter, heatmap of data) belong to `dataviz` or `scientific-visual-design`; use the chart types here only for an editorial schematic chart inside a technical diagram set.

Rules of thumb:

- If a 3-column table communicates the same thing, pick the table.
- If two types seem useful, pick the dominant axis; a semantic pattern may add behavior-specific primitives, not a second layout grammar.
- If you're past the complexity budget (§7), split into an overview + detail.

**Always load the chosen type reference before drawing.** When routed above, also load `semantic-patterns.md`; when animation is chosen, load `animation.md`.

### Confirm before drawing

State the type (and pattern), size preset and what the complexity budget forces out in one short message; let a present user redirect, otherwise proceed and note assumptions beside the deliverable.

---

## 4. Universal Anti-patterns

These mark "AI slop" schematics of any type:

| Anti-pattern | Why it fails |
|---|---|
| Dark mode + cyan/purple glow | Looks "technical" without design decisions |
| JetBrains Mono as blanket "dev" font | Mono is for *technical* content, ports, commands, URLs. Names go in the sans face (Be Vietnam Pro in the house skin). |
| Identical boxes for every node | Erases hierarchy |
| Legend floating inside the diagram area | Collides with nodes |
| Arrow labels with no masking rect | Bleeds through the line |
| Vertical `writing-mode` text on arrows | Unreadable |
| 3 equal-width summary cards as default | Generic grid, vary widths |
| Shadow on any element | Shadows are out. Borders are in. |
| `rounded-2xl` on boxes | Max radius 6-10px or none |
| Accent colour on every "important" node | The accent is 1-2 editorial marks, not a signaling system |
| Reproducing Mermaid's renderer layout | Imports automatic spacing and routing instead of making an editorial layout |
| Any breach of the six §6 connector rules | Automatic fail: diagonal slants, labels touching their stroke, masks clipped by a later node, overlapping paths, shared attach points, transit behind a non-endpoint box |

Type-specific anti-patterns live in each type reference linked in the guide.

---

## 5. Design system

[`references/style-guide.md`](references/style-guide.md) is the only source of colours, fonts and tokens; this file names roles. Roles: `paper`/`paper-2` backgrounds, `ink` text and strokes, `muted`/`soft` secondary text and default arrows, `rule` hairlines, `accent` 1-2 focal elements, `link` HTTP/API and external calls. Resolve placeholders such as `{ink}`, `{ink @ 0.40}`, `{node-name}` against style-guide.md before emitting.

Typography (house skin, default): Be Vietnam Pro for title, node names (600) and italic callouts; Geist Mono only for Latin technical sublabels (ports, URLs, field types); Vietnamese eyebrows and arrow labels in Be Vietnam Pro, never uppercase-tracked; never JetBrains Mono. The upstream skin (Instrument Serif, Geist, coral) only on request. Fonts offline, non-Latin labels and node treatments: style-guide.md. Long form: [full-rules.md § 5](references/full-rules.md).

---

## 6. Core SVG primitives

Markup for background, markers, node box, arrow label and legend: [`references/primitives-core.md`](references/primitives-core.md). Optional: callouts [primitive-annotation.md](references/primitive-annotation.md), sketchy [primitive-sketchy.md](references/primitive-sketchy.md), icons [primitive-icons.md](references/primitive-icons.md), terminal [primitive-terminal.md](references/primitive-terminal.md), motion [animation.md](references/animation.md).

Arrows: `muted` by default, `accent` for the headline path, `link` for HTTP/API, dashed `5,4` for optional or async; draw arrows before boxes. Node box: opaque paper mask, box `rx=6`, rectangular type tag `rx=2`, name in the sans face 600, sublabel in Geist Mono.

Mandatory connector rules (fail if any breaks; `scripts/verify_geometry.py <file>` checks them):
1. Orthogonal only: rounded right-angle elbows `r=8` (min 6); straight lines only when both ends share x or y.
2. Label gap: each arrow label (max 14 characters) on an opaque mask, 6 to 10 px from its stroke, beside vertical segments.
3. No overlaps: parallel routes 12 px apart or more; a bridge at a single crossing.
4. Fan attach points: connectors on one edge at `L * k / (N + 1)`, 12 px apart (8 px on very small boxes).
5. No transit behind a box that is not an endpoint: reroute; if unavoidable, dashed `4,3`, label at the visible end.
6. Mask before node: a label mask never overlaps a node drawn after it.

---

## 7. Layout & Spacing

Structural geometry sits on a 4px grid: node origins, widths, heights, gaps, and padding divide by 4. Type sizes follow the role ramp in [output-spec.md](references/output-spec.md), not the grid. Allowed values, the off-grid exceptions, and page layout: [`references/layout-budget.md`](references/layout-budget.md).

### Complexity budget (per diagram)

| Limit | Rule |
|---|---|
| Max nodes | 9 |
| Max arrows / transitions | 12 |
| Max accent elements | 2 |
| Max annotation callouts | 2 |
| Max motion (optional) | 8 steps, 12 marked items, 2 simultaneous items, see [animation.md](references/animation.md) |

Per-type limits (lifelines, lanes, series, bars, stages, and the rest): [layout-budget.md § Complexity budget](references/layout-budget.md#complexity-budget-per-diagram). Check your type's row before drawing.

If you exceed, split into two diagrams (overview + detail).

---

## 8. Summary Card Pattern

Don't use 3 identical generic cards. Vary the treatment: column widths such as `1.1fr 1fr 0.9fr`, a white background with a 1px hairline border and 6px radius, no `box-shadow`. Markup and the card-dot variants: [layout-budget.md § Summary Card Pattern](references/layout-budget.md#summary-card-pattern).

---

## 9. Taste gate (before delivering)

- Type fit: semantic pattern chosen first when behaviour matters; right visual type; plan stated; a table or paragraph would not do the same job; type reference loaded.
- Remove test: no node, arrow or label can go without losing meaning; nodes that always travel together merged.
- Signal: accent on 2 elements or fewer; legend covers exactly the types used; within the complexity budget (§7).
- Technical: `python3 scripts/self_check.py <file>` and `python3 scripts/verify_geometry.py <file>` pass; legend as a bottom strip; `min-width` equals the viewBox width inside an `overflow-x: auto` wrapper; 4 px grid.
- Typography: house skin faces as in §5; brand faces verified with `getComputedStyle`.
- Kit rules: Vietnamese visible text, `lang="vi"`, no AI glyphs or arrow entities in labels.

Full checklist: [full-rules.md § 9](references/full-rules.md).

---

## 10. Templates and new diagrams

Start from `assets/template.html` (minimal light, default), `template-dark.html`, `template-full.html` (cards), `template-motion.html` (only when motion is asked) or `template-terminal.html` (not brand-tokenised). Only these templates carry the house skin. The `example-*.html` files were restyled to the house palette and fonts in kit 0.2.4 but remain upstream layouts: copy layout and geometry only. Scripts named in references but absent from `scripts/` (verify-*.py, lint-*.py) exist only upstream; here use `self_check.py` and `verify_geometry.py`. self_check flags the gallery pages `assets/index.html` and `assets/icons.html`, which are not diagrams.

Steps:
1. Copy the closest template; replace eyebrow, h1, SVG body, `[diagram-slug]`, `<title>` and `<desc>`.
2. Load the type reference (and semantic pattern or `animation.md` when used).
3. Render and look: `python3 scripts/export_png.py <file> <scratch-dir>/preview.png 1` into a temporary folder, open the PNG, name at least one defect or say why none applies (clipped text, label away from its connector, connector through a box, stacked connectors, uneven gaps, content cut at the edge, text too small). Fix by restructuring, re-render at most twice; trust `verify_geometry.py` over the eye. No Playwright: report "automated checks passed; not visually reviewed".
4. Run the §9 gate.

Variants (consultant quadrant, sketchy, terminal, animation modes): [full-rules.md § 10](references/full-rules.md).

---

## 11. Importing an existing diagram

Converting a draw.io, Mermaid, Excalidraw or PlantUML source goes to the `diagram-import` skill in this kit; it extracts the content with this skill's `scripts/*_extract.py` and redraws it with this skill.

---

## 12. Output

One self-contained `.html` file: embedded CSS, inline SVG, no external images, static unless motion was asked (then it must still read without JavaScript and respect `prefers-reduced-motion`). Fonts: the Google Fonts link from style-guide.md, or system fonts when the user wants no external request.

Accessible SVG: `role="img"` and `aria-labelledby` naming `<title>` (first child, 60 characters or fewer) and `<desc>` (one sentence about the content); IDs `<slug>-title` and `<slug>-desc`; decorative SVG `aria-hidden="true"`. Export to PNG or SVG only when asked: [`references/export.md`](references/export.md) with `scripts/export_svg.py` and `scripts/export_png.py`. Long form: [full-rules.md § 12](references/full-rules.md).
