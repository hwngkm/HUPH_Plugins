#!/usr/bin/env python3
"""Render pipeline.json + status.json into one self-contained HTML status map.

Usage: python3 render_map.py pipeline.json status.json -o status-map.html

Layout comes from each node's "col" and "row" (grid), so placement is decided
by the author, not guessed. Status is shown by text, shape and colour together
(never colour alone). The page is a snapshot: it shows when it was checked and
does not refresh itself. No JavaScript.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse
import html
import json
import sys

NODE_W, NODE_H, GAP_X, GAP_Y, PAD = 214, 92, 116, 56, 40

# House skin tokens plus status colours checked for >= 4.5:1 on white
T = {"paper": "#ffffff", "paper2": "#f2f7fb", "ink": "#1c2733", "muted": "#5a6b7b",
     "line": "#d5e1ec", "accent": "#0e6ba8", "navy": "#0b2e4f"}
STATUS = {
    "up":            ("Đang chạy",          "#1d6b43", "#e8f3ec", "solid"),
    "degraded":      ("Suy giảm",           "#9a4a0c", "#fbefe4", "solid"),
    "standby":       ("Đang ngủ",           "#6b5600", "#f7f1dc", "solid"),
    "down":          ("Lỗi hoặc ngừng",     "#b3261e", "#fbe9e7", "solid"),
    "stale":         ("Quá hạn",            "#9a4a0c", "#fbefe4", "dashed"),
    "disabled":      ("Tắt theo cấu hình",  "#5a6b7b", "#f2f4f6", "dashed"),
    "unknown":       ("Chưa rõ",            "#5a6b7b", "#ffffff", "dashed"),
    "not_monitored": ("Không giám sát",     "#5a6b7b", "#ffffff", "dotted"),
}
DASH = {"solid": "", "dashed": "6 4", "dotted": "2 4"}


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def shape(status, x, y, c):
    """Small status glyph drawn as SVG so meaning does not rely on colour."""
    if status == "up":
        return '<circle cx="%d" cy="%d" r="5" fill="%s"/>' % (x, y, c)
    if status == "standby":
        return '<circle cx="%d" cy="%d" r="4.5" fill="none" stroke="%s" stroke-width="2"/>' % (x, y, c)
    if status in ("degraded", "stale"):
        return '<path d="M%d %d L%d %d L%d %d Z" fill="%s"/>' % (x, y - 5, x + 5.5, y + 4.5, x - 5.5, y + 4.5, c)
    if status == "down":
        return ('<path d="M%d %d L%d %d M%d %d L%d %d" stroke="%s" stroke-width="2.4" stroke-linecap="round"/>'
                % (x - 4, y - 4, x + 4, y + 4, x + 4, y - 4, x - 4, y + 4, c))
    if status == "disabled":
        return '<path d="M%d %d L%d %d" stroke="%s" stroke-width="2.4" stroke-linecap="round"/>' % (x - 5, y, x + 5, y, c)
    if status == "not_monitored":
        return '<rect x="%d" y="%d" width="9" height="9" fill="none" stroke="%s" stroke-width="1.6" stroke-dasharray="2 2"/>' % (x - 4.5, y - 4.5, c)
    return ('<text x="%d" y="%d" text-anchor="middle" font-size="11" font-weight="700" fill="%s">?</text>'
            % (x, y + 4, c))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pipeline")
    ap.add_argument("status")
    ap.add_argument("-o", "--out", default="status-map.html")
    a = ap.parse_args()
    spec = json.load(open(a.pipeline, encoding="utf-8"))
    st = json.load(open(a.status, encoding="utf-8"))
    bad = [n.get("id", "?") for n in spec["nodes"]
           if not all(isinstance(n.get(k), int) and n.get(k) >= 0 for k in ("col", "row"))]
    if bad:
        sys.exit("render_map: every node needs whole-number grid positions \"col\" and \"row\" (0, 1, 2 ...); "
                 "missing or invalid on: " + ", ".join(map(str, bad)) + ". See references/example-pipeline.json.")
    nodes = {n["id"]: n for n in spec["nodes"]}
    cols = max(n["col"] for n in spec["nodes"]) + 1
    rows = max(n["row"] for n in spec["nodes"]) + 1
    W = PAD * 2 + cols * NODE_W + (cols - 1) * GAP_X
    H = PAD * 2 + rows * NODE_H + (rows - 1) * GAP_Y

    def box(n):
        x = PAD + n["col"] * (NODE_W + GAP_X)
        y = PAD + n["row"] * (NODE_H + GAP_Y)
        return x, y

    svg = []
    svg.append('<defs><marker id="arr" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
               '<polygon points="0 0, 8 3, 0 6" fill="%s"/></marker>'
               '<marker id="arr-off" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
               '<polygon points="0 0, 8 3, 0 6" fill="%s"/></marker></defs>' % (T["muted"], T["line"]))
    # edges first, under nodes
    for e in spec.get("edges", []):
        s, t = nodes[e["from"]], nodes[e["to"]]
        sx, sy = box(s)
        tx, ty = box(t)
        flow = e.get("flow", "main")
        color = T["line"] if flow == "off" else T["muted"]
        dash = {"main": "", "fallback": "6 4", "off": "2 4"}.get(flow, "")
        marker = "arr-off" if flow == "off" else "arr"
        if e.get("route") == "down-left":
            x1 = sx + NODE_W / 2 + e.get("dx", 0)
            y1 = sy + NODE_H
            x2, y2 = tx + NODE_W + 2, ty + NODE_H / 2
            d = "M%.0f %.0f V%.0f H%.0f" % (x1, y1, y2, x2)
            lx, ly = x1, y1 + (y2 - y1) / 2
        elif t["col"] > s["col"]:
            x1, y1 = sx + NODE_W, sy + NODE_H / 2 + e.get("dy1", 0)
            x2, y2 = tx - 2, ty + NODE_H / 2 + e.get("dy2", 0)
            mx = x1 + 18 if e.get("label_pos") == "end" else x1 + (x2 - x1) / 2
            d = "M%.0f %.0f H%.0f V%.0f H%.0f" % (x1, y1, mx, y2, x2)
            lx, ly = mx, (y1 + y2) / 2 if abs(y2 - y1) > 30 else y1 - 8
        elif t["col"] < s["col"]:
            x1, y1 = sx, sy + NODE_H / 2
            x2, y2 = tx + NODE_W + 2, ty + NODE_H / 2
            mx = x1 + (x2 - x1) / 2
            d = "M%.0f %.0f H%.0f V%.0f H%.0f" % (x1, y1, mx, y2, x2)
            lx, ly = mx, (y1 + y2) / 2
        else:
            down = t["row"] > s["row"]
            x1 = sx + NODE_W / 2 + e.get("dx", 0)
            y1 = sy + (NODE_H if down else 0)
            y2 = ty + (-2 if down else NODE_H + 2)
            d = "M%.0f %.0f V%.0f" % (x1, y1, y2)
            lx, ly = x1, (y1 + y2) / 2
        svg.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="%s" marker-end="url(#%s)"/>'
                   % (d, color, dash, marker))
        if e.get("label_pos") == "end":
            lx, ly = mx + (x2 - mx) / 2, y2 - 10
        if e.get("label"):
            lab = esc(e["label"])
            w = 7 * len(e["label"]) + 12
            svg.append('<rect x="%.0f" y="%.0f" width="%d" height="16" rx="3" fill="%s"/>'
                       % (lx - w / 2, ly - 11, w, T["paper"]))
            svg.append('<text x="%.0f" y="%.0f" text-anchor="middle" class="elab" fill="%s">%s</text>'
                       % (lx, ly + 1, T["muted"], lab))
    for n in spec["nodes"]:
        x, y = box(n)
        s = st["nodes"].get(n["id"], {"status": "unknown", "detail": "Chưa chạy kiểm tra"})
        label, c, tint, border = STATUS.get(s["status"], STATUS["unknown"])
        if n.get("kind") == "artifact" and s["status"] == "up":
            label = "Có sẵn"
        focal = n.get("focal")
        stroke = T["accent"] if focal else c
        svg.append('<g><title>%s: %s. %s</title>' % (esc(n["label"]), esc(label), esc(s.get("detail"))))
        svg.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="%s" stroke="%s" stroke-width="%s" stroke-dasharray="%s"/>'
                   % (x, y, NODE_W, NODE_H, T["paper"], stroke, "2" if focal else "1.4", DASH[border]))
        if n.get("tag"):
            svg.append('<text x="%d" y="%d" class="tag" fill="%s">%s</text>' % (x + 12, y + 18, T["muted"], esc(n["tag"])))
        svg.append('<text x="%d" y="%d" class="nname" fill="%s">%s</text>' % (x + 12, y + 38, T["ink"], esc(n["label"])))
        if n.get("sublabel"):
            svg.append('<text x="%d" y="%d" class="sub" fill="%s">%s</text>' % (x + 12, y + 55, T["muted"], esc(n["sublabel"])))
        pw = 10 * len(label) * 0.62 + 30
        py = y + NODE_H - 24
        svg.append('<rect x="%d" y="%d" width="%.0f" height="18" rx="9" fill="%s"/>' % (x + 10, py, pw, tint))
        svg.append(shape(s["status"], x + 21, py + 9, c))
        svg.append('<text x="%d" y="%d" class="badge" fill="%s">%s</text>' % (x + 31, py + 13, c, esc(label)))
        svg.append('</g>')

    checked = st["checked_at"].replace("T", " ")
    path_chips = "".join(
        '<li><span class="chip" style="color:%s;background:%s">%s</span> %s</li>'
        % (STATUS[p["status"]][1], STATUS[p["status"]][2], esc(STATUS[p["status"]][0]), esc(p["name"]))
        for p in st.get("paths", []))
    CHECK_VI = {"hf_space": "Hub API, trạng thái Space", "hf_repo": "Hub API, thông tin repo", "http": "HTTP GET",
                "heartbeat_file": "Tuổi file heartbeat", "static": "Cấu hình có bằng chứng",
                "unknown": "Không kiểm tra được từ đây", "none": "Không có"}

    def status_label(i, v):
        if nodes[i].get("kind") == "artifact" and v["status"] == "up":
            return "Có sẵn"
        return STATUS[v["status"]][0]
    rows_html = "".join(
        "<tr><td>%s</td><td style='color:%s;font-weight:600'>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
        % (esc(nodes[i]["label"]), STATUS[v["status"]][1], esc(status_label(i, v)), esc(v["detail"]),
           esc(CHECK_VI.get(v.get("check_type"), v.get("check_type"))),
           "" if v.get("latency_ms") is None else "%d ms" % v["latency_ms"])
        for i, v in st["nodes"].items())
    legend = "".join(
        '<li><svg width="14" height="14" viewBox="0 0 14 14">%s</svg> %s</li>' % (shape(k, 7, 7, v[1]), esc(v[0]))
        for k, v in STATUS.items())

    page = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
body{margin:0;background:%(paper)s;color:%(ink)s;font-family:'Be Vietnam Pro',system-ui,sans-serif;padding:32px 28px}
.wrap{max-width:%(maxw)dpx;margin:0 auto}
.eyebrow{font-size:12px;letter-spacing:.06em;color:%(muted)s;margin:0 0 6px}
h1{font-size:28px;line-height:36px;margin:0 0 6px;font-weight:700;color:%(navy)s}
.lede{font-size:15px;line-height:24px;color:%(muted)s;margin:0 0 18px;max-width:820px}
.snap{display:inline-block;font-size:13px;padding:6px 10px;border:1px solid %(line)s;border-radius:8px;background:%(paper2)s;margin-bottom:18px}
.diagram{overflow-x:auto;border:1px solid %(line)s;border-radius:12px;background:%(paper)s}
svg text{font-family:'Be Vietnam Pro',system-ui,sans-serif}
.nname{font-size:13px;font-weight:600}.sub{font-size:11px}.tag{font-size:10px;font-weight:600;letter-spacing:.04em}
.badge{font-size:11px;font-weight:600}.elab{font-size:11px}
h2{font-size:18px;line-height:28px;margin:26px 0 8px;color:%(navy)s}
ul.paths,ul.legend{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px 18px;font-size:14px}
.chip{display:inline-block;font-size:12px;font-weight:600;padding:2px 10px;border-radius:9px}
table{border-collapse:collapse;width:100%%;font-size:13px;line-height:20px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid %(line)s;vertical-align:top}
th{background:%(paper2)s;font-weight:600}
.note{font-size:13px;color:%(muted)s;margin-top:18px;line-height:20px}
</style></head><body><div class="wrap">
<p class="eyebrow">%(eyebrow)s</p>
<h1>%(title)s</h1>
<p class="lede">%(subtitle)s</p>
<div class="snap">Ảnh chụp trạng thái lúc <strong>%(checked)s</strong> (%(tz)s). Trang không tự cập nhật.</div>
<div class="diagram"><svg width="%(W)d" height="%(H)d" viewBox="0 0 %(W)d %(H)d" role="img" aria-label="%(title)s">%(svg)s</svg></div>
<h2>Các luồng</h2><ul class="paths">%(paths)s</ul>
<h2>Chi tiết kiểm tra</h2>
<table><thead><tr><th>Thành phần</th><th>Trạng thái</th><th>Kết quả</th><th>Cách kiểm tra</th><th>Thời gian</th></tr></thead><tbody>%(rows)s</tbody></table>
<h2>Chú giải</h2><ul class="legend">%(legend)s</ul>
<p class="note">Nét liền: luồng chính. Nét đứt: luồng dự phòng. Nét chấm: luồng đang tắt. Trạng thái chỉ đến từ phép kiểm tra hoặc cấu hình có bằng chứng, không suy đoán. Luồng lấy trạng thái xấu nhất của các thành phần trong luồng. %(footer)s</p>
</div></body></html>
""" % dict(T, title=esc(spec.get("title", "Pipeline status")), eyebrow=esc(spec.get("eyebrow", "Trạng thái pipeline")),
           subtitle=esc(spec.get("subtitle", "")), checked=esc(checked), tz=esc(st.get("timezone", "")), W=W, H=H,
           svg="".join(svg), paths=path_chips, rows=rows_html, legend=legend, footer=esc(spec.get("footer", "")),
           maxw=max(W + 2, 900))
    open(a.out, "w", encoding="utf-8").write(page)
    print("wrote", a.out, "(%dx%d)" % (W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
