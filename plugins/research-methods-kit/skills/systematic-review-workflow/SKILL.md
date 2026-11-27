---
name: systematic-review-workflow
description: "Runs the user's own systematic review, meta-analysis, scoping or rapid review: protocol and PROSPERO or OSF registration, search strategies (PubMed and Vietnamese sources), screening, extraction, risk of bias and GRADE across studies, pooling, heterogeneity, forest and funnel plots of pooled studies, PRISMA 2020 or PRISMA-ScR counts. Use for \"tổng quan hệ thống\", \"phân tích gộp\", \"meta-analysis\", \"scoping review\", \"chiến lược tìm kiếm\", \"PRISMA\". Appraising one study or checking a finished review goes to research-quality-appraisal; drawing the PRISMA diagram goes to diagram-design; an odds-ratio plot from one regression goes to dataviz."
---

# Systematic review workflow

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if installed. Documents follow the institution's or journal's guideline first, Vietnamese administrative format per Nghị định 30/2020/NĐ-CP (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory. Every number has a source or [TBD].

Reply in the user's language (default Vietnamese); keep English method terms. Never cite a study that was not retrieved and checked; every included study is traceable to a record with DOI, PMID or URL.

## 1. Choose the review type
Systematic review (focused question, appraisal, possible meta-analysis), scoping review (map concepts and evidence, PCC, no pooled effect), rapid review (stated shortcuts), umbrella review (reviews of reviews). Check first for an existing or registered review (PROSPERO, Cochrane, Epistemonikos, OSF).

## 2. Protocol
Question (PICO or PCC), eligibility (designs, populations, settings, languages, dates and why), outcomes, sources, search, screening, extraction, risk of bias tool, synthesis plan, certainty approach. Register before screening (PROSPERO for health outcomes; OSF otherwise). Report per PRISMA-P.

## 3. Search
- Build concepts from the question; for each, controlled vocabulary (MeSH, Emtree) plus free-text synonyms, combined with OR within and AND between concepts; test against known relevant studies.
- Sources: PubMed/MEDLINE, Embase, CINAHL, PsycINFO, Web of Science or Scopus, CENTRAL, trial registries (ClinicalTrials.gov, WHO ICTRP), preprints (medRxiv), grey literature (WHO IRIS, ministry reports).
- Vietnamese evidence: OpenAlex filtered by language, Crossref, VJOL, Vietnamese journal sites, university repositories; use Vietnamese terms with and without diacritics. Google Scholar for discovery only.
- Citation searching (backward and forward) and a map of how included studies cite and resemble each other: skill `literature-network-map` (open data, report per TARCiS).
- Record each database, platform, date and full string for the appendix (PRISMA-S); have a librarian or second person peer review the strategy (PRESS).

## 4. Screening and extraction
Deduplicate (Zotero, EndNote, Rayyan, Covidence); two independent reviewers at title-abstract and full text, conflicts resolved by discussion or a third reviewer; reasons for full-text exclusion recorded. Get open-access full texts with `fulltext-retrieval` (manifest lists closed papers to request through the library); report papers not retrieved in the PRISMA flow. Piloted extraction form; double extraction of key data or a checked sample. LLM tools may assist screening only as an additional reviewer with human decisions, validated on a sample, and disclosed.

## 5. Risk of bias and synthesis
- Tool by design (see `research-quality-appraisal`): RoB 2, ROBINS-I V2, QUADAS-3 (diagnostic accuracy, per estimate), PROBAST+AI, NOS or JBI checklists.
- Meta-analysis only when studies are similar enough: choose effect measure (RR, OR, MD, SMD, proportions with suitable transformation), random-effects model with a modern estimator (REML) and confidence and prediction intervals, heterogeneity (I² with tau²), subgroup or meta-regression only if pre-specified and with enough studies, small-study effects with funnel plot and tests when at least 10 studies.
- Otherwise structured narrative synthesis following SWiM.
- Software: R `meta` or `metafor`, RevMan, Stata.

## 6. Certainty and reporting
GRADE for each critical outcome (risk of bias, inconsistency, indirectness, imprecision, publication bias; upgrades for observational evidence); Summary of Findings table. Report with PRISMA 2020 (or PRISMA-ScR) including the flow diagram with counts at each step.

Sources: Page MJ et al. BMJ 2021;372:n71 (PRISMA 2020); Tricco AC et al. Ann Intern Med 2018;169(7):467-73 (PRISMA-ScR); Rethlefsen ML et al. Syst Rev 2021;10:39 (PRISMA-S); McGowan J et al. J Clin Epidemiol 2016;75:40-6 (PRESS); Cochrane Handbook for Systematic Reviews of Interventions (training.cochrane.org/handbook); Campbell M et al. BMJ 2020;368:l6890 (SWiM); GRADE Handbook (gradepro.org).
