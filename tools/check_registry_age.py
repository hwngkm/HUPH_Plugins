#!/usr/bin/env python3
"""List law registry rows not re-checked for more than N days (default 90).

A row's date is the latest "checked", "rechecked" or "verified" date (dd/mm/yyyy) in that row; a row
without one takes the date in the file heading "(as of dd/mm/yyyy)". Reminds only: exit 0 unless
--strict. Re-check a listed row on an official source (vn-legal-policy-research) and write
"checked dd/mm/yyyy" in its Notes cell.
"""
import argparse, datetime, pathlib, re, sys

REPO = pathlib.Path(__file__).resolve().parent.parent
DEFAULT = REPO / "src/vn-research-design-kit/skills/vn-legal-policy-research/references/vn-law-registry.md"
DATE = r"(\d{1,2})/(\d{1,2})/(\d{4})"
MARK = re.compile(r"(?:re)?checked[^|]{0,60}?" + DATE + r"|verified[^|]{0,60}?" + DATE, re.I)


def to_date(d, m, y):
    return datetime.date(int(y), int(m), int(d))


def stale_rows(text, today, days):
    head = re.search(r"as of " + DATE, text)
    base = to_date(*head.groups()) if head else None
    out = []
    for line in text.splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Document"):
            continue
        dates = [to_date(*[g for g in mt.groups() if g]) for mt in MARK.finditer(line)]
        when = max(dates) if dates else base
        name = line.split("|")[1].strip()
        if when is None or (today - when).days > days:
            out.append((name, when))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("registry", nargs="?", default=str(DEFAULT))
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--today", help="dd/mm/yyyy, default today")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any row is stale")
    a = ap.parse_args()
    today = to_date(*re.fullmatch(DATE, a.today).groups()) if a.today else datetime.date.today()
    rows = stale_rows(pathlib.Path(a.registry).read_text(encoding="utf-8"), today, a.days)
    if not rows:
        print("clean")
        return 0
    print(f"{len(rows)} registry rows not re-checked in {a.days} days:")
    for name, when in rows:
        print(f"  {name}: last {when.strftime('%d/%m/%Y') if when else 'no date'}")
    return 1 if a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
