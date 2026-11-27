---
name: product-design-thinking
description: Runs design thinking and product discovery for a new product, feature or service - framing the problem, understanding users (JTBD, interviews), "How might we", ideation, assumption mapping, prototypes and lean experiments, then a decision. Use for "design thinking", "tư duy sản phẩm", "ý tưởng sản phẩm", "khám phá vấn đề", validating an idea before building. Specs, roadmaps and brainstorm partners live in the Product Management plugin.
---

# Product & design thinking

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese). Work as a sharp partner: push for evidence, name weak assumptions, keep the user deciding. Process: Double Diamond (discover -> define, develop -> deliver), diverging then converging twice.

## 1. Discover (diverge on the problem)
- Who exactly is struggling, in what situation, how often, what they do today (the real competitor is the current workaround).
- Jobs To Be Done: "When <situation>, I want to <motivation>, so I can <outcome>." Separate functional, emotional, social jobs.
- Interview guide: past behaviour, not opinions ("Lần gần nhất bạn... bạn đã làm gì?"); no leading questions; 5-8 interviews per segment before concluding.
- Evidence log: each insight with source (interview id, data, observation); unsupported = assumption.

## 2. Define (converge)
- Problem statement: user + need + insight; one sentence.
- 3-5 "How might we..." questions, neither too broad nor solution-shaped.
- Success metric that would prove the problem is solved (behaviour, not satisfaction).

## 3. Develop (diverge on solutions)
- Quantity first: ≥ 10 ideas per HMW, including "do nothing", non-software and service options; Crazy 8s, analogies from other industries, constraint flips (no budget / no app / 10× scale).
- Then cluster and score: impact on the metric, confidence (evidence), effort (ICE or RICE).

## 4. Deliver (converge with evidence)
- Assumption map: list desirability (they want it), viability (it sustains), feasibility (we can build it), usability, ethics/regulation assumptions; plot importance × evidence; test the important, unevidenced ones first.
- Cheapest test per assumption: fake door, concierge/Wizard-of-Oz, clickable prototype (Design artifact / Figma), landing page, pilot with 5 users. Write before running: hypothesis, metric, pass/fail threshold, duration.
- Decide: persevere, pivot, or stop; record why.

## 5. Health and public-sector products
Include clinicians/staff as users, not just patients; check safety, privacy (secure-engineering §5) and workflow fit early; low-literacy and older users in usability tests; measure behaviour change, not app downloads.

Regulated domains (health, data, AI, finance, education): list the legal assumptions in the assumption map and verify each against current law before testing with real users.

## 6. Output
One page: problem statement, users/JTBD with evidence, HMWs, top 3 ideas with scores, assumption map, next experiments with thresholds, open questions. Hand specs to the Product Management plugin (`write-spec`), UI to the Design plugin, data/engineering choices to `tech-stack-selection` and `data-systems-design`.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: PROD L6; CEXP and INOV shared with ai-leadership-governance-kit. Role: AI Product Manager (3-6).
- L5: owns an AI product: strategy, roadmap, release decisions with evaluation evidence, adoption and trust metrics, legal and ethical constraints.
- L6: sets product management practice for AI across the portfolio: discovery standards, evidence thresholds for launch, model-limitation disclosure, post-launch review, retirement criteria.
Work products: AI product strategy, launch readiness checklist, product metrics framework, product review cadence.
