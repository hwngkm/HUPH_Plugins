"""fin_calc.py: NPV, IRR, payback and the LLM cost line, against values worked by hand."""
import json, sys, tempfile, unittest, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from _helpers import script, run, load

F = script("eng-product-kit", "tech-finance-modeling", "fin_calc.py")
m = load(F)


class FinCalc(unittest.TestCase):
    def test_npv(self):
        # -100 + 60 / 1.1 + 60 / 1.21 = 4.1322
        self.assertAlmostEqual(m.npv(0.10, [-100, 60, 60]), 4.1322, places=4)

    def test_irr_is_root_of_npv(self):
        r = m.irr([-100, 60, 60])
        self.assertAlmostEqual(r, 0.130662, places=5)  # 1 + r = (60 + sqrt(60^2 + 4 x 100 x 60)) / 200
        self.assertAlmostEqual(m.npv(r, [-100, 60, 60]), 0, places=4)

    def test_irr_none_without_sign_change(self):
        self.assertIsNone(m.irr([100, 10, 10]))

    def test_payback_interpolates(self):
        # cumulative -100, -60, -20, +20: payback 2.5 years
        self.assertAlmostEqual(m.payback([-100, 40, 40, 40]), 2.5)
        self.assertIsNone(m.payback([-100, 10, 10]))

    def test_llm_cost(self):
        # 30000 x 1200 = 36 M input tokens x 0.30 = 10.80; 9 M output x 2.50 = 22.50
        code, out = run(F, "llm", "--requests", 30000, "--in-tokens", 1200, "--out-tokens", 300,
                        "--price-in", 0.30, "--price-out", 2.50)
        self.assertEqual(code, 0, out)
        self.assertIn("10.80", out)
        self.assertIn("22.50", out)
        self.assertIn("33.30", out)

    def test_model_runs_on_documented_example(self):
        model = {"currency": "VND", "discount_rate": 0.10, "years": 3, "initial_investment": 100,
                 "lines": [{"name": "Revenue", "type": "revenue", "base": 60, "growth": 0},
                           {"name": "Cost", "type": "cost", "base": 10, "growth": 0}], "swing": 0.2}
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "model.json"
            p.write_text(json.dumps(model), encoding="utf-8")
            code, out = run(F, "model", p)
        self.assertEqual(code, 0, out)
        # flows -100, 50, 50, 50 at 10 %: NPV = 50 x 2.4869 - 100 = 24.34 (printed rounded);
        # IRR solves annuity factor 2.0 over 3 years, about 23.38 %; cumulative reaches 0 at year 2
        self.assertIn("NPV @ 10.00%: 24 VND", out)
        self.assertIn("IRR: 23.38%", out)
        self.assertIn("Payback: 2.00 years", out)


if __name__ == "__main__":
    unittest.main()
