#!/usr/bin/env python3
"""Draw a map of Viet Nam (34 provincial units from 01/07/2025) as SVG, always with the
Hoang Sa and Truong Sa archipelagos and their labels.

Modes
  watermark   faded background map:  vn_map.py watermark out.svg [--fill #dcebf6] [--opacity 0.6]
  highlight   one or more provinces:  vn_map.py highlight out.svg --codes 01 [--ward 01:00160]
  choropleth  data by province:       vn_map.py choropleth out.svg --data values.csv --title "..."
              --unit "ca/100.000 dân" --source "Nguồn: ..." [--classes 5] [--method quantile|equal]
              CSV columns: code,value   (code = 2-digit provincial code of the 34-unit list;
              `vn_map.py codes` prints them). Rates, not counts, unless the message is about counts.
Common options: --width 520 --height 860 --labels (province names) --font "Be Vietnam Pro"
                --palette "#f2f7fb,#dcebf6,#9cc3e4,#4f93c9,#0e6ba8"  (light to dark)
Every map gets id="vn-map", the two archipelago labels, and a small source line with the
boundary vintage. svg_figure_lint.py fails a figure whose vn-map lacks either label.
Law: maps must show national sovereignty and borders correctly and use the current
administrative boundaries (Nghi dinh 18/2020/ND-CP as amended, consolidated text
72/2026/VBHN-NĐ-BNNMT, Dieu 11). Data dated before 01/07/2025 must be re-aggregated to the
34 units before mapping here, or drawn on a 63-unit map with that vintage stated.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import re, argparse, csv, gzip, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
PAL = ["#f2f7fb", "#dcebf6", "#9cc3e4", "#4f93c9", "#0e6ba8"]
SOURCE = "Nguồn ranh giới: 34 đơn vị hành chính cấp tỉnh từ 01/7/2025; dữ liệu Vietnamese Provinces Database (MIT) theo sapnhap.bando.com.vn"


def load(name):
    with gzip.open(os.path.join(DATA, name), "rt", encoding="utf-8") as f:
        return json.load(f)


class Proj:
    def __init__(self, units, x0, y0, w, h, pad=8):
        xs = [p[0] for u in units for r in u["rings"] for p in r]
        ys = [p[1] for u in units for r in u["rings"] for p in r]
        self.minx, self.maxx, self.miny, self.maxy = min(xs), max(xs), min(ys), max(ys)
        self.k = math.cos(math.radians((self.miny + self.maxy) / 2))
        sx = (w - 2 * pad) / ((self.maxx - self.minx) * self.k)
        sy = (h - 2 * pad) / (self.maxy - self.miny)
        self.s = min(sx, sy)
        self.ox = x0 + pad + ((w - 2 * pad) - (self.maxx - self.minx) * self.k * self.s) / 2
        self.oy = y0 + pad + ((h - 2 * pad) - (self.maxy - self.miny) * self.s) / 2

    def __call__(self, lon, lat):
        return (self.ox + (lon - self.minx) * self.k * self.s, self.oy + (self.maxy - lat) * self.s)


def path(unit, P):
    out = []
    for r in unit["rings"]:
        pts = [P(x, y) for x, y in r]
        out.append("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z")
    return " ".join(out)


def islets(unit, P, min_px=2.0):
    """Rings smaller than min_px on screen: return centres to mark with a dot so they stay visible."""
    pts = []
    for r in unit["rings"]:
        q = [P(x, y) for x, y in r]
        xs = [p[0] for p in q]; ys = [p[1] for p in q]
        if max(xs) - min(xs) < min_px and max(ys) - min(ys) < min_px:
            pts.append(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2))
    return pts


def ring_area(r):
    return abs(sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1))) / 2


def centroid(unit, P, biggest=True):
    r = max(unit["rings"], key=ring_area)
    pts = [P(x, y) for x, y in r]
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def classes(vals, n, method):
    v = sorted(vals)
    if method == "equal":
        lo, hi = v[0], v[-1]
        return [lo + (hi - lo) * i / n for i in range(1, n)]
    return [v[min(len(v) - 1, int(len(v) * i / n))] for i in range(1, n)]


def fmt(x):
    return f"{x:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".") if abs(x) < 1000 else f"{x:,.0f}".replace(",", ".")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["watermark", "highlight", "choropleth", "codes"])
    ap.add_argument("out", nargs="?")
    ap.add_argument("--width", type=float, default=520); ap.add_argument("--height", type=float, default=860)
    ap.add_argument("--fill", default="#dcebf6"); ap.add_argument("--stroke", default="#ffffff")
    ap.add_argument("--accent", default="#0e6ba8"); ap.add_argument("--ink", default="#5a6b7b")
    ap.add_argument("--opacity", type=float, default=1.0)
    ap.add_argument("--codes", default=""); ap.add_argument("--ward", default="")
    ap.add_argument("--ward-label", default=None, help="text next to the ward marker; default the ward name, 'none' for marker only (label it in the layout)")
    ap.add_argument("--data"); ap.add_argument("--classes", type=int, default=5); ap.add_argument("--method", default="quantile")
    ap.add_argument("--palette", default=",".join(PAL)); ap.add_argument("--title", default=""); ap.add_argument("--unit", default="")
    ap.add_argument("--source", default=""); ap.add_argument("--labels", action="store_true")
    ap.add_argument("--font", default="'Be Vietnam Pro', 'Segoe UI', sans-serif"); ap.add_argument("--no-source", action="store_true")
    ap.add_argument("--text-scale", type=float, default=1.7, help="multiply all label sizes; default 1.7 keeps a standalone map at or above the 15 px lint floor. When the map is nested in a larger figure, set it so that size x figure scale stays at 15 px or more, then run svg_figure_lint.py")
    a = ap.parse_args()
    d = load("vn_provinces_34.json.gz")
    units = d["units"]
    if a.mode == "codes":
        for u in units:
            print(u["code"], u["fullName"])
        return 0
    W, H = a.width, a.height
    ts = a.text_scale
    legend_h = (40 + 20 * a.classes) * ts if a.mode == "choropleth" else 0
    foot = 0 if a.no_source else 44 * ts
    P = Proj(units, 0, 0, W, H - legend_h - foot)
    pal = a.palette.split(",")
    vals = {}
    if a.data:
        with open(a.data, encoding="utf-8") as f:
            rd = csv.DictReader(f)
            if not rd.fieldnames or not {"code", "value"} <= set(rd.fieldnames):
                sys.exit(f"{a.data}: CSV needs columns code,value (got {rd.fieldnames})")
            for n, row in enumerate(rd, 2):
                code, raw = (row["code"] or "").strip().zfill(2), (row["value"] or "").strip()
                if raw == "":
                    continue  # no data: drawn as 'không có số liệu'
                try:
                    v = float(raw.replace(",", "."))
                except ValueError:
                    sys.exit(f"{a.data} line {n}: value {raw!r} for code {code} is not a number")
                if code in vals:
                    sys.exit(f"{a.data} line {n}: code {code} appears twice")
                vals[code] = v
        known = {u["code"] for u in units}
        unknown = sorted(set(vals) - known)
        if unknown:
            sys.exit(f"codes not in the 34-unit list (old 63-unit data?): {unknown}. Re-aggregate to the new units first.")
        missing = sorted(known - set(vals))
        if missing:
            print("WARN no value for", ", ".join(missing), "(drawn as 'không có số liệu')")
    breaks = classes(list(vals.values()), a.classes, a.method) if vals else []
    def colour(v):
        i = sum(v >= b for b in breaks)
        return pal[min(i, len(pal) - 1)]
    hl = set(c.zfill(2) for c in a.codes.split(",") if c)
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" font-family="{a.font}">',
         f'<title>Bản đồ Việt Nam{": " + a.title if a.title else ""}</title>',
         f'<desc>Bản đồ 34 đơn vị hành chính cấp tỉnh của Việt Nam, gồm quần đảo Hoàng Sa và quần đảo Trường Sa.</desc>',
         f'<g id="vn-map" opacity="{a.opacity}">']
    for u in units:
        if a.mode == "choropleth":
            f = colour(vals[u["code"]]) if u["code"] in vals else "#ffffff"
            extra = '' if u["code"] in vals else ' stroke-dasharray="2 2"'
            g.append(f'<path d="{path(u, P)}" fill="{f}" stroke="#ffffff" stroke-width="0.8"{extra}><title>{u["name"]}{": " + fmt(vals[u["code"]]) if u["code"] in vals else ": không có số liệu"}</title></path>')
        else:
            f = a.accent if u["code"] in hl else a.fill
            g.append(f'<path d="{path(u, P)}" fill="{f}" stroke="{a.stroke}" stroke-width="0.8"><title>{u["name"]}</title></path>')
    for u in units:
        for x, y in islets(u, P):
            g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.3" fill="{a.ink}" class="vn-islet"/>')
    # archipelago labels (always)
    by = {u["code"]: u for u in units}
    def far_ring(code, east_of):
        rs = [r for r in by[code]["rings"] if min(p[0] for p in r) > east_of]
        xs = [p[0] for r in rs for p in r]; ys = [p[1] for r in rs for p in r]
        return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(ys), max(ys)
    for code, east, label in (("48", 110.0, "Quần đảo Hoàng Sa"), ("56", 111.0, "Quần đảo Trường Sa")):
        cx, cy, y0, y1 = far_ring(code, east)
        rs = [r for r in by[code]["rings"] if min(p[0] for p in r) > east]
        xmin = min(p[0] for r in rs for p in r)
        x, y = P(xmin, y1)
        name = label.replace("Quần đảo ", "")
        est = max(len("Quần đảo"), len(name)) * 11 * ts * 0.62
        x = min(x, W - 4 - est)  # keep the label inside the canvas, in open sea east of the coast
        lh = 13 * ts
        g.append(f'<text x="{x:.1f}" y="{y - 6 * ts - lh:.1f}" font-size="11" fill="{a.ink}" stroke="#ffffff" stroke-width="{3 * ts:.1f}" paint-order="stroke" class="vn-archipelago">'
                 f'<tspan>Quần đảo </tspan><tspan x="{x:.1f}" dy="{lh:.1f}">{name}</tspan></text>')
    if a.labels:
        placed, dropped = [], []
        fh = 9 * ts
        # highlighted and data-bearing units get their labels first, so they are never the ones dropped
        for u in sorted(units, key=lambda u: (u["code"] not in hl, u["name"])):
            x, y = centroid(u, P)
            w = len(u["name"]) * fh * 0.58
            box = (x - w / 2 - 2, y - fh, x + w / 2 + 2, y + 3)
            if any(not (box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3]) for b in placed):
                dropped.append(u["name"])
                continue
            placed.append(box)
            g.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-size="9" fill="#1c2733" stroke="#ffffff" stroke-width="{2.5 * ts:.1f}" paint-order="stroke">{u["name"]}</text>')
        if dropped:
            print("labels dropped to avoid overlap (%d): %s; label them in a callout or a larger inset" % (len(dropped), ", ".join(dropped)), file=sys.stderr)
    if a.ward:
        pc, wc = a.ward.split(":")
        wd = load(f"vn_wards_{pc}.json.gz")
        w = next((x for x in wd["units"] if x["code"] == wc), None)
        if not w:
            sys.exit("ward code not found")
        x, y = centroid(w, P)
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.5 * ts:.1f}" fill="#ffffff" stroke="#0b2e4f" stroke-width="{2 * ts:.1f}"/>')
        wl = w["fullName"] if a.ward_label is None else ("" if a.ward_label == "none" else a.ward_label)
        if wl:
            g.append(f'<text x="{x + 10 * ts:.1f}" y="{y + 4 * ts:.1f}" font-size="12" font-weight="600" fill="#0b2e4f" stroke="#ffffff" stroke-width="{3 * ts:.1f}" paint-order="stroke">{wl}</text>')
    g.append("</g>")
    if a.mode == "choropleth":
        y0 = H - legend_h - foot + 16 * ts
        if a.title:
            g.append(f'<text x="8" y="{y0:.0f}" font-size="14" font-weight="600" fill="#1c2733">{a.title}</text>')
        edges = [min(vals.values())] + breaks + [max(vals.values())]
        for i in range(len(edges) - 1):
            yy = y0 + (14 + i * 20) * ts
            g.append(f'<rect x="8" y="{yy:.0f}" width="{22 * ts:.0f}" height="{14 * ts:.0f}" fill="{pal[min(i, len(pal) - 1)]}" stroke="#d5e1ec"/>')
            g.append(f'<text x="{8 + 30 * ts:.0f}" y="{yy + 12 * ts:.0f}" font-size="12" fill="#1c2733">{fmt(edges[i])} đến {"dưới " if i < len(edges) - 2 else ""}{fmt(edges[i + 1])}</text>')
        g.append(f'<text x="8" y="{y0 + (14 + (len(edges) - 1) * 20 + 12) * ts:.0f}" font-size="12" fill="#5a6b7b">{a.unit}{"; " if a.unit else ""}phân lớp {"phân vị" if a.method == "quantile" else "đều"}</text>')
    if not a.no_source:
        import textwrap
        src = (a.source + ". " if a.source else "") + SOURCE
        lines = textwrap.wrap(src, max(40, int((W - 16) / (4.9 * ts))), break_long_words=False, break_on_hyphens=False)[:3]
        for i, ln in enumerate(lines):
            g.append(f'<text x="8" y="{H - 6 - 12 * ts * (len(lines) - 1 - i):.0f}" font-size="9" fill="#5a6b7b" class="vn-map-source">{ln}</text>')
    g.append("</svg>")
    svg = "\n".join(g)
    if a.text_scale != 1.0:
        svg = re.sub(r'font-size="([0-9.]+)"', lambda m: f'font-size="{float(m.group(1)) * a.text_scale:g}"', svg)
    open(a.out, "w", encoding="utf-8").write(svg)
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
