---
name: sfia-growth-plan
description: Builds a personal SFIA 9 growth plan - pick SFIA skills, self-assess each against the live level descriptions (linked and paraphrased, never copied), keep an evidence log (work done, your role, result, who verified), find the gap to the next level and suggest projects that would create the missing evidence. Use for "SFIA", "tự đánh giá năng lực", "lên level", "career growth plan", "evidence log", "portfolio năng lực", preparing for a review or promotion.
---

# SFIA growth plan

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms and SFIA skill names in English.

## Licence and copying (read first)
- SFIA is the intellectual property of the SFIA Foundation. The free Personal User licence covers private use for one's own development only; it excludes use by other people or organisations, the SFIA trademark and commercial use (https://sfia-online.org/en/licensing-sfia/personal-user-licence). Team or company use needs a Corporate licence; check https://sfia-online.org/en/licensing-sfia/choosing-a-licence.
- Distribution of significant SFIA extracts and translation of SFIA are not permitted under the personal licence, so never paste or translate level or skill descriptions into files, sheets or chat. For each skill and level: give the code, the level number, the URL, and a paraphrase of at most two short sentences in your own words. The user reads the original on the site.
- Fetch descriptions live each time (WebFetch or browser). SFIA versions change; never assess from memory. State the version (SFIA 9 unless the user names another).

## Facts to rely on (verify live if a decision depends on them)
- Seven levels of responsibility, defined generically at https://sfia-online.org/en/sfia-9/responsibilities by generic attributes (autonomy, influence, complexity, knowledge, business skills and behavioural factors).
- Each professional skill is defined only at some levels. Many stop at level 6; level 7 exists as a generic level, not for every skill. Show the skill's own range before planning. Example: NFTS is defined at levels 1 to 6 (https://sfia-online.org/en/sfia-9/skills/non-functional-testing).
- Skill pages: `https://sfia-online.org/en/sfia-9/skills/<slug>`. Resolve slugs from https://sfia-online.org/en/sfia-9/all-skills-a-z; never guess a slug. Common codes for this plugin are in `references/skill-map.md`.

## AI roles: CWA 18398 archetypes mapped to SFIA (use for any AI career target)
- `references/cwa18398-ai-roles.json` holds the SFIA Foundation's indicative mapping of the 37 CWA 18398:2026 AI role profiles (7 groups, levels 1 to 7) to SFIA 9 core and supporting skills, retrieved 2026-11-24 from https://sfia-online.org/en/tools-and-resources/ai-skills-framework/illustrative-levelled-role-archetypes-for-cwa-18398-ai-professional-role-profiles-mapped-to-sfia. Codes, level numbers and skill names only. Licence: this table is a significant extract of SFIA Foundation material. The free Personal User licence covers only one person's own use; use by members of one organisation needs that organisation's free Corporate User licence (register on sfia-online.org), which allows in-house use but no distribution or publication outside it, even to sister organisations (Extended Corporate User licence). Keep this plugin inside the licensed organisation; never publish it.
- Per skill it stores the levels SFIA 9 defines, the highest target any role needs (capped by the skill's own range: GOVN, BURM, ITSP, POMG reach 7; MLNG, DATS, AIDE stop at 6), and the plugin skill that does the work at that level.
- `python3 <this skill's base dir>/scripts/role_plan.py --list` lists roles; `role_plan.py "<role>" [--level N] [--evidence evidence-log.csv]` prints core and supporting skills, target level, owning plugin skill and, with a log, met / emerging / no evidence per skill.
- The mapping is a starting point (the source says to tailor it to operating model, sector, maturity and risk). Pick 3 to 6 of the role's core skills for the plan; supporting skills only when the user's job needs them.
- Re-fetch the page before a decision: the mapping may be revised when SFIA 10 is published (consultation open at https://sfia-online.org/en/tools-and-resources/ai-skills-framework/ai-sfia-10-consultation-interim).

## Workflow
1. Scope. Ask (or infer from the request) the target role and horizon, then pick 3 to 6 SFIA skills. More than six dilutes evidence. For AI roles run `role_plan.py`; otherwise use `tech-org-roles` for role-to-skill mapping.
2. Read live. For each skill, fetch its page and the generic responsibilities page. Record: code, defined level range, URL, one-line paraphrase per relevant level.
3. Self-assess with evidence, not feeling.
   - For each skill, start at the level the user believes, then check it against both the skill description and the generic attributes for that level.
   - A level counts as "met" only when at least two logged pieces of evidence show it and at least one has a verifier. One item, or none verified, means "emerging".
   - Generic attributes cap the claim: deep technical work done under close direction is still level 2 or 3 on autonomy. Say so plainly.
   - Output per skill: claimed level, assessed level, confidence (met / emerging / no evidence), and the evidence IDs behind it.
4. Evidence log. Keep `evidence-log.csv` (template in `references/evidence-log-template.csv`) or a Sheets artifact with these columns:
   `id, date, sfia_code, level_claimed, work_done, my_role, scope_and_autonomy, result_metric, verifier_name, verifier_role, verifier_contact_or_link, artefact_link, status`
   - `my_role` states what the user personally did, separate from the team result.
   - `result_metric` needs a number with its source, or [TBD].
   - `status`: draft, verified, rejected. Never mark verified without a named verifier.
   - Do not log patient data, personal data of others or confidential client details; link to a redacted artefact instead.
   - Run `python3 <this skill's base dir>/scripts/evidence_summary.py evidence-log.csv` to count evidence per skill and level and list unverified items.
5. Gap to next level. For each skill, compare the assessed level with the next level on the live page and the generic attributes. Write 2 to 4 gaps as observable behaviours (for example "sets the test approach for a product, not just executes test cases"), each linked to the source URL.
6. Projects that create evidence. For each gap, propose one project sized to the user's situation (solo, student, junior employee, team lead):
   - what to build or do, the role the user must hold in it, the expected artefact, the metric, and who could verify.
   - Point to the plugin skill that helps execute it (see `references/skill-map.md`).
   - Prefer real stakeholders (a lab, a hospital department, an open-source repo, a client) over toy projects, because higher levels need influence and accountability that solo work cannot show.
7. Review cadence. Re-run the assessment every 3 months; move items from draft to verified; update the plan.

## Honesty limits (state them in every plan)
- Skills and tools here help do the work and record it; they cannot award a level. Levels 5 to 7 depend on accountability, influence and organisational scope that only a real role gives.
- A self-assessment is not a certification. For a formal one, point to accredited SFIA assessors listed by the SFIA Foundation (look up current list).
- Where the user has no evidence yet, say "no evidence" rather than inferring a level from study or certificates.

## Deliverable shape
1. Summary table: skill, code, range, claimed, assessed, confidence, link.
2. Evidence log (CSV or Sheets).
3. Gap and project plan per skill, with links.
4. Next review date and the three highest-value actions.
