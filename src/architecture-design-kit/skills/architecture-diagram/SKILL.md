---
name: architecture-diagram
description: "Builds an interactive click-through architecture diagram as one HTML file: animated step-by-step flows, mode toggles (dev and prod, v1 and v2), payload side panel, plus a markdown description. Use for service maps, data flows, RAG or agent flows, pipelines and integrations the user wants to click through or design before building: \"sơ đồ kiến trúc tương tác\", \"sơ đồ bấm từng bước\", \"mô phỏng luồng dữ liệu\", \"luồng hệ thống chạy thế nào\". Static diagrams, slides and printable handouts go elsewhere (diagram-design)."
license: MIT
metadata:
  version: "1.5.0"
---

> Kit output rules (architecture-design-kit, apply before the upstream instructions below): reply in the user's language, default Vietnamese, keeping English technical terms; for a Vietnamese reader set `lang="vi"` and translate visible UI text (buttons, hints, panel labels, legends); no AI-typical glyphs in text or labels (em/en dash, arrows, middle dot, ellipsis glyph, emoji; this includes HTML entities such as &rarr; &larr; &ndash; &mdash; &hellip;); every number has a source or [TBD]; Vietnamese law and policy is looked up live, never from memory.


# Interactive Architecture Diagrams

Build single-file, drop-in HTML pages that let workshop attendees, clients, or new team members **click through how a system works**, step by step, with animated data packets flowing between nodes, payload details on a side panel, and toggleable modes (offline/online, dev/prod, v1/v2). The aesthetic is dark and didactic-first: bounded nodes, gentle quadratic wires, packets that glow only on the active step, no rainbow gradients. Rebrand via the CSS tokens in `assets/css-tokens.css`.

---

## When to reach for this skill

| Situation | Use this skill? |
|---|---|
| "Show me how the auth flow works" (interactive, for a workshop) | **Yes** |
| "Design the RAG pipeline before we build it" (planning new service) | **Yes** |
| "Map our microservices and how they communicate" | **Yes** |
| "Visualize the CI/CD pipeline for onboarding docs" | **Yes** |
| "Show the data flow through our ETL pipeline" | **Yes** |
| "Draw an agentic multi-agent system with tool calls" | **Yes** |
| "Build me an architecture mockup we can iterate on with the team" | **Yes** |
| "Draw a sequence diagram for the PR" (static, goes in markdown) | No, a Mermaid sequence diagram inline is simpler |
| "Add a diagram to a slide deck or PDF" (static, not interactive) | No, this produces interactive HTML, not images or slides |
| "I just need a static boxes-and-arrows topology" (no flows/steps) | No, a Mermaid flowchart is enough |

The differentiator is **interactivity + sequenced data flow**: if the value is "click through it and watch what happens", use this skill; if you need a static image, a slide, or an inline diagram, use Mermaid instead.

---

## The mental model

Every diagram has four things:

1. **Nodes**, services, datastores, users, queues, external systems. Each has a role (color) and metadata (tech stack, port, deployment target).
2. **Flows**, named scenarios the user can pick (e.g. `RAG Query`, `Direct Query`, `Ingest`, `Auth`). Each flow is an ordered list of **steps**.
3. **Steps**, `{from, to, color, title, route, payload, desc, chips}`. Each step lights up one wire and one target node. (`color` and `title` are required, `color` must be a CSS variable name like `--c-orch`, anything else falls back to the brand accent; a missing `title` shows "-". Color it by the non-orchestrator endpoint: `flow-design-patterns.md` -> "Wire color logic".) A step with `from === to` renders as a loop on that node, above it, or below for a top-row node (internal work such as "CI -> CI: build").
4. **Modes**, orthogonal toggle (offline/online, dev/prod, v1/v2). Modes can:
   - hide/show entire nodes (e.g. Seed only exists offline)
   - rename a node (Qdrant -> BigQuery)
   - swap payload bodies, ports, auth headers, latency chips

Modes are NOT alternative flows. Flows describe **scenarios** ("user asks a question"); modes describe **deployment shape** ("on Docker" vs "on Cloud Run").

---

## Workflow when invoked

### Step 1, Capture intent

If the user has uploaded a SOLUTION.md, README, OpenAPI spec, or any architecture description, or described the system in their message, **read it first**. Extract:

- Service names + tech stack + ports
- Deployment modes (if any)
- Named endpoints/operations and what they do (these become flows)
- For each operation, the chain of internal service calls (these become steps)

Then ask ONLY the gaps that can't be reasonably defaulted. If the system, its main flows and its modes (or lack of them) are known, or the user said not to ask, proceed, and list your assumptions in `architecture.md`. Defaults: audience = engineers, language = the request's.

Only for a vague request ("diagram our backend") ask briefly: what system, which main flows, any mode toggles (offline/online, dev/prod, v1/v2), who the audience is.

### Step 2, Plan the topology on paper first

Before writing code, sketch on paper (literally in your head or a scratch file) WHICH services exist, WHERE they sit relative to each other, and WHICH flows connect WHICH nodes. **Avoid wire crossings**, this is the single biggest readability win. See `references/flow-design-patterns.md` for layout heuristics.

Quick rules:
- **Orchestrator/API gateway in the middle**, dependencies fanning out
- **User on the far left** (entry point), **datastores on the right** (exit), services in between
- **Read-only services above**, write-heavy services below (intuitive: data flows down into them)
- **Optional/one-shot services** (seed jobs, cron) tucked in a corner

### Step 3, Build from the template

