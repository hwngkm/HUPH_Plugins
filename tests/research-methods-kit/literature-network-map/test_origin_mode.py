"""citation_network.py --origin (Connected Papers style graph) on a small synthetic corpus, offline:
the OpenAlex calls are answered by a fake get() so no network is used."""
import csv, json, os, pathlib, sys, tempfile, unittest, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from _helpers import script, load

S = script("research-methods-kit", "literature-network-map", "citation_network.py")
U = "https://openalex.org/"


def work(i, year, refs, cited_by, title):
    return {"id": U + i, "doi": f"https://doi.org/10.1000/{i.lower()}", "ids": {}, "display_name": title,
            "publication_year": year, "type": "article", "authorships": [{"author": {"id": U + "A" + i, "display_name": "Author " + i}}],
            "primary_location": {"source": {"display_name": "J Test"}}, "cited_by_count": cited_by, "fwci": 1.0,
            "citation_normalized_percentile": {}, "referenced_works": [U + r for r in refs],
            "referenced_works_count": len(refs), "is_retracted": False, "open_access": {"is_oa": True}, "primary_topic": {}}


# origin O cites R1..R4; A, B, C cite O; X is never linked to O directly but is co-cited with it 3 times
CORPUS = {w["id"]: w for w in [
    work("W1000000", 2015, ["W2000001", "W2000002", "W2000003", "W2000004"], 3, "Origin malaria bednet trial"),
    work("W2000001", 2010, ["W9000001", "W9000002"], 50, "Bednet coverage survey"),
    work("W2000002", 2011, ["W9000001"], 40, "Bednet use in households"),
    work("W2000003", 2012, [], 30, "Malaria incidence cohort"),
    work("W2000004", 2009, [], 20, "Insecticide resistance review"),
    work("W3000001", 2018, ["W1000000", "W2000001", "W2000002", "W2000003", "W4000001"], 5, "Bednet trial follow up"),
    work("W3000002", 2019, ["W1000000", "W2000001", "W4000001"], 2, "Bednet distribution study"),
    work("W3000003", 2020, ["W1000000", "W4000001", "W2000004"], 1, "Malaria control programme"),
    work("W4000001", 2014, ["W2000001", "W2000002"], 4, "Parallel bednet trial"),
]}


def fake_get(url, data=None, headers=None, tries=5):
    q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
    key, _, vals = q.get("filter", "").partition(":")
    vals = vals.split("|") if vals else []
    if key == "openalex":
        res = [CORPUS[U + v] for v in vals if U + v in CORPUS]
    elif key == "doi":
        res = [w for w in CORPUS.values() if w["doi"].replace("https://doi.org/", "") in vals]
    elif key == "cites":
        res = [w for w in CORPUS.values() if any(U + v in w["referenced_works"] for v in vals)]
    else:
        res = []
    page = int(q.get("page", 1))
    return {"results": res if page == 1 else [], "meta": {"count": len(res), "next_cursor": None}}


class OriginMode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        mod = load(S)
        mod.get = fake_get
        argv = sys.argv
        sys.argv = ["citation_network.py", "-", cls.tmp, "--origin", "10.1000/w1000000", "--origin-n", "5",
                    "--no-s2", "--no-icite", "--no-crossref", "--lib", "x.js"]
        try:
            mod.main()
        finally:
            sys.argv = argv
        cls.net = json.load(open(os.path.join(cls.tmp, "network.json"), encoding="utf-8"))
        cls.rows = list(csv.DictReader(open(os.path.join(cls.tmp, "origin_candidates.csv"), encoding="utf-8")))

    def test_origin_is_tl1(self):
        o = [n for n in self.net["nodes"] if n["origin"]]
        self.assertEqual([n["id"] for n in o], ["W1000000"])
        self.assertEqual(o[0]["ref"], 1)
        self.assertEqual(self.net["meta"]["origin"]["id"], "W1000000")

    def test_second_order_paper_found_by_cocitation(self):
        # X is cited together with the origin by all 3 citing works but neither cites nor is cited by it
        x = next(r for r in self.rows if r["openalex"] == "W4000001")
        self.assertEqual((x["relation"], x["co_cited"], x["shared_refs"]), ("second order", "3", "2"))
        self.assertEqual(x["kept"], "1")

    def test_ranking_by_score(self):
        scores = [float(r["score"]) for r in self.rows]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(sum(r["kept"] == "1" for r in self.rows), min(5, len(self.rows)))
        # a citing work sharing 3 references is kept; one sharing only 1 (below --min-shared 2) is not scored
        ids = {r["openalex"] for r in self.rows}
        self.assertIn("W3000001", ids)
        self.assertNotIn("W3000003", ids)

    def test_paths_end_at_origin(self):
        for n in self.net["nodes"]:
            if n["path_to_origin"]:
                self.assertEqual(n["path_to_origin"][0], n["id"])
                self.assertEqual(n["path_to_origin"][-1], "W1000000")
        self.assertTrue(any(n["path_to_origin"] for n in self.net["nodes"]))

    def test_report_and_files(self):
        rep = open(os.path.join(self.tmp, "report.md"), encoding="utf-8").read()
        self.assertIn("kiểu Connected Papers", rep)
        for f in ("network.html", "network3d.html", "nodes.csv", "network.graphml"):
            self.assertTrue(os.path.isfile(os.path.join(self.tmp, f)), f)
        page = open(os.path.join(self.tmp, "network3d.html"), encoding="utf-8").read()
        self.assertIn("Giống bài gốc", page)

    def test_origin_and_reference_file_conflict(self):
        from _helpers import run
        ref = os.path.join(self.tmp, "refs.txt")
        open(ref, "w").write("10.1000/x\n")
        code, out = run(S, ref, self.tmp, "--origin", "10.1000/x")
        self.assertNotEqual(code, 0)
        self.assertIn("--origin starts from one paper", out)


if __name__ == "__main__":
    unittest.main()
