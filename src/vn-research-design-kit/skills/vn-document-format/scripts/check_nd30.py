#!/usr/bin/env python3
"""Check a .docx against the general rules of Phụ lục I, Nghị định 30/2020/NĐ-CP (administrative documents):
A4 210x297 mm; margins top/bottom 20-25 mm, left 30-35 mm, right 15-20 mm; Times New Roman.
Header checks: Quốc hiệu on one line (width estimated with Times New Roman metrics or the
metric-compatible Liberation Serif), bold, 12-13 pt; Tiêu ngữ bold 13-14 pt with a rule under it
(paragraph border or drawn line); a rule under the agency name; địa danh-ngày in italic.
Also reports font sizes used for manual review. Rendering is still the final check.
Usage: check_nd30.py file.docx   (exit 1 on any FAIL). Needs: pip install python-docx"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import sys, collections
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
for _f in sys.argv[1:2]:
    if not _f.startswith("-") and not __import__("os").path.exists(_f): sys.exit(f"File not found: {_f}")
from docx import Document
from docx.shared import Mm
d = Document(sys.argv[1]); bad = 0
def chk(ok, msg):
    global bad; bad += not ok; print(("PASS " if ok else "FAIL ") + msg)
for i, s in enumerate(d.sections, 1):
    w, h = round(s.page_width.mm), round(s.page_height.mm)
    chk({w, h} == {210, 297}, f"section {i}: page {w}x{h} mm (A4 210x297)")
    for name, v, lo, hi in [("top", s.top_margin, 20, 25), ("bottom", s.bottom_margin, 20, 25), ("left", s.left_margin, 30, 35), ("right", s.right_margin, 15, 20)]:
        mm = round(v.mm, 1); chk(lo <= mm <= hi, f"section {i}: {name} margin {mm} mm ({lo}-{hi})")
fonts, sizes = collections.Counter(), collections.Counter()
default = d.styles["Normal"].font
for p in d.paragraphs + [p for t in d.tables for r in t.rows for c in r.cells for p in c.paragraphs]:
    for r in p.runs:
        if not r.text.strip(): continue
        f = r.font.name or (p.style.font.name if p.style is not None else None) or default.name
        sz = r.font.size or (p.style.font.size if p.style is not None else None) or default.size
        fonts[f or "(theme default)"] += len(r.text); sizes[sz.pt if sz else "(inherited)"] += len(r.text)
other = {f: n for f, n in fonts.items() if f != "Times New Roman"}
chk(not other, "font Times New Roman" + (f"; other fonts by chars: {other}" if other else ""))
print("font sizes by chars:", dict(sizes.most_common()))

import re, unicodedata, glob
from docx.oxml.ns import qn


def norm(t):
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", t)).strip().upper().replace("HOÀ", "HÒA")


def size_of(p):
    for r in p.runs:
        if r.text.strip():
            sz = r.font.size or (p.style.font.size if p.style is not None else None) or default.size
            return sz.pt if sz else None


def all_bold(p):
    return all((r.bold if r.bold is not None else bool(p.style is not None and p.style.font.bold)) for r in p.runs if r.text.strip())


def all_italic(p):
    return all((r.italic if r.italic is not None else bool(p.style is not None and p.style.font.italic)) for r in p.runs if r.text.strip())


def has_rule(el):
    x = el.xml
    return (("<w:bottom " in x) and ("w:pBdr" in x or "w:tcBorders" in x)) or "<w:drawing" in x or "<v:line" in x or "<w:pict" in x


def text_width_mm(text, pt, bold=True):
    try:
        from PIL import ImageFont
        cands = glob.glob("/usr/share/fonts/**/times*bd*.ttf", recursive=True) + glob.glob("/usr/share/fonts/**/LiberationSerif-Bold.ttf", recursive=True) \
            + glob.glob("/Library/Fonts/Times New Roman Bold.ttf") + glob.glob("C:/Windows/Fonts/timesbd.ttf")
        if cands:
            f = ImageFont.truetype(cands[0], 1000)
            return f.getlength(text) / 1000 * pt * 25.4 / 72
    except Exception:
        pass
    return len(text) * pt * 0.70 * 25.4 / 72  # rough uppercase estimate


cells = [(c, t) for t in d.tables for r in t.rows for c in r.cells]
QH = "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"
qh = [(p, c) for c, _ in cells for p in c.paragraphs if QH in norm(p.text)] or [(p, None) for p in d.paragraphs if QH in norm(p.text)]
split = [p for c, _ in cells for p in c.paragraphs if norm(p.text) in ("CỘNG HÒA XÃ HỘI", "CHỦ NGHĨA VIỆT NAM", "CỘNG HÒA XÃ HỘI CHỦ NGHĨA")]
if not qh:
    chk(False, "Quốc hiệu 'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM' not found in one paragraph" + (" (it is split across paragraphs)" if split else ""))
else:
    p, c = qh[0]; sz = size_of(p)
    chk(sz is not None and 12 <= sz <= 13, f"Quốc hiệu size {sz} pt (12-13)")
    chk(all_bold(p), "Quốc hiệu bold")
    if c is not None and sz:
        cw = c.width.mm if c.width is not None else None
        # LibreOffice and some Word layouts follow the table grid, not the cell width: use the narrower
        tbl = c._tc.getparent().getparent()
        grid = [int(g.get(qn("w:w"))) for g in tbl.iter(qn("w:gridCol"))]
        idx = list(c._tc.getparent()).index(c._tc) - sum(1 for e in c._tc.getparent() if e.tag != qn("w:tc"))
        if grid and 0 <= idx < len(grid):
            gw = grid[idx] / 1440 * 25.4
            cw = min(cw, gw) if cw else gw
        tw = text_width_mm(QH, sz)
        if cw:
            chk(tw <= cw - 3.8, f"Quốc hiệu fits one line: text about {tw:.0f} mm, cell {cw:.0f} mm (widen the right column or use 12 pt)")
        else:
            print(f"WARN Quốc hiệu cell width unknown; text about {tw:.0f} mm, check on render")
TN = "ĐỘC LẬP - TỰ DO - HẠNH PHÚC"
tn = [(i, p, c) for c, _ in cells for i, p in enumerate(c.paragraphs) if norm(p.text).replace("\u2013", "-") == TN]
if not tn:
    chk(False, "Tiêu ngữ 'Độc lập - Tự do - Hạnh phúc' not found as its own paragraph")
else:
    i, p, c = tn[0]; sz = size_of(p)
    chk(sz is not None and 13 <= sz <= 14, f"Tiêu ngữ size {sz} pt (13-14)")
    chk(all_bold(p), "Tiêu ngữ bold")
    nxt = c.paragraphs[i + 1] if i + 1 < len(c.paragraphs) else None
    chk(has_rule(p._p) or (nxt is not None and has_rule(nxt._p)) or (nxt is None and has_rule(c._tc.tcPr) if c._tc.tcPr is not None else False), "rule under Tiêu ngữ (paragraph or cell bottom border, or drawn line)")
    row = next((r for t in d.tables for r in t.rows if any(cc._tc is c._tc for cc in r.cells)), None)
    if row is not None:
        left = row.cells[0]
        if left._tc is not c._tc:
            chk(any(has_rule(pp._p) for pp in left.paragraphs) or (left._tc.tcPr is not None and has_rule(left._tc.tcPr)), "rule under the agency name (left header cell)")
# document order, first match: the header date comes before any body sentence or body table that
# contains ", ngày ... tháng ... năm", whether the header is a table or plain paragraphs
from docx.table import Table
from docx.text.paragraph import Paragraph
def in_order(parent):
    for el in parent.iterchildren():
        tag = el.tag.rsplit("}", 1)[-1]
        if tag == "p":
            yield Paragraph(el, d)
        elif tag == "tbl":
            for r in Table(el, d).rows:
                seen = set()
                for c in r.cells:
                    if id(c._tc) in seen:
                        continue
                    seen.add(id(c._tc))
                    yield from in_order(c._tc)
dd = [p for p in in_order(d.element.body) if re.search(r", ngày .{0,8} tháng .{0,8} năm", p.text)][:1]
if dd:
    chk(all_italic(dd[0]), "địa danh-ngày in italic")
else:
    print("WARN địa danh-ngày line not found")
is_cong_van = any(norm(p.text).upper().startswith("V/V") for p in d.paragraphs + [p for c, _ in cells for p in c.paragraphs])
print("manual: " + ("trích yếu V/v 12-13 đứng, dưới số và ký hiệu" if is_cong_van else "tên loại in hoa 13-14 đậm")
      + "; page numbers centred in top margin, hidden on page 1; render to PDF and look at the header")
sys.exit(1 if bad else 0)
