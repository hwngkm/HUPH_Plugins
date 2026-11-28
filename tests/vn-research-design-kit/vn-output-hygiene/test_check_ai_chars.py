"""check_ai_chars.py flags AI-typical glyphs and leaves the official motto, code and URLs alone."""
import sys, tempfile, unittest, pathlib, zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from _helpers import script, run, load

C = script("vn-research-design-kit", "vn-output-hygiene", "check_ai_chars.py")
m = load(C)
EM, ARROW, ELLIPSIS, DOT = "—", "→", "…", "·"


class AiChars(unittest.TestCase):
    def test_scan_line_flags(self):
        for ch in (EM, ARROW, ELLIPSIS, DOT, "⇒", "⬆", "\U0001F680"):
            with self.subTest(ch=hex(ord(ch))):
                self.assertTrue(m.scan_line("x " + ch + " y"))

    def test_hyphen_and_motto_are_clean(self):
        self.assertEqual(m.scan_line("Độc lập - Tự do - Hạnh phúc"), [])

    def test_allow_list(self):
        self.assertEqual(m.scan_line("a " + ARROW + " b", allow={ARROW}), [])

    def _file(self, d, name, text):
        p = pathlib.Path(d) / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_markdown_code_and_urls_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._file(d, "a.md", "Bình thường.\n\n```\nx " + ARROW + " y\n```\n`a" + EM + "b` https://e.org/a" + EM + "b\n")
            code, out = run(C, p)
        self.assertEqual(code, 0, out)
        self.assertIn("clean", out)

    def test_txt_flags_leftover_markdown(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._file(d, "a.txt", "## Tiêu đề\n**đậm**\n")
            code, out = run(C, p)
        self.assertEqual(code, 1)
        self.assertIn("leftover # heading", out)
        self.assertIn("leftover **bold** markdown", out)

    def test_docx_text_runs(self):
        xml = ('<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
               '<w:body><w:p><w:r><w:t>Kết quả ' + EM + ' tốt</w:t></w:r></w:p></w:body></w:document>')
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "a.docx"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("word/document.xml", xml)
            code, out = run(C, p)
        self.assertEqual(code, 1)
        self.assertIn("em dash", out)


if __name__ == "__main__":
    unittest.main()
