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

    # Designs added from the HUPH 2020 manual (Phuong phap chon mau va tinh toan co mau). Where the
    # manual's worked example is right the test pins its number; where it is wrong the test pins the
    # corrected value and the comment says what the manual printed.

    def test_mean_relative_precision_62(self):
        # sd 20, mean 100, relative precision 5%: d = 5 mmHg, 61.46, manual 62
        code, out = run(S, "mean", "--sd", 20, "--d", 0.05, "--relative", "--mu", 100)
        self.assertEqual(code, 0, out)
        self.assertEqual(required(out), [62])

    def test_one_mean_test_31_and_paired_73(self):
        # (1.96 + 0.8416)^2 x 9.8^2 / 5^2 = 30.15 (manual 31); paired sd_diff 9.1, delta 3 = 72.22 (manual 73)
        code, out = run(S, "mean-test", "--sd", 9.8, "--delta", 5)
        self.assertEqual(required(out), [31], out)
        code, out = run(S, "mean-test", "--sd", 9.1, "--delta", 3)
        self.assertEqual(required(out), [73], out)

    def test_one_proportion_test_624(self):
        # p0 0.26 vs pa 0.31: 623.95, manual 624
        code, out = run(S, "prop-test", "--p0", 0.26, "--pa", 0.31)
        self.assertEqual(code, 0, out)
        self.assertEqual(required(out), [624])

    def test_mcnemar_power_80_is_145_not_193(self):
        # Connor 1987, OR 2, PD 0.48. The manual prints 193 for "80% power" but plugs in z_beta 1.28 (90%)
        code, out = run(S, "mcnemar", "--p10", 0.32, "--p01", 0.16)
        self.assertEqual(required(out), [145], out)
        code, out = run(S, "mcnemar", "--p10", 0.32, "--p01", 0.16, "--power", 0.9)
        self.assertEqual(required(out), [193], out)

    def test_case_control_pooled_99_lwanga_81(self):
        # exposure 35% in cases vs 17.5% in controls: Fleiss pooled 99 per group; Lwanga-Lemeshow form 81 (manual)
        code, out = run(S, "two-prop", "--p1", 0.35, "--p2", 0.175)
        self.assertEqual(required(out), [99], out)
        code, out = run(S, "two-prop", "--p1", 0.35, "--p2", 0.175, "--null-p2")
        self.assertEqual(required(out), [81], out)

    def test_odds_ratio_gives_p1(self):
        # OR 2.5385 with p2 0.175 gives p1 0.35
        code, out = run(S, "two-prop", "--or", 2.5385, "--p2", 0.175)
        self.assertEqual(code, 0, out)
        self.assertIn("= 0.3500", out)

    def test_survival_freedman_145_not_52(self):
        # S 0.25 vs 0.397, HR 1.5: 195.84 events, 144.74 per group. The manual prints 52 (drops the square on
        # (z_a + z_b) and uses 0.15 for S1)
        code, out = run(S, "survival", "--s1", 0.25, "--s2", 0.397)
        self.assertEqual(code, 0, out)
        self.assertIn("Required events = 196", out)
        self.assertEqual(required(out), [145])

    def test_diagnostic_buderer_1230(self):
        # sens 0.8, spec 0.9, d 0.05, prevalence 0.2: 1229.27 for sensitivity, 172.87 for specificity (manual 1230, 173)
        code, out = run(S, "diagnostic", "--sens", 0.8, "--spec", 0.9, "--d", 0.05, "--prev", 0.2)
        self.assertEqual(code, 0, out)
        self.assertIn("172.87", out)
        self.assertEqual(required(out), [1230])

    def test_cluster_trial_8_clusters(self):
        # sd 25, delta 10, 20 per cluster, ICC 0.03: VIF 1.57, 154.03 per arm, 8 clusters per arm (manual 8)
        code, out = run(S, "two-mean", "--sd", 25, "--delta", 10, "--icc", 0.03, "--m", 20)
        self.assertEqual(code, 0, out)
        self.assertIn("arm 1 = 8", out)

    def test_noninferiority_means(self):
        # sd 10, true difference 0, margin 2, one-sided alpha 0.025: 2 x (1.96 + 0.8416)^2 x 100 / 4 = 392.44
        code, out = run(S, "noninf", "--sd", 10, "--delta", 0, "--margin", 2, "--alpha", 0.025)
        self.assertEqual(code, 0, out)
        self.assertEqual(required(out), [393])

    def test_equivalence_zero_difference_uses_half_beta(self):
        # sd 10, margin 2, alpha 0.05 per one-sided test: 2 x (1.6449 + 1.2816)^2 x 100 / 4 = 428.19
        code, out = run(S, "equiv", "--sd", 10, "--delta", 0, "--margin", 2)
        self.assertEqual(code, 0, out)
        self.assertEqual(required(out), [429])

    def test_equivalence_refuses_difference_outside_margin(self):
        # the manual's example (expected difference 3, margin 2) cannot show equivalence
        code, out = run(S, "equiv", "--sd", 10, "--delta", 3, "--margin", 2)
        self.assertNotEqual(code, 0)
        self.assertIn("inside the margin", out)


if __name__ == "__main__":
    unittest.main()
