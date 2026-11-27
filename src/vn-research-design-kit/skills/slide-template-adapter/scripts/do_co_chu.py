#!/usr/bin/env python3
"""Đo cỡ chữ THẬT từ PDF xuất từ deck (đã gồm autofit/co chữ). In mỗi trang: trung vị, % ký tự dưới ngưỡng,
cỡ nhỏ nhất (bỏ 10% đáy trang = dải chân trang); quy đổi về khung 13,33" để so giữa deck 10" (Slidesgo/Google Slides) và 13,33" (PowerPoint).
Dùng: do_co_chu.py deck.pdf [nguong_quy_doi=16]"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import sys, statistics, warnings; warnings.filterwarnings("ignore"); import fitz
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
for _f in sys.argv[1:2]:
    if not _f.startswith("-") and not __import__("os").path.exists(_f): sys.exit(f"File not found: {_f}")
doc = fitz.open(sys.argv[1]); th = float(sys.argv[2]) if len(sys.argv) > 2 else 16
w_in = doc[0].rect.width / 72; k = 13.333 / w_in
print(f'khung {w_in:.2f}" -> hệ số quy đổi x{k:.2f}; ngưỡng {th}pt quy đổi = {th/k:.1f}pt thật')
print("trang  trung_vị_thật  quy_đổi  %ký_tự<ngưỡng  nhỏ_nhất_thật")
for i, p in enumerate(doc, 1):
    sz = [round(s["size"], 1) for b in p.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if s["bbox"][1] < 0.9 * p.rect.height for _ in s["text"].strip()]  # bỏ dải chân trang
    if not sz: print(f"{i:>5}  (không có chữ)"); continue
    med = statistics.median(sz); low = sum(s * k < th - 0.25 for s in sz) / len(sz)
    print(f"{i:>5}  {med:>12.1f}  {med*k:>7.1f}  {low:>13.0%}  {min(sz):>13.1f}{'  <--' if med*k < th - 0.25 else ''}")
