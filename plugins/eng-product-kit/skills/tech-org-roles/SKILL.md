---
name: tech-org-roles
description: Maps the functions, roles, skills and levels of a technology R&D and product company (research, product, design, engineering, data and AI, MLOps/DevOps/SRE, security, quality, delivery, go-to-market, legal and people) and turns them into org designs, staffing plans, job descriptions, RACI, skills matrices and career ladders. Use for "vị trí, vai trò trong công ty công nghệ", "cơ cấu team", "tuyển ai trước", "JD", "skills matrix", "career ladder".
---

# Tech R&D company roles

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English role titles beside Vietnamese ones. The full role catalog (mission, core skills, outputs, works with) is in `references/role-catalog.md`; read only the sections the task needs.

## 1. Frame
- Stage (idea, MVP, product-market fit, scale), product type (B2B, B2C, health, public sector), regulated domain or not, budget for headcount, existing people and their real skills.
- Roles are bundles of responsibilities; in small teams one person holds several. Map responsibilities first, then people.

## 2. Team shape (Team Topologies, Skelton and Pais)
- Stream-aligned teams own a user journey end to end; platform teams provide self-service internal tools (CI/CD, data platform, ML platform); enabling teams coach on a capability (security, accessibility, MLOps) for a period; complicated-subsystem teams own deep specialist parts (e.g. a speech or NLP model).
- Interaction modes: collaboration, X-as-a-Service, facilitating. Keep each team's cognitive load small enough to own its domain.

## 3. Levels (SFIA 9)
Use SFIA's seven levels of responsibility for ladders: 1 Follow, 2 Assist, 3 Apply, 4 Enable, 5 Ensure/advise, 6 Initiate/influence, 7 Set strategy/inspire/mobilise. SFIA 9 lists 147 professional skills; map each role to the skills it needs and the level per skill, never one level for the whole person.

## 4. Typical deliverables
- Org map: functions, teams, roles, reporting and collaboration lines.
- Staffing plan by stage: which responsibilities are covered by whom now, gaps, hire order with the reason for each hire.
- RACI for key processes (discovery, release, incident, data access, model launch, security review, legal review).
- Job description: mission, outcomes for 6 to 12 months, responsibilities, must-have and nice-to-have skills with SFIA level, how success is measured. Check employment terms against current Bộ luật Lao động and related decrees by fresh lookup before publishing; avoid discriminatory requirements.
- Skills matrix: people by skills with current and target SFIA level; training plan for gaps. For one person's evidence-based self-assessment and growth plan, use `sfia-growth-plan`. Company-wide SFIA use needs the SFIA Corporate licence, not the personal one.

## 5. Checks
- Every critical responsibility has exactly one accountable owner (security, privacy/data protection, incident command, model risk, clinical safety in health products).
- Regulated domains (health, data, AI): name who owns legal and regulatory compliance and when it is involved; legal duties come from fresh lookups.
- No role exists only on paper: each has outputs and a measure.

Sources: SFIA 9 (sfia-online.org, levels of responsibility; BCS on 147 skills); Skelton M, Pais M. Team Topologies. IT Revolution; 2019.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
For AI teams use the 37 CWA 18398 role archetypes and their SFIA mapping (`sfia-growth-plan/references/cwa18398-ai-roles.json`, `role_plan.py --list`). Supports ORDI and WFPL (owners: `ai-strategy-transformation`, `ai-workforce-learning`). Use the archetype level range to set the ladder for each role rather than inventing levels.
