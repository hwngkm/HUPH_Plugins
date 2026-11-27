#!/usr/bin/env python3
"""Kiểm font NHÚNG trong .pptx: đọc payload EOT trong ppt/fonts/*.fntdata, in tên thật (name table),
fsType, số glyph và độ phủ 146 chữ cái tiếng Việt (144 nguyên âm có/không dấu + đ Đ). Tên khai trong presentation.xml có thể sai.
Dùng: kiem_font_nhung.py file.pptx   (thoát mã 1 nếu có tệp thiếu chữ tiếng Việt, tên lệch, hoặc font dùng mà không nhúng)"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import io, re, struct, sys, zipfile, unicodedata
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
for _f in sys.argv[1:2]:
    if not _f.startswith("-") and not __import__("os").path.exists(_f): sys.exit(f"File not found: {_f}")
from fontTools.ttLib import TTFont
VI = sorted({unicodedata.normalize("NFC", b + m) for b in "aăâeêioôơuưyAĂÂEÊIOÔƠUƯY"
            for m in ("", "̀", "́", "̉", "̃", "̣")} | set("đĐ"))
z = zipfile.ZipFile(sys.argv[1]); bad = 0
pres = z.read("ppt/presentation.xml").decode("utf8", "ignore")
rels = z.read("ppt/_rels/presentation.xml.rels").decode("utf8", "ignore")
rid2t = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels)) | {a: b for b, a in re.findall(r'Target="([^"]+)"[^>]*Id="([^"]+)"', rels)}
declared = {}
for fam, body in re.findall(r'<p:embeddedFont><p:font typeface="([^"]+)"[^>]*/>(.*?)</p:embeddedFont>', pres, re.S):
    for sty, rid in re.findall(r'<p:(\w+) r:id="([^"]+)"', body):
        declared["ppt/" + rid2t.get(rid, "?").lstrip("/").removeprefix("ppt/")] = f"{fam} / {sty}"
print("saveSubsetFonts:", re.search(r'saveSubsetFonts="(\d)"', pres).group(1) if 'saveSubsetFonts' in pres else "không đặt")
print(f"{'tệp':38} {'khai báo':28} {'tên thật':28} fsType glyph  thiếu-VI")
for n in sorted(x for x in z.namelist() if x.startswith("ppt/fonts/")):
    b = z.read(n)
    eot, fd, ver, flags = struct.unpack("<IIII", b[:16])
    payload = b[eot - fd:eot] if ver in (0x20001, 0x20002) and eot == len(b) else b
    try:
        if ver in (0x20001, 0x20002) and flags & 0x4: raise ValueError("nén MTX")
        f = TTFont(io.BytesIO(payload)); real = f["name"].getDebugName(4) or "?"
        cmap = f.getBestCmap(); miss = sum(ord(c) not in cmap for c in VI)
        fs = f["OS/2"].fsType; ng = len(f.getGlyphOrder())
    except Exception as e:
        real, miss, fs, ng = f"KHÔNG KIỂM ĐƯỢC ({e}) -> nhúng lại", -1, "?", "?"
    dec = declared.get(n, "không khai báo")
    fam = dec.split(" / ")[0].replace(" ", "").lower()
    lech = fam not in real.replace(" ", "").lower()
    if miss != 0 or lech: bad = 1
    print(f"{n.removeprefix('ppt/fonts/'):38} {dec:28} {real:28} {fs!s:6} {ng!s:6} {miss}{'  <-- TÊN LỆCH' if lech else ''}")
OFFICE = {"Arial", "Calibri", "Cambria", "Times New Roman", "Tahoma", "Verdana", "Segoe UI", "Aptos", "Georgia", "Symbol", "Wingdings"}
used = set(re.findall(r'<a:latin typeface="([^"+][^"]*)"', "".join(z.read(x).decode("utf8", "ignore") for x in z.namelist() if re.match(r"ppt/(slides|slideLayouts|slideMasters)/[^/]+\.xml$", x)))) - OFFICE
emb = set(re.findall(r'<p:font typeface="([^"]+)"', pres))
print("Font Latin ngoài Office được dùng mà không nhúng:", sorted(used - emb) or "không")
if used - emb: bad = 1   # nhung_lai_font.py thay TOÀN BỘ danh sách: họ font nào không truyền vào sẽ mất
sys.exit(bad)
