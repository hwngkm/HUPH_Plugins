---
name: fullstack-delivery
description: Delivers a full-stack feature or app end to end - API contract, database schema and migrations, backend, frontend, auth, tests, accessibility, performance, Vietnamese localisation, deploy - as thin vertical slices. Use for "full-stack", "làm web app", "xây tính năng từ đầu đến cuối", "frontend + backend", building an MVP or internal tool.
---

# Full-stack delivery

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Stack choice comes from `tech-stack-selection`; minimal-change coding from `ponytail-vi` if installed.

## 1. Slice, don't layer
Build one thin user journey end to end (UI, API, DB, deploy) before widening. Each slice is demoable and shippable.

## 2. Order per slice
1. Contract first: OpenAPI (or typed tRPC/GraphQL schema) with request, response, errors; generate client types from it.
2. Data: schema with constraints, versioned migration, seed data; personal-data columns classified (`data-systems-design` §7).
3. Backend: validation at the boundary, authorisation check on every object (`secure-engineering` A01), idempotent writes, pagination, consistent error format.
4. Frontend: states for loading, empty, error, success; forms with inline validation; no business rules only in the client.
5. Auth: use a proven provider or framework auth; sessions via secure cookies; never roll your own crypto.
6. Tests: unit for logic, integration for API plus DB, a few end-to-end tests (Playwright) on the critical journey.
7. Ship through the pipeline (`devops-sre` §1); feature flag if risky.

## 3. Quality bars
- Accessibility WCAG 2.2 AA: keyboard reachable, visible focus, labels, contrast 4.5:1 for text (Design plugin `accessibility-review` if installed).
- Performance budget: measure Core Web Vitals on a mid-range phone and slow network; optimise images and bundle size.
- Vietnamese localisation: UTF-8 end to end, fonts with full Vietnamese glyphs, `vi-VN` number and date formats (1.234,5; dd/mm/yyyy), collation-aware sorting and accent-insensitive search, text expansion room in UI.
- Observability from day one: request ids, structured logs, error tracking.

## 4. Output
Slice plan, contract file, migration, code, tests, run and deploy instructions, and a short list of what was not built.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: PROG L6, SWDN L6, SINT L6; DESN and DLMG shared. Roles: AI Engineer, AI Application Developer (to 5), AI Tech Lead (4-6).
- L5: leads design and build of AI features: integration of model APIs with timeouts, retries, fallbacks, guardrails, logging and tests; reviews code.
- L6: sets software design, coding and integration standards for AI applications (prompt and context handling as versioned code, contract tests against model providers, secrets and PII handling, observability hooks), reference implementations and review practice across teams.
Work products: engineering standards, reference app or template repo, integration pattern catalogue, review checklist.
