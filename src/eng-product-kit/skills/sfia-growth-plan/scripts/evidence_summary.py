#!/usr/bin/env python3
"""Summarise an SFIA evidence log CSV.

Usage: python3 evidence_summary.py evidence-log.csv [--json]

Per (sfia_code, level_claimed): total items, verified items, and a status
"met" (>=2 items and >=1 verified), "emerging" (otherwise >=1 item).
Also lists rows that claim "verified" without a verifier, and rows whose
result_metric is empty or [TBD], duplicate ids, and levels outside 1 to 7.
Exit 0 when the log has no problems, 1 when it lists any.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import csv
import json
import sys
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
for _f in sys.argv[1:2]:
    if not _f.startswith("-") and not __import__("os").path.exists(_f): sys.exit(f"File not found: {_f}")
from collections import defaultdict

REQUIRED = ["id", "sfia_code", "level_claimed", "work_done", "my_role",
            "result_metric", "verifier_name", "status"]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    path = argv[1]
    as_json = "--json" in argv
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("empty log")
        return 1
    missing = [c for c in REQUIRED if c not in rows[0]]
    if missing:
        print("missing columns: " + ", ".join(missing))
        return 1

    def blank(v):
        v = (v or "").strip()
        return v == "" or v.upper() in ("[TBD]", "TBD", "-")  # same rule as role_plan.py

    groups = defaultdict(lambda: {"items": 0, "verified": 0, "ids": []})
    problems = []
    seen = set()
    for r in rows:
        rid = r["id"].strip()
        if rid in seen:
            problems.append(rid + ": duplicate id")
        seen.add(rid)
        lvl = r["level_claimed"].strip()
        if lvl not in {"1", "2", "3", "4", "5", "6", "7"}:
            problems.append(rid + ": level_claimed must be 1 to 7 (SFIA levels), got " + repr(lvl))
        key = (r["sfia_code"].strip().upper(), r["level_claimed"].strip())
        g = groups[key]
        g["items"] += 1
        g["ids"].append(r["id"])
        status = r["status"].strip().lower()
        if status == "verified":
            if blank(r["verifier_name"]):
                problems.append(r["id"] + ": verified but no verifier")
            else:
                g["verified"] += 1
        if blank(r["result_metric"]):
            problems.append(r["id"] + ": result_metric missing or [TBD]")
        if blank(r["my_role"]):
            problems.append(r["id"] + ": my_role missing")

    out = []
    for (code, lvl), g in sorted(groups.items()):
        state = "met" if g["items"] >= 2 and g["verified"] >= 1 else "emerging"
        out.append({"sfia_code": code, "level": lvl, "items": g["items"],
                    "verified": g["verified"], "state": state, "ids": g["ids"]})

    if as_json:
        print(json.dumps({"summary": out, "problems": problems},
                         ensure_ascii=False, indent=1))
    else:
        print("code\tlevel\titems\tverified\tstate\tids")
        for o in out:
            print("%s\t%s\t%d\t%d\t%s\t%s" % (o["sfia_code"], o["level"], o["items"],
                                            o["verified"], o["state"], " ".join(o["ids"])))
        if problems:
            print("\nproblems:")
            for p in problems:
                print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
