---
name: tech-finance-modeling
description: Works out whether a tech, AI or health-IT project is financially viable - cost estimation (people, cloud, LLM tokens, licences, operations), TCO for build vs buy vs SaaS and cloud vs on-prem, unit economics (cost per user, request or patient, margin, CAC, LTV), budget and cash runway, investment appraisal (NPV, IRR, payback, break-even), scenarios and sensitivity, FinOps cost control, and cost-effectiveness for health interventions. Use for "tính chi phí", "khả năng tài chính", "dự toán", "TCO", "unit economics", "NPV", "hoà vốn", "chi phí cloud/LLM", "runway", "có lời không".
---

# Tech finance modeling

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. This is decision support, not financial, tax or investment advice; say so once, and point to an accountant or the finance office for tax and procurement decisions.

## Non-negotiables
- Every input number has a source (quote, price page with date, payslip band, invoice, log data) or is marked [TBD] or labelled "giả định" with who owns it. Never fill a gap with a plausible figure.
- Prices change: fetch cloud, LLM and SaaS prices live from the vendor's pricing page and record the date. Exchange rates from the State Bank of Vietnam or a named bank, with date.
- Keep inputs, calculations and outputs separate (Sheets: an Inputs sheet with source column, a Model sheet with formulas only, a Summary sheet). Formulas, not typed results, so the user can change an assumption.
- Show ranges: base, low and high scenarios, and say which two or three inputs move the result most.

## 1. Cost model
- People: role, FTE share, months, monthly cost to employer. Employer cost includes mandatory insurance contributions and benefits; look up current rates (social, health, unemployment insurance) before using them.
- Build: discovery, design, development, testing, security review, deployment, training, data labelling, legal and ethics review.
- Run: cloud compute, storage, egress, managed services, LLM API (tokens in, tokens out, cached), monitoring, backups, support, on-call, licences, domain and certificates, incident reserve.
- One-off vs recurring; capex vs opex; currency per line.
- LLM cost: `python3 <this skill's base dir>/scripts/fin_calc.py llm --requests N --in-tokens I --out-tokens O --price-in P1 --price-out P2 [--cached-share s --price-cached Pc --fx rate]`. Token counts per request come from logs or a measured sample, not a guess. Compare with a self-hosted or smaller model when volume is high.

## 2. TCO and option comparison
Compare options over the same horizon (usually 3 to 5 years, state why): build in-house, buy licence, SaaS, open source plus support; cloud, on-prem, hybrid. Include exit and migration cost, staff to operate, security and compliance cost, and data residency constraints (look up current Vietnamese rules with `vn-legal-policy-research`). Pair with `infrastructure-operations` for the operating side and `tech-stack-selection` for the technical side.

## 3. Unit economics (products)
- Cost per active user, per request, per patient or per case served; gross margin per unit.
- CAC, retention or churn, LTV, LTV to CAC, payback months on CAC. For B2B or government sales add sales cycle length and procurement time.
- Break-even volume: `fin_calc.py breakeven --fixed F --price P --unit-cost C`.

## 4. Investment appraisal
- Build a yearly model JSON (format in the script docstring) and run `fin_calc.py model model.json` for cash flows, NPV, IRR, payback, discounted payback and one-at-a-time sensitivity.
- Discount rate: take it from the funder, company policy or a cited cost of capital; state it. Use real or nominal consistently with the cash flows.
- IRR can mislead with non-conventional cash flows; report NPV first.
- For a startup or grant-funded project, also show monthly burn, runway and the milestone that unlocks the next funding.

## 5. Health interventions (cost-effectiveness)
When the question is value for health, not profit: define perspective (health system, payer, societal), comparator, horizon, outcome (cases detected, DALY or QALY averted), discount rate per the national or funder guideline (cite it), and report cost per outcome or ICER with sensitivity analysis. Follow CHEERS 2022 for reporting. Do not claim cost-effectiveness against a threshold without citing where the threshold comes from.

## 6. Vietnam specifics (look up each time)
VAT, corporate income tax and personal income tax rules, mandatory insurance rates, invoice rules, procurement rules for public and health facilities (Luật Đấu thầu and its decrees), rules for state-budget IT investment and IT service hiring, and financial norms for science and technology tasks. Cite số hiệu, điều/khoản and validity as of today; unverified means [TBD].

## 7. FinOps (running cost control)
Tag every resource by project and owner; budgets and alerts; monthly review of top cost drivers; rightsizing, autoscaling, scheduled shutdown of dev environments, storage tiering, commitment discounts only for stable load; LLM prompt caching, shorter prompts, smaller models for easy routes. Follows the FinOps Foundation phases Inform, Optimize, Operate.

## Deliverable
Sheets artifact (Inputs with sources, Model with formulas, Scenarios, Summary) or the user's format; a one-page memo with the decision, base result with range, top sensitivities, assumptions to confirm, and [TBD] list. Run `vn-output-hygiene` on the memo. Log the work as SFIA FMIT or INVA evidence with `sfia-growth-plan` if the user tracks growth.

Sources: FinOps Foundation framework (finops.org/framework); Husereau D et al. CHEERS 2022 statement, BMJ 2022;376:e067975; WHO Guide to cost-effectiveness analysis (WHO-CHOICE).

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: COMG L6; FEAS and BENM shared. Roles: Sustainable AI Lead, CAIO (support).
- L5: builds and tracks cost models for AI services (compute, tokens, licences, people), variance and forecasts.
- L6: sets AI cost management policy: unit cost metrics, allocation and tagging, budget guardrails and alerts, FinOps review with engineering, cost and carbon trade-offs with `sustainable-ai`.
Work products: AI cost policy, unit economics dashboard spec, monthly cost review pack.
