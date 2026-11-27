#!/usr/bin/env python3
"""Plan against a CWA 18398 AI role archetype mapped to SFIA 9.

Usage:
  role_plan.py --list                      list the 37 roles with group and level range
  role_plan.py "AI Risk Manager"           core and supporting skills, levels, plugin skills
  role_plan.py "AI Risk Manager" --level 6 cap targets at the level you aim for
  role_plan.py "AI Risk Manager" --evidence evidence-log.csv
        add verified evidence count per skill at the target level (columns: sfia_code,
        level_claimed, status) and mark each skill met / emerging / no evidence.
Data: ../references/cwa18398-ai-roles.json (codes and level numbers only; read
descriptions on the SFIA site, never copy them).
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "references", "cwa18398-ai-roles.json")


def load():
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def evidence(path):
    ev = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            code = (row.get("sfia_code") or "").strip().upper()
            try:
                lvl = int(row.get("level_claimed") or 0)
            except ValueError:
                continue
            st = (row.get("status") or "").strip().lower()
            ver = (row.get("verifier_name") or "").strip()
            # same rule as evidence_summary.py: "verified" needs a named verifier
            ok = st == "verified" and ver and ver.upper() not in ("[TBD]", "TBD", "-")
            d = ev.setdefault(code, {})
            d.setdefault(lvl, {"verified": 0, "draft": 0})
            d[lvl]["verified" if ok else "draft"] += 1
    return ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("role", nargs="?")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--level", type=int, help="your target level (default: role top level)")
    ap.add_argument("--evidence")
    a = ap.parse_args()
    d = load()
    roles, skills = d["roles"], d["skills"]
    if a.list or not a.role:
        for r, v in roles.items():
            print(f"{v['group']:<30} {r:<42} L{v['levels'][0]}-{v['levels'][1]}")
        return
    match = [r for r in roles if r.lower() == a.role.lower()] or [r for r in roles if a.role.lower() in r.lower()]
    if len(match) != 1:
        sys.exit(f"Role not found or ambiguous: {a.role}. Matches: {match}. Use --list.")
    r = match[0]
    v = roles[r]
    top = a.level or v["levels"][1]
    if not v["levels"][0] <= top <= v["levels"][1]:
        print(f"Note: L{top} is outside this archetype's range L{v['levels'][0]}-{v['levels'][1]}.")
    ev = evidence(a.evidence) if a.evidence else None
    print(f"{r} ({v['group']}), archetype range L{v['levels'][0]}-{v['levels'][1]}, planning for L{top}")
    print("Source:", d["source"])
    for kind in ("core", "support"):
        print(f"\n{kind.upper()}")
        print(f"{'code':<5} {'skill':<44} {'defined':<8} {'target':<6} plugin skill" + ("  evidence@target" if ev else ""))
        for c in v[kind]:
            s = skills[c]
            lv = s["sfia9_levels"]
            t = max([x for x in lv if x <= top] or [min(lv)])
            line = f"{c:<5} {s['name'][:44]:<44} {lv[0]}-{lv[-1]:<6} L{t:<5} {s['plugin_skills'][0]}"
            if ev is not None:
                e = ev.get(c, {}).get(t, {"verified": 0, "draft": 0})
                tot = e["verified"] + e["draft"]
                status = "met" if tot >= 2 and e["verified"] >= 1 else ("emerging" if tot else "no evidence")
                line += f"  {e['verified']}v/{e['draft']}d {status}"
            print(line)
    print("\nRead each level at", d["skill_url"].replace("{code}", "<CODE>"), "and paraphrase; do not copy.")


if __name__ == "__main__":
    main()
