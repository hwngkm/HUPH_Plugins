"""storyboard.py: timing, readability, size floor and source rules; SRT timing."""
import json, sys, tempfile, unittest, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from _helpers import script, run, load

S = script("vn-research-design-kit", "video-script-storyboard-vi", "storyboard.py")
m = load(S)

GOOD = {"width": 1920, "height": 1080, "wps": 3.0, "target_seconds": 10, "shots": [
    {"id": "s1", "seconds": 4, "visual": "cuff on arm", "voiceover": "Ngồi nghỉ trước khi đo.",
     "on_screen_text": "Ngồi nghỉ trước khi đo", "text_px": 64, "sources": ["guide p.3"]},
    {"id": "s2", "seconds": 6, "visual": "reading the monitor", "voiceover": "Đo hai lần, ghi lại cả hai số. Mang sổ khi đi khám."}]}


class Storyboard(unittest.TestCase):
    def test_good_board_is_clean(self):
        lines, fails = m.check(json.loads(json.dumps(GOOD)))
        self.assertEqual(fails, 0, lines)

    def test_each_rule(self):
        sb = json.loads(json.dumps(GOOD))
        sb["shots"][0]["voiceover"] = " ".join(["từ"] * 15)      # 15 words / 3 wps = 5 s > 4 s
        sb["shots"][0]["text_px"] = 20                            # below 28 px at 1080p
        sb["shots"][1]["on_screen_text"] = "Huyết áp 140/90"      # number, no sources
        sb["shots"][1]["text_px"] = 40
        sb["shots"].append({"id": "s1", "seconds": 2, "visual": "", "on_screen_text": "một hai ba bốn năm sáu", "text_px": 40})
        lines, fails = m.check(sb)
        text = "\n".join(lines)
        for msg in ("voiceover needs 5.0 s", "below 28 px", "s2: states a number but has no sources",
                    "s1: duplicate id", "no visual described", "needs 2.3 s to read", "more than 10% off"):
            with self.subTest(msg=msg):
                self.assertIn(msg, text)

    def test_missing_wps_fails(self):
        sb = json.loads(json.dumps(GOOD)); del sb["wps"]
        lines, fails = m.check(sb)
        self.assertTrue(any("wps missing" in l for l in lines))

    def test_srt_timing(self):
        out = m.srt(GOOD)
        self.assertIn("1\n00:00:00,000 --> 00:00:04,000\nNgồi nghỉ trước khi đo.", out)
        # shot 2: 8 words then 5 words over 6 s from 4 s: 4 + 6 x 8 / 13 = 7.692
        self.assertIn("00:00:04,000 --> 00:00:07,692\nĐo hai lần, ghi lại cả hai số.", out)
        self.assertIn("00:00:07,692 --> 00:00:10,000\nMang sổ khi đi khám.", out)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "sb.json"
            p.write_text(json.dumps(GOOD, ensure_ascii=False), encoding="utf-8")
            code, out = run(S, "check", p)
            self.assertEqual(code, 0, out)
            code, out = run(S, "srt", p, "--out", pathlib.Path(d) / "c.srt")
            self.assertEqual(code, 0, out)
            self.assertTrue((pathlib.Path(d) / "c.srt").read_text(encoding="utf-8").startswith("1\n"))


if __name__ == "__main__":
    unittest.main()
