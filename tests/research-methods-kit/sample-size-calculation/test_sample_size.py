"""sample_size.py against hand-checked textbook values."""
import re, sys, unittest, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from _helpers import script, run

S = script("research-methods-kit", "sample-size-calculation", "sample_size.py")


def required(out):
    return [int(x) for x in re.findall(r"Required n1? = (\d+)", out)]


class SampleSize(unittest.TestCase):
    def test_one_proportion_385(self):
        # 1.96^2 x 0.5 x 0.5 / 0.05^2 = 384.15, rounded up
        code, out = run(S, "prop", "--p", 0.5, "--d", 0.05)
        self.assertEqual(code, 0, out)
        self.assertEqual(required(out), [385])

    def test_round_first_then_nonresponse_428(self):
        # Vietnamese textbook practice: 385 first, then / 0.9 = 427.8, rounded up to 428
        code, out = run(S, "prop", "--p", 0.5, "--d", 0.05, "--nonresponse", 0.1, "--round-first")
        self.assertEqual(code, 0, out)
        self.assertEqual(required(out), [428])

    def test_two_proportions_fleiss(self):
        # Fleiss without continuity correction, p1 0.2 vs p2 0.3, alpha 0.05, power 0.8: 293.15 per group
        code, out = run(S, "two-prop", "--p1", 0.2, "--p2", 0.3)
        self.assertEqual(code, 0, out)
        self.assertIn("293.15", out)
        self.assertEqual(required(out), [294])

    def test_two_means(self):
        # 2 x (1.96 + 0.8416)^2 x 10^2 / 5^2 = 62.79 per group
        code, out = run(S, "two-mean", "--sd", 10, "--delta", 5)
        self.assertEqual(code, 0, out)
        self.assertEqual(required(out), [63])

    def test_design_effect_from_icc(self):
        # DEFF = 1 + (20 - 1) x 0.05 = 1.95; 384.15 x 1.95 = 749.1, rounded up
        code, out = run(S, "prop", "--p", 0.5, "--d", 0.05, "--icc", 0.05, "--m", 20)
        self.assertEqual(code, 0, out)
        self.assertIn("1.950", out)
        self.assertEqual(required(out), [750])

    def test_percent_instead_of_fraction_is_refused(self):
        code, out = run(S, "prop", "--p", 30, "--d", 0.05)
        self.assertNotEqual(code, 0)
        self.assertIn("write 0.3, not 30", out)


if __name__ == "__main__":
    unittest.main()
