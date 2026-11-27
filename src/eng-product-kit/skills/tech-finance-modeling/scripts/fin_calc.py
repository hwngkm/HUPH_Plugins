#!/usr/bin/env python3
"""Small, dependency-free financial calculator for tech projects.

Subcommands
  model <model.json>   yearly cash flows, NPV, IRR, payback, discounted payback,
                       one-at-a-time sensitivity of NPV to each line (+/- swing)
  llm                  monthly LLM API cost from tokens and per-million prices
  breakeven            units per period to cover fixed cost

model.json
{
  "currency": "VND",
  "discount_rate": 0.10,          # annual, decimal; state its source
  "years": 5,                     # periods after year 0
  "initial_investment": 500000000,# year-0 outflow (positive number)
  "lines": [
    {"name": "Subscriptions", "type": "revenue", "base": 300000000, "growth": 0.25},
    {"name": "Cloud and LLM", "type": "cost", "base": 80000000, "growth": 0.15},
    {"name": "Staff", "type": "cost", "base": 400000000, "growth": 0.08,
     "start_year": 1}
  ],
  "swing": 0.2                    # sensitivity +/- 20 % on each line's base
}
"base" is the value in start_year (default 1); later years grow by "growth".
Every input should carry a source in the user's sheet; this script only computes.

Examples
  python3 fin_calc.py model model.json
  python3 fin_calc.py llm --requests 30000 --in-tokens 1200 --out-tokens 300 \
      --price-in 0.30 --price-out 2.50 --cached-share 0.5 --price-cached 0.03
  python3 fin_calc.py breakeven --fixed 120000000 --price 99000 --unit-cost 21000
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse
import json
import sys


def npv(rate, flows):
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(flows))


def irr(flows, lo=-0.99, hi=10.0, tol=1e-7):
    f_lo, f_hi = npv(lo, flows), npv(hi, flows)
    if f_lo * f_hi > 0:
        return None
    for _ in range(300):
        mid = (lo + hi) / 2
        f_mid = npv(mid, flows)
        if abs(f_mid) < tol:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2


def payback(flows, rate=None):
    cum = 0.0
    for t, cf in enumerate(flows):
        v = cf if rate is None else cf / (1 + rate) ** t
        prev = cum
        cum += v
        if t > 0 and cum >= 0 > prev:
            return t - 1 + (-prev / v if v else 0)
    return None


def build_flows(m, override=None):
    years = int(m["years"])
    flows = [-float(m.get("initial_investment", 0))] + [0.0] * years
    rows = {}
    for ln in m["lines"]:
        base = float(ln["base"])
        if override and override[0] == ln["name"]:
            base *= override[1]
        g = float(ln.get("growth", 0))
        start = int(ln.get("start_year", 1))
        sign = 1 if ln["type"] == "revenue" else -1
        vals = [0.0] * (years + 1)
        for y in range(start, years + 1):
            vals[y] = base * (1 + g) ** (y - start)
            flows[y] += sign * vals[y]
        rows[ln["name"]] = (ln["type"], vals)
    return flows, rows


def fmt(x):
    return "{:,.0f}".format(x)


def cmd_model(a):
    m = json.load(open(a.file, encoding="utf-8"))
    r = float(m["discount_rate"])
    flows, rows = build_flows(m)
    cur = m.get("currency", "")
    years = int(m["years"])
    print("Year\t" + "\t".join(str(y) for y in range(years + 1)))
    for name, (typ, vals) in rows.items():
        print("%s (%s)\t%s" % (name, typ, "\t".join(fmt(v) for v in vals)))
    print("Net cash flow\t" + "\t".join(fmt(v) for v in flows))
    v_npv = npv(r, flows)
    v_irr = irr(flows)
    pb = payback(flows)
    dpb = payback(flows, r)
    print()
    print("NPV @ %.2f%%: %s %s" % (r * 100, fmt(v_npv), cur))
    print("IRR: %s" % ("%.2f%%" % (v_irr * 100) if v_irr is not None else "n/a (no sign change)"))
    print("Payback: %s" % ("%.2f years" % pb if pb is not None else "not within horizon"))
    print("Discounted payback: %s" % ("%.2f years" % dpb if dpb is not None else "not within horizon"))
    swing = float(m.get("swing", 0.2))
    print()
    print("Sensitivity of NPV, each line base +/- %d%% (others fixed):" % round(swing * 100))
    res = []
    for ln in m["lines"]:
        lo = npv(r, build_flows(m, (ln["name"], 1 - swing))[0])
        hi = npv(r, build_flows(m, (ln["name"], 1 + swing))[0])
        res.append((abs(hi - lo), ln["name"], lo, hi))
    for _, name, lo, hi in sorted(res, reverse=True):
        print("  %s\tNPV at base -%d%%: %s\tat base +%d%%: %s" % (name, round(swing * 100), fmt(lo), round(swing * 100), fmt(hi)))
    if a.json:
        print(json.dumps({"flows": flows, "npv": v_npv, "irr": v_irr,
                          "payback": pb, "discounted_payback": dpb}))


def cmd_llm(a):
    cached = max(0.0, min(1.0, a.cached_share))
    p_cached = a.price_cached if a.price_cached is not None else a.price_in
    in_cost = a.requests * a.in_tokens * ((1 - cached) * a.price_in + cached * p_cached) / 1e6
    out_cost = a.requests * a.out_tokens * a.price_out / 1e6
    total = in_cost + out_cost
    print("Input cost:  %.2f" % in_cost)
    print("Output cost: %.2f" % out_cost)
    print("Total per period: %.2f (same currency as prices)" % total)
    if a.requests:
        print("Per request: %.6f" % (total / a.requests))
    if a.fx:
        print("Total in local currency at fx %.4f: %s" % (a.fx, fmt(total * a.fx)))


def cmd_breakeven(a):
    margin = a.price - a.unit_cost
    if margin <= 0:
        print("No break-even: price does not exceed unit cost.")
        return 1
    units = a.fixed / margin
    print("Contribution margin per unit: %s" % fmt(margin))
    print("Break-even units per period: %.1f" % units)
    print("Break-even revenue per period: %s" % fmt(units * a.price))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("model"); s.add_argument("file"); s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_model)
    s = sub.add_parser("llm")
    s.add_argument("--requests", type=float, required=True)
    s.add_argument("--in-tokens", type=float, required=True)
    s.add_argument("--out-tokens", type=float, required=True)
    s.add_argument("--price-in", type=float, required=True, help="per 1M input tokens")
    s.add_argument("--price-out", type=float, required=True, help="per 1M output tokens")
    s.add_argument("--cached-share", type=float, default=0.0)
    s.add_argument("--price-cached", type=float, default=None)
    s.add_argument("--fx", type=float, default=None, help="local currency per 1 unit of price currency")
    s.set_defaults(fn=cmd_llm)
    s = sub.add_parser("breakeven")
    s.add_argument("--fixed", type=float, required=True)
    s.add_argument("--price", type=float, required=True)
    s.add_argument("--unit-cost", type=float, required=True)
    s.set_defaults(fn=cmd_breakeven)
    a = p.parse_args()
    return a.fn(a) or 0


if __name__ == "__main__":
    sys.exit(main())
