#!/usr/bin/env python3
"""Sample size for common health-research designs (standard library only).

Subcommands (alpha two-sided unless --one-sided):
  prop       one proportion (prevalence survey):  n = z^2 p(1-p) / d^2
             --p 0.3 --d 0.05 [--relative]  (d as fraction of p if --relative)
  mean       one mean:                          n = z^2 sd^2 / d^2
             --sd 12 --d 2
  two-prop   compare two proportions (Fleiss, no continuity correction;
             --cc adds the Fleiss-Tytun-Ury correction)  n per group
             --p1 0.2 --p2 0.3 --power 0.8 [--ratio 1]
  two-mean   compare two means, equal sd, n per group
             --sd 10 --delta 5 --power 0.8 [--ratio 1]
             with --icc --m it is a cluster randomised trial: also prints clusters per arm
  mean       --relative --mu 100 : precision as a fraction of the mean (n = z^2 sd^2 / (e mu)^2)
  mean-test  test one mean against a reference, or paired means (sd = SD of the differences)
             n = (z_alpha + z_beta)^2 sd^2 / delta^2        --sd 9.1 --delta 3
  prop-test  test one proportion against p0
             n = {z_a sqrt(p0 q0) + z_b sqrt(pa qa)}^2 / (pa - p0)^2   --p0 0.26 --pa 0.31
  mcnemar    paired proportions (matched case-control, before-after), Connor 1987
             --p10 0.32 --p01 0.16   (discordant cell proportions)
  two-prop   --or 2 --p2 0.175 derives p1 from an odds ratio (case-control: exposure in
             cases and controls); --null-p2 uses p2 instead of the pooled p under H0
             (Lwanga and Lemeshow 1991 case-control form, equal groups only)
  survival   log-rank, fixed follow-up, Freedman 1982: events and n per group
             --s1 0.25 --s2 0.397  (survival proportions at the end of follow-up) or --s1 --hr
  diagnostic sensitivity and/or specificity with precision d, Buderer 1996
             --sens 0.8 --spec 0.9 --d 0.05 --prev 0.2
  noninf     non-inferiority, one-sided alpha, n per group
             means: --sd 10 --delta 0 --margin 2 ; proportions: --p1 0.4 --p2 0.4 --margin 0.1
             delta (or p1 - p2) is the expected new minus standard, positive = new better
  equiv      equivalence (two one-sided tests), alpha per one-sided test, n per group
             same inputs as noninf; needs |expected difference| < margin
  kappa-like or complex designs: use G*Power, PASS, R pwr/epiR, or a statistician.

Adjustments, any subcommand:
  --deff 2         design effect for cluster sampling
  --icc 0.05 --m 20  design effect 1 + (m - 1) ICC (overrides --deff)
  --N 5000         finite population correction n / (1 + (n - 1) / N)
  --nonresponse 0.1  inflate by 1 / (1 - rate) (divide, never add 10 percent)
  --round-first    round the base n up before the adjustments (common Vietnamese
                   textbook practice, e.g. 385 then 428); default rounds once at the end
Proportions and rates are fractions (0.3, not 30). Invalid input exits with an error.
Output shows each step so it can be written into the protocol.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse
import math
from statistics import NormalDist

Z = NormalDist().inv_cdf


def z_alpha(a):
    return Z(1 - a.alpha) if a.one_sided else Z(1 - a.alpha / 2)


def validate(a, p):
    def need(*names):
        miss = ["--" + x.replace("_", "-") for x in names if getattr(a, x) is None]
        if miss:
            p.error("%s needs %s" % (a.design, ", ".join(miss)))
    def frac(*names):
        for name in names:
            v = getattr(a, name)
            if v is not None and not (0 < v < 1):
                p.error("--%s must be a fraction between 0 and 1 (got %g); write 0.3, not 30" % (name, v))
    def positive(*names):
        for name in names:
            v = getattr(a, name)
            if v is not None and v <= 0:
                p.error("--%s must be positive" % name)
    if not 0 < a.alpha < 1:
        p.error("--alpha must be between 0 and 1")
    if not 0.5 <= a.power < 1:
        p.error("--power must be between 0.5 and 1")
    frac("p", "p1", "p2", "p0", "pa", "p10", "p01", "s1", "s2", "sens", "spec", "prev")
    positive("sd", "mu", "margin", "hr", "or_")
    d = a.design
    if a.relative and d not in ("prop", "mean"):
        p.error("--relative applies to prop and mean only")
    if d == "prop":
        need("p", "d")
        if a.relative:
            if not 0 < a.d < 1:
                p.error("--relative --d is a fraction of p, between 0 and 1")
        elif not 0 < a.d < min(a.p, 1 - a.p, 0.5) + 1e-12:
            p.error("--d must be an absolute precision below p and 1 - p (got d=%g, p=%g); use 0.05 for 5 percentage points" % (a.d, a.p))
    elif d == "mean":
        need("sd", "d")
        if a.d <= 0:
            p.error("--d must be positive")
        if a.relative:
            need("mu")
            if not 0 < a.d < 1:
                p.error("--relative --d is a fraction of the mean, between 0 and 1")
    elif d == "two-prop":
        need("p2")
        if a.or_ is not None:
            if a.p1 is not None:
                p.error("give --p1 or --or, not both")
            a.p1 = a.or_ * a.p2 / (1 + a.p2 * (a.or_ - 1))
        need("p1")
        if a.p1 == a.p2:
            p.error("--p1 and --p2 are equal; no difference to detect")
        if a.null_p2 and (a.ratio != 1 or a.cc):
            p.error("--null-p2 is the equal-groups Lwanga-Lemeshow form; drop --ratio and --cc")
    elif d in ("two-mean", "mean-test"):
        need("sd", "delta")
        if a.delta == 0:
            p.error("--delta must be non-zero")
    elif d == "prop-test":
        need("p0", "pa")
        if a.p0 == a.pa:
            p.error("--p0 and --pa are equal; no difference to detect")
    elif d == "mcnemar":
        need("p10", "p01")
        if a.p10 == a.p01:
            p.error("--p10 and --p01 are equal; no difference to detect")
        if a.p10 + a.p01 > 1:
            p.error("--p10 + --p01 cannot exceed 1")
    elif d == "survival":
        need("s1")
        if (a.s2 is None) == (a.hr is None):
            p.error("survival needs --s2 or --hr (one of them)")
        if a.hr is not None:
            a.s2 = math.exp(math.log(a.s1) / a.hr)
        if a.s1 == a.s2 or a.hr == 1:
            p.error("no difference to detect (hazard ratio 1)")
    elif d == "diagnostic":
        need("d", "prev")
        if a.sens is None and a.spec is None:
            p.error("diagnostic needs --sens, --spec or both")
        if not 0 < a.d < 0.5:
            p.error("--d is the absolute precision of sensitivity or specificity, e.g. 0.05")
    elif d in ("noninf", "equiv"):
        need("margin")
        props = a.p1 is not None or a.p2 is not None
        if props:
            need("p1", "p2")
            diff = a.p1 - a.p2
        else:
            need("sd", "delta")
            diff = a.delta
        if d == "noninf" and diff + a.margin <= 0:
            p.error("expected difference %g is not above -margin %g; non-inferiority cannot be shown" % (diff, a.margin))
        if d == "equiv" and abs(diff) >= a.margin:
            p.error("|expected difference| %g is not below the margin %g; equivalence cannot be shown "
                    "(the expected difference must lie inside the margin)" % (abs(diff), a.margin))
    if a.ratio <= 0:
        p.error("--ratio must be positive")
    if a.deff < 1:
        p.error("--deff must be 1 or more")
    if (a.icc is None) != (a.m is None):
        p.error("--icc and --m must be given together")
    if a.icc is not None and not (0 <= a.icc < 1 and a.m >= 1):
        p.error("--icc must be in [0, 1) and --m (cluster size) at least 1")
    if a.N is not None and a.N < 2:
        p.error("--N must be at least 2")
    if not 0 <= a.nonresponse < 1:
        p.error("--nonresponse must be a fraction in [0, 1); write 0.1, not 10")


def adjust(n, a, steps):
    if a.round_first:
        n = math.ceil(n - 1e-9)
        steps.append("Base n rounded up first = %d" % n)
    deff = a.deff
    if a.icc is not None and a.m is not None:
        deff = 1 + (a.m - 1) * a.icc
        steps.append("Design effect = 1 + (%g - 1) x %g = %.3f" % (a.m, a.icc, deff))
    if deff and deff != 1:
        n = n * deff
        steps.append("x DEFF %.3f = %.2f" % (deff, n))
    if a.N:
        n = n / (1 + (n - 1) / a.N)
        steps.append("Finite population correction (N=%d) = %.2f" % (a.N, n))
    if a.nonresponse:
        n = n / (1 - a.nonresponse)
        steps.append("Inflate for nonresponse %.0f%% = %.2f" % (a.nonresponse * 100, n))
    return n


def two_group_var(a):
    """Variance term and label for noninf / equiv: means or proportions, n2 = ratio x n1."""
    r = a.ratio
    if a.p1 is not None:
        v = a.p1 * (1 - a.p1) + a.p2 * (1 - a.p2) / r
        return v, a.p1 - a.p2, "p1(1-p1) + p2(1-p2)/%g = %.4f" % (r, v)
    v = (1 + 1 / r) * a.sd ** 2
    return v, a.delta, "(1 + 1/%g) x %g^2 = %.4f" % (r, a.sd, v)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("design", choices=["prop", "mean", "two-prop", "two-mean", "mean-test", "prop-test",
                                      "mcnemar", "survival", "diagnostic", "noninf", "equiv"])
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--one-sided", action="store_true")
    p.add_argument("--power", type=float, default=0.8)
    p.add_argument("--p", type=float); p.add_argument("--d", type=float)
    p.add_argument("--relative", action="store_true")
    p.add_argument("--mu", type=float, help="mean, for mean --relative")
    p.add_argument("--sd", type=float); p.add_argument("--delta", type=float)
    p.add_argument("--p1", type=float); p.add_argument("--p2", type=float)
    p.add_argument("--or", dest="or_", type=float, help="odds ratio; with --p2 gives p1 (two-prop)")
    p.add_argument("--null-p2", action="store_true")
    p.add_argument("--p0", type=float); p.add_argument("--pa", type=float)
    p.add_argument("--p10", type=float); p.add_argument("--p01", type=float)
    p.add_argument("--s1", type=float); p.add_argument("--s2", type=float); p.add_argument("--hr", type=float)
    p.add_argument("--sens", type=float); p.add_argument("--spec", type=float); p.add_argument("--prev", type=float)
    p.add_argument("--margin", type=float, help="non-inferiority or equivalence margin, positive")
    p.add_argument("--ratio", type=float, default=1.0, help="n2 / n1")
    p.add_argument("--cc", action="store_true")
    p.add_argument("--deff", type=float, default=1.0)
    p.add_argument("--icc", type=float); p.add_argument("--m", type=float)
    p.add_argument("--N", type=int); p.add_argument("--nonresponse", type=float, default=0.0)
    p.add_argument("--round-first", action="store_true")
    a = p.parse_args()
    validate(a, p)
    one_sided = a.one_sided or a.design in ("noninf", "equiv")
    za = Z(1 - a.alpha) if one_sided else Z(1 - a.alpha / 2)
    zb = Z(a.power)
    steps = ["alpha=%g (%s), z_alpha=%.4f" % (a.alpha, "one-sided" if one_sided else "two-sided", za)]
    groups = None
    extra = []

    if a.design == "prop":
        d = a.d * a.p if a.relative else a.d
        n = za ** 2 * a.p * (1 - a.p) / d ** 2
        steps.append("n = %.4f^2 x %g x %g / %g^2 = %.2f" % (za, a.p, 1 - a.p, d, n))
        n = adjust(n, a, steps)
    elif a.design == "mean":
        d = a.d * a.mu if a.relative else a.d
        if a.relative:
            steps.append("d = %g x %g = %g (relative precision)" % (a.d, a.mu, d))
        n = za ** 2 * a.sd ** 2 / d ** 2
        steps.append("n = %.4f^2 x %g^2 / %g^2 = %.2f" % (za, a.sd, d, n))
        n = adjust(n, a, steps)
    elif a.design == "mean-test":
        n = (za + zb) ** 2 * a.sd ** 2 / a.delta ** 2
        steps.append("power=%g, z_beta=%.4f; n = (%.4f + %.4f)^2 x %g^2 / %g^2 = %.2f"
                     % (a.power, zb, za, zb, a.sd, a.delta, n))
        n = adjust(n, a, steps)
    elif a.design == "prop-test":
        p0, pa = a.p0, a.pa
        n = (za * math.sqrt(p0 * (1 - p0)) + zb * math.sqrt(pa * (1 - pa))) ** 2 / (pa - p0) ** 2
        steps.append("power=%g, z_beta=%.4f; n = {%.4f sqrt(%g x %g) + %.4f sqrt(%g x %g)}^2 / (%g - %g)^2 = %.2f"
                     % (a.power, zb, za, p0, 1 - p0, zb, pa, 1 - pa, pa, p0, n))
        n = adjust(n, a, steps)
    elif a.design == "mcnemar":
        orr = a.p10 / a.p01
        pd = a.p10 + a.p01
        n = (za * (orr + 1) + zb * math.sqrt((orr + 1) ** 2 - (orr - 1) ** 2 * pd)) ** 2 / ((orr - 1) ** 2 * pd)
        steps.append("power=%g, z_beta=%.4f; OR = p10/p01 = %.4f, PD = p10 + p01 = %.4f" % (a.power, zb, orr, pd))
        steps.append("n pairs = {z_a(OR+1) + z_b sqrt((OR+1)^2 - (OR-1)^2 PD)}^2 / ((OR-1)^2 PD) = %.2f" % n)
        n = adjust(n, a, steps)
    elif a.design == "two-prop":
        r = a.ratio
        p1, p2 = a.p1, a.p2
        if a.or_ is not None:
            steps.append("p1 from OR %g and p2 %g: p1 = OR p2 / (1 + p2 (OR - 1)) = %.4f" % (a.or_, p2, p1))
        if a.null_p2:
            pbar = p2
            steps.append("power=%g, z_beta=%.4f, p under H0 = p2 = %.4f (Lwanga-Lemeshow)" % (a.power, zb, pbar))
        else:
            pbar = (p1 + r * p2) / (1 + r)
            steps.append("power=%g, z_beta=%.4f, pooled p=%.4f" % (a.power, zb, pbar))
        num = (za * math.sqrt((1 + 1 / r) * pbar * (1 - pbar)) +
               zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2) / r)) ** 2
        n = num / (p1 - p2) ** 2
        steps.append("n1 (uncorrected) = %.2f" % n)
        if a.cc:
            n = n / 4 * (1 + math.sqrt(1 + 2 * (r + 1) / (n * r * abs(p1 - p2)))) ** 2
            steps.append("n1 with continuity correction = %.2f" % n)
        n = adjust(n, a, steps); groups = r
    elif a.design == "two-mean":
        r = a.ratio
        n = (1 + 1 / r) * (za + zb) ** 2 * a.sd ** 2 / a.delta ** 2
        steps.append("power=%g, z_beta=%.4f; n1 = (1 + 1/%g) x (%.4f + %.4f)^2 x %g^2 / %g^2 = %.2f"
                     % (a.power, zb, r, za, zb, a.sd, a.delta, n))
        n = adjust(n, a, steps); groups = r
    elif a.design == "survival":
        if a.ratio != 1:
            p.error("survival here assumes equal groups; use PASS, R or a statistician for unequal allocation")
        hr = math.log(a.s1) / math.log(a.s2)
        events = (za + zb) ** 2 * (1 + hr) ** 2 / (hr - 1) ** 2
        n = events / (2 - a.s1 - a.s2)
        steps.append("power=%g, z_beta=%.4f; S1=%.4f, S2=%.4f, HR = ln S1 / ln S2 = %.4f" % (a.power, zb, a.s1, a.s2, hr))
        steps.append("events (total) = (z_a + z_b)^2 (1 + HR)^2 / (HR - 1)^2 = %.2f" % events)
        steps.append("n per group = events / (2 - S1 - S2) = %.2f" % n)
        extra.append("Required events = %d" % math.ceil(events - 1e-9))
        n = adjust(n, a, steps); groups = 1
    elif a.design == "diagnostic":
        res = []
        for name, v, share, label in (("sensitivity", a.sens, a.prev, "prevalence"),
                                      ("specificity", a.spec, 1 - a.prev, "1 - prevalence")):
            if v is None:
                continue
            k = za ** 2 * v * (1 - v) / a.d ** 2
            ni = k / share
            steps.append("%s: diseased-or-not needed = %.4f^2 x %g x %g / %g^2 = %.2f; / %s %g = %.2f"
                         % (name, za, v, 1 - v, a.d, k, label, share, ni))
            res.append((ni, name))
        n, which = max(res)
        steps.append("larger requirement (%s) = %.2f" % (which, n))
        n = adjust(n, a, steps)
    else:  # noninf, equiv
        v, diff, label = two_group_var(a)
        if a.design == "noninf":
            zbb = zb
            den = diff + a.margin
            steps.append("power=%g, z_beta=%.4f; variance term %s; (difference + margin) = %g" % (a.power, zbb, label, den))
        else:
            if abs(diff) < 1e-12:
                zbb = Z(1 - (1 - a.power) / 2)
                steps.append("expected difference 0: z_(1-beta/2) = %.4f" % zbb)
            else:
                zbb = zb
                steps.append("expected difference %g: z_beta = %.4f (conservative approximation)" % (diff, zbb))
            den = a.margin - abs(diff)
            steps.append("variance term %s; (margin - |difference|) = %g" % (label, den))
        n = (za + zbb) ** 2 * v / den ** 2
        steps.append("n1 = (%.4f + %.4f)^2 x %.4f / %g^2 = %.2f" % (za, zbb, v, den, n))
        n = adjust(n, a, steps); groups = a.ratio

    for s in steps:
        print(s)
    for s in extra:
        print(s)
    n1 = math.ceil(n - 1e-9)
    if groups is None:
        print("Required n = %d" % n1)
    else:
        n2 = math.ceil(n1 * groups - 1e-9)
        print("Required n1 = %d, n2 = %d, total = %d" % (n1, n2, n1 + n2))
    if a.m is not None and a.icc is not None:
        c1 = math.ceil(n / a.m - 1e-9)
        if groups is None:
            print("Clusters of %g = %d" % (a.m, c1))
        else:
            print("Clusters of %g: arm 1 = %d, arm 2 = %d" % (a.m, c1, math.ceil(n * groups / a.m - 1e-9)))


if __name__ == "__main__":
    main()
