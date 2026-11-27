---
name: vn-document-format
description: "Formats Vietnamese documents to the official standard and verifies the .docx: administrative documents (công văn, quyết định, tờ trình, báo cáo, kế hoạch) per Nghị định 30/2020/NĐ-CP, normative documents per Nghị định 78/2025/NĐ-CP, academic documents per the institution guideline, and reference lists (Vancouver unless told otherwise). Use for \"trình bày đúng thể thức\", \"soạn công văn\", \"căn lề chuẩn Nghị định 30\", \"format báo cáo\", \"tài liệu tham khảo đúng Vancouver\". Checking that references exist goes to claim-verification, run first when both are asked."
---

# Vietnamese document format

Build the file with the `docx` skill; this skill decides the format and checks it. Reply in Vietnamese.

## 1. Pick the standard
| Document | Standard | Get the exact spec from |
|---|---|---|
| Văn bản hành chính (công văn, quyết định cá biệt, tờ trình, báo cáo, kế hoạch, thông báo, biên bản...) | Nghị định 30/2020/NĐ-CP, Phụ lục I (thể thức, kỹ thuật trình bày), Phụ lục II (viết hoa), later appendices for templates (Mẫu 1.4 văn bản có tên loại, Mẫu 1.5 công văn) | the appendix file itself (vbpl.vn, or official copies such as vanban.vcci.com.vn/hm_content/uploads/van-ban/ND_30-2020-ND-CP_Phu_luc.pdf) |
| Văn bản quy phạm pháp luật | Nghị định 78/2025/NĐ-CP, Phụ lục I (amended by Nghị định 187/2025/NĐ-CP) | the appendix file |
| Thesis, đề cương, academic report | the institution's / journal's own guideline (no single national template) | the user; none -> ask, never invent margins or sizes |

Always confirm the standard is still in force with `vn-legal-policy-research` (format rules change: VBQPPL format moved to Nghị định 78/2025 in 2025). Read the appendix for every component size; the summary below is the verified minimum, not the whole spec.

## 2. Verified core of Nghị định 30/2020, Phụ lục I
- Paper: A4 (210 × 297 mm), portrait; landscape only for tables not split into separate appendices.
- Margins: top and bottom 20-25 mm, left 30-35 mm, right 15-20 mm.
- Font: Times New Roman, Unicode TCVN 6909:2001, black.
- Page numbers: Arabic, size 13-14, upright, centred in the top margin, not shown on page 1.
- Quốc hiệu "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM": caps, 12-13, upright, bold. Tiêu ngữ "Độc lập - Tự do - Hạnh phúc": lowercase with initial caps, 13-14, upright, bold, centred below, with a solid rule under it.
- Địa danh, ngày tháng: 13-14, italic. Tên loại văn bản: caps, 13-14, upright, bold.
- Components in order (Điều 8): Quốc hiệu và Tiêu ngữ; tên cơ quan ban hành; số, ký hiệu; địa danh và thời gian; tên loại và trích yếu; nội dung; chức vụ, họ tên, chữ ký; dấu/chữ ký số; nơi nhận.
- Keep the motto's " - " hyphens and Vietnamese curly quotes; don't "fix" them.

## 2b. Reference lists (Vancouver by default)
Source: NLM sample references for the ICMJE Recommendations (https://www.nlm.nih.gov/bsd/uniform_requirements.html), full rules in NLM Citing Medicine (https://www.ncbi.nlm.nih.gov/books/NBK7256/). A school or journal guideline overrides this.
- Number references in order of first citation; cite with the same number every time.
- Authors: surname then initials without periods, separated by commas; more than six authors: first six, then "et al." (journals may ask for all).
- Journal article pattern: `Halpern SD, Ubel PA, Caplan AL. Solid-organ transplantation in HIV-infected patients. N Engl J Med. 2002 Jul 25;347(4):284-7.` Journal titles abbreviated as in the NLM Catalog; Vietnamese journals keep their own Vietnamese title when no NLM abbreviation exists.
- Vietnamese author names: follow the school or journal guideline (full name or surname plus initials); when it says nothing, ask once and keep one form throughout. Mark [TBD] for any element you could not confirm.
- Whether each reference exists and matches its DOI or PMID is checked by claim-verification (verify_refs.py), not here.

## 3. Verify
```bash
python3 <this skill's base dir>/scripts/check_nd30.py OUT.docx        # A4, margins, Times New Roman, header layout; lists font sizes
python3 <vn-output-hygiene base dir>/scripts/check_ai_chars.py OUT.docx   # AI glyphs; curly quotes allowed
```
Header table (measured, not a rule in the Phụ lục): Quốc hiệu in bold 12 pt Times New Roman is about 88 mm wide, so the right header column needs about 92 mm of text width (about 95 mm cell with default padding); set both the cell width and the table grid, because LibreOffice follows the grid. A 2-column table of about 60 to 75 mm and 90 to 105 mm inside the 165 mm text block works; size the left column to the longest agency line (a 26-character name such as TRẠM Y TẾ PHƯỜNG HOÀNG MAI in bold 12 pt is about 66 mm, so give it about 72 mm) and keep the right cell at least 92 mm. Put a short rule under the Tiêu ngữ and under the agency name. check_nd30.py fails a Quốc hiệu that would wrap, missing rules and a non-italic địa danh-ngày; the render is still the final check.

Then render to PDF (`docx` skill) and view page 1 against the Phụ lục I layout grid (the numbered ô số in Phần I, Mục IV). Report PASS/FAIL lines and what was checked by eye. For institution formats, check against their guideline the same way and list any rule you couldn't verify.
