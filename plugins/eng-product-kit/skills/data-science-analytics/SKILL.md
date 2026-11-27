---
name: data-science-analytics
description: "Does and leads data science and analytics: framing a business or clinical question, EDA, features, model choice and validation without leakage, uncertainty, BI and dashboards, data storytelling, analytics standards and team building. Use for \"phân tích dữ liệu\", \"dashboard\", \"dashboard ca bệnh\", \"dashboard Streamlit\", \"BI\", \"mô hình dự báo\", \"data leakage\", \"kể chuyện bằng dữ liệu\", \"xây đội data\". Analysis of research data for a study goes to statistical-analysis-plan; a single chart for a report, thesis or survey goes to dataviz."
---

# Data science and analytics

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms.

## SFIA scope (CWA 18398 AI roles)
Targets: DATS L6, DAAN L6, NUAN L6, BINT L5, VISL L5. Roles: Data Scientist (3-6), Data Analyst (2-6), AI Researcher (NUAN, VISL), AI Observability Specialist (DATS). Level text: https://sfia-online.org/en/skillcode/9/<CODE>, paraphrase only. Related: statistics plans in `research-methods-kit:statistical-analysis-plan`, data pipelines in `data-systems-design`, production models in `mlops-llmops`.
Limit: analysis supports a decision; it does not make it. State what the data cannot show.

## Evidence base
- Leakage is common and inflates reported performance across ML-based science; use a model info sheet that checks train/test separation, temporal leakage, feature legitimacy and sampling (Kapoor and Narayanan 2023, doi:10.1016/j.patter.2023.100804).
- Production readiness rubric for ML tests on data, model, infrastructure and monitoring (Breck et al. 2017, doi:10.1109/BigData.2017.8258038).
- Charts: follow the `dataviz` skill if listed (palette, form choice, accessibility).

## Workflow
1. Frame. Decision to inform, owner, metric that matters, acceptable error, time horizon, constraints (privacy, fairness). Write the question so a wrong answer is recognisable.
2. Data audit. Provenance, collection process, coverage of subgroups, missingness pattern, label quality, time ranges; data dictionary. Record gaps as limitations.
3. Explore. Distributions, outliers, relationships, subgroup differences, time trends; keep a notebook log of what was tried, including dead ends.
4. Model (when a model is needed). Baseline first (rule, mean, logistic regression); split by time or by group where the deployment demands it; tune only on validation; test once; report calibration, subgroup metrics and uncertainty (bootstrap CI). Run the leakage checklist before reporting any score.
5. Numerical care (NUAN). Floating point and scaling, convergence checks, solver choice, simulation seeds, sensitivity analysis; reproduce key numbers twice from scratch.
6. BI and dashboards (BINT). Metric definitions in one place, source tables, refresh schedule, owner, data quality checks; each chart answers one question; show uncertainty and data freshness.
7. Communicate (VISL). Lead with the answer, then evidence and limits; one main message per chart; plain-language captions; alt text; numbers with source and date.
8. Reproducibility. Versioned code and data, environment file, seed, one-command rerun; peer review of analysis before release.

## What each level adds (own paraphrase; check live text)
- L5: leads analyses and models end to end, advises on method and interpretation, ensures quality.
- L6 (DATS, DAAN, NUAN): sets data science and analytics standards, methods and capability across the organisation; shapes how evidence enters decisions. DAAN is defined to L7 in SFIA 9 but the AI roles stop at 6.

## Deliverables
Analysis brief, data audit, EDA report, model card or analysis report with leakage checklist, metric dictionary, dashboard spec or Data artifact, results memo, reproducibility package, team standards (review checklist, notebook conventions, metric governance).
