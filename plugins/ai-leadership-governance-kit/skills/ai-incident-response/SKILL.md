---
name: ai-incident-response
description: "Prepares for and handles incidents in AI systems: severity scale, detection, triage, containment (rollback, disable, human fallback), root cause, serious-incident reporting to authorities looked up live, user communication, AI service desk, postmortems and trend reports. Use for \"sự cố AI\", \"AI incident\", \"báo cáo sự cố nghiêm trọng\", \"rollback mô hình\", \"mô hình trả lời sai hàng loạt\", \"postmortem AI\", \"service desk AI\". Outages of non-AI systems (HIS, servers, network), and infrastructure faults under an AI service, go to infrastructure-operations."
---

# AI incident response and reporting

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Every number, citation and legal statement carries a checkable source; otherwise write [TBD], never an estimate.

## SFIA scope (CWA 18398 AI roles)
Targets: USUP L6, SCAD L6, PBMG L5, ASUP L5, CSMG L5; works with BURM, MEAS, RLMT, INAS, PEDP, AUDT. Roles: AI Incident Response and Reporting Lead (2-6), AI Service Support Specialist (1-5), AI Operations Manager (4-6), AI Observability and Monitoring Specialist. Level text: https://sfia-online.org/en/skillcode/9/<CODE>, paraphrase only.
Limit: legal reporting duties and deadlines differ by law, sector and role (provider, deployer). Look them up now for the case; never state a deadline from memory. Notification to an authority is decided and sent by the accountable person.

## Evidence base
- OECD definitions of AI incident and AI hazard (OECD AI Papers No. 16, 2024, doi:10.1787/d1a8d965-en); AI Incident Database for precedent search (McGregor 2021, doi:10.1609/aaai.v35i17.17817).
- IT incident and problem practice: `infrastructure-operations` (ITSM) and `devops-sre` (blameless postmortem, error budgets); security incidents: `secure-engineering`.

## Prepare
1. Definition and scope. What counts as an AI incident here (harm to health, safety, rights, property, environment, critical service; also near misses and hazards), what stays a normal defect.
2. Severity scale with examples per level (for example S1 harm to a person or legal breach, S2 wrong outputs at scale without known harm, S3 degraded quality, S4 cosmetic), and the response time and escalation for each.
3. Detection signals. Monitoring alerts (drift, error rate, refusal rate, toxicity or safety classifier hits, latency, cost spikes), user reports, complaint channel, staff reports, red-team findings, media. Every AI service has a visible "report a problem" path.
4. Runbooks per system: how to roll back the model or prompt version, disable a feature, switch to the human or rules fallback, preserve logs and inputs (respect personal data rules), who to call. Test them in drills.
5. Reporting map. For each jurisdiction and role: what must be reported, to whom, how fast, by whom; sources and retrieval date. Vietnam: Luật Trí tuệ nhân tạo 134/2025/QH15 Điều 12 and Nghị định 142/2026/NĐ-CP (serious incidents: preliminary report on the Bộ Khoa học và Công nghệ one-stop AI portal within 72 hours for urgent incidents or 5 working days for others, follow-up within 15 days, preserve logs; secondary sources tilleke.com and hethongphapluat.com, verify the article text live), personal data breach rules under Luật 91/2025/QH15 and Nghị định 356/2025/NĐ-CP, sector rules (health). EU: AI Act serious incident duties as amended, read on EUR-Lex.

## Respond
1. Triage: confirm, classify severity, open the record, name the incident lead and communicator.
2. Contain first: stop harm (rollback, disable, fallback), then investigate. Record every action with time.
3. Preserve evidence: model and prompt versions, config, inputs and outputs, monitoring snapshots, user reports.
4. Assess impact: who was affected, how many, which decisions were made on bad outputs, whether those decisions need reversal or contact with affected people.
5. Notify: internal escalation per severity; regulator or authority when the reporting map requires; affected users in plain language. Drafts go to the accountable person for approval.
6. Recover: fix, validate on the failing cases plus regression suite, staged re-release.

## Learn (PBMG)
- Blameless postmortem within the agreed window: timeline, detection gap, root causes (technical, data, process, human factors, governance), what went well, actions with owners and dates.
- Problem records for recurring causes; trend report by system, cause and severity; feed risks into the register (`ai-governance-risk-compliance`) and tests into evaluation suites.

## Service support (ASUP, CSMG)
Service desk scripts that state what the AI can and cannot do, escalation to a human, knowledge articles for known issues and workarounds, user feedback loop into product backlog, support metrics (first contact resolution, reopen rate, satisfaction).

## What each level adds (own paraphrase; check live text)
- L5: leads response for a service, ensures procedures work, writes reports.
- L6 (USUP, SCAD): sets the AI incident management and reporting framework across the organisation, aligns it with security and regulatory duties, influences leadership on systemic fixes.

## Deliverables
Incident policy and severity scale, reporting map with live sources, per-system runbooks, incident record template, notification drafts, postmortem report, problem register, quarterly trend report, drill plan.
