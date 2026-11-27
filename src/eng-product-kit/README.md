# eng-product-kit

Eleven skills for IT systems, coding, security, data and product thinking. Instructions in English (fewer tokens); replies in the user's language, Vietnamese by default.

| Skill | Use for |
|---|---|
| tech-stack-selection | Choosing language/framework/library (Python, Go, Rust, TS/JS, Java/Kotlin, C#, SQL...) and vetting each dependency (maintenance, license, vulnerabilities, pinning) |
| agent-harness-design | Designing or reading LLM agent harnesses: workflow vs agent, tool/ACI design, context, sandbox/approvals, evaluation |
| secure-engineering | Threat model, OWASP Top 10:2025, LLM/agent risks, secret and dependency audits, personal/health data controls (Vietnam) |
| data-systems-design | Storage choice, modelling, idempotent pipelines, data quality and contracts, ML data hygiene, governance |
| repo-and-model-research | Reading GitHub repos and Hugging Face models/datasets: structure, health, license, exact model specs via `hf_model_specs.py` |
| product-design-thinking | Double Diamond discovery: JTBD, interviews, HMW, ideation, assumption mapping, lean experiments |
| fullstack-delivery | End-to-end feature slices: API contract, schema and migrations, backend, frontend, auth, tests, accessibility, Vietnamese localisation |
| devops-sre | CI/CD, IaC, containers, release strategies, observability, SLI/SLO/error budgets, incidents, DORA five metrics |
| mlops-llmops | MLOps maturity levels 0-2, continuous training, validation, registry, monitoring; LLMOps evals, RAG, guardrails, tracing |
| aiops | Noise reduction, anomaly detection, event correlation, root-cause assistance, forecasting, LLM incident assistant |
| tech-org-roles | Functions, roles, skills and SFIA levels of a tech R&D company; org design, staffing, JD, RACI, skills matrix, ladders |
| non-functional-testing | Performance, reliability, security, accessibility, compatibility, Vietnamese localisation and ML/LLM quality tests mapped to ISO/IEC 25010:2023 |
| ai-ethics-impact-assessment | AI impact assessment record: stakeholders, harms, fairness by subgroup, transparency, human oversight, privacy, monitoring; NIST AI RMF, ISO/IEC 42001/42005, live VN law lookup |
| ba-project-management | BABOK-aligned analysis (BPMN, user stories, Gherkin, traceability, UAT) and PMBOK 8 project management (charter, WBS, schedule, RACI, RAID, change control, status) |
| sfia-growth-plan | SFIA 9 self-assessment against live level pages (linked, paraphrased), evidence log with verifiers, gap to next level, evidence-creating projects |
| tech-finance-modeling | Cost model, TCO, unit economics, NPV/IRR/payback/break-even, LLM and cloud cost, FinOps, health cost-effectiveness; fin_calc.py |
| infrastructure-operations | Inventory, capacity, ITSM practices, patching, 3-2-1 backup and DR drills, identity, network segmentation, on-prem vs cloud, hospital IT, vendor SLAs |

Works best alongside: Engineering plugin (architecture/ADR, code-review, system-design, testing-strategy, debug), Product Management (brainstorm, specs, roadmap), Design (critique, UX copy, accessibility), and `vn-research-design-kit` (`ponytail-vi` for minimal-change coding, `vn-legal-policy-research` for Vietnamese law checks).

Sources: Google SRE book; dora.dev; Google Cloud MLOps guide; Gartner AIOps definition; SFIA 9 (sfia-online.org, personal licence terms); ISO/IEC 25010:2023; ISO/IEC 42001:2023; ISO/IEC 42005:2025; NIST AI RMF 1.0; WHO ethics and governance of AI for health; IIBA BABOK v3; PMI PMBOK Guide 8th ed.; FinOps Foundation framework; CHEERS 2022 (BMJ 2022;376:e067975); AXELOS ITIL 4; NIST SP 800-207 and 800-34; CISA KEV; Team Topologies; Anthropic "Building effective agents"; SWE-agent ACI docs (arXiv:2405.15793); Aider repo map; smolagents; OpenHands; openai/codex; OWASP Top 10:2025; Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15.

## Output rules
Every skill: no AI-typical glyphs in deliverables, official or institutional formats, and fresh lookups for any Vietnamese law or policy claim (uses the research kit's `vn-output-hygiene`, `vn-document-format`, `vn-legal-policy-research` when installed).
| data-science-analytics | Framing, EDA, leakage-safe modelling, numerical care, BI and dashboards, visualisation, analytics standards |

Every skill that serves a CWA 18398 AI role ends with a "Top-level practice" section naming its SFIA codes and target levels. Role map and `role_plan.py`: `sfia-growth-plan`. Leadership, governance, audit, safety, incident, workforce and sustainability skills: ai-leadership-governance-kit.
