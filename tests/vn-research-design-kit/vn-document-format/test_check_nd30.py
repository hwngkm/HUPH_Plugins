"""check_nd30.py on two generated .docx files: one that follows Nghị định 30/2020 layout, one that does not.

Needs python-docx (skipped when missing, as the skill itself requires it).
"""
import sys, tempfile, unittest, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from _helpers import script, run

N = script("vn-research-design-kit", "vn-document-format", "check_nd30.py")
try:
    import docx
    from docx.shared import Mm, Pt
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    docx = None


def bottom_rule(p):
    ppr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "000000")):
        b.set(qn(k), v)
    bdr.append(b)
    ppr.append(bdr)


def make(path, good=True):
    d = docx.Document()
    st = d.styles["Normal"].font
    st.name, st.size = ("Times New Roman" if good else "Arial"), Pt(13)
    s = d.sections[0]
    s.page_width, s.page_height = Mm(210), Mm(297)
    s.top_margin, s.bottom_margin = Mm(20), Mm(20)
    s.left_margin, s.right_margin = (Mm(30), Mm(15)) if good else (Mm(20), Mm(20))
    t = d.add_table(rows=1, cols=2)
    left, right = t.rows[0].cells
    left.width, right.width = Mm(65), Mm(100)
    t.autofit = False
    for col, w in zip(t.columns, (Mm(65), Mm(100))):
        col.width = w  # the checker reads the table grid as LibreOffice does
    a = left.paragraphs[0]
    r = a.add_run("BỘ Y TẾ"); r.bold = True; r.font.name = st.name
    bottom_rule(a)
    q = right.paragraphs[0]
    r = q.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"); r.bold = True; r.font.size = Pt(12); r.font.name = st.name
    tn = right.add_paragraph()
    r = tn.add_run("Độc lập - Tự do - Hạnh phúc"); r.bold = True; r.font.size = Pt(14 if good else 11); r.font.name = st.name
    bottom_rule(tn)
    dl = right.add_paragraph()
    r = dl.add_run("Hà Nội, ngày 01 tháng 12 năm 2026"); r.italic = good; r.font.name = st.name
    d.add_paragraph("Nội dung văn bản.")
    d.save(path)


@unittest.skipIf(docx is None, "python-docx not installed")
class Nd30(unittest.TestCase):
    def test_conforming_document_passes(self):
        with tempfile.TemporaryDirectory() as dd:
            p = pathlib.Path(dd) / "ok.docx"
            make(p, good=True)
            code, out = run(N, p)
        self.assertEqual(code, 0, out)
        self.assertNotIn("FAIL", out)

    def test_wrong_margins_font_and_motto_size_fail(self):
        with tempfile.TemporaryDirectory() as dd:
            p = pathlib.Path(dd) / "bad.docx"
            make(p, good=False)
            code, out = run(N, p)
        self.assertEqual(code, 1, out)
        for msg in ("left margin 20.0 mm", "font Times New Roman", "Tiêu ngữ size 11.0 pt", "địa danh-ngày in italic"):
            with self.subTest(msg=msg):
                self.assertTrue(any(l.startswith("FAIL") and msg in l for l in out.splitlines()), out)


if __name__ == "__main__":
    unittest.main()
