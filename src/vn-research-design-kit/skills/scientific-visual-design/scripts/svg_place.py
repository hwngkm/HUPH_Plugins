#!/usr/bin/env python3
"""Compose a figure from licensed SVG assets placed into slots of a layout SVG.

Usage:
  svg_place.py layout.svg manifest.json out.svg

Layout: draw the figure as usual (text, arrows, panels) and mark where each asset goes
with a placeholder rectangle: <rect id="slot-mosquito" x=".." y=".." width=".." height=".."/>.
Manifest (JSON):
  {"assets": [{"slot": "slot-mosquito", "file": "assets/fever_mosquito.svg",
               "recolor": null | "#0e6ba8" | {"#aaaaaa": "#0e6ba8"},
               "title": "fever_mosquito", "author": "DBCLS", "source": "https://bioicons.com",
               "license": "CC-BY-4.0", "modified": false}]}
  recolor: null keeps original colours; a hex string turns every non-white, non-none fill
  and stroke (and currentColor) into that colour; a dict maps colours one to one.
Each asset is inlined as a nested <svg> fitted to the slot (aspect ratio kept, centred),
ids are prefixed so assets cannot clash, and the placeholder rect is removed.
Then run asset_manifest.py for licence checks and the credit line, and svg_figure_lint.py.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import json, os, re, sys
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)
COLOR = re.compile(r"#[0-9a-fA-F]{3,6}\b|rgb\([^)]*\)|currentColor")
KEEP = {"none", "#fff", "#ffffff", "white", "transparent"}


def recolor_value(v, rule):
    if rule is None or v is None:
        return v
    if isinstance(rule, str) and v.strip().startswith("url("):
        return rule  # flatten gradients and patterns to the flat colour
    if isinstance(rule, str) and "url(" in v:
        v = re.sub(r"url\(#[^)]+\)", rule, v)
    def rep(m):
        c = m.group(0)
        if isinstance(rule, dict):
            return rule.get(c.lower(), rule.get(c, c))
        return c if c.lower() in KEEP else rule
    return COLOR.sub(rep, v)


def prefix_ids(root, pre):
    ids = {}
    for el in root.iter():
        i = el.get("id")
        if i:
            ids[i] = pre + i
            el.set("id", pre + i)
    if not ids:
        return
    pat = re.compile(r"url\(#([^)]+)\)")
    for el in root.iter():
        for k, v in list(el.attrib.items()):
            if "url(#" in v:
                el.set(k, pat.sub(lambda m: "url(#%s)" % ids.get(m.group(1), m.group(1)), v))
            if k in ("href", "{%s}href" % XLINK) and v.startswith("#"):
                el.set(k, "#" + ids.get(v[1:], v[1:]))
        if el.tag == "{%s}style" % SVG and el.text:
            el.text = re.sub(r"#([A-Za-z][\w-]*)", lambda m: "#" + ids.get(m.group(1), m.group(1)), el.text)


def load_asset(path, rule, pre):
    tree = ET.parse(path)
    src = tree.getroot()
    vb = src.get("viewBox")
    if not vb:
        w = float(re.sub(r"[^\d.]", "", src.get("width", "100")))
        h = float(re.sub(r"[^\d.]", "", src.get("height", "100")))
        vb = f"0 0 {w} {h}"
    prefix_ids(src, pre)
    for el in src.iter():
        for k in ("fill", "stroke", "stop-color", "color"):
            if k in el.attrib:
                el.set(k, recolor_value(el.get(k), rule))
        if "style" in el.attrib:
            el.set("style", recolor_value(el.get("style"), rule))
        if el.tag == "{%s}style" % SVG and el.text:
            el.text = recolor_value(el.text, rule)
    if isinstance(rule, str):
        src.set("color", rule)
    return src, vb


def load_raster(path):
    """Trim transparent or white margins, return (base64 data URI, viewBox)."""
    import base64, io
    from PIL import Image, ImageChops
    im = Image.open(path).convert("RGBA")
    alpha = im.split()[-1]
    box = alpha.getbbox()
    if box == (0, 0) + im.size or box is None:
        bg = Image.new("RGB", im.size, (255, 255, 255))
        diff = ImageChops.difference(im.convert("RGB"), bg).convert("L").point(lambda v: 255 if v > 12 else 0)
        box = diff.getbbox() or (0, 0) + im.size
    im = im.crop(box)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    return uri, f"0 0 {im.width} {im.height}"


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__); sys.exit(0)
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    layout, manifest, out = sys.argv[1:]
    base = os.path.dirname(os.path.abspath(manifest))
    m = json.load(open(manifest, encoding="utf-8"))
    tree = ET.parse(layout)
    root = tree.getroot()
    parents = {c: p for p in root.iter() for c in p}
    slots = {el.get("id"): el for el in root.iter("{%s}rect" % SVG) if (el.get("id") or "").startswith("slot-")}
    used = set()
    for n, a in enumerate(m["assets"]):
        s = slots.get(a["slot"])
        if s is None:
            sys.exit(f"slot not found in layout: {a['slot']}")
        path = os.path.join(base, a["file"])
        raster = path.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"))
        if raster:
            uri, vb = load_raster(path)
            src = ET.Element("{%s}svg" % SVG)
            w, h = vb.split()[2:]
            ET.SubElement(src, "{%s}image" % SVG, {"href": uri, "x": "0", "y": "0", "width": w, "height": h})
        else:
            src, vb = load_asset(path, a.get("recolor"), f"a{n}-")
        nested = ET.Element("{%s}svg" % SVG, {
            "x": s.get("x", "0"), "y": s.get("y", "0"),
            "width": s.get("width"), "height": s.get("height"),
            "viewBox": vb, "preserveAspectRatio": a.get("fit", "xMidYMid meet")})
        if src.get("color"):
            nested.set("color", src.get("color"))
        nested.append(ET.Comment(f" {a.get('title','asset')} | {a.get('author','?')} | {a.get('license','?')} | {a.get('source','')} "))
        for child in list(src):
            nested.append(child)
        p = parents[s]
        idx = list(p).index(s)
        p.remove(s)
        p.insert(idx, nested)
        used.add(a["slot"])
    left = set(slots) - used
    if left:
        print("WARN empty slots left in layout:", ", ".join(sorted(left)))
    tree.write(out, encoding="utf-8", xml_declaration=False)
    print(f"placed {len(used)} assets into {out}")


if __name__ == "__main__":
    main()
