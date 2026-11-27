---
name: ba-project-management
description: "Business analysis and project management for tech and health-IT projects: stakeholders, as-is and to-be BPMN process models, requirements and user stories with Gherkin criteria, traceability, UAT; charter, WBS, schedule, RACI, risk register, change control, status reports, budget, closure, for agile, predictive or hybrid delivery. Use for \"phân tích nghiệp vụ\", \"viết yêu cầu\", \"user story\", \"BRD\", \"SRS\", \"quản lý dự án\", \"kế hoạch dự án\", \"WBS\", \"RACI\", \"báo cáo tiến độ\"."
---

# Business analysis and project management

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Size the paperwork to the project: a two-person, six-week build needs a one-page charter, a backlog and a weekly update, not a full PMO pack. Related: `product-management:write-spec`, `product-management:sprint-planning`, `product-management:stakeholder-update` (if installed); `product-design-thinking` for discovery before requirements.

## Reference frames (cite, do not copy text)
- BABOK Guide v3 (IIBA), six knowledge areas: Business Analysis Planning and Monitoring; Elicitation and Collaboration; Requirements Life Cycle Management; Strategy Analysis; Requirements Analysis and Design Definition; Solution Evaluation.
- PMBOK Guide 8th edition (PMI, published November 2025; principles and domain count checked on pmi.org/standards/pmbok 24/11/2026): six principles (adopt a holistic view, focus on value, embed quality, lead accountably, integrate sustainability, build empowered teams), seven performance domains and five focus areas; verify domain names on pmi.org before listing them. Scrum Guide and Kanban for agile delivery.
- Public projects in Vietnam using state budget for IT, and health-IT projects (EMR, HIS, data sharing), follow specific decrees and circulars: look them up with `vn-legal-policy-research` before planning approvals, procurement or timelines.

## Business analysis workflow
1. Problem and value. Problem statement, who has it, evidence (data, interviews), desired outcome with a measurable indicator and its source ([TBD] if none), constraints, out of scope.
2. Stakeholders. Map by influence and interest; note decision makers, users, data owners, IT/security, legal and ethics. For hospitals: clinical lead, nursing, IT, quality, finance, data protection.
3. Elicit. Interviews, observation (shadowing a clinic flow), document and form review, workshops, existing system data. Record source of every requirement.
4. Model current and future state. BPMN 2.0 for processes (swimlanes per role), context diagram, data flow or entity list for data. Mark pain points and the change.
5. Requirements.
   - Business, stakeholder, solution (functional and non-functional) and transition requirements. Non-functional ones get measurable targets via `non-functional-testing`.
   - User story: "As a <role>, I want <capability> so that <outcome>"; INVEST check.
   - Acceptance criteria in Gherkin (Given, When, Then), including error and edge cases, Vietnamese text and permission cases.
   - Prioritise with MoSCoW or value versus effort; state who decided.
6. Traceability. Matrix: requirement id, source, priority, design or story, test case, release, status. Every requirement traces to a need; every test traces to a requirement.
7. Validate and evaluate. Walkthrough with stakeholders, prototype checks, UAT plan (scenarios, real users, entry and exit criteria, defect triage), then post-release evaluation against the outcome indicator.

## Project management workflow
1. Charter (one page): goal and value, scope and non-scope, deliverables, milestones, budget [TBD if unknown], sponsor, PM, key risks, success criteria, approval.
2. Approach: predictive (fixed scope, regulated approvals), agile (uncertain scope, frequent feedback) or hybrid (fixed milestones, agile inside). Say why.
3. Scope and WBS: deliverable-based breakdown to work packages of a size one person can own; WBS dictionary for anything ambiguous.
4. Schedule: dependencies, critical path, milestones, buffers; Gantt for predictive, release plan and sprint cadence for agile. Estimates as ranges with assumptions; never present a single invented date as certain.
5. Team and RACI: one Accountable per deliverable; check that every decision has an owner (see `tech-org-roles`).
6. RAID log: risks (probability, impact, response, owner, trigger), assumptions, issues, dependencies. Review weekly.
7. Change control: request, impact on scope, time, cost, quality and risk, decision, record. Agile: changes go through backlog refinement with the product owner.
8. Monitoring: status report with RAG per area, progress against milestones, burn-up or earned value where useful, top risks, decisions needed. Use `product-management:stakeholder-update` for audience-specific versions.
9. Quality and compliance gates: security review, data protection and AI impact assessment where relevant (`secure-engineering`, `ai-ethics-impact-assessment`), UAT sign-off, go-live checklist (`engineering:deploy-checklist`).
10. Closure: acceptance, handover and support model, benefits review date, lessons learned.

## Templates to produce on request
BRD or SRS outline, user story set with Gherkin, traceability matrix (Sheets), charter, WBS, schedule, RACI (Sheets), RAID log (Sheets), status report, change request form, UAT plan, lessons learned. Vietnamese administrative documents (tờ trình, kế hoạch, báo cáo) follow Nghị định 30/2020/NĐ-CP format via `vn-document-format`.

## SFIA mapping
BA work evidences BUSA, REQM, BSMO, FEAS, BPTS; PM work evidences PRMG, BURM, BENM, RLMT; larger scope PGMG, POMG. Log evidence with `sfia-growth-plan`.

Sources: IIBA BABOK Guide v3 (iiba.org); PMI PMBOK Guide 8th edition (pmi.org); Scrum Guide 2020 (scrumguides.org); OMG BPMN 2.0.2 (omg.org/spec/BPMN).

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: BUSA L6, REQM L6, FEAS L6, BENM L6, PRMG L6, PROF L6, DEMG L6, BPTS L6; BPRE to 7 with `ai-strategy-transformation`. Roles: AI Business Analyst (2-6), AI Project Manager (4-6), AI Product Manager.
- L5: leads analysis, requirements and delivery of an AI project: use-case feasibility including data readiness and risk tier, acceptance criteria for model behaviour, benefits baseline, UAT with seeded AI errors.
- L6: sets the organisation's methods for AI business analysis, feasibility, requirements, delivery and benefits management: stage gates that include ethics, risk and evaluation evidence, a project management office standard for AI uncertainty (experiments, kill criteria), and benefits tracking across projects.
Work products: AI use-case intake and feasibility template, requirements standard for AI behaviour, AI project lifecycle with gates, benefits register, PMO reporting pack.
