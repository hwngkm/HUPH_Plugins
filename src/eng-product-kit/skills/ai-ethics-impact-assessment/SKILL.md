---
name: ai-ethics-impact-assessment
description: "Runs the ethics review and impact assessment of one AI system or feature: intended use and misuse, affected people, harms and benefits, subgroup fairness, transparency, human oversight, privacy, safety, monitoring, with NIST AI RMF, ISO/IEC 42005, WHO guidance for AI in health and current Vietnamese law looked up live. Use for \"đánh giá tác động AI\", \"AI impact assessment\", \"AI có công bằng không\", \"rủi ro của tính năng AI này\", before launching or changing an AI feature. A DPIA under personal data law goes to secure-engineering, or research-ethics-protocol for research data."
---

# AI ethics and impact assessment

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. This skill supports judgment; it is not legal advice. Flag where a lawyer, ethics committee (Hội đồng đạo đức) or regulator must decide.

## When to run
At design, before deployment, and on any significant change (new model, new population, new data source, new use). ISO/IEC 42005:2025 frames impact assessment across the AI system life cycle; repeat, do not run once.

## Frameworks (use as structure, cite, do not paste text)
- NIST AI RMF 1.0 (NIST AI 100-1): functions Govern, Map, Measure, Manage; Generative AI Profile NIST AI 600-1 for LLM risks. Free.
- ISO/IEC 42001:2023 AI management system (certifiable) and ISO/IEC 42005:2025 AI system impact assessment (guidance). Paid standards: cite clause numbers only from a licensed copy.
- WHO "Ethics and governance of artificial intelligence for health" and its guidance on large multi-modal models, for health use cases.
- EU AI Act only if the product is placed on the EU market.

## Vietnamese law (look up every time)
Before writing any legal statement, run `vn-legal-policy-research` for at least: Luật Trí tuệ nhân tạo số 134/2025/QH15 (Điều 9 levels cao, trung bình, thấp; Điều 35 transition, 18 months for health), Nghị định 142/2026/NĐ-CP (classification, labelling, serious incidents) and Quyết định 33/2026/QĐ-TTg (high-risk list from 15/08/2026); Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 and Nghị định 356/2025/NĐ-CP (sensitive data, consent, impact assessment dossiers); Luật Dữ liệu số 60/2024/QH15; for health, Luật Khám bệnh, chữa bệnh số 15/2023/QH15, Nghị định 102/2025/NĐ-CP and medical device rules if the AI is software as a medical device. Record số hiệu, điều/khoản, hiệu lực as of today; unverified means [TBD].

## Workflow
1. System card. Purpose, intended users, intended setting, out-of-scope uses, model and data sources, decision the output feeds, degree of automation (advice, recommendation, automatic action).
2. Stakeholders and impacts. List directly affected people (patients, citizens, staff), indirectly affected groups and vulnerable groups (children, elderly, ethnic minorities, people with disability, low digital literacy). For each: benefits, harms, likelihood, severity, reversibility.
3. Risk tier. Classify under the current Vietnamese AI law (looked up) and, if relevant, the EU AI Act. Explain the reasoning in two lines. Health, credit, employment, education and public services usually need the strictest review.
4. Fairness. Define subgroups that matter for the context. Report performance per subgroup with confidence intervals and sample sizes; choose the fairness criterion explicitly (equal error rates, calibration, equal opportunity) and say which trade-off it implies. Small subgroups: say the estimate is unreliable rather than claiming fairness.
5. Transparency. What users are told (that AI is involved, its limits, how to contest); labelling of AI-generated content as required by law; model and data documentation (model card, datasheet).
6. Human oversight. Who can override, when the system must abstain or escalate, how operators are trained, how automation bias is countered. For clinical use, a qualified clinician stays responsible for the decision.
7. Privacy and security. Legal basis and consent, data minimisation, retention, cross-border transfer, de-identification, prompt-injection and data-leak risks (`secure-engineering`).
8. Safety and robustness. Hazard list with mitigations; non-functional and robustness tests (`non-functional-testing`); fail-safe behaviour.
9. Accountability and monitoring. Named owner, incident and complaint channel, metrics and thresholds that trigger review, review date, decommission criteria.
10. Decision. Go, go with conditions (list them with owners and dates), or no-go. Record who decided.

## Deliverable: impact assessment record
Sections 1 to 10 above, a risk register table (risk, affected group, likelihood, severity, mitigation, residual risk, owner, status), the legal basis table with links, open questions [TBD], and sign-off. Keep it as a Docs artifact or the institution's form. Log the work as SFIA AIDE or SFAS evidence with `sfia-growth-plan` if the user tracks growth.

## Do not
- Do not declare a system "fair", "safe" or "compliant" without the evidence and the legal lookup.
- Do not use real patient data in examples; use synthetic or de-identified data.
- Do not treat an ethics checklist as a substitute for ethics committee approval in research involving humans.

Sources: NIST AI 100-1 (nist.gov/itl/ai-risk-management-framework); NIST AI 600-1; ISO/IEC 42001:2023 (iso.org/standard/81230.html); ISO/IEC 42005:2025 (iso.org/standard/44545.html); WHO 2021 ethics and governance of AI for health.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: AIDE L6 (primary owner for policy, organisation-level register and governance is `ai-governance-risk-compliance`; hazard analysis, red teaming and safety cases go to `ai-safety-engineering`; both in ai-leadership-governance-kit). Roles: Responsible AI Officer, AI Governance Officer, most AI roles in support.
- L5: leads impact assessments and ethics reviews for systems; advises owners on mitigations.
- L6: designs the organisation's impact assessment method and ethics review process (when required, who reviews, escalation to an ethics board, publication), and builds ethics competence (`ai-workforce-learning`).
