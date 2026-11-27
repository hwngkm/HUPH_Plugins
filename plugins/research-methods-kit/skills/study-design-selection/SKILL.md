---
name: study-design-selection
description: "Chooses and justifies the study design for a research question (cross-sectional, case-control, cohort, RCT and cluster RCT, quasi-experimental and ITS, diagnostic accuracy, prediction models, ML and NLP evaluation, qualitative, mixed methods, implementation, economic evaluation, reviews), with the main biases of each and how to control them. Use for \"thiết kế nghiên cứu\", \"chọn loại nghiên cứu\", \"cắt ngang hay bệnh chứng\", \"nghiên cứu can thiệp\", \"bias\", \"nhiễu\"."
---

# Study design selection

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if installed. Documents follow the institution's or journal's guideline first, Vietnamese administrative format per Nghị định 30/2020/NĐ-CP (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory. Every number has a source or [TBD].

Reply in the user's language (default Vietnamese); keep English method terms.

## Decide by the question, then by feasibility
1. Aim: describe (how many, what), explain (does X cause Y), predict (who will), understand (how, why), or synthesise existing evidence.
2. Can the investigator assign the exposure? Yes and ethical: experimental. No: observational.
3. Time order needed? Exposure must precede outcome for causal claims; a single cross-section rarely gives it.
4. Outcome rare: case-control. Exposure rare: cohort of the exposed. Long latency: case-control or existing records.
5. Feasibility: sample, time, money, data access, ethics.

## Designs, what they answer, main threats
| Design | Answers | Main threats and controls |
|---|---|---|
| Descriptive cross-sectional | Prevalence, KAP, distribution | Selection and nonresponse bias (probability sampling, response rate), measurement bias (validated tools) |
| Analytic cross-sectional | Associations at one time | Reverse causation, confounding (adjust, DAG); report prevalence ratio when outcome is common |
| Case-control | Risk factors for rare outcomes, odds ratio | Selection of controls, recall bias, matching then matched analysis |
| Prospective or retrospective cohort | Incidence, risk ratio, prognosis | Loss to follow-up, confounding, immortal time bias, information bias from records |
| RCT, cluster RCT | Causal effect of an intervention | Allocation concealment, blinding, attrition, contamination (cluster designs need ICC and cluster-level analysis) |
| Quasi-experimental, controlled before-after, interrupted time series | Effect where randomisation is impossible | Secular trends, regression to the mean; use ITS with enough time points or difference-in-differences |
| Diagnostic accuracy | Sensitivity, specificity, predictive values | Spectrum bias, imperfect or partial reference standard, review bias |
| Prediction model (regression or ML) | Individual risk or classification | Overfitting, leakage, small sample for events, missing external validation, poor calibration |
| ML/NLP model evaluation | How well a model performs on a task | Train-test contamination, label quality and agreement, unrepresentative test set, metric choice, subgroup gaps |
| Qualitative | Meaning, experience, process | Researcher influence (reflexivity), shallow sampling (purposive, saturation logic), see `qualitative-methods` |
| Mixed methods | Explain or build on numbers with words | Integration plan: convergent, explanatory sequential, exploratory sequential |
| Implementation research | Adoption, fidelity, reach, sustainability | Use a framework (RE-AIM, CFIR); hybrid effectiveness-implementation designs |
| Economic evaluation | Cost per outcome | Perspective, horizon, comparator; report per CHEERS 2022 |
| Systematic, scoping review | What the evidence says | See `systematic-review-workflow` |

## Rules
- Name the design precisely in the protocol and title (for example "nghiên cứu cắt ngang có phân tích").
- Causal language only for designs that support it, with confounding addressed; otherwise say "liên quan".
- A design hierarchy is a heuristic, not a verdict: a well-run cohort can beat a poorly run RCT; judge with `research-quality-appraisal`.
- List the 3 biggest threats for the chosen design and what the protocol does about each.

Sources: Rothman KJ, Greenland S, Lash TL. Modern Epidemiology, 4th ed; Grimes DA, Schulz KF. Lancet 2002;359(9300):57-61 (overview of study designs); Creswell JW, Plano Clark VL. Designing and Conducting Mixed Methods Research, 3rd ed; Glasgow RE et al. RE-AIM (re-aim.org); Damschroder LJ et al. Implement Sci 2022;17:75 (CFIR update).
