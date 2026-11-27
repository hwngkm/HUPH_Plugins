#!/usr/bin/env python3
"""Ward-level (cap xa) maps of one province or city after 01/07/2025.

Views
  zoom (default when --codes names 1 to 8 wards): only the focus wards and their neighbours, zoomed
       to fill the frame, neighbours named, a km scale bar, and locators: the whole province with a
       box showing the zoomed area, and the whole country with both archipelagos labelled.
  city (default otherwise): every ward of the province, with the national locator.
Usage
  vn_ward_map.py highlight out.svg --province 01 --codes 00160            # zoom on one ward
  vn_ward_map.py highlight out.svg --province 01 --codes 00160,00166 --margin 0.8
  vn_ward_map.py choropleth out.svg --province 01 --data wards.csv --title "..." --unit "ca/100.000 dân"
                 [--codes ... --view zoom] [--classes 5] [--method quantile|equal] [--source "Nguồn số liệu: ..."]
  vn_ward_map.py list --province 01 [--near 00160]     ward codes and names (with --near: neighbours)
CSV columns: code,value with 5-digit ward codes of the current list. Codes from before 01/07/2025
are refused: re-aggregate first, only where old wards nest inside new ones.
Data: data/vn_wards_PP.json.gz from vn_map_build.py --wards PP (Hà Nội 01 and TP.HCM 79 ship).
Options: --view zoom|city --margin 0.9 (extra view around the focus, as a share of its size, min 1.2 km)
         --width 1100 --height 820 --text-scale 1.0 --no-national --no-locator --no-source
Neighbours are found by distance between simplified boundaries (a vertex within ~160 m of the other ward's edge), not topology.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, csv, math, os, sys, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn_map import load, Proj, path, centroid, classes, fmt, islets, PAL, ring_area  # noqa: E402

KM_LAT = 111.32


def bbox(units):
    xs = [p[0] for u in units for r in u["rings"] for p in r]
    ys = [p[1] for u in units for r in u["rings"] for p in r]
    return min(xs), min(ys), max(xs), max(ys)


def _seg_d2(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2


def near(a, b, gap):
    """True when any vertex of one ward lies within gap degrees of an edge of the other."""
    ax0, ay0, ax1, ay1 = bbox([a]); bx0, by0, bx1, by1 = bbox([b])
    if ax0 - gap > bx1 or bx0 - gap > ax1 or ay0 - gap > by1 or by0 - gap > ay1:
        return False
    g2 = gap * gap
    for u, v in ((a, b), (b, a)):
        segs = [(r[i], r[i + 1]) for r in v["rings"] for i in range(len(r) - 1)]
        for r in u["rings"]:
            for px, py in r:
                if any(_seg_d2(px, py, s0[0], s0[1], s1[0], s1[1]) < g2 for s0, s1 in segs):
                    return True
    return False


def neighbours(wards, focus, gap=0.0015):
    fs = [w for w in wards if w["code"] in focus]
    return {w["code"] for w in wards if w["code"] not in focus and any(near(f, w, gap) for f in fs)}


def inside(x, y, unit, P):
    hit = False
    for r in unit["rings"]:
        q = [P(a, b) for a, b in r]
        for i in range(len(q) - 1):
            (x1, y1), (x2, y2) = q[i], q[i + 1]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                hit = not hit
    return hit


def label(g, x, y, text, fs, ts, bold, colour, boxes, anchor="middle"):
    wdt = len(text) * fs * 0.56
    x0 = x - wdt / 2 if anchor == "middle" else x
    box = (x0, y - fs, x0 + wdt, y + 3)
    if any(not (box[2] < b[0] or b[2] < box[0] or box[3] < b[1] or b[3] < box[1]) for b in boxes):
        return False
    boxes.append(box)
    g.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{fs:g}" font-weight="{700 if bold else 400}" '
             f'fill="{colour}" stroke="#ffffff" stroke-width="{3.5 * ts:.1f}" paint-order="stroke">{text}</text>')
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["highlight", "choropleth", "list"])
    ap.add_argument("out", nargs="?")
    ap.add_argument("--province", required=True); ap.add_argument("--codes", default=""); ap.add_argument("--near", default="")
    ap.add_argument("--view", choices=["zoom", "city"]); ap.add_argument("--margin", type=float, default=0.9)
    ap.add_argument("--data"); ap.add_argument("--classes", type=int, default=5); ap.add_argument("--method", default="quantile")
    ap.add_argument("--title", default=""); ap.add_argument("--unit", default=""); ap.add_argument("--source", default="")
    ap.add_argument("--width", type=float, default=1100); ap.add_argument("--height", type=float, default=820)
    ap.add_argument("--text-scale", type=float, default=1.0)
    ap.add_argument("--fill", default="#dcebf6"); ap.add_argument("--accent", default="#0e6ba8"); ap.add_argument("--ink", default="#5a6b7b")
    ap.add_argument("--palette", default=",".join(PAL))
    ap.add_argument("--no-locator", action="store_true"); ap.add_argument("--no-national", action="store_true")
    ap.add_argument("--no-source", action="store_true")
    ap.add_argument("--font", default="'Be Vietnam Pro', 'Segoe UI', sans-serif")
    a = ap.parse_args()
    pc = a.province.zfill(2)
    try:
        wards = load(f"vn_wards_{pc}.json.gz")["units"]
    except FileNotFoundError:
        sys.exit(f"no ward data for {pc}; build it: vn_map_build.py SRC/json/geojson --wards {pc}")
    byc = {w["code"]: w for w in wards}
    prov = {u["code"]: u for u in load("vn_provinces_34.json.gz")["units"]}
    focus = [c.zfill(5) for c in a.codes.split(",") if c]
    for c in focus:
        if c not in byc:
            sys.exit(f"ward {c} not in the current list of {pc} (pre-01/07/2025 code?)")
    if a.mode == "list":
        sel = wards
        if a.near:
            nb = neighbours(wards, {a.near.zfill(5)})
            sel = [w for w in wards if w["code"] in nb]
        for w in sel:
            print(w["code"], w["fullName"])
        return 0
    view = a.view or ("zoom" if 1 <= len(focus) <= 8 else "city")
    if view == "zoom" and not focus:
        sys.exit("--view zoom needs --codes")
    ts = a.text_scale
    W, H = a.width, a.height
    vals = {}
    if a.data:
        with open(a.data, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                vals[row["code"].strip().zfill(5)] = float(row["value"])
        bad = sorted(set(vals) - set(byc))
        if bad:
            sys.exit(f"ward codes not in the current list (pre-01/07/2025 data?): {bad[:10]}")
    breaks = classes(list(vals.values()), a.classes, a.method) if vals else []
    pal = a.palette.split(",")

    legend_h = (40 + 22 * a.classes) * ts if a.mode == "choropleth" else 0
    foot = 0 if a.no_source else 56 * ts
    title_h = 34 * ts if a.title else 0
    side = 0 if a.no_locator else W * 0.30
    mx, my, mw, mh = 0, title_h, W - side - (12 if side else 0), H - legend_h - foot - title_h

    if view == "zoom":
        fu = [byc[c] for c in focus]
        x0, y0, x1, y1 = bbox(fu)
        k = math.cos(math.radians((y0 + y1) / 2))
        minpad = 1.2 / KM_LAT  # at least 1.2 km of context
        px = max((x1 - x0) * a.margin / 2, minpad / k); py = max((y1 - y0) * a.margin / 2, minpad)
        x0, x1, y0, y1 = x0 - px, x1 + px, y0 - py, y1 + py
        want = mw / mh  # widen to the frame's aspect so the view fills it
        cur = (x1 - x0) * k / (y1 - y0)
        if cur < want:
            d = ((y1 - y0) * want / k - (x1 - x0)) / 2; x0, x1 = x0 - d, x1 + d
        else:
            d = ((x1 - x0) * k / want - (y1 - y0)) / 2; y0, y1 = y0 - d, y1 + d
        P = Proj([{"rings": [[(x0, y0), (x1, y1)]]}], mx, my, mw, mh, pad=0)
        drawn = [w for w in wards if not (bbox([w])[0] > x1 or bbox([w])[2] < x0 or bbox([w])[1] > y1 or bbox([w])[3] < y0)]
        nb = neighbours(wards, set(focus))
    else:
        P = Proj(wards, mx, my, mw, mh)
        drawn, nb = wards, set()

    g = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" font-family="{a.font}">',
         f'<title>Bản đồ cấp xã, {prov[pc]["fullName"]}{": " + a.title if a.title else ""}</title>']
    if view == "zoom":
        names = ", ".join(byc[c]["fullName"] for c in focus)
        g.append(f'<desc>{names} và các xã, phường lân cận ({prov[pc]["fullName"]}), ranh giới sau ngày 01/7/2025; khung nhỏ cho biết vị trí trong thành phố và trong cả nước.</desc>')
    else:
        g.append(f'<desc>Ranh giới {len(wards)} đơn vị hành chính cấp xã của {prov[pc]["fullName"]} sau ngày 01/7/2025.</desc>')
    g.append(f'<defs><clipPath id="clip-view"><rect x="{mx}" y="{my:.1f}" width="{mw:.1f}" height="{mh:.1f}"/></clipPath></defs>')
    if a.title:
        g.append(f'<text x="8" y="{24 * ts:.0f}" font-size="{20 * ts:g}" font-weight="700" fill="#0b2e4f">{a.title}</text>')
    g.append('<g id="vn-ward-map" clip-path="url(#clip-view)">')
    g.append(f'<rect x="{mx}" y="{my:.1f}" width="{mw:.1f}" height="{mh:.1f}" fill="#f7f9fb"/>')
    for w in drawn:
        c = w["code"]
        if a.mode == "choropleth":
            v = vals.get(c)
            f = pal[min(sum(v >= b for b in breaks), len(pal) - 1)] if v is not None else "#ffffff"
            dash = "" if v is not None else ' stroke-dasharray="3 2"'
            tip = fmt(v) if v is not None else "không có số liệu"
            g.append(f'<path d="{path(w, P)}" fill="{f}" stroke="#ffffff" stroke-width="1.2"{dash}><title>{w["fullName"]}: {tip}</title></path>')
        else:
            f = a.accent if c in focus else (a.fill if c in nb or view == "city" else "#eef3f8")
            g.append(f'<path d="{path(w, P)}" fill="{f}" stroke="#ffffff" stroke-width="{1.6 if view == "zoom" else 0.8}"><title>{w["fullName"]}</title></path>')
    if a.mode == "choropleth" and focus:
        for c in focus:
            g.append(f'<path d="{path(byc[c], P)}" fill="none" stroke="#0b2e4f" stroke-width="2.5"/>')
    boxes = []
    fsz = 15 * ts
    if view == "zoom":
        for c in focus:
            x, y = centroid(byc[c], P)
            label(g, x, y + fsz * 0.35, byc[c]["fullName"], fsz * 1.2, ts, True, "#0b2e4f", boxes)
        for w in sorted(drawn, key=lambda u: -max(ring_area(r) for r in u["rings"])):
            if w["code"] in focus:
                continue
            # place the name at the centre of the ward's visible part, not its true centroid
            pts = [P(px_, py_) for r in w["rings"] for px_, py_ in r]
            vis = [(x, y) for x, y in pts if mx + 40 < x < mx + mw - 40 and my + 24 < y < my + mh - 50]
            if len(vis) < 3:
                continue
            x = (min(p[0] for p in vis) + max(p[0] for p in vis)) / 2
            y = (min(p[1] for p in vis) + max(p[1] for p in vis)) / 2
            if not inside(x, y, w, P) or any(inside(x, y, byc[c], P) for c in focus):
                x, y = sum(p[0] for p in vis) / len(vis), sum(p[1] for p in vis) / len(vis)
                if any(inside(x, y, byc[c], P) for c in focus):
                    continue
            label(g, x, y + fsz * 0.35, w["name"], fsz, ts, False, "#1c2733" if w["code"] in nb else "#5a6b7b", boxes)
        km_px = P.s / KM_LAT  # scale bar
        L = next(v for v in (0.25, 0.5, 1, 2, 5, 10) if v * km_px >= mw * 0.12)
        bx, by = mx + 16, my + mh - 18
        g.append(f'<rect x="{bx - 6}" y="{by - fsz - 10:.0f}" width="{L * km_px + 12 + 40 * ts:.0f}" height="{fsz + 20:.0f}" fill="#ffffff" fill-opacity="0.85"/>'
                 f'<path d="M{bx},{by - 6} V{by} H{bx + L * km_px:.1f} V{by - 6}" fill="none" stroke="#1c2733" stroke-width="2"/>'
                 f'<text x="{bx + L * km_px + 8:.1f}" y="{by:.0f}" font-size="{fsz:g}" fill="#1c2733">{fmt(L).replace(",0", "")} km</text>')
    else:
        for c in focus:
            x, y = centroid(byc[c], P)
            g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3 * ts:.1f}" fill="#0b2e4f"/>')
            label(g, x + 8 * ts, y + 5 * ts, byc[c]["fullName"], fsz, ts, True, "#0b2e4f", boxes, anchor="start")
    g.append('</g>')
    g.append(f'<rect x="{mx}" y="{my:.1f}" width="{mw:.1f}" height="{mh:.1f}" fill="none" stroke="#d5e1ec"/>')

    if a.mode == "choropleth" and vals:
        y0l = H - legend_h - foot + 18 * ts
        edges = [min(vals.values())] + breaks + [max(vals.values())]
        for i in range(len(edges) - 1):
            yy = y0l + i * 22 * ts
            g.append(f'<rect x="8" y="{yy:.0f}" width="{22 * ts:.0f}" height="{15 * ts:.0f}" fill="{pal[min(i, len(pal) - 1)]}" stroke="#d5e1ec"/>'
                     f'<text x="{8 + 30 * ts:.0f}" y="{yy + 13 * ts:.0f}" font-size="{15 * ts:g}" fill="#1c2733">{fmt(edges[i])} đến {"dưới " if i < len(edges) - 2 else ""}{fmt(edges[i + 1])}</text>')
        g.append(f'<text x="8" y="{y0l + (len(edges) - 1) * 22 * ts + 14 * ts:.0f}" font-size="{15 * ts:g}" fill="#5a6b7b">{a.unit}{"; " if a.unit else ""}phân lớp {"phân vị" if a.method == "quantile" else "đều"} trên toàn bộ số liệu đưa vào; nét đứt: không có số liệu</text>')

    if side:
        lx = W - side
        top = my
        avail = H - foot - top - 4
        n_loc = (1 if view == "zoom" else 0) + (0 if a.no_national else 1)
        hgt = avail / max(n_loc, 1) - 8
        if view == "zoom":
            CP = Proj(wards, lx, top, side, hgt, pad=6)  # province locator with the zoom box
            g.append(f'<g class="ward-locator"><rect x="{lx:.0f}" y="{top:.0f}" width="{side:.0f}" height="{hgt:.0f}" fill="#ffffff" stroke="#d5e1ec"/>')
            for w in wards:
                g.append(f'<path d="{path(w, CP)}" fill="{a.accent if w["code"] in focus else "#d5e1ec"}" stroke="#ffffff" stroke-width="0.3"/>')
            (ax, ay), (bx2, by2) = CP(x0, y1), CP(x1, y0)
            g.append(f'<rect x="{ax:.1f}" y="{ay:.1f}" width="{bx2 - ax:.1f}" height="{by2 - ay:.1f}" fill="none" stroke="#a8510d" stroke-width="2"/>')
            g.append(f'<text x="{lx + 8:.0f}" y="{top + hgt - 8:.0f}" font-size="{15 * ts:g}" fill="#5a6b7b">{prov[pc]["fullName"]}</text></g>')
            top += hgt + 8
        if not a.no_national:
            units = list(prov.values())
            LP = Proj(units, lx, top, side, hgt, pad=4)
            g.append(f'<g id="vn-map" class="vn-locator"><rect x="{lx:.0f}" y="{top:.0f}" width="{side:.0f}" height="{hgt:.0f}" fill="#ffffff" stroke="#d5e1ec"/>')
            for u in units:
                g.append(f'<path d="{path(u, LP)}" fill="{a.accent if u["code"] == pc else "#d5e1ec"}" stroke="#ffffff" stroke-width="0.4"/>')
                for x, y in islets(u, LP, 1.5):
                    g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1" fill="{a.ink}"/>')
            fs = 15 * ts
            for code, east, name in (("48", 110.0, "Hoàng Sa"), ("56", 111.0, "Trường Sa")):
                rs = [r for r in prov[code]["rings"] if min(p[0] for p in r) > east]
                x, y = LP(min(p[0] for r in rs for p in r), max(p[1] for r in rs for p in r))
                x = min(x, lx + side - 4 - len("Quần đảo") * fs * 0.6)
                g.append(f'<text x="{x:.1f}" y="{y - 4 * ts - fs * 1.15:.1f}" font-size="{fs:g}" fill="{a.ink}" class="vn-archipelago">'
                         f'<tspan>Quần đảo </tspan><tspan x="{x:.1f}" dy="{fs * 1.15:.1f}">{name}</tspan></text>')
            g.append('</g>')
    if not a.no_source:
        src = (a.source + ". " if a.source else "") + ("Nguồn ranh giới: đơn vị hành chính cấp xã sau ngày 01/7/2025, "
               "Vietnamese Provinces Database (MIT) theo sapnhap.bando.com.vn; bản đồ minh hoạ, không dùng xác định địa giới")
        lines = textwrap.wrap(src, int((W - 16) / (8.6 * ts)), break_long_words=False, break_on_hyphens=False)[:3]
        for i, ln in enumerate(lines):
            g.append(f'<text x="8" y="{H - 8 - 19 * ts * (len(lines) - 1 - i):.0f}" font-size="{15 * ts:g}" fill="#5a6b7b">{ln}</text>')
    g.append("</svg>")
    open(a.out, "w", encoding="utf-8").write("\n".join(g))
    print("wrote", a.out, f"view={view}, {len(drawn)} wards drawn" + (f", {len(nb)} neighbours" if view == "zoom" else ""))


if __name__ == "__main__":
    sys.exit(main())
