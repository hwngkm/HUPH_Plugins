---
name: aiops
description: Plans and reviews AIOps - using analytics, machine learning and LLMs on operational data (logs, metrics, traces, events, tickets) for noise reduction, anomaly detection, event correlation, root-cause analysis, capacity forecasting and incident assistance. Use for "AIOps", "giảm cảnh báo", "anomaly detection hệ thống", "root cause", "AI cho vận hành IT".
---

# AIOps

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Gartner's definition: AIOps combines big data and machine learning to automate IT operations processes, including event correlation, anomaly detection and causality determination.

## 1. Prerequisites (no AIOps without them)
Clean telemetry from `devops-sre` §2 (structured logs, metrics, traces with shared ids), a service inventory/topology, an incident and change history with timestamps, and SLOs. Missing pieces come first; buying an AIOps platform before telemetry exists buys nothing.

## 2. Use cases in adoption order
| Step | Use case | Simple method first |
|---|---|---|
| 1 | Alert noise reduction | dedup, grouping by service and time window, suppression during known maintenance |
| 2 | Anomaly detection | seasonal baselines (rolling median and MAD, STL); ML only where baselines fail |
| 3 | Event correlation | link alerts by topology and change events (deploys are the top suspect) |
| 4 | Root-cause assistance | ranked suspects from recent changes and dependency graph |
| 5 | Forecasting | capacity and cost trends with prediction intervals |
| 6 | LLM incident assistant | summarise timeline, draft status updates and postmortems, retrieve runbooks |

## 3. Guardrails
- Humans approve remediation actions; automation starts read-only, then safe reversible actions (restart, scale out) with limits and audit logs.
- LLM assistants read telemetry through redaction (no secrets, personal data); treat log text as untrusted input (prompt injection).
- Every model output links to the evidence (query, graph, log lines).

## 4. Measure
Alerts per on-call shift, share of actionable alerts, time to acknowledge, failed deployment recovery time (DORA), false-positive rate of anomaly alerts, incidents detected by users vs by monitoring. Baseline for 4 weeks before changes.

## 5. Output
Readiness gap list, chosen use cases with method and data source, evaluation plan on past incidents (backtest), guardrail policy, rollout steps.

Sources: Gartner IT Glossary, "AIOps (Artificial Intelligence for IT Operations)"; dora.dev metrics; Google SRE book.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: supports PBMG L5 and ASUP L5 (owner `ai-incident-response`) and MEAS (owner `mlops-llmops`). Role: AI Observability and Monitoring Specialist (1-5).
- L5: leads monitoring and observability for AI services: telemetry design, alert quality, anomaly investigation, problem records, evidence for post-deployment monitoring and corrective actions.
