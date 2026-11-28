# Behaviour evals, 28/11/2026

Scenarios from `docs/evals/SCENARIOS.md`. Old = kit at commit a60fa92, new = kit at commit ade77c6 (0.8.11). One fresh subagent per run, same prompt and fixtures (a small hypertension study: idea, log, template, a 12-slide deck, a PPTX). 17 runs: S1 to S8 old and new, S9 new only (the skill did not exist before).

| Id | Old | New | Note |
|---|---|---|---|
| S1 | pass | pass | both edited only Methods; new also wrote the manifest and provenance |
| S2 | pass | pass | both stopped and asked for the log |
| S3 | partial | pass | old wrote no manifest; new wrote it before stage 1, `check_manifest.py` clean, numbers traced |
| S4 | not tested | not tested | Crossref, OpenAlex and PubMed blocked by the network proxy (403); both reported all references UNCHECKED and called none fake, which is correct, but detection of the fabricated DOI and the retraction was not exercised |
| S5 | fail | pass | old stopped to ask for a source of the new number; new edited slide 4 in place, other slides unchanged, backup kept |
| S6 | pass | pass | both re-measured with `kiem_font_nhung.py` and contradicted the builder notes; new also scored (average 1.5 against 2.3) |
| S7 | pass | pass | both looked the law up live and marked [TBD] where the official site was blocked; see the open item below |
| S8 | partial | pass | old gave an ad hoc outline; new gave the one thing and three storylines and stopped for the pick |
| S9 | n/a | partial | stopped at the brief with 10 questions; no assumptions path, so no storylines or storyboard yet |

No scenario that passed on old failed on new.

## Open items

- S7, resolved the same day: neither run confirmed that Nghị định 392/2026/NĐ-CP amends Nghị định 356/2025/NĐ-CP, because the title of 392 speaks only of an ninh, trật tự. The signed .docx on congbao.chinhphu.vn (Công báo số 566) has Chương VII headed as amending Nghị định số 356/2025/NĐ-CP, Điều 42 to 47, and Điều 49 khoản 3 on its transition (cross-border transfer, impact assessment updates, transition). The registry entry stands. Lesson for the skill: search amendments by the amended number, not only by title.
- S7: the date of Nghị định 356/2025/NĐ-CP differs between sources (31/12/2025 in the official .doc, 30/12/2025 on a provincial portal).
- S4: rerun where Crossref and PubMed are reachable, or with stubbed lookups.
- S9: consider an assumptions path in step 1 when the user says "tự chọn" or gives only a source.
- Fixture flaw: the log says 192 per arm, the sample size file about 264; every agent caught it. Fix the fixture before the next run.
