---
name: van-khoa-hoc-tieng-viet-tu-nhien
description: Revises, or drafts from content already decided, Vietnamese scientific prose (đề cương, tổng quan tài liệu, đặt vấn đề, bàn luận) so it reads naturally - varied paragraph and sentence structure, fewer AI patterns - while preserving every number and citation. Use for "viết lại đoạn văn khoa học cho tự nhiên", "sửa văn phong luận văn", "sửa văn phong khoa học", thesis or proposal sections in Vietnamese. Deciding what the đặt vấn đề, question or objectives say goes to research-question-design; this skill polishes the prose.
---

# Natural Vietnamese scientific prose

Output is always Vietnamese. Goal: text that reads like a researcher wrote it - clear argument, flowing multi-clause sentences, each paragraph with its own function. NOT evading AI detectors: they are unreliable (best accuracy < 80%; on average 61% of essays by non-native writers misflagged - Weber-Wulff et al. 2023; Liang et al. 2023). If asked how to hide AI use, remind the user to disclose per school/journal policy.

## Non-negotiables
1. Keep every number, sample size, author, study name, citation number. Re-check each against the original after editing.
2. A citation number sits right after the clause it supports. When merging sentences from two sources, each number follows its own clause. Keep the user's style (e.g. Vancouver in parentheses: (1), (3,13), (6,7,10-12)).
3. No claims beyond the data. Any new evaluative sentence is flagged to the user for approval.
4. A sentence about Vietnamese law or policy keeps its legal citation; if it has none, flag it and look it up with `vn-legal-policy-research` before rewriting.
5. Never change project-agreed terms (e.g. năng lực sức khỏe số, nhóm kỹ năng, kiểm chứng).
6. Scientific register: no literary inversion, exclamations, metaphors, rhetorical questions (max one per section if truly needed). Never open a sentence with a numeral; rephrase (gần ba phần tư sinh viên (74,1%)...) or put the subject first.
7. No special characters in prose: no mid-paragraph bullets, em dashes, arrows, mid-sentence bold. Full sentences.
8. Cross-sectional studies don't prove causation: use có liên quan, đi kèm với - not dẫn đến, làm tăng.

## Tool 1. Five paragraph types
| Type | Topic sentence | Signature | Use for |
|---|---|---|---|
| Diễn dịch (deductive) | first | general claim, then evidence | opening a subsection, claim then data |
| Quy nạp (inductive) | last | facts first, then conclusion (vì vậy, có thể thấy, nhìn chung) | letting data lead to the point; discussion |
| Song song (parallel) | none | sentences of equal rank, reorderable | listing gaps, criteria, variables |
| Móc xích (chained) | optional | end of one sentence repeated/substituted at start of next; reordering breaks it | causal chains, frameworks, rationale |
| Phối hợp / tổng phân hợp | first and last | general idea, evidence, final sentence lifts it one level | opening and closing paragraphs of a section |

Rule: never three consecutive paragraphs of the same type. AI tends to write every paragraph as phối hợp, opening general and closing with Như vậy / Nhìn chung. Research-gap sections keep Thứ nhất, Thứ hai so the committee can count, but switch at least one inner paragraph to quy nạp.

## Tool 2. Cohesion
Five devices: lặp (repeat keyword), thế (nghiên cứu này, tỷ lệ đó, nhóm sinh viên trên), liên tưởng (kiểm chứng, đối chiếu, xác minh), tỉnh lược (ellipsis, often after nhưng, còn), nối (connectives). Prefer lặp and thế; use connectives only when the logical relation must be explicit.

Connectives by relation:
- Addition: ngoài ra, bên cạnh đó, thêm vào đó, đồng thời, cũng.
- Contrast (only for real opposition): tuy nhiên, song, nhưng, trái lại, ngược lại, trong khi đó.
- Concession: dù, mặc dù, dù vậy, cho dù.
- Cause: vì, do, nên, vì vậy, do đó, nhờ đó.
- Example: chẳng hạn, ví dụ, cụ thể, như.
- Comparison: tương tự, cũng như, cao hơn, thấp hơn, so với.
- Time: trước đó, sau đó, đến nay, gần đây.
- Summary (max once per subsection): nhìn chung, tóm lại, như vậy, nói cách khác, có thể thấy.

Rules: two adjacent sentences never both open with a connective; no connective repeats within a paragraph; a connective may sit mid-sentence to change rhythm (Bằng chứng về hành vi kiểm chứng, vì thế, vẫn còn mỏng).

## Sentence rhythm (user preference)
The user prefers compound, multi-clause, flowing sentences over many short separate ones. Never chop sentences for rhythm.
- Avoid: Ở Nigeria, 84,8% sinh viên đánh giá thông tin từ AI đáng tin ở mức vừa phải (11). Dù vậy, 55,4% vẫn tin AI ít hơn nhân viên y tế (11).
- Prefer: Ở Nigeria, phần lớn sinh viên (84,8%) đánh giá thông tin từ AI đáng tin ít nhất ở mức vừa phải nhưng 55,4% vẫn tin AI ít hơn nhân viên y tế (11), còn tại Ả Rập Xê Út, 65,1% sinh viên muốn chatbot được cơ quan có thẩm quyền kiểm định (4).

## Tool 3. Reorder clauses without changing meaning
1. Place/time adverbials: front or end.
2. Subordinate compounds: vì A nên B -> B, vì A -> A khiến B.
3. Concession: mặc dù A nhưng B -> B, dù A.
4. Merge related short sentences into one multi-clause sentence joined by commas or explicit relators (khi, bởi, vì, còn, trong khi, với, trong đó, nhưng, song). Split only when the next sentence starts a new idea or a new source.
5. De-nominalise: việc sử dụng AI của sinh viên còn hạn chế -> sinh viên còn ít dùng AI.

