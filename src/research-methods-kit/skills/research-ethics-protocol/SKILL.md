---
name: research-ethics-protocol
description: "Writes the research protocol (đề cương nghiên cứu) to the institution template and prepares ethics review: SPIRIT 2025 for trials, risk and benefit, vulnerable groups, informed consent, de-identification, secondary and social-media data, AI use, registration, and the dossier for a Vietnamese Hội đồng đạo đức under current Bộ Y tế rules looked up live. Use for \"đề cương nghiên cứu\", \"hội đồng đạo đức\", \"xin chấp thuận đạo đức\", \"phiếu đồng ý tham gia\", \"đăng ký thử nghiệm\", \"DPIA cho nghiên cứu\", \"hồ sơ đánh giá tác động xử lý dữ liệu cá nhân\"."
---

# Research ethics and protocol

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if installed. Documents follow the institution's or journal's guideline first, Vietnamese administrative format per Nghị định 30/2020/NĐ-CP (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory. Every number has a source or [TBD].

Reply in the user's language (default Vietnamese); keep English method terms. This skill prepares documents; the ethics committee decides. Never state that a study is exempt from review; only the committee or the institution's policy can say so.

## 1. Protocol (đề cương)
Use the institution's or funder's template first. If none, cover: title with design; background and gap; question, objectives, hypotheses; design; setting and time; population, eligibility, sample size and sampling; variables and instruments; procedures and field plan; data management; analysis plan; ethics; timeline, budget, team; dissemination; references (Vancouver unless told otherwise). For randomised trials follow SPIRIT 2025; for other designs borrow items from the matching reporting guideline so the protocol already contains what the paper will need.

## 2. Ethical analysis
- Principles: respect for persons, beneficence, justice (Belmont Report); Declaration of Helsinki, 2024 revision (WMA, October 2024); CIOMS 2016 guidelines for health-related research.
- Risks and benefits for participants and communities, including psychological, social, legal and data risks; how each is minimised.
- Vulnerable groups (children, prisoners, people with limited capacity, patients dependent on the researcher, ethnic minorities): justification and extra protections.
- Incentives that do not coerce; reimbursement of costs.
- Conflicts of interest and funding disclosed.

## 3. Informed consent
Plain Vietnamese at the participants' literacy level: purpose, what participation involves and how long, risks, benefits, voluntariness and right to withdraw without penalty, confidentiality and data use, recording, contact for questions and complaints, investigator and committee contacts. Consent for children needs parent or guardian permission plus the child's assent. Document the process (written, witnessed for illiterate participants, or electronic where approved). Waiver of consent only by committee decision.

## 4. Data protection
Vietnam: Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 and Nghị định 356/2025/NĐ-CP as amended by Điều 44 Nghị định 392/2026/NĐ-CP from 15/11/2026 (processing impact assessment dossier on Mẫu 02a/02b within 60 days of starting processing, filed through Cổng dịch vụ công quốc gia, in person or by post with the Bộ Công an data protection agency; 60 days and Mẫu 02a/02b were already in 356 as first issued, review is 11 working days; health data is sensitive personal data); confirm live with vn-legal-policy-research before writing it into a protocol. Collect the minimum; separate identifiers from data; secure storage and access control; retention and destruction schedule; rules for sharing and cross-border transfer. Social media, medical records or secondary datasets: describe the source, terms of use, de-identification and why consent is or is not obtained, for the committee to decide. Check current Vietnamese personal data protection law and decree with `vn-legal-policy-research` before writing this section.

## 5. AI in the research
Disclose AI tools used for data processing, analysis, writing or translation; keep human verification of outputs; do not upload identifiable participant data to external AI services without approval and a lawful basis.

## 6. Vietnamese ethics review (look up each time)
- The current Bộ Y tế circular on establishing and operating ethics committees in biomedical research sets the dossier, review levels and forms. As of 2026-11-22 a search found Thông tư 43/2024/TT-BYT (ban hành 12/12/2024, hiệu lực 01/02/2025) on this subject; verify it is still in force and read the applicable điều and phụ lục before preparing the dossier.
- Clinical trials of drugs, vaccines or devices have further rules (GCP and registration); look up the current ones.
- Prepare: application form, protocol, consent forms, instruments, investigator CVs and GCP or ethics training certificates as required, budget, site permissions. Track approval number and date; submit amendments, annual or progress reports, adverse events and the final report as the committee requires.

## 7. Registration
Trials: a WHO ICTRP primary registry or ClinicalTrials.gov before first enrolment (ICMJE requirement). Observational studies and analysis plans: optional registration on OSF or a registry. Reviews: PROSPERO.

Sources: WMA Declaration of Helsinki 2024 (wma.net); CIOMS International Ethical Guidelines for Health-related Research Involving Humans 2016; The Belmont Report 1979; Chan AW et al. SPIRIT 2025 statement (consort-spirit.org); Thông tư 43/2024/TT-BYT (vbpl.vn); ICMJE Recommendations on clinical trial registration.
