---
name: measurement-instruments
description: Designs, adapts and validates research instruments - questionnaires, KAP surveys, scales, interview and observation forms, data extraction and annotation guidelines - including question wording, response options, translation and cultural adaptation (dịch xuôi, dịch ngược), content validity (CVI), reliability (Cronbach's alpha, test-retest, inter-rater kappa), construct validity (factor analysis), scoring, piloting and digital forms. Use for "bộ câu hỏi", "thiết kế phiếu điều tra", "bộ công cụ", "thang đo", "chuẩn hoá công cụ", "độ tin cậy", "Cronbach", "KAP", "hướng dẫn gán nhãn".
---

# Measurement instruments

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if installed. Documents follow the institution's or journal's guideline first, Vietnamese administrative format per Nghị định 30/2020/NĐ-CP (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory. Every number has a source or [TBD].

Reply in the user's language (default Vietnamese); keep English method terms.

## 1. Prefer an existing validated tool
Search for instruments already validated in Vietnamese or a similar population (PubMed, Vietnamese journals, COSMIN database). Check licence and permission; cite the validation study. Build new items only when nothing fits, and say why.

## 2. Writing items
- One idea per question; no double-barrelled, leading or double-negative items; plain Vietnamese at the respondents' literacy level; define recall periods ("trong 30 ngày qua").
- Knowledge items have one correct answer and a "không biết" option; attitude items use a balanced Likert scale; practice items ask about behaviour, not intention.
- Map each item to a variable and objective in a codebook (item, variable, type, codes, skip logic, scoring).
- Sensitive questions late and with privacy; demographics last unless needed for skips.

## 3. Translation and adaptation
Forward translation by two translators, reconciliation, back translation by a blind translator, expert committee review, cognitive interviews with target respondents until no new comprehension problems appear, then pilot (ISPOR good practice principles).

## 4. Validity and reliability evidence
- Content validity: a panel of experts (Lynn 1986 suggests 3 to 10) rates relevance; report item-level and scale-level CVI with the thresholds you apply and their source.
- Face validity and comprehension: cognitive interviews.
- Construct validity: exploratory then confirmatory factor analysis on separate samples where sample allows; report fit indices and the criteria used.
- Internal consistency: Cronbach's alpha or McDonald's omega per subscale, not for the whole mixed questionnaire.
- Test-retest: ICC with interval stated; inter-rater or inter-annotator agreement: Cohen's or Fleiss' kappa, Krippendorff's alpha, with confidence intervals.
- Scoring rules and cut-offs (for example "kiến thức đạt") are set before data collection and cited; a cut-off invented after seeing data is a bias.

## 5. Annotation guidelines (NLP and labelling studies)
Label definitions with positive and negative examples, edge cases, decision order, "uncertain" handling; train annotators; double-annotate a sample; measure agreement; adjudicate disagreements; version the guideline and log changes.

## 6. Pilot and digital forms
Pilot on a small group similar to the sample and outside it, size justified for its purpose (Hertzog 2008); record time, unclear items, skip errors, ceiling or floor effects. Build the form in KoBoToolbox, ODK or REDCap with constraints, required fields and skip logic; test export to analysis.

Sources: COSMIN (cosmin.nl) guidance; Wild D et al. Value Health 2005;8(2):94-104 (ISPOR translation principles); Polit DF, Beck CT. Res Nurs Health 2006;29(5):489-97 (CVI); Koo TK, Li MY. J Chiropr Med 2016;15(2):155-63 (ICC); Lynn MR. Nurs Res 1986;35(6):382-5; Hertzog MA. Res Nurs Health 2008;31(2):180-91.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Supports ANCC L6 (owner `data-systems-design` in eng-product-kit): annotation guidelines, gold items, agreement targets and annotator qualification are measurement instruments; validate them as such.
