#!/usr/bin/env python3
"""Check a three-pass reading record of one paper before writing the appraisal.

Usage:
  python3 reading_ledger.py ledger.json [--pages N] [--md out.md]

ledger.json (write each pass when it ends; findings last):
{
  "purpose": "journal club | review | reuse method | replicate | data extraction",
  "pass1": {"category": "...", "context": "...", "correctness": "...", "contributions": "...", "clarity": "...",
            "scope_match": "title, abstract and conclusion claim the same scope? say where they differ",
            "verdict": "what it shows and does not show", "worth_more_time": true},
  "pass2": {"pages_read": [1, 2, 3],
            "claims": [{"id": "c1", "claim": "...", "where": "p4 Table 2", "evidence": "...",
                        "supports": "yes|partly|no|unclear", "limits": "...", "would_settle": "...",
                        "decision": "finding:f1 | skip: reason"}],
            "figures": [{"id": "Fig 1", "viewed": true, "shows": "what the image shows, not the caption",
                         "supports_text": "yes|partly|no"},
                        {"id": "Fig 3", "viewed": false, "unavailable_reason": "..."}],
            "numbers_checked": "which totals, denominators, units were recomputed"},
  "pass3": {"missing_controls": [], "alternatives": [], "overclaims": [], "would_change_conclusion": "..."},
  "findings": [{"id": "f1", "type": "concern|error|gap|strength|question", "priority": "high|normal",
                "where": "p5 para 2", "note": "what, why it matters, what would settle it"}]
}

Checks: every pass recorded; every page read when --pages is given; every figure viewed or declared
unavailable with a reason; every claim has a source location, a support judgement and a decision; claims
judged partly, no or unclear lead to a finding or a stated limit; every high-priority finding is backed by a
claim; findings name a location and are not vague. It checks that the record is complete and consistent;
it cannot prove the paper was understood. Exit 1 on errors.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse
import json
import re
import sys

SUPPORTS = {"yes", "partly", "no", "unclear"}
TYPES = {"concern", "error", "gap", "strength", "question"}
VAGUE = re.compile(r"^\W*(more research (is )?needed|further (study|research) (is )?needed|interesting|unclear|"
                   r"needs? more work|important|good point|see above)\W*$", re.I)


def words(v):
    return len(" ".join(str(v or "").split()).split())


def check(L, pages=None):
    err, warn = [], []
    p1, p2, p3 = L.get("pass1") or {}, L.get("pass2") or {}, L.get("pass3") or {}
    if words(L.get("purpose")) < 1:
        err.append("purpose missing: say why the paper is read (it decides when to stop)")
    for f in ("category", "contributions", "scope_match", "verdict"):
        if words(p1.get(f)) < 2:
            err.append(f"pass1.{f} missing or too thin")
    if "worth_more_time" not in p1:
        err.append("pass1.worth_more_time (true/false) missing")
    if p1.get("worth_more_time") is False and not L.get("findings"):
        warn.append("pass 1 said not worth more time; the record stops there, which is fine if the purpose is met")
        return err, warn
    read = set(p2.get("pages_read") or [])
    if pages:
        miss = [p for p in range(1, pages + 1) if p not in read]
        if miss:
            err.append(f"pages not read in pass 2: {miss[:20]}{' ...' if len(miss) > 20 else ''}")
    claims = p2.get("claims") or []
    if not claims:
        err.append("pass2.claims is empty: log each major claim next to its evidence")
    linked = set()
    for i, c in enumerate(claims):
        t = f"claim {c.get('id') or i + 1}"
        for f in ("claim", "where", "evidence", "decision"):
            if words(c.get(f)) < 1:
                err.append(f"{t}: {f} missing")
        if c.get("supports") not in SUPPORTS:
            err.append(f"{t}: supports must be one of {sorted(SUPPORTS)}")
        d = str(c.get("decision") or "").strip()
        m = re.match(r"finding:\s*([\w\-, ]+)$", d, re.I)
        if m:
            linked |= {k.strip() for k in m.group(1).split(",") if k.strip()}
        elif d.lower().startswith("skip"):
            if words(d) < 3:
                err.append(f"{t}: say why it is skipped")
            if c.get("supports") in ("partly", "no", "unclear") and words(c.get("limits")) < 2:
                warn.append(f"{t}: evidence is {c.get('supports')} but no finding and no limit recorded")
        else:
            err.append(f"{t}: decision must be 'finding:<id>' or 'skip: <reason>'")
    figs = p2.get("figures")
    if figs is None:
        err.append("pass2.figures missing: list every figure and table image, viewed or unavailable")
    for g in figs or []:
        t = f"figure {g.get('id') or '?'}"
        if g.get("viewed") is True:
            if words(g.get("shows")) < 3:
                err.append(f"{t}: say what the image shows (axes, groups, trend), not the caption")
            if g.get("supports_text") not in ("yes", "partly", "no"):
                err.append(f"{t}: supports_text must be yes, partly or no")
        elif words(g.get("unavailable_reason")) < 2:
            err.append(f"{t}: not viewed and no reason given; open the image or declare it unavailable")
    if words(p2.get("numbers_checked")) < 2:
        warn.append("pass2.numbers_checked empty: recompute at least totals, denominators and units")
    if not any(p3.get(k) for k in ("missing_controls", "alternatives", "overclaims")) and words(p3.get("would_change_conclusion")) < 2:
        err.append("pass3 empty: list missing controls, alternative explanations or overclaims, or say none were found and why")
    ids = set()
    for f in L.get("findings") or []:
        t = f"finding {f.get('id') or '?'}"
        ids.add(f.get("id"))
        if f.get("type") not in TYPES:
            err.append(f"{t}: type must be one of {sorted(TYPES)}")
        if words(f.get("where")) < 1:
            err.append(f"{t}: where missing (page, section, table or figure)")
        if VAGUE.match(str(f.get("note") or "")) or words(f.get("note")) < 8:
            err.append(f"{t}: note too vague; say what, why it matters, what would settle it")
        if f.get("priority") == "high" and f.get("id") not in linked:
            err.append(f"{t}: high priority but no claim in pass 2 leads to it")
    for k in linked - ids:
        err.append(f"claim decision points to finding {k!r}, which does not exist")
    return err, warn


def to_md(L):
    out = ["| Claim | Where | Evidence | Supports | Decision |", "|---|---|---|---|---|"]
    for c in (L.get("pass2") or {}).get("claims") or []:
        out.append("| " + " | ".join(str(c.get(k, "")).replace("|", "/") for k in ("claim", "where", "evidence", "supports", "decision")) + " |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger")
    ap.add_argument("--pages", type=int, help="page count of the paper, to check coverage")
    ap.add_argument("--md", help="write the claim ledger as a markdown table")
    a = ap.parse_args()
    try:
        L = json.load(open(a.ledger, encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {a.ledger}: {e}")
    err, warn = check(L, a.pages)
    for w in warn:
        print("WARN  " + w)
    for e in err:
        print("ERROR " + e)
    if a.md:
        open(a.md, "w", encoding="utf-8").write(to_md(L))
    print("RESULT: " + ("OK" if not err else f"{len(err)} error(s)"))
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
