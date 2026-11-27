---
name: non-functional-testing
description: "Plans and runs non-functional testing with measurable targets mapped to ISO/IEC 25010: performance (load, stress, soak), resilience (failover, chaos, restore), security testing, accessibility, compatibility, usability, Vietnamese localisation, ML and LLM quality (robustness, slice fairness, latency, cost). Use for \"kiểm thử phi chức năng\", \"load test\", \"test hiệu năng\", \"kiểm thử bảo mật\", \"NFR\", \"chịu tải bao nhiêu user\". A single-page WCAG audit goes to design:accessibility-review."
---

# Non-functional testing

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Functional test strategy lives in `engineering:testing-strategy`; this skill covers how well the system works, not whether a feature works.

## 1. Turn quality wishes into testable NFRs
- Use the ISO/IEC 25010:2023 product quality model as the checklist: functional suitability, performance efficiency, compatibility, interaction capability, reliability, security, maintainability, flexibility, safety (nine characteristics; 2023 edition added safety and renamed usability and portability). Verify subcharacteristics on a licensed copy before quoting them.
- Write each NFR as: characteristic, scenario, measure, target, source of target, how tested. Example shape: "Reliability. Booking API under expected peak. Error rate and p95 latency. Target [TBD from SLO]. Source: product SLO doc. Test: k6 load profile in staging."
- Targets come from an SLO, a contract, a regulation or a measured baseline. Never invent a number; write [TBD] and list who decides it.
- Prioritise with risk: what breaks for users, patients or the law if this characteristic fails.

## 2. Test types and tools
| Area | Tests | Common open tools |
|---|---|---|
| Performance efficiency | baseline, load, stress, soak (endurance), spike, capacity, frontend performance | k6, Locust, JMeter, Gatling, Lighthouse, WebPageTest |
| Reliability | failover, retry and timeout behaviour, chaos experiments, backup and restore drill, disaster recovery | Toxiproxy, Chaos Mesh, LitmusChaos, provider fault injection |
| Security | SAST, dependency and secret scans, DAST, auth and access control tests, fuzzing; pentest only with written authorisation and scope | Semgrep, CodeQL, Trivy, gitleaks, OWASP ZAP, Schemathesis |
| Interaction capability and accessibility | WCAG 2.2 AA automated scan plus manual keyboard and screen-reader pass, small iterative usability rounds with real users (see Nielsen Norman Group guidance) | axe-core, Pa11y, Lighthouse, NVDA, VoiceOver |
| Compatibility | browser and device matrix, API contract and version compatibility, co-existence | Playwright, BrowserStack or real devices, Pact |
| Maintainability | static analysis, complexity, test coverage trend, build time | ruff, ESLint, SonarQube or similar |
| Flexibility | install and upgrade, config by environment, migration up and down | CI matrix, container builds |
| Safety | hazard analysis for features that can harm (clinical advice, dosing, triage); fail-safe defaults | hazard log, see `ai-ethics-impact-assessment` |

Security tests follow `secure-engineering`. Never scan or load-test systems the user does not own or lacks written permission for; production load tests need an agreed window and a stop switch.

## 3. Performance test method
1. Model the workload from real data (logs, analytics) or stated assumptions marked [TBD]: user journeys, think time, arrival rate, data volume.
2. Production-like environment and data size; record versions and config.
3. Baseline at low load, then step load; run soak long enough to show leaks; spike for sudden traffic.
4. Measure from both sides: client latency percentiles (p50, p95, p99), throughput, error rate; server CPU, memory, DB connections, queue depth (OpenTelemetry, see `devops-sre`).
5. Find the bottleneck, change one thing, re-run, compare. Keep a results table (run id, change, metrics, keep or discard).
6. Put a small smoke-performance check with thresholds in CI so regressions fail the build.

## 4. Vietnamese localisation checks
- Text in Unicode NFC; search and sort work with and without diacritics; no mojibake in exports (CSV with UTF-8 BOM for Excel).
- Fonts cover all Vietnamese glyphs (stacked diacritics such as ẫ, ặ, ỗ); test in PDF and print.
- Formats: dd/mm/yyyy, 24-hour time, VND with dot as thousands separator and no decimals, Asia/Ho_Chi_Minh timezone.
- Long labels do not break layout; address fields fit current administrative units (look up the current list; units changed in 2025).

## 5. ML and LLM systems
- Robustness: typos, no-diacritic Vietnamese, abbreviations, code-switching, adversarial and prompt-injection inputs.
- Slice performance and fairness: metrics per subgroup (age band, sex, region, facility) with confidence intervals; flag gaps for `ai-ethics-impact-assessment`.
- Calibration and abstention: does the model say "không chắc" when it should.
- Latency and cost per request at expected load; token usage; timeouts and fallbacks.
- Drift and regression: fixed eval set run on every model or prompt change (`mlops-llmops`).

## 6. Report
Per NFR: target, result, pass/fail, evidence link (run id, dashboard, report), environment, known limits, owner of follow-up. State what was not tested and why. Map work to SFIA NFTS evidence with `sfia-growth-plan` if the user tracks growth.

Sources: ISO/IEC 25010:2023 (iso.org/standard/78176.html); W3C WCAG 2.2; OWASP Web Security Testing Guide; Google SRE book; k6 and OpenTelemetry docs.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: TEST L6, NFTS L6; QUAS evidence with `ai-audit-assurance`. Roles: AI Quality and Evaluation Specialist, AI Reliability Engineer, AI Engineer.
- L5: designs the test strategy for an AI product: functional, non-functional and model evaluation, seeded failure cases, subgroup and robustness tests, acceptance criteria tied to risk.
- L6: sets the organisation's testing and evaluation standards for AI (minimum eval sets per risk tier, regression suites on every model or prompt change, independence of evaluators, test data governance), builds shared evaluation tooling, and reports test coverage and escaped defects to leadership.
Work products: AI test and evaluation standard, eval set governance rules, coverage dashboard spec, test strategy template per risk tier.
