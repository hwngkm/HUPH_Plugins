#!/usr/bin/env python3
"""Nhúng lại font ĐẦY ĐỦ (EOT, không subset, không nén) vào .pptx, thay toàn bộ ppt/fonts cũ.
Dùng: nhung_lai_font.py in.pptx out.pptx "Be Vietnam Pro=DIR/BeVietnamPro" "Fira Sans=DIR/FiraSans"
Mỗi tiền tố cần đủ 4 tệp: -Regular.ttf -Bold.ttf -Italic.ttf -BoldItalic.ttf (thiếu kiểu nào thì bỏ kiểu đó).
Chỉ nhúng font có fsType cho phép (0 = installable, 8 = editable)."""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import os, re, struct, sys, zipfile
if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
for _f in sys.argv[1:2]:
    if not _f.startswith("-") and not __import__("os").path.exists(_f): sys.exit(f"File not found: {_f}")
from fontTools.ttLib import TTFont
STY = [("regular", "Regular"), ("bold", "Bold"), ("italic", "Italic"), ("boldItalic", "BoldItalic")]
def u(s): b = s.encode("utf-16le"); return struct.pack("<H", len(b)) + b
def eot(path):
    raw = open(path, "rb").read(); f = TTFont(path); o = f["OS/2"]; g = lambda i: f["name"].getDebugName(i) or ""
    assert o.fsType & 0x2 == 0, f"{path}: fsType={o.fsType} cấm nhúng"
    pan = bytes(getattr(o.panose, k) for k in ["bFamilyType","bSerifStyle","bWeight","bProportion","bContrast","bStrokeVariation","bArmStyle","bLetterForm","bMidline","bXHeight"])
    body = pan + struct.pack("<BBIHH", 1, 1 if o.fsSelection & 1 else 0, o.usWeightClass, o.fsType, 0x504C)
    body += struct.pack("<6I", o.ulUnicodeRange1, o.ulUnicodeRange2, o.ulUnicodeRange3, o.ulUnicodeRange4, o.ulCodePageRange1, o.ulCodePageRange2)
    body += struct.pack("<I", f["head"].checkSumAdjustment) + b"\0" * 16
    for i in (1, 2, 5, 4): body += b"\0\0" + u(g(i))
    body += b"\0\0" + struct.pack("<H", 0) + struct.pack("<IIHHII", 0, 0, 0, 0, 0, 0)
    return struct.pack("<IIII", 16 + len(body) + len(raw), len(raw), 0x00020002, 0) + body + raw
src, dst, *specs = sys.argv[1:]
files = []
for sp in specs:
    fam, pre = sp.split("=", 1); pre = os.path.expanduser(pre)
    for k, suf in STY:
        p = f"{pre}-{suf}.ttf"
        if os.path.exists(p): files.append((fam, k, f"fonts/emb-{os.path.basename(pre)}-{k}.fntdata", p))
zin = zipfile.ZipFile(src); out = zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    n = it.filename
    if n.startswith("ppt/fonts/"): continue
    d = zin.read(n)
    if n == "ppt/presentation.xml":
        x = d.decode("utf8")
        lst = "<p:embeddedFontLst>" + "".join(
            f'<p:embeddedFont><p:font typeface="{fam}" pitchFamily="2" charset="0"/>'
            + "".join(f'<p:{k} r:id="rIdEF{i}"/>' for i, (fm, k, _, _) in enumerate(files) if fm == fam)
            + "</p:embeddedFont>" for fam in dict.fromkeys(f[0] for f in files)) + "</p:embeddedFontLst>"
        x, c = re.subn(r"<p:embeddedFontLst>.*?</p:embeddedFontLst>|<p:embeddedFontLst/>", lst, x, flags=re.S)
        if not c:  # chưa có danh sách: chèn sau notesSz (đúng thứ tự schema)
            x = re.sub(r"(<p:notesSz[^>]*/>)", r"\1" + lst, x, count=1)
        if "embedTrueTypeFonts" not in x: x = x.replace("<p:presentation ", '<p:presentation embedTrueTypeFonts="1" ', 1)
        x = x.replace('saveSubsetFonts="1"', 'saveSubsetFonts="0"'); d = x.encode("utf8")
    elif n == "ppt/_rels/presentation.xml.rels":
        x = re.sub(r'<Relationship [^>]*relationships/font"[^>]*/>', "", d.decode("utf8"))
        x = x.replace("</Relationships>", "".join(f'<Relationship Id="rIdEF{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="{t}"/>' for i, (_, _, t, _) in enumerate(files)) + "</Relationships>")
        d = x.encode("utf8")
    elif n == "[Content_Types].xml" and b'Extension="fntdata"' not in d:
        d = d.replace(b"<Default ", b'<Default Extension="fntdata" ContentType="application/x-fontdata"/><Default ', 1)
    out.writestr(it, d)
for _, _, t, p in files: out.writestr("ppt/" + t, eot(p))
out.close(); print("đã nhúng", len(files), "tệp ->", dst)
