#!/usr/bin/env python3
"""Background motifs inspired by Vietnamese decorative traditions, drawn from scratch as
simple geometry (no traced artwork), for subtle backgrounds of slides, posters and figures.

Motifs
  trong-dong   concentric rings, sawtooth band, dotted ring and a 14-ray star, after the
               Dong Son bronze drum tympanum (use as a corner or centre seal, not a tile)
  song-nuoc    rows of overlapping wave scallops (water), tileable
  may          cloud scrolls (may), tileable
  sen          simplified lotus outline, tileable or single
  ca-ro        diamond lattice with dots (generic woven geometry), tileable

Usage
  vn_patterns.py MOTIF out.svg [--mode tile|corner|band|seal] [--width 1600 --height 1000]
                 [--color #0e6ba8] [--opacity 0.06] [--scale 1.0]
Output: an SVG whose motif group has id="bg-motif" and the opacity given, ready to place
under content (svg_place.py slot, or copy the <defs> and <g id="bg-motif">).
Rules (references/localisation-vn.md): opacity 0.04 to 0.10; never behind body text
or data marks unless text contrast still passes; one motif family per piece; no national
emblem, flag or Party symbol as decoration; do not label a generic motif as belonging to
a specific ethnic group.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, math, sys


def trong_dong(cx, cy, R, c):
    g = [f'<g fill="none" stroke="{c}" stroke-width="{max(1, R/120):.2f}">']
    rings = [1.0, 0.93, 0.78, 0.70, 0.52, 0.46, 0.30, 0.24]
    for r in rings:
        g.append(f'<circle cx="{cx}" cy="{cy}" r="{R*r:.1f}"/>')
    # sawtooth band between 0.93 and 0.78
    n = 72
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        r = R * (0.92 if i % 2 == 0 else 0.79)
        pts.append(f"{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f}")
    g.append(f'<polyline points="{" ".join(pts)}"/>')
    g.append('</g>')
    # dotted ring between 0.70 and 0.52
    g.append(f'<g fill="{c}">')
    for i in range(48):
        a = 2 * math.pi * i / 48
        r = R * 0.61
        g.append(f'<circle cx="{cx + r*math.cos(a):.1f}" cy="{cy + r*math.sin(a):.1f}" r="{R*0.018:.1f}"/>')
    # small concentric-circle ring between 0.46 and 0.30
    g.append('</g>')
    g.append(f'<g fill="none" stroke="{c}" stroke-width="{max(1, R/160):.2f}">')
    for i in range(24):
        a = 2 * math.pi * i / 24
        r = R * 0.38
        x, y = cx + r*math.cos(a), cy + r*math.sin(a)
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R*0.045:.1f}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{R*0.018:.1f}"/>')
    g.append('</g>')
    # 14-ray star
    pts = []
    for i in range(28):
        a = math.pi * i / 14 - math.pi / 2
        r = R * (0.24 if i % 2 == 0 else 0.07)
        pts.append(f"{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f}")
    g.append(f'<polygon points="{" ".join(pts)}" fill="{c}"/>')
    return "\n".join(g)


def tile_defs(motif, c, s):
    sw = 1.6 * s
    if motif == "song-nuoc":
        w, h = 48 * s, 24 * s
        body = (f'<path d="M0,{h} A{w/4},{w/4} 0 0 1 {w/2},{h} A{w/4},{w/4} 0 0 1 {w},{h}" fill="none" stroke="{c}" stroke-width="{sw}"/>'
                f'<path d="M{w/8},{h} A{w/8},{w/8} 0 0 1 {3*w/8},{h} M{5*w/8},{h} A{w/8},{w/8} 0 0 1 {7*w/8},{h}" fill="none" stroke="{c}" stroke-width="{sw*0.8}"/>')
    elif motif == "may":
        # cloud scroll: an arc ending in two inward spirals (may cuon), drawn as polylines
        w, h = 96 * s, 56 * s

        def spiral(cx, cy, r0, a0, turns, sign):
            pts = []
            n = 40
            for i in range(n + 1):
                t = i / n
                a = a0 + sign * 2 * math.pi * turns * t
                r = r0 * (1 - 0.85 * t)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            return pts
        r0 = 12 * s
        left = spiral(26 * s, 30 * s, r0, math.pi / 2, 1.25, 1)[::-1]
        right = spiral(70 * s, 30 * s, r0, math.pi / 2, 1.25, -1)
        arc = [(26 * s + (70 - 26) * s * t, 30 * s + r0 + 6 * s * math.sin(math.pi * t)) for t in [i / 20 for i in range(1, 20)]]
        pts = left + arc + right
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        body = f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
    elif motif == "sen":
        w, h = 80 * s, 80 * s
        cx, base = 40 * s, 58 * s
        body = (f'<path d="M{cx},{base} C{cx-10*s},{base-14*s} {cx-6*s},{base-30*s} {cx},{base-38*s} C{cx+6*s},{base-30*s} {cx+10*s},{base-14*s} {cx},{base} Z" fill="none" stroke="{c}" stroke-width="{sw}"/>'
                f'<path d="M{cx},{base} C{cx-18*s},{base-6*s} {cx-24*s},{base-20*s} {cx-20*s},{base-28*s} C{cx-12*s},{base-22*s} {cx-6*s},{base-12*s} {cx},{base} Z" fill="none" stroke="{c}" stroke-width="{sw}"/>'
                f'<path d="M{cx},{base} C{cx+18*s},{base-6*s} {cx+24*s},{base-20*s} {cx+20*s},{base-28*s} C{cx+12*s},{base-22*s} {cx+6*s},{base-12*s} {cx},{base} Z" fill="none" stroke="{c}" stroke-width="{sw}"/>'
                f'<path d="M{cx-22*s},{base+4*s} Q{cx},{base+12*s} {cx+22*s},{base+4*s}" fill="none" stroke="{c}" stroke-width="{sw}"/>')
    elif motif == "ca-ro":
        w, h = 32 * s, 32 * s
        body = (f'<path d="M{w/2},0 L{w},{h/2} L{w/2},{h} L0,{h/2} Z" fill="none" stroke="{c}" stroke-width="{sw}"/>'
                f'<circle cx="{w/2}" cy="{h/2}" r="{2.2*s}" fill="{c}"/>')
    else:
        sys.exit("unknown motif")
    return w, h, f'<pattern id="pat-{motif}" width="{w:.1f}" height="{h:.1f}" patternUnits="userSpaceOnUse">{body}</pattern>'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("motif", choices=["trong-dong", "song-nuoc", "may", "sen", "ca-ro"])
    ap.add_argument("out")
    ap.add_argument("--mode", choices=["tile", "corner", "band", "seal"], default=None)
    ap.add_argument("--width", type=float, default=1600); ap.add_argument("--height", type=float, default=1000)
    ap.add_argument("--color", default="#0e6ba8"); ap.add_argument("--opacity", type=float, default=0.06)
    ap.add_argument("--scale", type=float, default=1.0)
    a = ap.parse_args()
    if not 0.02 <= a.opacity <= 0.12:
        print("WARN opacity outside 0.02 to 0.12; background motifs should stay subtle")
    W, H = a.width, a.height
    mode = a.mode or ("corner" if a.motif == "trong-dong" else "tile")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">',
           f'<title>Hoạ tiết nền {a.motif}</title>']
    if a.motif == "trong-dong":
        R = min(W, H) * 0.42 * a.scale
        if mode == "corner":
            cx, cy = W - R * 0.35, H - R * 0.35
        else:
            cx, cy = W / 2, H / 2
        out.append(f'<g id="bg-motif" opacity="{a.opacity}">' + trong_dong(cx, cy, R, a.color) + '</g>')
        if mode == "corner":
            out.insert(2, f'<defs><clipPath id="clip-bg"><rect width="{W:.0f}" height="{H:.0f}"/></clipPath></defs>')
            out[-1] = out[-1].replace('<g id="bg-motif"', '<g id="bg-motif" clip-path="url(#clip-bg)"', 1)
    else:
        w, h, d = tile_defs(a.motif, a.color, a.scale)
        out.append(f"<defs>{d}</defs>")
        if mode == "band":
            out.append(f'<rect id="bg-motif" x="0" y="{H - h*2:.1f}" width="{W:.0f}" height="{h*2:.1f}" fill="url(#pat-{a.motif})" opacity="{a.opacity}"/>')
        elif mode == "corner":
            out.append(f'<defs><radialGradient id="fade" cx="1" cy="1" r="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
                       f'<mask id="m"><rect width="{W:.0f}" height="{H:.0f}" fill="url(#fade)"/></mask></defs>')
            out.append(f'<rect id="bg-motif" width="{W:.0f}" height="{H:.0f}" fill="url(#pat-{a.motif})" opacity="{a.opacity}" mask="url(#m)"/>')
        else:
            out.append(f'<rect id="bg-motif" width="{W:.0f}" height="{H:.0f}" fill="url(#pat-{a.motif})" opacity="{a.opacity}"/>')
    out.append("</svg>")
    open(a.out, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
