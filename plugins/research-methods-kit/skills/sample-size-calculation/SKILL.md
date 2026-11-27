---
name: sample-size-calculation
description: Calculates and justifies sample size (cỡ mẫu) and chooses the sampling method (chọn mẫu) - one proportion or mean for surveys, two proportions or means for comparisons, design effect for cluster sampling, finite population correction, nonresponse inflation - with every input cited, plus guidance for qualitative samples, prediction models and ML test sets. Use for "tính cỡ mẫu", "công thức cỡ mẫu", "chọn mẫu", "cỡ mẫu bao nhiêu", "sample size", "power", "design effect".
---

# Sample size calculation

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if installed. Documents follow the institution's or journal's guideline first, Vietnamese administrative format per Nghị định 30/2020/NĐ-CP (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory. Every number has a source or [TBD].

Reply in the user's language (default Vietnamese); keep English method terms.

## Rules
- Each input has a source: expected proportion or SD from a cited prior study in a similar population (or a pilot); precision or minimal important difference from clinical or policy relevance, not from convenience. With no prior estimate for a proportion use p = 0.5 and say why.
- Match the formula to the primary objective; if there are several objectives, calculate for each and take the largest feasible one.
- Write the formula, each symbol, each value with its source, the result, and every adjustment in that order, as the protocol will print it.
- Run the numbers with the script, never by mental arithmetic:
  `python3 <this skill's base dir>/scripts/sample_size.py prop --p 0.3 --d 0.05 --deff 2 --nonresponse 0.1`
  Subcommands: `prop`, `mean`, `two-prop` (Fleiss, `--cc` for continuity correction), `two-mean`; options `--alpha`, `--power`, `--ratio`, `--deff` or `--icc --m`, `--N`, `--nonresponse`, `--relative`, `--round-first`. Inputs are fractions (`--p 0.3 --d 0.05`, `--nonresponse 0.1`); out-of-range or missing inputs stop with an error instead of printing a wrong n. Rounding: the script rounds once at the end (p 0.5, d 0.05, 10% nonresponse gives 427); many Vietnamese textbooks and schools round the base n first (385, then 428), which `--round-first` reproduces. State which convention the protocol uses. `two-mean` uses the normal approximation; a t-based calculation may add one or two per group.
- An input with no source yet (precision, design effect, nonresponse, prior proportion): run the script with a stated provisional value marked [TBD], label the resulting n provisional, and add a small table of n over two or three plausible values of each [TBD] input, so the user sees which source matters most. Never present a provisional n as final.
- Benchmarks the script reproduces: p = 0.5, d = 0.05 gives 385; p1 = 0.2 vs p2 = 0.3, power 0.8 gives 294 per group (313 with continuity correction).

## Beyond the script
- Odds ratio in case-control, survival (log-rank), equivalence and non-inferiority, repeated measures, multilevel models, agreement (kappa), correlation: use G*Power, R (`pwr`, `epiR`, `pmsampsize`), PASS, or a statistician, and report the tool and inputs.
- Regression with many covariates: check events per parameter is adequate and justify; for clinical prediction models use the Riley et al. criteria (`pmsampsize`) rather than rules of thumb.
- ML or NLP test sets: size the test set from the precision wanted on the main metric (confidence interval width for accuracy, sensitivity or F1 via bootstrap), and per subgroup if subgroup results will be reported.
- Qualitative: no formula. Justify with information power or a saturation strategy, give a planned range and the stopping rule (Malterud et al. 2016).

## Sampling method
Name the method and how units are drawn: simple random, systematic, stratified (state strata and allocation), cluster or multistage (state stages, PPS if used, and the design effect source), consecutive (clinical), purposive or snowball (qualitative). Describe the sampling frame and inclusion and exclusion criteria. Non-probability samples cannot support population prevalence claims; say so in limitations.

Sources: Lwanga SK, Lemeshow S. Sample size determination in health studies. WHO; 1991; Fleiss JL, Levin B, Paik MC. Statistical Methods for Rates and Proportions, 3rd ed; Riley RD et al. BMJ 2020;368:m441; Malterud K et al. Qual Health Res 2016;26(13):1753-60.
