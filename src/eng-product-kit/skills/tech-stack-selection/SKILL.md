---
name: tech-stack-selection
description: Chooses programming languages, frameworks, libraries and infrastructure (Python, Go, Rust, TypeScript/JavaScript, Java/Kotlin, C#, SQL, and others) for a concrete project, and vets individual dependencies for maintenance, license and security. Use for "nên dùng ngôn ngữ/framework/thư viện nào", "chọn stack", comparing libraries, or before adding a dependency.
---

# Tech stack selection

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Output a decision with its trade-offs, not a survey. Record lasting decisions as an ADR (Engineering plugin `architecture` skill if installed).

## 1. Constraints first (ask only what's unknown)
Who maintains it after you (their languages), deadline, expected load (users, requests/s, data size), runtime target (browser, server, mobile, notebook, CLI, embedded), hosting budget, data sensitivity, existing codebase. **The team's existing language and the codebase already in place beat any benchmark**; switching needs a measured reason.

## 2. Language defaults
| Need | Default | Why / when not |
|---|---|---|
| Data analysis, ML, NLP, notebooks, research scripts | Python | richest scientific ecosystem; slow CPU loops -> vectorise (NumPy/Polars) before changing language |
| Web front end, full-stack web app | TypeScript | runs in the browser natively; types catch errors early; plain JS only for tiny scripts |
| Network services, CLIs, infra tools, high concurrency with simple deploy | Go | single static binary, fast builds, simple concurrency; weaker for heavy generics/data science |
| Performance- or safety-critical core, systems code, WASM, parsers | Rust | memory safety without GC, top speed; steep learning curve, slower to iterate |
| Large enterprise backends, Android | Java / Kotlin | mature ecosystem, JVM tooling; heavier runtime |
| Windows/.NET shops, Unity | C# | ecosystem fit |
| Data at rest, analytics | SQL (Postgres; DuckDB for local analytics) | push work to the database before writing loops |
| Mobile cross-platform | Flutter (Dart) or React Native (TS) | pick the one matching the team's language |

Mixing is normal: Python for models + TypeScript UI; Rust/Go only for the hot path that measurement proves slow.

## 3. Framework defaults (change with a reason)
- Python web/API: FastAPI (typed APIs), Django (admin + ORM + auth batteries), Flask (tiny). Data apps/dashboards: Streamlit (fast internal tools), Dash/Panel (more control).
- Python data: pandas (ubiquitous) or Polars (faster, larger data); scikit-learn; PyTorch for deep learning; Hugging Face Transformers for pretrained NLP.
- TS front end: React + Vite (SPA), Next.js (SSR/SEO, full stack), SvelteKit/Vue if the team prefers them.
- Go: standard library `net/http` first; a router (chi) before a framework.
- Rust: tokio + axum for services; serde for data.
- Storage: Postgres default; SQLite for single-user/local; Redis only for a measured cache/queue need; object storage for files.

## 4. Vet every new dependency
Before adding, check and report:
1. Need: can the standard library or an existing dependency do it? (prefer no new dependency)
2. Maintenance: last release, open-issue response, bus factor (single maintainer?). Sources: the repo, deps.dev, OpenSSF Scorecard (`scorecard --repo=github.com/<org>/<repo>` or securityscorecards.dev).
3. Security: known vulnerabilities via OSV (osv.dev; `osv-scanner`), `pip-audit`, `npm audit`, `govulncheck ./...`, `cargo audit`.
4. License: compatible with the project (MIT/BSD/Apache-2.0 permissive; GPL/AGPL copyleft obligations; no license = not usable).
5. Size and transitive dependencies (`npm ls`, `pipdeptree`, `cargo tree`).
6. Pin exact versions with a lockfile (uv/poetry, package-lock/pnpm-lock, go.sum, Cargo.lock); prefer releases older than ~2 weeks to dodge freshly compromised versions.
Typosquatting guard: confirm the exact package name on the official registry page before installing.

Delivery and operations after the choice: `fullstack-delivery`, `devops-sre`, `mlops-llmops`.

## 5. Output
- Recommendation (one stack), 2-3 rejected alternatives with the reason each lost, risks, what would change the decision.
- Dependency table: name, version, purpose, license, last release, known vulns, verdict.
- Facts that change over time (versions, release dates, maintenance status) are looked up now, never from memory; unknown -> [TBD].
