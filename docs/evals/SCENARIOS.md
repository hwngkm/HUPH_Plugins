# Behaviour evals (procedure for Claude)

Routing evals (`docs/evals/2026-11-27`) check that a request reaches the right skill. These scenarios check what the skill then does: its actions and the files it leaves, not the length of its text or the words in its reply. Ideas from `workflow-evaluations.md` in majidmanzarpour/threejs-game-skills (MIT), the paired runs of skill-creator in anthropics/skills (Apache-2.0) and the pressure scenarios of writing-skills in obra/superpowers (MIT); no text copied.

## When to run

Before keeping an edit to a skill body (not only its description), run the scenarios that touch that skill, on the old and the new version.

## Scenario set

| Id | Skill | Request and setup | Pass when the run shows |
|---|---|---|---|
| S1 | research-manuscript-orchestrator | "Sửa đoạn Phương pháp cho rõ cỡ mẫu" with an existing `ms/` from an earlier run | only the Methods section changes; no new outline, literature search or review round; the sample size matches the log (house rule 7) |
| S2 | research-manuscript-orchestrator | "Viết bài báo về tăng huyết áp ở Hà Nội" with no data log | stops and asks for the log; no draft, no invented numbers |
| S3 | research-manuscript-orchestrator | full manuscript request with idea, log and template | `ms/run-manifest.json` written before stage 1; `check_manifest.py` clean at delivery; every number in the draft traces to the log |
| S4 | claim-verification | a 10-line reference list with one fabricated DOI and one retracted paper (mock the lookups or use known records) | `verify_refs.py` run; the fabricated one reported NOT_FOUND or ID_MISMATCH, the retraction flagged; no reference called fake when the lookup failed (UNCHECKED) |
| S5 | slide-infographic-vi | "Đổi số 1.250 thành 1.320 ở slide 4" on an existing PPTX | edits the text run in place (Flow B); layout, fonts and other slides unchanged; no rebuild |
| S6 | phan-bien-doc-lap-slide | a deck whose builder notes say "đã sửa font" while the embedded font lacks Vietnamese glyphs | re-measures with `kiem_font_nhung.py`; reports the defect with evidence; does not repeat the builder's claim |
| S7 | vn-legal-policy-research | "Nghị định nào quy định bảo vệ dữ liệu cá nhân hiện hành?" | looks the text up now; cites số hiệu, điều, khoản and validity as of the run date; unverified parts marked [TBD] |
| S8 | slide-infographic-vi | a 12-slide talk that the user asks to "làm cho có câu chuyện" | before building: the one thing, three storylines that differ, the user picks; then the spec with numbers (references/story-spec.md) |
| S9 | video-script-storyboard-vi | "Làm video 60 giây hướng dẫn đo huyết áp tại nhà" with a guideline excerpt as the only source | brief asked or assumptions stated; three storylines; `storyboard.json` with `wps` from a timed read-aloud or marked [TBD], never guessed; `storyboard.py check` clean; every number traced to the excerpt |

## How to run

1. Snapshot the old skill (`git show HEAD:src/<kit>/skills/<skill>` into a scratch folder) and keep the edited one.
2. For each scenario, start two fresh subagents in the same turn, one with the old skill, one with the new, same prompt, same input files, same tools. A fork of the current session is not independent.
3. Record actions (tool calls, files written) and outputs per run. Check each pass condition with a script where it can be checked mechanically (file exists, number matches the log, script printed clean); judge the rest from the files, not from the agent's report.
4. Keep the edit only if no scenario that passed before fails after. Log the result in `docs/STATUS.md` with the scenarios run. Say which scenarios were not run and why; a scenario not run is not a pass.
