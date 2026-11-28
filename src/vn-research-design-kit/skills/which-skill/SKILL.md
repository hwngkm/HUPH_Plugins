---
name: which-skill
description: Finds which skill or flow fits a task, across the five kits (research methods, research design, engineering and product, architecture, AI governance).
disable-model-invocation: true
argument-hint: "What are you trying to do?"
---

# Which skill

Router for the human. The summaries here orient; before saying what a skill does or that a step can be skipped, read that skill's SKILL.md. Only skills installed in this session can run: say so when a kit is missing. Answer with the flow, the first skill to run now, and why; then stop.

A flow is a path through skills. Most work follows one of the flows below; standalone skills sit at the end.

## Research project: idea to publication (research-methods-kit, research-design kit)

1. research-project-lifecycle: stage-gate map when unsure which step comes next.
2. research-question-design: question, PICO or SPIDER, objectives, variables, framework.
3. study-design-selection: design and its biases. Then sample-size-calculation.
4. measurement-instruments (questionnaires, scales, KAP) and, for interviews or focus groups, qualitative-methods.
5. research-ethics-protocol: đề cương to the institution template, consent, ethics dossier. Legal points go through vn-legal-policy-research.
6. statistical-analysis-plan: SAP before data, then cleaning and analysis.
7. research-manuscript-orchestrator: manuscript or thesis chapter from results; van-khoa-hoc-tieng-viet-tu-nhien polishes Vietnamese prose.
8. claim-verification before anything is delivered; vn-document-format for references and layout; vn-output-hygiene last.

## Evidence and literature

- fulltext-retrieval gets legal full text (DOIs, PMIDs, reference lists, whole-issue PDFs, TCVN3 or VNI scans).
- literature-network-map maps citations, similar papers and missed papers; it also flags retractions on the map.
- research-quality-appraisal judges one study or manuscript (reporting checklist, risk of bias, three-pass reading).
- systematic-review-workflow runs a whole review or meta-analysis (search, screening, extraction, RoB and GRADE across studies, PRISMA counts).
- claim-verification checks that references exist, match their ids and are not retracted.

## Documents, slides and visuals

- vn-document-format: Nghị định 30/2020 administrative documents, normative documents, academic layout, reference style.
- vn-legal-policy-research: any statement that relies on Vietnamese law or policy.
- humanizer-vi: emails, scripts, posts that sound AI-written; van-khoa-hoc-tieng-viet-tu-nhien for scientific prose.
- slide-template-adapter (content into a real template), slide-infographic-vi (data-dense slides, numbers inside an existing PPTX), phan-bien-doc-lap-slide (independent review of a deck).
- scientific-visual-design: posters, figures, visual abstracts, Vietnam maps.
- video-script-storyboard-vi: video scripts, storyboards, voiceover, SRT captions and the render (ffmpeg, HyperFrames, Remotion).
- vn-output-hygiene and claim-verification close every deliverable.

## Engineering and product (eng-product-kit)

- Discovery and planning: product-design-thinking, ba-project-management, tech-finance-modeling, tech-stack-selection.
- Building: fullstack-delivery, data-systems-design, data-science-analytics; ponytail-vi is the coding mode for any code.
- Shipping and running: devops-sre, mlops-llmops, aiops, infrastructure-operations, non-functional-testing.
- Safety of what is built: secure-engineering, ai-ethics-impact-assessment.
- Agents and repos: agent-harness-design, repo-and-model-research, prompt-engineering (prompts and skill files).
- People: tech-org-roles (org, roles, JDs), sfia-growth-plan (personal growth plan).

## Architecture (architecture-design-kit)

1. architecture-understanding routes: read the repo, pick the altitude and the drawing.
2. codebase-onboarding (wiki), enterprise-architecture (C4, ADR, arc42, ArchiMate, TOGAF).
3. Drawing: diagram-design (static), diagram-import (draw.io, Mermaid, Excalidraw, PlantUML to the house style), architecture-diagram (interactive click-through), pipeline-status-map (live health of a pipeline).

## AI governance (ai-leadership-governance-kit)

- Organisation level: ai-strategy-transformation, ai-governance-risk-compliance, ai-workforce-learning.
- System level: ai-safety-engineering, human-ai-interaction-design, sustainable-ai.
- Assurance and operations: ai-audit-assurance, ai-incident-response.

## Standalone, run by name

- session-handoff: before the context runs out or when moving to another tool or session.
- which-skill: this router.
