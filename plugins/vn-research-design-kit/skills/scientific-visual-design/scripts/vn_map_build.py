#!/usr/bin/env python3
"""Rebuild data/vn_provinces_34.json.gz (and optional ward files) from the
Vietnamese Provinces Database GeoJSON (MIT, ThangLeQuoc/vietnamese-provinces-database,
boundaries from sapnhap.bando.com.vn). Douglas-Peucker simplification; every polygon is
kept, including the smallest islands (Hoang Sa, Truong Sa), so sovereignty is preserved.

Usage: vn_map_build.py PATH/json/geojson [--tol 0.006] [--wards 01,79] [--ward-tol 0.0002]
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, glob, gzip, json, math, os


def dp_open(pts, tol):
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]; bx, by = pts[b]
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-12
        far, idx = -1, None
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L
            if d > far:
                far, idx = d, i
        if far > tol:
            keep[idx] = True; stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(pts, keep) if k]


def dp(pts, tol):
    """Closed ring: split at the vertex farthest from the start, simplify both halves."""
    if len(pts) < 6:
        return pts
    x0, y0 = pts[0]
    far = max(range(len(pts)), key=lambda i: (pts[i][0] - x0) ** 2 + (pts[i][1] - y0) ** 2)
    out = dp_open(pts[: far + 1], tol)[:-1] + dp_open(pts[far:], tol)
    return out if len(out) >= 4 else pts


def rings_of(geom):
    t, c = geom["type"], geom["coordinates"]
    polys = [c] if t == "Polygon" else c
    return [ring for poly in polys for ring in poly[:1]]  # outer rings only; holes are rare at this scale


def load(path, tol):
    d = json.load(open(path, encoding="utf-8"))
    feats = d["features"] if d.get("type") == "FeatureCollection" else [d]
    p = feats[0]["properties"]
    rings = []
    for ft in feats:
        for r in rings_of(ft["geometry"]):
            r = [(round(x, 4), round(y, 4)) for x, y in r]
            rings.append(dp(r, tol) if len(r) > 12 else r)
    return {"code": p["code"], "name": p["name"], "fullName": p.get("fullName"), "rings": rings}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("--tol", type=float, default=0.006); ap.add_argument("--wards", default="")
    ap.add_argument("--ward-tol", type=float, default=0.0002, help="degrees; about 20 m, fine enough for zoomed ward maps")
    ap.add_argument("--out", help="output folder (default: this skill's data/ folder, which the map scripts read; use a scratch folder to test)")
    a = ap.parse_args()
    out_dir = a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    os.makedirs(out_dir, exist_ok=True)
    if not a.out:
        print("writing into the skill's own data/ folder:", os.path.abspath(out_dir))
    provs = [load(f, a.tol) for f in sorted(glob.glob(os.path.join(a.src, "*", "*.geojson")))]
    meta = {"source": "Vietnamese Provinces Database (MIT), github.com/ThangLeQuoc/vietnamese-provinces-database; boundaries from sapnhap.bando.com.vn (NXB Tai nguyen, Moi truong va Ban do Viet Nam)",
            "vintage": "34 provincial units from 01/07/2025 (Nghi quyet 202/2025/QH15)", "units": provs}
    with gzip.open(os.path.join(out_dir, "vn_provinces_34.json.gz"), "wt", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    print(len(provs), "provinces,", sum(len(r) for p in provs for r in p["rings"]), "points")
    for code in [c for c in a.wards.split(",") if c]:
        d = glob.glob(os.path.join(a.src, f"{code}_*", "wards"))[0]
        wards = [load(f, a.ward_tol) for f in sorted(glob.glob(os.path.join(d, "*.geojson")))]
        with gzip.open(os.path.join(out_dir, f"vn_wards_{code}.json.gz"), "wt", encoding="utf-8") as f:
            json.dump({"source": meta["source"], "vintage": meta["vintage"], "province": code, "units": wards}, f, ensure_ascii=False, separators=(",", ":"))
        print(code, len(wards), "wards")


if __name__ == "__main__":
    main()
