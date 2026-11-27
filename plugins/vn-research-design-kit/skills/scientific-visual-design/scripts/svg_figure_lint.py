#!/usr/bin/env python3
"""Lint a self-drawn SVG scientific figure before delivery.

Usage: svg_figure_lint.py figure.svg [--palette tokens.json] [--min-font 15]
Checks (rubric items 5 to 8 in references/figure-quality-rubric.md):
  - <title> and <desc> present (accessibility)
  - smallest font size and number of distinct font sizes (hierarchy, max 4 body sizes + title)
  - colours used vs the palette (default: house palette tokens) and count of distinct colours
  - text contrast of each fill against white, warns under 4.5:1
  - AI-typical glyphs in text (em/en dash, arrows, middle dot, ellipsis)
  - genus/species names from a short list not set in italic
  - a source line ("Nguồn" or "Source") present
  - text likely running past the canvas (rough width estimate)
  - a Vietnam map (id="vn-map") names both Quần đảo Hoàng Sa and Quần đảo Trường Sa
  - background motifs (id="bg-motif") stay at opacity 0.12 or lower
Exit 1 when any ERROR is found.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, json, re, sys
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/2000/svg}"
KIM = {"#ffffff", "#f2f7fb", "#dcebf6", "#0e6ba8", "#0b2e4f", "#1c2733", "#5a6b7b", "#d5e1ec", "#a8510d", "#9cc3e4", "#4f93c9"}
GENERA = ["Aedes", "Anopheles", "Culex", "Plasmodium", "Escherichia", "Staphylococcus", "Mycobacterium",
          "Streptococcus", "Salmonella", "Wolbachia", "Homo sapiens", "Mus musculus"]
GLYPHS = {"\u2014": "em dash", "\u2013": "en dash", "\u2192": "arrow", "\u2190": "arrow", "\u00b7": "middle dot",
          "\u2026": "ellipsis", "\u2022": "bullet"}


def lum(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def inherited(el, parents, attr):
    while el is not None:
        v = el.get(attr)
        if v:
            return v
        el = parents.get(el)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--palette", help="tokens.json with color.tokens[].value")
    ap.add_argument("--min-font", type=float, default=15)
    a = ap.parse_args()
    pal = KIM
    if a.palette:
        d = json.load(open(a.palette, encoding="utf-8"))
        pal = {t["value"].lower() for t in d["color"]["tokens"]}
    raw = open(a.svg, encoding="utf-8").read()
    root = ET.fromstring(raw)
    parents = {c: p for p in root.iter() for c in p}
    vb = [float(x) for x in (root.get("viewBox") or "0 0 0 0").split()]
    W = vb[2] or float(root.get("width", "0").rstrip("px") or 0)
    errs, warns = [], []

    if root.find(NS + "title") is None:
        errs.append("missing <title>")
    if root.find(NS + "desc") is None:
        warns.append("missing <desc> (alt text)")

    nested = set()
    for sv in root.iter(NS + "svg"):
        if sv is not root:
            nested.update(sv.iter())
    def col_of(el):
        out = re.findall(r"#[0-9a-fA-F]{6}\b", el.text or "") if el.tag == NS + "style" else []
        for k, v in el.attrib.items():
            out += re.findall(r"#[0-9a-fA-F]{6}\b", v)
        return [c.lower() for c in out]
    colours = set(c for el in root.iter() if el not in nested for c in col_of(el))
    asset_cols = set(c for el in nested for c in col_of(el))
    if asset_cols - pal:
        warns.append(f"placed assets keep {len(asset_cols - pal)} own colours (fine for realistic organisms; recolour icons)")
    off = sorted(colours - pal)
    if off:
        warns.append(f"colours outside palette: {', '.join(off)}")
    if len(colours) > 9:
        warns.append(f"{len(colours)} distinct colours; aim for 6 or fewer plus neutrals")

    def scale_of(el):
        # rendered scale of text inside nested <svg> assets (width / viewBox width)
        k = 1.0
        while el is not None:
            if el.tag == NS + "svg" and el is not root and el.get("viewBox") and el.get("width"):
                try:
                    vb = [float(v) for v in el.get("viewBox").split()]
                    sx = float(el.get("width").rstrip("px")) / vb[2]
                    sy = float((el.get("height") or "0").rstrip("px") or 0) / vb[3] if el.get("height") else sx
                    k *= min(sx, sy)  # preserveAspectRatio meet
                except (ValueError, ZeroDivisionError):
                    pass
            el = parents.get(el)
        return k

    sizes, texts = set(), []
    for t in root.iter(NS + "text"):
        s = "".join(t.itertext()).strip()
        if not s:
            continue
        fs = round(float(inherited(t, parents, "font-size") or 16) * scale_of(t), 1)
        sizes.add(fs)
        fill = (inherited(t, parents, "fill") or "#000000").lower()
        texts.append((s, fs, fill, t))
        if fs < a.min_font:
            errs.append(f"font {fs:g}px below {a.min_font:g}px: '{s[:40]}'")
        if re.fullmatch(r"#[0-9a-f]{6}", fill) and fill not in ("#ffffff",):
            c = contrast(fill, "#ffffff")
            if c < 4.5 and fs < 24:
                warns.append(f"contrast {c:.2f}:1 on white for '{s[:30]}' ({fill}); check its actual background")
        for g, name in GLYPHS.items():
            if g in s:
                errs.append(f"AI glyph ({name}) in '{s[:40]}'")
        if t in nested:
            continue
        x = float(t.get("x", "0") or 0)
        anchor = inherited(t, parents, "text-anchor") or "start"
        est = len(s) * fs * 0.52
        right = x + est if anchor == "start" else (x + est / 2 if anchor == "middle" else x)
        if W and right > W + 2:
            warns.append(f"text may run past canvas (est. right edge {right:.0f} > {W:.0f}): '{s[:40]}'")
    body = sorted(sizes)
    if len(body) > 6:
        warns.append(f"{len(body)} font sizes {body}; aim for 4 to 5")

    alltext = " ".join(s for s, *_ in texts)
    for g in GENERA:
        if g in alltext:
            italic_ok = any(g in "".join(el.itertext()) and (inherited(el, parents, "font-style") == "italic")
                            for el in root.iter() if el.tag in (NS + "text", NS + "tspan"))
            if not italic_ok:
                errs.append(f"'{g}' not set in italic")
    if not re.search(r"Nguồn|Source|Created with BioRender", alltext):
        errs.append("no source line")

    # Vietnam map: both archipelagos must be named (Nghị định 18/2020/NĐ-CP as amended, Điều 11)
    ids = {el.get("id") for el in root.iter() if el.get("id")}
    if any(re.search(r"(^|-)vn-map$", i) for i in ids):
        for name in ("Quần đảo Hoàng Sa", "Quần đảo Trường Sa"):
            if name not in alltext:
                errs.append(f"Vietnam map without the label '{name}'")
        if not re.search(r"01/7/2025|34 đơn vị|63 tỉnh|vintage|năm dữ liệu", alltext):
            warns.append("Vietnam map: state the boundary vintage (34 units from 01/7/2025 or older 63-unit map)")
    # background motif must stay subtle
    for el in root.iter():
        if re.search(r"(^|-)bg-motif$", el.get("id") or ""):
            op = el.get("opacity")
            m = re.search(r"opacity:\s*([0-9.]+)", el.get("style") or "")
            op = float(op if op else (m.group(1) if m else 1))
            if op > 0.12:
                errs.append(f"bg-motif opacity {op:g} above 0.12; it competes with content")
            elif op > 0.10:
                warns.append(f"bg-motif opacity {op:g}; 0.04 to 0.10 is the safe range")

    for e in errs:
        print("ERROR ", e)
    for w in warns:
        print("WARN  ", w)
    print(f"fonts {body} | colours {len(colours)} | texts {len(texts)} | errors {len(errs)} | warnings {len(warns)}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
