---
name: ai-audit-assurance
description: Plans and runs internal AI audits and assurance - audit universe and annual plan, scoping one AI system or the AI management system, criteria, evidence sufficiency, sampling, testing controls and model behaviour (fairness, accuracy, robustness, logging, human oversight), findings and non-conformities, corrective action follow-up, conformity readiness, and the quality system that keeps AI work assured. Use for "kiểm toán AI", "AI audit", "đánh giá tuân thủ AI", "assurance", "internal audit ISO 42001", "conformity assessment", "kiểm tra hồ sơ mô hình", "chuẩn bị chứng nhận".
---

# AI audit and assurance

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Every number, citation and legal statement carries a checkable source; otherwise write [TBD], never an estimate.

## SFIA scope (CWA 18398 AI roles)
Targets: AUDT L7, QUMG L7 (shared with `ai-governance-risk-compliance`), QUAS L6; supports TEST and MEAS evidence. Roles: AI Auditor (3-6), AI Quality and Evaluation Specialist (3-6), AI Compliance Officer, AI Governance Officer (to 7). Level text: https://sfia-online.org/en/skillcode/9/<CODE>, paraphrase only.
Limit: an audit is only independent if the auditor did not build or own the system. When Claude helped build it in this conversation, label the output "self-review, not independent audit" and recommend a separate reviewer (a fresh agent or a person).

## Evidence base
- Raji et al. 2020 end-to-end internal audit framework (SMACTR: scoping, mapping, artifact collection, testing, reflection) doi:10.1145/3351095.3372873.
- Birhane et al. 2024 on audit quality gaps: scope chosen by the auditee, no access to models or data, no follow-up arXiv:2401.14462.
- ISO 19011:2018 audit principles and programme management; ISO/IEC 42001:2023 clause 9.2 internal audit; ISO/IEC 42006:2025 for certification bodies (check scope live); model cards doi:10.1145/3287560.3287596, datasheets doi:10.1145/3458723 as artefacts to request.

## Workflow
1. Audit universe and plan (L6 to L7 work). List auditable entities from the AI inventory; rate each by risk tier, change since last audit, incidents, regulatory exposure; produce a rolling plan with coverage targets and resourcing. Board or audit committee approves it.
2. Scope one engagement. System or process, period, criteria (law article, standard clause title, internal policy, contract), exclusions with reasons, access needed (code, data, model, logs, people). Refuse a scope that hides the risky part; record the limitation if access is denied.
3. Map. Lifecycle from data to decommission, owners, controls claimed, prior findings.
4. Collect artefacts. Inventory entry, risk register rows, impact assessment, data sheet, model card, evaluation reports, change and release log, monitoring dashboards, incident log, training records, supplier contracts.
5. Test. For each control: design adequacy, then operating effectiveness on a sample (state sample size and selection method). Re-perform at least one model evaluation independently: same metric, held-out data, subgroup breakdown, robustness probe. Check logs can reconstruct a decision. Check human oversight happens in practice (sample override records).
6. Findings. Condition, criterion, cause, effect, rating (major, minor, observation), owner, due date. Evidence reference for every finding; no finding from opinion.
7. Report and follow-up. Executive summary, scope and limitations, opinion, findings, management responses. Track corrective actions to closure and re-test before closing.

## Quality system (QUMG, QUAS)
- Define quality objectives for AI work (evaluation coverage, documentation completeness, defect escape), measure them, review them in management review.
- Peer review of evaluations and documentation before release; checklists versioned.
- Non-conformity to corrective action to effectiveness check loop, with trend analysis across audits.

## What each level adds (own paraphrase; check live text)
- L5: leads audits of defined systems, judges evidence sufficiency, writes opinions.
- L6: designs the audit and assurance methodology for AI, sets the programme, influences control design across the organisation.
- L7 (AUDT, QUMG): sets audit and quality strategy and independence arrangements at board level.

## Deliverables
Audit plan, engagement scope memo, test programme (control, test step, sample, result, evidence ref), findings register, audit report, corrective action tracker, conformity readiness checklist (clause titles only).
