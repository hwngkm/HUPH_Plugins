---
name: sustainable-ai
description: Measures and reduces the environmental footprint and cost of AI - energy, carbon and water accounting for training and inference, Software Carbon Intensity (ISO/IEC 21031), model and hardware right-sizing, region and scheduling choices, efficiency targets, sustainability criteria in procurement and design, lifecycle and decommissioning, and ESG or responsible technology reporting. Use for "AI xanh", "sustainable AI", "green AI", "phát thải carbon của mô hình", "năng lượng AI", "chi phí và phát thải inference", "ESG", "báo cáo bền vững".
---

# Sustainable AI

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms.

## SFIA scope (CWA 18398 AI roles)
Targets: SUST L6; works with COMG L6 (`tech-finance-modeling`), CPMG (`infrastructure-operations`), ARCH, ITSP, SUPP, MEAS. Role: Sustainable AI Lead (4-6); CAIO and AI Architect in support. Level text: https://sfia-online.org/en/skillcode/9/<CODE>, paraphrase only.
Limit: footprint numbers are estimates with wide uncertainty (grid intensity, hardware embodied carbon, provider disclosure). Show method, inputs, sources and ranges; mark missing inputs [TBD]; never present a single number as exact.

## Evidence base
- Training cost and policy implications (Strubell et al. 2019, doi:10.18653/v1/P19-1355); carbon of large training runs depends strongly on hardware, data centre and grid (Patterson et al. 2021, arXiv:2104.10350).
- Inference can dominate over a model's life; task type and model size drive energy per query (Luccioni et al. 2024, doi:10.1145/3630106.3658542).
- Method: ISO/IEC 21031:2024 Software Carbon Intensity, a rate per functional unit: ((E x I) + M) per R, where E is energy, I grid carbon intensity, M embodied emissions share, R the functional unit (for example per 1,000 requests or per patient report). Check the formula against the standard or the Green Software Foundation text before publishing.
- Policy hook: Vietnam's AI law includes a green and energy-efficient AI principle (Luật Trí tuệ nhân tạo 134/2025/QH15; read the article live before citing).

## Workflow
1. Boundary. Which systems, lifecycle stages (data, training, fine-tuning, evaluation, inference, storage, network, end devices, decommissioning), and functional unit.
2. Measure or estimate. Prefer measured energy (GPU and node telemetry, provider dashboards); otherwise estimate from hardware power x utilisation x hours x PUE, with sources. Grid intensity for the actual region and time. Embodied emissions amortised over hardware life. Water where data centre data exist.
3. Baseline and targets. SCI per functional unit, total per year, cost per functional unit (`tech-finance-modeling`). Targets tied to growth, not only totals.
4. Reduce, in order of usual leverage: do not use a large model where a small or non-AI method meets the requirement; right-size and distil; cache, batch and shorten prompts and outputs; quantise; choose efficient hardware and low-carbon regions within data residency rules; schedule batch jobs at low-intensity hours; stop idle resources; retire unused models and datasets. Check quality on the evaluation set after each change.
5. Procurement and design criteria (SUPP, ARCH). Ask providers for energy and carbon disclosure per unit, region choices, hardware efficiency, renewable sourcing evidence; weight them in selection; include in architecture decision records.
6. Report. Method statement, boundary, inputs and sources, results with uncertainty, trend, actions; align with the organisation's ESG framework (look up the applicable reporting rules live).

## What each level adds (own paraphrase; check live text)
- L5: leads footprint measurement and reduction for a set of systems; ensures methods are sound.
- L6: sets the organisation's sustainable AI policy, targets and criteria; influences strategy, architecture and procurement.

## Deliverables
Footprint method statement, measurement plan, SCI calculation sheet (Sheets artifact), reduction roadmap with quality checks, procurement questionnaire, ADR template section for sustainability, annual sustainable AI report.
