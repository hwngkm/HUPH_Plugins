---
name: vn-legal-policy-research
description: Researches Vietnamese laws, decrees, circulars, decisions, guidelines and policy documents (luật, nghị định, thông tư, quyết định, công văn, hướng dẫn chuyên môn Bộ Y tế), verifies issuer, number, dates and current validity (hiệu lực, sửa đổi, thay thế), and cites them correctly. Mandatory whenever an output states or relies on Vietnamese law or policy, especially health, data, personal data, AI, cybersecurity and digital technology. Use for "tra cứu văn bản pháp luật", "căn cứ pháp lý", "chính sách", "văn bản còn hiệu lực không".
---

# Vietnamese legal & policy research

Reply in Vietnamese. Describe what documents say; never give a legal opinion on the user's own case - say it is not legal advice and suggest a lawyer or the issuing agency for binding interpretation.

## 0. When this is mandatory
Run this skill before any output (paper, đề cương, slide, poster, report, product spec, system design, chat answer) that states what Vietnamese law or policy requires, allows or forbids, or cites a legal basis (căn cứ pháp lý). Priority domains: health (khám chữa bệnh, hồ sơ bệnh án, dữ liệu y tế, dược), data and personal data, AI, cybersecurity, digital technology, administrative document format. Start from `references/vn-law-registry.md` (verified 22/11/2026 starting list), then re-verify every document you cite; the registry is never a substitute for today's lookup.

## 1. Classify first
| Kind | Examples | Binding? |
|---|---|---|
| VBQPPL (normative) | Hiến pháp, Luật, Nghị quyết QH, Pháp lệnh, Nghị định, Nghị quyết CP, Quyết định TTg, Thông tư, local Nghị quyết HĐND / Quyết định UBND | yes; hierarchy per Luật Ban hành VBQPPL số 64/2025/QH15 (amended by Luật số 87/2025/QH15) |
| Administrative / individual | Công văn, Quyết định cá biệt, Kế hoạch, Thông báo | for its addressees only |
| Professional guidance | Bộ Y tế Quyết định ban hành hướng dẫn chẩn đoán, điều trị; quy trình chuyên môn | per the issuing decision |
| Draft / policy | Dự thảo, Đề án, Chiến lược, Nghị quyết TW | dự thảo = not in force; say so explicitly |

## 2. Sources, in order
1. Official: vbpl.vn / vbpl.moj.gov.vn (Bộ Tư pháp legal database, original files), congbao.chinhphu.vn (Công báo), chinhphu.vn, quochoi.vn / thuvienso.quochoi.vn, the issuing ministry's site (e.g. moh.gov.vn, kcb.vn for Bộ Y tế), provincial portals for local documents.
2. Secondary, for discovery and status hints only: thuvienphapluat.vn (status and full text often behind login), luatvietnam.vn, hethongphapluat.com. Re-verify on an official source before citing.
3. Access: WebSearch `site:vbpl.vn <số hiệu>` or `site:chinhphu.vn ...`; WebFetch the page or its attached .doc/.pdf. vbpl.vn may refuse WebFetch -> Firecrawl scrape or a browser. Never paste a whole law into the reply; quote the needed điều/khoản. Before stating what a điều or khoản says, fetch the official text and quote the needed sentence; a statement not backed by fetched text is [TBD]. Retrieval-based legal tools still hallucinate (Magesh et al., J Empir Leg Stud 2025;22:216-42), so a search snippet or an AI summary is never the source.

## 3. Record for every document (`legal_registry`)
`loại, số/ký hiệu, ngày ban hành, cơ quan ban hành, người ký, trích yếu, ngày hiệu lực, tình trạng (còn hiệu lực / hết hiệu lực / hết hiệu lực một phần / chưa có hiệu lực), sửa đổi bởi, thay thế bởi, hướng dẫn bởi, URL official, ngày tra cứu`.
- Status is as of the lookup date; say that date. Check amendments and replacements, not just the original (e.g. Luật 64/2025/QH15 took effect 01/4/2025 and was amended by Luật 87/2025/QH15; a later replacement law may be in draft).
- Cite the consolidated text (văn bản hợp nhất) when one exists, with its own number.
- Omnibus amending decrees ("sửa đổi, bổ sung các Nghị định có liên quan đến...") often do not name each amended decree in their title: Nghị định 392/2026/NĐ-CP, titled only for an ninh, trật tự, has Chương VII amending Nghị định 356/2025/NĐ-CP on personal data. Search amendments by the amended document's number (`"356/2025/NĐ-CP" sửa đổi`), then read the chương headings and the transition article of each hit in the official file.
- A claim that a document is or is not amended, from the user, an earlier note or a secondary site, is a lead, not a finding: confirm or refute it in the official text before changing a citation or the registry, and say which file you read.
- Official site blocked from the sandbox: open the Công báo page in a browser (the user's device browser if available) and read its signed .docx or .pdf there; quote the chương heading and điều numbers.
- Can't confirm status from an official source -> write "tình trạng hiệu lực: [TBD], cần kiểm tra trên vbpl.vn" rather than guessing.

## 4. Citing
- In prose (viện dẫn): full form on first mention, e.g. "khoản 2 Điều 9 Nghị định số 30/2020/NĐ-CP ngày 05 tháng 3 năm 2020 của Chính phủ về công tác văn thư"; short form after ("Nghị định số 30/2020/NĐ-CP"). Point to điều/khoản/điểm, never "theo quy định".
- Reference list (Vancouver, unless the venue says otherwise): `Cơ quan ban hành. Loại văn bản số <số hiệu> ngày <dd/mm/yyyy> về <trích yếu>. [Internet]. Nơi; năm [trích dẫn ngày <tra cứu>]. Có tại: <URL official>`.
- Keep names, diacritics and capitalisation exactly as in the official title.

## 5. Output
Table of documents (number, issuer, date, effective, status, what it says for the question, URL), then the answer citing điều/khoản, then open `[TBD]`s and what the user should confirm with the issuing agency. Run `vn-output-hygiene` (curly quotes allowed) on any file delivered.
