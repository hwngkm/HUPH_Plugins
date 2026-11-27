# research-methods-kit

Methods support for scientific research in health, public health and AI. Skills are written in English for lower token use; replies default to Vietnamese with English method terms. Every number needs a source or [TBD]; Vietnamese law and policy are looked up live, never from memory.

| Skill | What it does |
|---|---|
| research-project-lifecycle | Stage gates from idea to dissemination, data management plan, data quality, reproducibility, integrity |
| research-question-design | Problem and gap, PICO/PECO/SPIDER/PCC, FINER, objectives, hypotheses, variables, DAG and framework |
| study-design-selection | Design choice by aim and feasibility, threats and controls per design, ML/NLP and implementation studies |
| sample-size-calculation | Formulas with cited inputs, cluster and finite population adjustments, sampling methods; sample_size.py |
| measurement-instruments | Questionnaires, KAP, translation and adaptation, CVI, reliability, factor analysis, annotation guidelines, pilot |
| statistical-analysis-plan | SAP before data, test choice, regression, confounding, missing data, survey design, ML evaluation, reproducible code |
| qualitative-methods | Approaches, purposive sampling, guides, transcription, thematic and framework analysis, rigour, mixed methods |
| systematic-review-workflow | Protocol and registration, search incl. Vietnamese sources, screening, extraction, meta-analysis, GRADE, PRISMA 2020 |
| literature-network-map | Citation network of a reference set (cites, shared references, co-citation, content similarity), paper metrics (citations, FWCI, RCR), likely missed papers (incl. same author group), citations per year, monitor mode for new papers; interactive 3D and 2D HTML maps, CSV, GraphML, VOSviewer (script) |
| fulltext-retrieval | Legal open-access full text for a reference list: Europe PMC XML, Unpaywall, OpenAlex, arXiv; PDF plus text and a manifest of closed papers (script) |
| research-ethics-protocol | Protocol (đề cương), Helsinki 2024, CIOMS, consent, data protection, AI disclosure, Vietnamese ethics committee dossier, registration |
| research-quality-appraisal | Reporting completeness, risk of bias, GRADE, statistical and integrity red flags, journal checks, peer review |

Works with, if installed: vn-research-design-kit (manuscript writing, Vietnamese legal lookup, document format, output hygiene) and eng-product-kit (project management, AI ethics impact assessment).

`sample_size.py` reproduces standard benchmarks: one proportion p = 0.5, d = 0.05 gives 385; two proportions 0.2 vs 0.3 with power 0.8 gives 294 per group (313 with continuity correction).

Sources: EQUATOR Network; WMA Declaration of Helsinki 2024; CIOMS 2016; CONSORT 2025 and SPIRIT 2025 (consort-spirit.org); STROBE; STARD 2015; STARD-AI (Nat Med 2025); TRIPOD+AI (BMJ 2024;385:e078378); TRIPOD-LLM (Nat Med 2025;31:60-69); PROBAST+AI (BMJ 2025;388:e082505); PRISMA 2020 (BMJ 2021;372:n71); RoB 2; ROBINS-I V2 (draft 20/11/2025); QUADAS-3 (Ann Intern Med 2026); AMSTAR 2; GRADE; COREQ; SRQR; CHEERS 2022; Cochrane Handbook; Thông tư 43/2024/TT-BYT.
