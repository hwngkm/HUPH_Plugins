---
name: ai-safety-engineering
description: Engineers and assesses the safety of AI systems - hazard and harm analysis, misuse and abuse cases, safety requirements, safety cases, red teaming and dangerous-capability evaluation, safeguards and fallbacks, human oversight and intervention design, functional safety where AI sits in a safety-related function, release gates and post-deployment safety monitoring. Use for "AI safety", "an toàn AI", "red teaming", "đánh giá nguy hại", "misuse", "safety case", "guardrails an toàn", "kiểm thử an toàn mô hình", "AI y tế có an toàn không".
---

# AI safety engineering

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Every number, citation and legal statement carries a checkable source; otherwise write [TBD], never an estimate.

## SFIA scope (CWA 18398 AI roles)
Targets: SFEN L6, SFAS L6; contributes to BURM, TEST, MEAS, AIDE. Roles: AI Safety Specialist (3-6), AI Researcher (support), AI Quality and Evaluation Specialist. Level text: https://sfia-online.org/en/skillcode/9/<CODE>, paraphrase only.
Limit: a safety case argues that residual risk is acceptable; the acceptance decision belongs to the accountable owner and, for medical devices or regulated products, to the regulator's process. Never write "safe" without the context, the evidence and the residual risks.

## Evidence base
- Sociotechnical layering of evaluation: capability, human interaction, systemic impact (Weidinger et al. 2023, arXiv:2310.11986).
- Red teaming practice and lessons (Ganguli et al. 2022, arXiv:2209.07858); evaluations for extreme risks feeding deployment decisions (Shevlane et al. 2023, arXiv:2305.15324).
- Misuse, disuse and over-reliance on automation (Parasuraman and Riley 1997, doi:10.1518/001872097778543886; Lee and See 2004, doi:10.1518/hfes.46.1.50_30392).
- Functional safety with AI elements: ISO/IEC TR 5469:2024. Generative AI risk catalogue: NIST AI 600-1.

## Workflow
1. Define the system and context. Intended use, users, environment, autonomy level, what it can actuate or influence, foreseeable misuse. Health use: clinical setting and who acts on the output.
2. Hazard and harm analysis. Combine a top-down method (for example STPA-style unsafe control actions, or FMEA per component) with AI failure modes: wrong but confident output, hallucinated facts or citations, distribution shift, subgroup failure, prompt injection leading to unsafe action, unsafe content, over-reliance, silent degradation. Record severity, exposure, detectability.
3. Misuse and abuse cases. Who could use it to cause harm, how, with what effort; which are out of scope and why.
4. Safety requirements. Each hazard gets requirements: refuse or abstain conditions, confidence thresholds, scope limits, rate limits, human confirmation for consequential actions, safe defaults, fallback to non-AI path, kill switch and rollback. Make them testable.
5. Evaluation and red teaming. Test set per hazard (including adversarial and out-of-distribution items), subgroup breakdown, red team with domain experts and diverse testers, success criteria fixed before testing. Re-run on every model or prompt change (`mlops-llmops`, `non-functional-testing`).
6. Human oversight design. Who monitors, what they see, when they can intervene, how overrides are logged, how over-reliance is reduced (`human-ai-interaction-design`).
7. Safety case. Claims, arguments, evidence, assumptions, residual risks, monitoring commitments; GSN-style structure is acceptable. Link every piece of evidence.
8. Release gate and monitoring. Go or no-go criteria; staged rollout; safety metrics and triggers in production; incident path to `ai-incident-response`.

## What each level adds (own paraphrase; check live text)
- L5: leads safety analysis and assessment for a system, ensures requirements and evidence are complete.
- L6: sets the organisation's AI safety engineering and assessment approach, release criteria and red-team programme; influences design and leadership decisions.

## Deliverables
Hazard log, misuse case list, safety requirements with test links, red-team plan and report, evaluation report by hazard and subgroup, safety case, release gate checklist, production safety monitoring plan.
