#!/usr/bin/env python3
"""So mọi con số (chữ trên slide + dữ liệu chart) trên slide (không tính ghi chú) giữa bản đã duyệt và bản mới: số nào mất, số nào mới xuất hiện.
Dùng: so_so_lieu.py ban_cu.pptx ban_moi.pptx   (bỏ qua số trang/ năm nếu cần bằng --bo "2025,2026")"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import re, sys, zipfile, collections
if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
for _f in sys.argv[1:3]:
    if not _f.startswith("-") and not __import__("os").path.exists(_f): sys.exit(f"File not found: {_f}")
def nums(path):
    z = zipfile.ZipFile(path); c = collections.Counter()
    for n in z.namelist():
        if re.match(r"ppt/slides/slide\d+\.xml$", n):
            x = z.read(n).decode("utf8", "ignore")
            t = " ".join("".join(re.findall(r"<a:t>([^<]*)</a:t>", p)) for p in re.findall(r"<a:p>.*?</a:p>", x, re.S))
            for m in re.findall(r"\d+(?:[.,]\d+)*\s*%?", t.replace("\xa0", " ")): c[m.replace(" ", "")] += 1
        elif re.match(r"ppt/charts/chart\d+\.xml$", n):  # số trong biểu đồ gốc (có thể lưu khác dạng, vd 7038 thay 0,7038)
            for m in re.findall(r"<c:v>([-\d.]+)</c:v>", z.read(n).decode("utf8", "ignore")): c["chart:" + m] += 1
    return c
a, b = nums(sys.argv[1]), nums(sys.argv[2])
bo = set(sys.argv[sys.argv.index("--bo") + 1].split(",")) if "--bo" in sys.argv else set()
mat = {k: v for k, v in (a - b).items() if k not in bo}; moi = {k: v for k, v in (b - a).items() if k not in bo}
print("MẤT so với bản cũ:", mat or "không"); print("MỚI so với bản cũ:", moi or "không")
sys.exit(1 if mat or moi else 0)
