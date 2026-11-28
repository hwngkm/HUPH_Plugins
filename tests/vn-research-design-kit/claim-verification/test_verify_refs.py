"""verify_refs.py, offline: parsing, title matching and verdict logic with the lookups replaced.

No request leaves the machine: crossref_doi, datacite_doi, pubmed and search_title are stubbed.
"""
import sys, tempfile, unittest, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from _helpers import script, load

V = script("vn-research-design-kit", "claim-verification", "verify_refs.py")
m = load(V)

TITLE = "Prevalence of hypertension among adults in Hanoi, Vietnam"
REC = {"title": TITLE, "year": "2020", "doi": "10.1000/xyz123", "author": "Nguyen"}


class Stubbed(unittest.TestCase):
    def setUp(self):
        self.saved = {n: getattr(m, n) for n in ("crossref_doi", "datacite_doi", "pubmed", "search_title")}
        m.crossref_doi = lambda doi: dict(REC) if doi.lower() == REC["doi"] else None
        m.datacite_doi = lambda doi: None
        m.pubmed = lambda pmid: None
        m.search_title = lambda title: None

    def tearDown(self):
        for n, f in self.saved.items():
            setattr(m, n, f)

    def test_verified(self):
        v, found, s = m.check({"title": TITLE, "doi": "10.1000/xyz123", "year": "2020"}, 0.85)
        self.assertEqual(v, "VERIFIED")

    def test_doi_points_to_other_work(self):
        v, *_ = m.check({"title": "Deep learning for chest radiograph triage in rural clinics", "doi": "10.1000/xyz123"}, 0.85)
        self.assertEqual(v, "ID_MISMATCH")

    def test_year_off_by_more_than_one_is_not_verified(self):
        v, *_ = m.check({"title": TITLE, "doi": "10.1000/xyz123", "year": "2015"}, 0.85)
        self.assertEqual(v, "PARTIAL")

    def test_identifier_without_title_resolves(self):
        v, *_ = m.check({"title": "", "doi": "10.1000/xyz123"}, 0.85)
        self.assertEqual(v, "RESOLVES")

    def test_nothing_found(self):
        v, *_ = m.check({"title": "A study that does not exist anywhere at all", "doi": None}, 0.85)
        self.assertEqual(v, "NOT_FOUND")

    def test_found_by_title(self):
        m.search_title = lambda title: (0.97, dict(REC))
        v, *_ = m.check({"title": TITLE, "year": "2020"}, 0.85)
        self.assertEqual(v, "FOUND_BY_TITLE")


class Parsing(unittest.TestCase):
    def test_vancouver_line(self):
        line = ("1. Nguyen VA, Tran TB. Prevalence of hypertension among adults in Hanoi, Vietnam. "
                "J Hypertens. 2020;38(4):123-30. doi:10.1000/xyz123")
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "refs.txt"
            p.write_text(line + "\n", encoding="utf-8")
            refs = m.parse(str(p))
        self.assertEqual(len(refs), 1)
        r = refs[0]
        self.assertEqual(r["doi"], "10.1000/xyz123")
        self.assertEqual(r["year"], "2020")
        self.assertEqual(r["author"], "Nguyen")
        self.assertEqual(r["title"], "Prevalence of hypertension among adults in Hanoi, Vietnam")

    def test_similarity_ignores_diacritics_and_case(self):
        self.assertGreater(m.sim("Tăng huyết áp ở người trưởng thành", "TANG HUYET AP O NGUOI TRUONG THANH"), 0.99)


if __name__ == "__main__":
    unittest.main()