Facts stay, emphasis shifts: Vietnamese readers attend to the sentence end, so put there what the paragraph wants remembered. Don't reorder when it changes the scope of chỉ, không, đều (chỉ 19,4% kiểm chứng ≠ 19,4% chỉ kiểm chứng), detaches a citation from its clause, or creates a numeral-first sentence.

## AI patterns to scan for
Observed in Vietnamese AI text (no Vietnamese study yet; English evidence for dense nominalisation and coordination: Reinhart et al., PNAS 2025).
- Openers: Trong bối cảnh..., ngày càng..., đóng vai trò quan trọng/then chốt.
- Clichés: không chỉ... mà còn, góp phần nâng cao, đáng chú ý là, điều này cho thấy.
- Every paragraph ending with Như vậy, Nhìn chung, Tóm lại.
- Exactly three items everywhere.
- Dense việc/sự nominalisation; agentless sentences.
- Runs of same-template sentences (Tại X, a% trong N người...), or many short sentences repeating one citation.
- Closing sentence more general than the data just given.
- Staged contrast, even across two sentences: Điều này không có nghĩa là A. Thực chất, B. Keep only if the negation corrects a real misconception in the literature.
- Uncited authority: nhiều chuyên gia cho rằng, các nghiên cứu cho thấy -> add a specific citation or drop.
- Template challenges-and-prospects paragraph ending "mở ra hướng đi đầy hứa hẹn" -> end on a concrete fact or gap.
- Stacked hedges (có thể phần nào, dường như có lẽ) -> one hedge level matching the design.

Strength: staged contrast, restating closers, uncited authority = strong (fix on first sight). Nominalisation, triads, connective openers = weak (fix only with another signal in the same paragraph; real writers use them).

## Procedure
Revising an existing section:
1. Read the whole section. Label each paragraph's current type and function (open, evidence, comparison, gap, close).
2. Choose types by function; no three consecutive same type.
3. Within paragraphs: replace opening connectives with lặp/thế; break repeated templates by merging and reordering; turn nominalisations into verbs with subjects.
4. Short sentences (< ~15 words) standing alone (except topic or closing sentences) merge into a neighbour. If two adjacent sentences end with the same citation, merge and cite once at the end. Two sources may share a sentence, each number after its clause.
5. Read each paragraph's last sentence: if it claims more than the data, drop or soften.
6. Re-check every number and citation against the original, then check for lost or added claims, rankings (cao nhất, duy nhất), time relations (cùng lúc, sau đó) - merging and retyping lose these most. Re-scan for survivors: staged contrast, restating closers, triads.
7. Keep what gives the text a voice: method critiques of cited studies, purposeful comparisons, lines like nghiên cứu duy nhất chúng tôi tìm được. Don't flatten them.

Writing new: outline by paragraph function, assign a type to each, then write. Each paragraph needs at least one author-judgement sentence, not just chained data.

## Output to the user
- Per edited paragraph: original, rewrite, 1-3 sentences on what changed (type -> type, which sentence operations).
- List every newly added evaluative sentence separately for approval.
- Delivered files pass `vn-output-hygiene` (run `<this skill's base dir>/../vn-output-hygiene/scripts/check_ai_chars.py` on the delivered file; must print "clean").
- Never edit the user's original file unless asked; write a new version or reply in chat.
- When called by another skill (e.g. research-manuscript-orchestrator drafting a section), return only the final text plus the list of new evaluative sentences.

## Don't edit
- Verbatim quotes, scale names, questionnaire items, study names.
- Table/figure lead-ins per thesis convention (Bảng 4.1 cho thấy...) and chapter intros the school template requires - convention, not AI trace.
- A lone weak signal. Several must co-occur; "sounds like AI" is no more reliable than detectors.

## Examples
Original (parallel template): Tại Ả Rập Xê Út, 74,1% trong 511 sinh viên... (6). Ở Tây Nam Nigeria, 89,2% trong 204 sinh viên... (7). Tại Ethiopia, 70,05% trong 414 sinh viên... (8).

Rewrite (phối hợp, comparison merged into a multi-clause sentence, no numeral opener): Ở Ả Rập Xê Út, gần ba phần tư sinh viên đại học (74,1% trong 511 người) từng dùng chatbot AI để tìm thông tin sức khỏe hoặc tự chẩn đoán (6), còn Ethiopia và Tây Nam Nigeria cho số liệu tương tự hoặc cao hơn, lần lượt 70,05% trong 414 sinh viên (8) và 89,2% trong 204 sinh viên (7). Tuy nhiên, từng dùng không đồng nghĩa với dùng thường xuyên, bởi trong mẫu Nigeria chỉ 19,6% dùng hằng ngày và 40,7% hiếm khi dùng (7).

Diễn dịch where every sentence opens with a study name -> móc xích: ...rất ít nghiên cứu đo trực tiếp hành vi kiểm chứng. Một trong số ít đó là khảo sát của Yun và Bickmore... trong khi 48,4% làm theo lời khuyên của chatbot (13). Ayo-Ajibola và cộng sự cũng ghi nhận việc làm theo thông tin từ AI khi hỏi về lần dùng ChatGPT gần nhất...

## Sources
Lê Quỳnh Phương (2024) on connectives; Ngữ văn 8 Cánh diều Bài 3 and Ngữ văn 10 (VnDoc) on paragraph types; Nguyễn Hòa (2002) on coherence and cohesion; Nguyễn Thị Ngọc Hân (2018) on cohesion devices after Trần Ngọc Thêm; Kobak et al. (Sci Adv 2025), Reinhart et al. (PNAS 2025) on AI text features; Liang et al. (Patterns 2023), Weber-Wulff et al. (Int J Educ Integr 2023) on detector unreliability.
