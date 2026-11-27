#!/usr/bin/env python3
"""Check that every borrowed asset in a figure is allowed for the intended use, and write
the credit line.

Usage: asset_manifest.py manifest.json --use USE [--lang vi|en]
USE: poster | slides | thesis-unpublished | thesis-published | journal-cc-by |
     journal-subscription | social | commercial
Manifest format: see svg_place.py. License codes: CC0, PD (public domain, for example
NIH BioArt items), CDC-PD (CDC PHIL or cdc.gov public-domain items, extra CDC conditions), MIT, BSD, CC-BY-3.0, CC-BY-4.0,
CC-BY-SA-4.0, CC-BY-NC-4.0, CC-BY-ND-4.0, CC-BY-NC-ND, SHUTTERSTOCK-STD,
SHUTTERSTOCK-ENH, SHUTTERSTOCK-EDITORIAL, FREEPIK-FREE, FLATICON-FREE, NOUN-CC-BY,
CANVA-FREE, BIORENDER-FREE, UNKNOWN.
Rules are a conservative summary checked on 2026-11-24 (see
references/asset-sourcing-and-composition.md); they are not legal advice. Exit 1 if any
asset is BLOCKED.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, json, sys

OPEN = {"CC0", "PD", "MIT", "BSD", "CC-BY-3.0", "CC-BY-4.0"}
CDC = {"CDC-PD"}
PUBLISHED = {"thesis-published", "journal-cc-by", "journal-subscription"}


def judge(lic, use, modified):
    lic = lic.upper()
    if lic in OPEN:
        return "OK", ""
    if lic in CDC:
        return "OK", ("CDC terms: credit CDC (and photographer), say it is free on the CDC site, add a "
                      "no-endorsement line, no CDC logo, no change to the substance (crop or recolour is fine, "
                      "altering what the image shows is not)")
    if lic.startswith("CC-BY-SA"):
        if use == "journal-cc-by":
            return "CHECK", "share-alike: the whole figure must be CC BY-SA; ask the journal"
        return "OK", "share-alike: release the figure under CC BY-SA"
    if "-ND" in lic:
        return "BLOCKED", "no derivatives: cannot be modified or composited into a new figure"
    if "-NC" in lic:
        if use in ("commercial", "journal-cc-by"):
            return "BLOCKED", "non-commercial licence conflicts with this use"
        return "CHECK", "non-commercial only; many journals reject NC third-party content"
    if lic.startswith("SHUTTERSTOCK"):
        if lic.endswith("EDITORIAL"):
            return "BLOCKED", "editorial-only content: no alteration of context, no commercial or non-editorial use"
        if use == "journal-cc-by":
            return "BLOCKED", "stock licence cannot be sublicensed under CC BY; needs written permission the agency rarely grants"
        if use in PUBLISHED:
            return "CHECK", "allowed within the licence (print cap 500,000 on Standard); confirm the journal accepts stock and credit it"
        return "OK", "keep the licence record; no sensitive use of people (illness depiction)"
    if lic in ("FREEPIK-FREE", "FLATICON-FREE"):
        if use == "journal-cc-by":
            return "BLOCKED", "Freepik/Flaticon content cannot be relicensed under CC BY"
        return "OK", "attribution mandatory on free plan"
    if lic == "NOUN-CC-BY":
        return "OK", "free icon: CC BY 3.0 credit to creator, from the Noun Project"
    if lic == "CANVA-FREE":
        if use == "journal-cc-by":
            return "BLOCKED", "Canva content cannot be relicensed under CC BY"
        return "CHECK", "only inside an original Canva design, never standalone; check the element's own licence"
    if lic == "BIORENDER-FREE":
        if use in PUBLISHED or use == "commercial":
            return "BLOCKED", "BioRender free plan: no publication or commercial use"
        return "OK", "keep watermark; 'Created with BioRender.com'"
    return "BLOCKED", "unknown licence: find the source and licence or drop the asset"


def credit(a, lang):
    if a.get("credit"):
        return a["credit"]
    lic = a["license"].upper()
    if lic in ("CC0", "PD"):
        return None
    verb = ("adapted from" if a.get("modified") else "from") if lang == "en" else ("phỏng theo" if a.get("modified") else "từ")
    names = {"CC-BY-3.0": "CC BY 3.0", "CC-BY-4.0": "CC BY 4.0", "CC-BY-SA-4.0": "CC BY-SA 4.0", "MIT": "MIT",
             "BSD": "BSD", "NOUN-CC-BY": "CC BY 3.0", "FREEPIK-FREE": "Freepik free licence",
             "FLATICON-FREE": "Flaticon free licence"}
    ln = names.get(lic, a["license"])
    return f"{a.get('title','?')} {verb} {a.get('author','?')} ({a.get('source','?')}), {ln}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--use", required=True)
    ap.add_argument("--lang", default="vi")
    x = ap.parse_args()
    m = json.load(open(x.manifest, encoding="utf-8"))
    bad = 0
    for a in m["assets"]:
        v, note = judge(a["license"], x.use, a.get("modified"))
        bad += v == "BLOCKED"
        print(f"{v:8} {a.get('title','?')[:30]:30} {a['license']:18} {note}")
    parts = [c for c in (credit(a, x.lang) for a in m["assets"]) if c]
    pd = [a.get("source", "") for a in m["assets"] if a["license"].upper() in ("CC0", "PD") and not a.get("credit")]
    head = "Hình minh hoạ: " if x.lang == "vi" else "Illustrations: "
    line = head + "; ".join(dict.fromkeys(parts))
    if pd:
        line += ("; biểu tượng CC0/miền công cộng từ " if x.lang == "vi" else "; CC0/public-domain icons from ") + ", ".join(dict.fromkeys(pd))
    if any(a["license"].upper() in CDC for a in m["assets"]):
        line += (". Việc sử dụng hình của CDC không hàm ý CDC, HHS hay Chính phủ Hoa Kỳ xác nhận hay khuyến nghị tài liệu này"
                 if x.lang == "vi" else ". Use of CDC material does not imply endorsement by CDC, HHS or the U.S. Government")
    print("\nCredit line:\n" + line + ".")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