Copy `assets/template.html` to the working directory. It's a fully working drop-in: dark theme, side panel, player controls (play/pause/step), keyboard shortcuts, animated SVG packets, mode toggle. Edit only these regions (the template's top `EDIT THESE THINGS` comment is the authoritative list):

1. **`<title>` + `<h1>`**, replace `{{SYSTEM_NAME}}` and the header text. The template ships in Vietnamese (`<html lang="vi">`, Vietnamese controls, legend, hints and panel labels, kit 0.2.6); for an English audience set `lang="en"` and translate those strings back.
2. **`.modepick` buttons**, mode toggle labels (or remove the whole `.modepick` if single-mode; the panel badge and `O` key adapt). Three or more modes are fine, `O` cycles through them.
3. **`.flowtabs`**, one `.flowtab` per scenario; `data-flow` must match a `flows` key. Tab order = keyboard digits `1`-`9`; nothing else to keep in sync.
4. **`.node` divs** in `.stage`, one per service: `data-id`, `data-role`, `style="left/top"`, label, tech, port. Place them on the grid in `references/flow-design-patterns.md` (`left` 2/26/52/78%, `top` 8/38/70%, ≥ 24% apart in a row), fixed 150px tiles overlap or clip otherwise.
5. **The `flows` object in JS**, one entry per scenario, each with an ordered `steps[]` array. Set `state.mode` / `state.flow` to the keys you want shown first (an unknown key falls back to the first button and logs a warning).

Always edit the `.legend`: one item per role you use, labelled with what that color means in your system (e.g. `compute` -> "Worker"); delete the rest. Recolor `:root` CSS variables only for a restyle. After editing, search the file for `{{[A-Z]` (regex), a correctly filled file has zero matches.

Don't reinvent the CSS, the player, the SVG wire renderer, or the side panel, they all work.

### Step 4, Validate before showing the user

After generating, do this self-check:

- [ ] Open the file mentally: does every flow's step sequence make narrative sense? (Step 1 sets up, last step delivers a result to the user.)
- [ ] Do wires cross unnecessarily? If yes, reposition nodes (try moving the late-arriving dependency away from the early ones).
- [ ] Are there flows where a single node is the `to` of two consecutive steps? That's fine if it's a loop, but check the description explains why.
- [ ] Mode swap: pick the most different node between modes (usually the database) and verify ALL its mode-dependent fields are filled in (label, tech, port, payload, chips).
- [ ] Did you generate the companion `architecture.md`? (Required, see Step 5.)

Then run every check in `references/validation.md` the environment allows: the static check (needs only `node`); then, with `puppeteer-core` + Chrome, `node <skill-dir>/references/screenshot.js architecture.html /tmp/arch-preview` from the user's project (`<skill-dir>` = this SKILL.md's folder; exit `1` = page error, `2` = lint warnings, non-zero means fix the HTML) and read the canvas PNGs for overlapping or cut-off tiles; without either, `window.archValidate()` in the browser console (`[]` = clean).

### Step 5, Output the files

Always two files:
- `architecture.html`, the interactive diagram
- `architecture.md`, text description (components, flows step-by-step, mode differences, scenarios for the workshop)

Save to the current working directory. Platform-specific overrides:
- **Claude.ai**, use `/mnt/user-data/outputs/` instead
- **Claude Code / Gemini CLI / OpenCode / Copilot CLI**, save to the current working directory (default)

Both should be self-sufficient, someone can read the markdown without opening the HTML, and vice versa.

### Step 6, Present the output

Tell the user where the files were saved and how to open them (`open architecture.html` on macOS, `xdg-open architecture.html` on Linux, or just open in browser). If `present_files` is available (Claude.ai), call it to display the HTML first, then the markdown.

---

## File reference

| File | When to read |
|---|---|
| `assets/template.html` | **Always.** This is the starting point you copy and modify. |
| `assets/css-tokens.css` | If user asks to restyle (e.g. light theme, different brand colors). Standalone tokens you can splice into existing CSS. |
| `references/flow-design-patterns.md` | When planning a new system from scratch. Heuristics for node placement, naming flows, sequencing steps, choosing modes. |
| `references/component-library.md` | When building the nodes list. Copy-paste node snippets for User/API/Service/DB/Queue/Cache/LLM/Cron/External/etc. with proper roles and icons. |
| `references/validation.md` | **Step 4.** Static check (node only), how to run `references/screenshot.js` (headless-Chrome previews + lint) and its exit codes, browser-console fallback. |
| `examples/rag-eskadra-bielik.json` | Reference example: a real RAG system with 5 flows and offline/online modes. Read for topology layout, offline/online mode design (per-node tech/port swapping), and flow decomposition via `step_outline`. Payload/chip conventions are in references/details.md, not the examples. |
| `examples/auth-oauth2.json` | Reference example: an OAuth2 + session flow with dev/prod modes. Shows redirect flows and external IdP nodes. |
| `examples/event-driven.json` | Reference example: event-driven microservices with Kafka, showing async fan-out flows. |
| `examples/cicd-pipeline.json` | Reference example: CI/CD pipeline with GitHub Actions, staging/prod modes, rollback flow. |
| `examples/agentic-tool-calling.json` | Reference example: agentic AI system with tool calling, single-agent vs multi-agent modes. |

**The `examples/*.json` files are planning specs, not drop-in code**, JSON outlines you translate into the template's HTML nodes + inline JS `flows` object. See `references/flow-design-patterns.md` -> "Example JSON -> template mapping" for the field-by-field translation.

---

## Details (read when building)

`references/details.md` holds node roles and colours, visual states, the interaction model, the payload format, chips, naming conventions, common pitfalls, extending the template and iteration tips.
