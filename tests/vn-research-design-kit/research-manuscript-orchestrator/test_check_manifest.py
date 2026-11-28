"""check_manifest.py: missing, stale, stub, invalid JSON and missing run id are each caught."""
import json, os, sys, tempfile, time, unittest, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from _helpers import script, run

M = script("vn-research-design-kit", "research-manuscript-orchestrator", "check_manifest.py")


class Manifest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.d.name)

    def tearDown(self):
        self.d.cleanup()

    def manifest(self, outputs, started="2000-01-01T00:00:00+00:00", run_id="r1"):
        p = self.root / "run-manifest.json"
        p.write_text(json.dumps({"runId": run_id, "started": started, "outputs": outputs}), encoding="utf-8")
        return p

    def write(self, name, data):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        return p

    def test_all_present_and_fresh(self):
        self.write("ms/outline.json", '{"sections": [1, 2]}')
        self.write("ms/review/scores.json", '{"run": "r1", "score": 7}')
        code, out = run(M, self.manifest([{"path": "ms/outline.json"}, {"path": "ms/review/scores.json", "contains": "r1"}]))
        self.assertEqual(code, 0, out)
        self.assertIn("2/2 outputs", out)

    def test_each_problem_is_reported(self):
        self.write("tiny.png", b"\x89PNG")
        self.write("bad.json", "{not json")
        self.write("old.md", "an old draft from an earlier run, long enough")
        self.write("noid.json", '{"run": "r0"}')
        future = "2999-01-01T00:00:00+00:00"
        p = self.manifest([{"path": "missing.docx"}, {"path": "tiny.png"}, {"path": "bad.json"},
                           {"path": "noid.json", "contains": "r1"}], started="2000-01-01T00:00:00+00:00")
        code, out = run(M, p)
        self.assertEqual(code, 1, out)
        for msg in ("missing.docx: missing", "below the 1024-byte floor", "invalid JSON", "does not contain 'r1'"):
            with self.subTest(msg=msg):
                self.assertIn(msg, out)
        code, out = run(M, self.manifest([{"path": "old.md"}], started=future))
        self.assertEqual(code, 1, out)
        self.assertIn("stale", out)

    def test_bad_manifest_exit_2(self):
        p = self.write("run-manifest.json", '{"runId": "r1", "outputs": []}')
        code, out = run(M, p)
        self.assertEqual(code, 2, out)

    def test_new_writes_skeleton_and_refuses_overwrite(self):
        code, out = run(M, "--new", "draft-1", cwd=self.root)
        self.assertEqual(code, 0, out)
        m = json.loads((self.root / "run-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((m["runId"], m["outputs"]), ("draft-1", []))
        code, out = run(M, "--new", "draft-1", cwd=self.root)
        self.assertNotEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
