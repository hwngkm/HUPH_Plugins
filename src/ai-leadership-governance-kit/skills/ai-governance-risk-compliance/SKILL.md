---
name: ai-governance-risk-compliance
description: "Sets up AI governance, risk management and compliance at organisation level: AI policy and decision rights, AI inventory and risk tiering, risk register, ISO/IEC 42001 management system, third-party and foundation-model risk, supplier controls, board reporting, against Vietnamese AI and data law and the EU AI Act looked up live. Use for \"quản trị AI\", \"khung quản trị rủi ro AI\", \"sổ rủi ro AI của tổ chức\", \"tuân thủ AI\", \"Luật Trí tuệ nhân tạo\", \"EU AI Act\", \"ISO 42001\", \"chính sách AI\". The impact assessment of one AI feature goes to ai-ethics-impact-assessment."
---

# AI governance, risk and compliance

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms.

## SFIA scope (CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (data: eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`): GOVN L7, BURM L7, INAS L7, QUMG L7, SUPP L7, ITCM L6, IRMG L6, PEDP L6, AIDE L6. Roles served: AI Governance Officer (5-7), AI Risk Manager (3-7), AI Compliance Officer (3-6), Responsible AI Officer (4-6), CAIO (6-7). Read level text at https://sfia-online.org/en/skillcode/9/<CODE>; paraphrase, never copy.
Limit: this skill drafts the policy, register, reports and controls a level 6 or 7 holder would own. Approval, risk appetite and accountability stay with named people in the organisation; write their names and decision dates, or [TBD].

## Legal and standards base (check live before relying on it)
- Vietnam: Vietnamese AI and data legal set (same list as eng-product-kit `ai-ethics-impact-assessment`; verified 24/11/2026, re-check live): Luật Trí tuệ nhân tạo số 134/2025/QH15 (in force 01/03/2026; Điều 9 three risk levels: cao, trung bình, thấp; Điều 35 transition for systems running before 01/03/2026, 18 months for y tế, giáo dục, tài chính, 12 months (to 01/03/2027) for other sectors); Nghị định 142/2026/NĐ-CP (30/04/2026, in force 01/05/2026) detailing classification before use, notification on the Bộ Khoa học và Công nghệ one-stop AI portal, conformity assessment of high-risk systems, labelling, serious incident reporting and sandbox; Quyết định 33/2026/QĐ-TTg (30/06/2026) Danh mục hệ thống AI có rủi ro cao, applying from 15/08/2026 and covering health among 6 sectors; Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 with Nghị định 356/2025/NĐ-CP (Chương VII of Nghị định 392/2026/NĐ-CP amends its impact assessment procedures and the giấy chứng nhận đủ điều kiện kinh doanh dịch vụ xử lý dữ liệu cá nhân from 15/11/2026: dossiers still due within 60 days on Mẫu 01a/01b and 02a/02b as in 356, review now 11 working days) and sanctions in Nghị định 330/2026/NĐ-CP (19/08/2026); Luật Dữ liệu số 60/2024/QH15; for health, Luật Khám bệnh, chữa bệnh số 15/2023/QH15, Nghị định 102/2025/NĐ-CP and medical device rules for software as a medical device. Read the article text before citing; secondary summaries disagree on details.
- EU: AI Act (Regulation (EU) 2024/1689) as amended by the Digital Omnibus on AI (Regulation (EU) 2026/1744 of 8 July 2026, OJ L 24/07/2026, in force 27/07/2026; eur-lex.europa.eu/eli/reg/2026/1744/oj). Annex III high-risk obligations apply from 2 December 2027 and Annex I product-embedded systems from 2 August 2028. Article 4 AI literacy is now a duty to take measures supporting AI literacy, not to ensure a sufficient level. Read article text on EUR-Lex for any obligation you cite; article content changed in the Omnibus.
- Standards: ISO/IEC 42001:2023 AI management system; ISO/IEC 23894:2023 AI risk management; ISO/IEC 38507:2022 governance implications of AI; ISO/IEC 42005:2025 impact assessment; ISO 31000:2018; NIST AI RMF 1.0 (doi:10.6028/NIST.AI.100-1) and Generative AI Profile NIST AI 600-1 (doi:10.6028/NIST.AI.600-1).

## Workflow
1. Context and scope. Organisation type (provider, deployer, both; public, hospital, startup), sectors, jurisdictions, existing ISMS/QMS, who sits on the board. Decide which law applies before designing controls.
2. AI inventory. One row per AI system or use: owner, purpose, users and affected people, model and supplier, data categories (health, children, biometrics flagged), autonomy, deployment status. Unknown fields stay [TBD]; inventory gaps are findings.
3. Risk tiering. Classify each system under each applicable law (live article cites) and an internal tier. For Vietnam use the Law 134 Điều 9 levels (cao, trung bình, thấp) plus prohibited acts, check the Quyết định 33/2026/QĐ-TTg list first, and note the Điều 35 deadline for systems already running; use EU tiers (prohibited, high, limited, minimal) only for EU scope. Record the reasoning and the person who signed it. Ambiguous cases go to the governance committee, not to the analyst.
4. Risk register (ISO 31000 / ISO/IEC 23894 shape): risk ID, system, cause, event, consequence for people and organisation, likelihood, impact, inherent score, controls, owner, residual score, treatment, review date. Separate model, data, operational, security, legal, third-party and societal risks. Division of work: this skill owns the organisation-level inventory, tiering record and register; `ai-ethics-impact-assessment` (eng-product-kit) owns the per-system impact assessment, and `ai-safety-engineering` the hazard analysis and safety case. Link to them, do not redo them.
5. Controls. Map each risk to controls and evidence: data governance, documentation (model cards, datasheets), logging, human oversight, accuracy and robustness testing, security (`secure-engineering`), incident handling (`ai-incident-response`), change control, supplier clauses. Use ISO/IEC 42001 Annex A as the control catalogue; justify every exclusion.
6. Third parties and foundation models. Due diligence on providers: documentation available, data use and retention, region, sub-processors, incident notice, audit rights, exit plan. Put these into the contract (ITCM) and the supplier review cycle (SUPP).
7. Governance structure. Decision rights (who approves a new high-tier use, who can stop a system), committee terms of reference, escalation paths, reporting cadence, policy owner. Three lines: owners, risk/compliance oversight, independent audit (`ai-audit-assurance`).
8. Reporting. Board pack: inventory counts by tier, top residual risks against appetite, incidents and near misses, overdue actions, regulatory changes, decisions needed. Numbers come from the register with its date.

## What each level adds (own paraphrase; check live text)
- L5: runs the register and compliance checks for a set of systems, advises owners, ensures controls operate.
- L6: designs the organisation's AI governance framework, policies and risk methodology; leads committees; influences senior decisions and external obligations.
- L7 (GOVN, BURM, INAS, QUMG, SUPP): sets AI risk appetite, enterprise governance direction and assurance strategy with the board; accountable for the whole system of control.

## Deliverables
- AI policy (purpose, scope, principles, prohibited uses, roles, approval gates, exceptions, review date).
- AI inventory and risk-tiering record; risk register (Sheets artifact or CSV); control matrix (risk to control to evidence to owner).
- Committee terms of reference and RACI; board report template; regulatory watch log with sources and dates.
- AIMS gap analysis against ISO/IEC 42001 clauses 4 to 10 and Annex A (clause titles only; do not reproduce ISO text).

## Checks before delivery
- Every legal statement has a live source, article and validity date; every number has a source or [TBD] (`claim-verification`).
- No control is marked effective without evidence and a test date.
- Risk appetite and acceptance decisions name a human approver.
