---
name: human-ai-interaction-design
description: "Designs and evaluates how people work with AI systems: mental models, explanation and uncertainty display, appropriate reliance and over-reliance countermeasures, human-in-the-loop and oversight roles, override and feedback controls, accessibility, usability testing of AI features, oversight metrics. Use for \"thiết kế tương tác người và AI\", \"UX cho AI\", \"giải thích kết quả AI\", \"giám sát của con người\", \"human oversight\", \"tin quá mức vào AI\". An accessibility audit of a page or app goes to design:accessibility-review."
---

# Human-AI interaction design

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Every number, citation and legal statement carries a checkable source; otherwise write [TBD], never an estimate.

## SFIA scope (CWA 18398 AI roles)
Targets: HCEV L6, USEV L6, ACIN L6, CEXP L6, UNAN L5; works with REQM and AIDE. Roles: Human-AI Interaction Lead (3-6), AI Product Designer (3-5), AI Product Manager (CEXP). Level text: https://sfia-online.org/en/skillcode/9/<CODE>, paraphrase only.
Limit: design claims need user evidence. Without testing with real users, label findings as heuristic review.

## Evidence base
- 18 guidelines for human-AI interaction across initial use, interaction, errors and over time (Amershi et al. 2019, doi:10.1145/3290605.3300233). Use the guideline names as a review checklist; read the paper for detail.
- Appropriate reliance: trust should match capability (Lee and See 2004, doi:10.1518/hfes.46.1.50_30392). Explanations can raise acceptance of wrong advice (Bansal et al. 2021, doi:10.1145/3411764.3445717); cognitive forcing functions reduce over-reliance at some cost to satisfaction (Buçinca et al. 2021, doi:10.1145/3449287).
- Accessibility: WCAG 2.2 (W3C); human-centred design process ISO 9241-210:2019.

## Workflow
1. Understand users and tasks (UNAN). Who decides what with the AI output, under what time pressure, with what expertise; consequences of acting on a wrong output; existing workflow. Interviews or contextual observation; for clinicians, observe real sessions where allowed.
2. Choose the oversight pattern. Human-in-the-loop (approves each output), human-on-the-loop (monitors and can stop), human-in-command (sets scope and can withdraw the system). Match to risk tier and to legal requirements looked up live.
3. Design for calibrated reliance (HCEV).
   - Show what the system is for and not for, at first use and at the point of decision.
   - Communicate uncertainty in a form users can act on (abstain, confidence band, "needs review" flag); test that users read it correctly.
   - Evidence over explanation: link to the source passage, data or rule; avoid persuasive rationales that cannot be checked.
   - For high-stakes decisions consider asking the user's judgement before revealing the AI suggestion (cognitive forcing) and measure the trade-off.
   - Make override easy, logged and blame-free; capture the reason as feedback.
   - Graceful failure: clear error states, fallback path, no silent degradation.
4. Accessibility and inclusion (ACIN). WCAG 2.2 AA as floor; plain language; Vietnamese diacritics and dialect coverage; low-literacy and older users; check model performance per user group, not just interface access.
5. Evaluate (USEV). Usability tests with realistic, partly wrong AI outputs seeded in; measure task success, decision accuracy with AI vs without, over-reliance (accepting wrong advice) and under-reliance (rejecting right advice), time, workload, override rate, comprehension of uncertainty. Pre-register success criteria.
6. Customer experience (CEXP). Journey map across channels, complaint and appeal route for people affected by AI decisions, disclosure that AI is involved where law or ethics requires.
7. Oversight effectiveness in production. Oversight instructions, training and qualification records for reviewers, intervention logs, periodic review of override patterns and automation bias signals.

## What each level adds (own paraphrase; check live text)
- L5: leads design and evaluation for a product, ensures research evidence drives decisions.
- L6: sets human-AI interaction and accessibility standards across products, builds the research practice, influences product and governance leaders.

## Deliverables
User and task analysis, oversight pattern decision, interaction specification (states, copy, uncertainty display, override), Amershi-guideline review, accessibility audit, usability test plan and report with reliance metrics, oversight operating procedure and metrics dashboard spec.
