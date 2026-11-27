---
name: ai-strategy-transformation
description: "Builds enterprise AI strategy and leads AI transformation: vision tied to organisation strategy, AI portfolio and programme management, operating model, process redesign, change management and adoption, benefits realisation, advice to executives. Use for \"chiến lược AI\", \"chuyển đổi AI\", \"lộ trình AI\", \"AI roadmap\", \"danh mục dự án AI\", \"operating model AI\", \"CAIO\", \"tư vấn AI cho lãnh đạo\"."
---

# AI strategy and transformation

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Every number, citation and legal statement carries a checkable source; otherwise write [TBD], never an estimate.

## SFIA scope (CWA 18398 AI roles)
Targets: ITSP L7, POMG L7, PGMG L7, INOV L7, OCDV L7, ORDI L7, BPRE L7, RLMT L7, CIPM L6, OCEN L6, CNSL L6, TECH L6, EMRG L6; works with BENM L6 (`ba-project-management`). Roles: Chief AI Officer (6-7), AI Transformation Lead (5-7), AI Advisor (4-6), AI Product Manager and AI Manager in part. Level text: https://sfia-online.org/en/skillcode/9/<CODE>, paraphrase only.
Limit: strategy outputs are proposals until the executive team decides. Write who decides, by when, and what evidence would change the decision.

## Principles (evidence)
- Start from organisation outcomes, not models. Each AI initiative states the decision or process it changes, the measure, the owner and the human role around it.
- Treat governance as part of strategy: risk appetite, prohibited uses and approval gates come from `ai-governance-risk-compliance`; ISO/IEC 38507:2022 frames board responsibilities for AI.
- Value claims need a baseline and a counterfactual; adoption without measured benefit is not success.
- Adding AI to a process does not guarantee a better human-AI team: explanations can raise acceptance of AI advice whether or not it is right (Bansal et al. 2021, doi:10.1145/3411764.3445717). Plan process redesign and measurement, not just tool roll-out.

## Workflow
1. Diagnose. Strategy documents, current AI use (inventory), data and platform readiness (`data-systems-design`, `infrastructure-operations`), skills (`ai-workforce-learning`), risk posture, budget. Interview leaders; note conflicting goals.
2. Scan (EMRG, INOV). Technology radar of AI capabilities relevant to the sector with maturity, cost, risk and vendor lock-in; check claims against primary sources (`repo-and-model-research`, `claim-verification`). Separate hype from evidence; mark unknowns [TBD].
3. Vision and objectives (ITSP). 3 to 5 objectives with measurable key results, horizon, dependencies, explicit non-goals and the risk appetite statement they assume.
4. Portfolio (POMG, PGMG). Candidate use cases scored on value, feasibility, data readiness, risk tier, time to value and strategic fit; kill criteria; balance quick wins, platform enablers and bets. Group into programmes with benefits maps, dependencies and stage gates. Cost and NPV from `tech-finance-modeling`.
5. Operating model (ORDI, OCDV). Hub, spoke or federated AI team; decision rights; platform vs product responsibilities; role mix from the CWA 18398 archetypes (`sfia-growth-plan` role map); sourcing (build, buy, partner); capability roadmap (data, MLOps, governance, skills).
6. Process redesign (BPRE). As-is and to-be for each process the AI touches, with the human task that remains, error handling and override; measure cycle time, quality and workload before and after.
7. Change and adoption (CIPM, OCEN). Stakeholder map (RLMT), impact on each group, communication plan, training, champions, resistance log, adoption metrics, feedback channel; workforce impact handled openly with HR and employee representatives.
8. Benefits realisation (BENM). Benefit owner, baseline, target, measurement date, attribution method; quarterly review; stop or pivot initiatives that miss.
9. Advise (TECH, CNSL). Options papers for executives: question, options, evidence, risks, cost, recommendation, what would change it. Independent of vendor interest; disclose conflicts.

## What each level adds (own paraphrase; check live text)
- L5: plans and delivers a programme or an advisory engagement; ensures benefits are tracked.
- L6: shapes the organisation's AI strategy, portfolio method and operating model; influences executives and external partners.
- L7: sets AI vision and direction for the whole organisation, mobilises resources and culture, holds strategic accountability with the board.

## Deliverables
AI strategy (context, vision, objectives and key results, principles and risk appetite reference, portfolio, operating model, roadmap, investment, risks, governance, review cycle); use-case scoring sheet (Sheets artifact); programme charter and benefits map; operating model and RACI; change and communication plan; executive options paper; board update. Use `research-methods-kit` and `claim-verification` for any external figure.
