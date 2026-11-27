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
  kappa-like or complex designs: use G*Power, PASS, R pwr/epiR, or a statistician.

Adjustments, any subcommand:
  --deff 2         design effect for cluster sampling
  --icc 0.05 --m 20  design effect 1 + (m - 1) ICC (overrides --deff)
  --N 5000         finite population correction n / (1 + (n - 1) / N)
  --nonresponse 0.1  inflate by 1 / (1 - rate)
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
        miss = ["--" + x for x in names if getattr(a, x) is None]
        if miss:
            p.error("%s needs %s" % (a.design, ", ".join(miss)))
    def frac(name, lo_open=True):
        v = getattr(a, name)
        if v is not None and not (0 < v < 1):
            p.error("--%s must be a fraction between 0 and 1 (got %g); write 0.3, not 30" % (name, v))
    if not 0 < a.alpha < 1:
        p.error("--alpha must be between 0 and 1")
    if not 0.5 <= a.power < 1:
        p.error("--power must be between 0.5 and 1")
    if a.design == "prop":
        need("p", "d"); frac("p")
        if a.relative:
            if not 0 < a.d < 1:
                p.error("--relative --d is a fraction of p, between 0 and 1")
        elif not 0 < a.d < min(a.p, 1 - a.p, 0.5) + 1e-12:
            p.error("--d must be an absolute precision below p and 1 - p (got d=%g, p=%g); use 0.05 for 5 percentage points" % (a.d, a.p))
    elif a.design == "mean":
        need("sd", "d")
        if a.relative:
            p.error("--relative applies to prop only")
        if a.sd <= 0 or a.d <= 0:
            p.error("--sd and --d must be positive")
    elif a.design == "two-prop":
        need("p1", "p2"); frac("p1"); frac("p2")
        if a.p1 == a.p2:
            p.error("--p1 and --p2 are equal; no difference to detect")
    else:
        need("sd", "delta")
        if a.sd <= 0 or a.delta == 0:
            p.error("--sd must be positive and --delta non-zero")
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


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("design", choices=["prop", "mean", "two-prop", "two-mean"])
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--one-sided", action="store_true")
    p.add_argument("--power", type=float, default=0.8)
    p.add_argument("--p", type=float); p.add_argument("--d", type=float)
    p.add_argument("--relative", action="store_true")
    p.add_argument("--sd", type=float); p.add_argument("--delta", type=float)
    p.add_argument("--p1", type=float); p.add_argument("--p2", type=float)
    p.add_argument("--ratio", type=float, default=1.0, help="n2 / n1")
    p.add_argument("--cc", action="store_true")
    p.add_argument("--deff", type=float, default=1.0)
    p.add_argument("--icc", type=float); p.add_argument("--m", type=float)
    p.add_argument("--N", type=int); p.add_argument("--nonresponse", type=float, default=0.0)
    p.add_argument("--round-first", action="store_true")
    a = p.parse_args()
    validate(a, p)
    za = z_alpha(a)
    zb = Z(a.power)
    steps = ["alpha=%g (%s), z_alpha=%.4f" % (a.alpha, "one-sided" if a.one_sided else "two-sided", za)]

    if a.design == "prop":
        d = a.d * a.p if a.relative else a.d
        n = za ** 2 * a.p * (1 - a.p) / d ** 2
        steps.append("n = %.4f^2 x %g x %g / %g^2 = %.2f" % (za, a.p, 1 - a.p, d, n))
        n = adjust(n, a, steps); groups = None
    elif a.design == "mean":
        n = za ** 2 * a.sd ** 2 / a.d ** 2
        steps.append("n = %.4f^2 x %g^2 / %g^2 = %.2f" % (za, a.sd, a.d, n))
        n = adjust(n, a, steps); groups = None
    elif a.design == "two-prop":
        r = a.ratio
        p1, p2 = a.p1, a.p2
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
    else:
        r = a.ratio
        n = (1 + 1 / r) * (za + zb) ** 2 * a.sd ** 2 / a.delta ** 2
        steps.append("power=%g, z_beta=%.4f; n1 = (1 + 1/%g) x (%.4f + %.4f)^2 x %g^2 / %g^2 = %.2f"
                     % (a.power, zb, r, za, zb, a.sd, a.delta, n))
        n = adjust(n, a, steps); groups = r

    for s in steps:
        print(s)
    n1 = math.ceil(n - 1e-9)
    if groups is None:
        print("Required n = %d" % n1)
    else:
        n2 = math.ceil(n1 * groups - 1e-9)
        print("Required n1 = %d, n2 = %d, total = %d" % (n1, n2, n1 + n2))


if __name__ == "__main__":
    main()
