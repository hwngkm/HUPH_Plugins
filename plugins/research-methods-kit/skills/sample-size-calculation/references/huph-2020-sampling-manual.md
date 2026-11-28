# Notes from the HUPH 2020 sampling manual

Source: Hoàng Văn Minh, Lưu Ngọc Hoạt (chủ biên). Phương pháp chọn mẫu và tính toán cỡ mẫu trong nghiên cứu khoa học sức khỏe. Hà Nội: Trường Đại học Y tế công cộng, Mạng lưới Nghiên cứu Khoa học Sức khỏe Việt Nam; 2020. 90 pages, with the companion calculator HSS 1.0.

Vietnamese schools of public health and medicine often expect protocols to follow this manual. What follows is a synthesis in our own words, plus the places where its worked examples should not be copied. Cite the manual (and the primary source named below) when a protocol uses one of these conventions.

## 1. Which kind of formula

- The manual splits every calculation by the inference the study will report. An estimate with a confidence interval (prevalence, a mean) is sized for precision: alpha and the margin of error d, no power. A comparison or association (two groups, OR, RR, HR, a test against a reference value) is sized for a hypothesis test: alpha, power and the effect size.
- Conventions it states: alpha 0.05, power at least 80 percent, two-sided unless the direction is certain beforehand; a one-sided test gives more power for the same n, and is only defensible when stated in the protocol before data collection.
- The effect size or minimum important difference comes from earlier studies or clinical judgement, not from what makes n affordable. A very large sample can make a trivial difference significant (the manual's example is a 1 mmHg fall in systolic pressure), so the protocol names the difference that matters in practice.

## 2. Precision for a proportion

- Suggested absolute precision by expected p (the manual gives it as a statisticians' convention without a primary citation; present it as a convention and still justify the choice):

  | expected p | d |
  |---|---|
  | below 0.1 | p/2 |
  | 0.1 to 0.3 | 0.05 |
  | 0.3 to 0.7 | 0.1 |
  | 0.7 to 0.9 | 0.05 |
  | above 0.9 | (1 - p)/2 |

  d = 0.1 around p = 0.5 is loose for most prevalence surveys; prefer a d the decision actually needs.
- Relative precision (epsilon x p) is the alternative for rare outcomes: `prop --relative`. For means the same idea is `mean --relative --mu`.
- For the analysis, the manual recommends the exact (Clopper-Pearson) interval when p is below 5 or above 95 percent; the normal approximation otherwise.

## 3. Adjustments

- Design effect: DE = 1 + ICC (k - 1), k the number sampled per cluster. ICC comes from earlier studies or variance components (between-cluster variance over total variance). With no source, the manual's bands are a starting point: very low 0 to 0.01, moderate 0.01 to 0.03, strong 0.03 to 0.05, very strong above 0.05. Its example: k = 35, ICC 0.05 gives DE 2.7. DE = 2 is the traditional fallback when nothing better exists; label it [TBD] and show a sensitivity table.
- Fewer people per cluster and more clusters lowers DE and total n but costs more travel. The manual advises more than 30 clusters, and applying a design effect again at each cluster stage of a multistage design.
- Finite population: correct when n exceeds about 10 percent of N. The manual writes n x N / (n + N); the script uses n / (1 + (n - 1)/N), which differs by less than one person. State which.
- Nonresponse or loss to follow-up: divide by (1 - rate), never add the rate. The manual's illustration: 500 with 10 percent loss needs 556, while 550 would leave 495.
- Unequal groups: N' = N (1 + k)^2 / (4k) for allocation 1:k (400 at 1:1 becomes 450 at 1:2). Use `--ratio`. Beyond about 4 controls per case precision barely improves. In trials, when allocation is unequal, the larger arm is usually control.
- Regression models: the manual quotes 10 to 30 observations per model parameter. Reviewers trained on it may ask for this; for prediction models still use Riley et al. (pmsampsize), and for association models report events per parameter.

## 4. Designs the script now covers (manual section in brackets)

| design | subcommand | primary source |
|---|---|---|
| test one mean, paired means (III.2.1, 2.4) | `mean-test` (paired: sd of differences) | normal approximation |
| test one proportion (III.2.2) | `prop-test` | Lwanga and Lemeshow 1991 |
| paired proportions, matched case-control (III.2.6) | `mcnemar` | Connor 1987 |
| case-control OR (III.2.7) | `two-prop --or --p2`, `--null-p2` for the manual's form | Lwanga and Lemeshow 1991; Fleiss 2003 |
| cohort RR (III.2.8) | `two-prop` | Fleiss 2003 |
| survival, fixed follow-up (III.2.9) | `survival` | Freedman 1982 |
| sensitivity and specificity (III.3) | `diagnostic` | Buderer 1996 |
| equivalence, non-inferiority (III.4, III.5) | `equiv`, `noninf` | Chow, Shao, Wang 2008; Julious 2004 |
| cluster randomised trial (III.6) | `two-mean` or `two-prop` with `--icc --m` | Donner and Klar 2000 |

## 5. Worked examples not to copy

Every example was recomputed on 28/11/2026, with the script where it has the design and by hand for the two-group precision forms (56 and 562). Most match (385, 62, 56, 36, 562, 31, 624, 227, 73, 81, 99, 1230, 173, 8 clusters). These do not:

| section | manual prints | problem | correct (script) |
|---|---|---|---|
| III.2.6 McNemar | 193 pairs | text says power 80 percent, arithmetic uses z_beta 1.28 (90 percent) | 145 at 80 percent; 193 at 90 percent |
| III.2.9 survival | 52 per group | the sum (z_a + z_b) is not squared, and 0.15 replaces S1 = 0.25 | 145 per group, 196 events |
| III.4 equivalence | 561 and 1009 per group | (z_a + z_b) not squared; the expected difference (3 points, 10 percentage points) is larger than the margin (2 points, 5 points), so equivalence cannot be shown at any n; uses two-sided z 1.96 where TOST uses one-sided alpha | refuse; with a true difference inside the margin use `equiv` |
| III.5 non-inferiority | 498 and 896 per group | (z_a + z_b) not squared; the denominator subtracts the margin from an expected advantage instead of adding it | `noninf`, for example 50 per group for sd 10, advantage 3, margin 2, one-sided alpha 0.05 |
| III.2.7 vs III.2.8 | 81 vs 99 for the same 35 vs 17.5 percent | not an error: the case-control formula uses p2 under H0 (Lwanga and Lemeshow), the cohort one the pooled p | say which form; `--null-p2` reproduces 81 |
| III.2.5 two proportions | 860 per group | uses a pooled effect size, not the Fleiss formula | Fleiss gives 859; report the formula used |

When a protocol cites the manual for one of these designs, cite the formula from the manual, take the number from the script, and if a reviewer compares, explain the difference in one line.

## 6. Sampling methods (manual chapter II)

- Simple random: needs a full frame; units scatter, so fieldwork is costly; can leave small subgroups under-represented.
- Systematic: k = N/n, random start i between 1 and k, then i + k, i + 2k. Without a frame, fix the walking rule in advance (start point, turn direction, every k-th household). Watch for periodicity: if the list repeats every k units (10 households per row and k = 10), every pick can land on the same position.
- Stratified: strata do not overlap and are homogeneous inside; proportional allocation n_i = n N_i / N; disproportionate allocation (more where variance is high, cost low, or a stratum must be analysed alone) needs weights in the analysis.
- Cluster: one stage (take everyone in selected clusters) or two stage (sample inside selected clusters); select unequal-sized clusters with PPS; multiply n by the design effect; analysis must account for clustering.
- Multistage: often stratify first, then cluster within strata, then sample individuals; probability and non-probability stages can be combined, and the limitations of each stage are reported.
- Non-probability: convenience (common in clinical studies), quota (like stratified but not random), purposive (exploratory and in-depth work). Fine for exploring knowledge, motives or beliefs; not a basis for population estimates.
- Trials: the sample is volunteers who consent, so it represents people like those enrolled, not the general population; what matters is random allocation.
- Ethics: when picking some members of a class or team would cause resentment, take whole clusters instead.

## 7. Hard-to-reach populations (manual appendix)

For people who inject drugs, sex workers, men who have sex with men, transgender people, homeless people: no sampling frame, small share of the population, stigma.

Respondent-driven sampling (RDS, Heckathorn 1997):
- Dual incentive: pay for the interview and for each eligible peer recruited; each participant gets a fixed number of coupons, usually 3 or 4 (3 to 5 in the literature). After enough waves (often 5 to 7) the sample composition stops depending on the seeds (equilibrium).
- Size the sample with the usual formula for the main objective, times a design effect (the manual's example: p 0.49, d 0.1, DE 2 gives 192 per city).
- Seeds: diverse across the subgroups that matter for the outcome (age, behaviour), well connected, not project staff or peer educators. Rough count a = n / (b + b^2 + ... + b^c) for b coupons and c expected waves (192 with b = 3, c = 3 gives about 5 seeds); keep spare seeds for chains that stop at wave 1 or 2.
- Manage coupons and duplicates with software (RDS Coupon Manager), screening for repeat participation; analyse with RDS estimators (RDS-Analyst or RDSAT) using each participant's network size, not as a simple random sample.

Time-location sampling (TLS, also venue-day-time):
- Formative work with key informants and field observation to list venues and the days and time slots when the population is there, with expected attendance.
- Frame = venue x day x time slot units; select units at random (a 30 clusters design is one option); prefer more venues with fewer people each.
- At the venue: count or estimate attendance (needed for weights), approach people by a fixed systematic rule, screen, consent, stop at the target.
- RDS reaches more hidden members; TLS needs fewer staff and less money (Vietnamese comparisons: Johnston et al. 2006; Tran et al. 2015).

## Primary sources named above

- Lwanga SK, Lemeshow S. Sample size determination in health studies: a practical manual. Geneva: WHO; 1991.
- Fleiss JL, Levin B, Paik MC. Statistical methods for rates and proportions. 3rd ed. Hoboken: Wiley; 2003.
- Connor RJ. Sample size for testing differences in proportions for the paired-sample design. Biometrics. 1987;43(1):207-11.
- Freedman LS. Tables of the number of patients required in clinical trials using the logrank test. Stat Med. 1982;1(2):121-9.
- Buderer NM. Statistical methodology: I. Incorporating the prevalence of disease into the sample size calculation for sensitivity and specificity. Acad Emerg Med. 1996;3(9):895-900.
- Chow SC, Shao J, Wang H. Sample size calculations in clinical research. 2nd ed. Boca Raton: Chapman and Hall/CRC; 2008.
- Julious SA. Sample sizes for clinical trials with normal data. Stat Med. 2004;23(12):1921-86.
- Donner A, Klar N. Design and analysis of cluster randomization trials in health research. London: Arnold; 2000.
- Heckathorn DD. Respondent-driven sampling: a new approach to the study of hidden populations. Soc Probl. 1997;44(2):174-99.
- Johnston LG, Sabin K, Mai TH, Pham TH. Assessment of respondent driven sampling for recruiting female sex workers in two Vietnamese cities. J Urban Health. 2006;83(6 Suppl):i16-28.
- Tran HV, Le LV, Johnston LG, et al. Sampling males who inject drugs in Haiphong, Vietnam: comparison of time-location and respondent-driven sampling methods. J Urban Health. 2015;92(4):744-57.
