#!/usr/bin/env python3
"""Kiểm kê .pptx/.potx: theme màu & font, font thực dùng, layout, transition/animation,
media; kiểm tra đủ 146 chữ cái tiếng Việt. Dùng: pptx_inventory.py file.pptx [--install-fonts]"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import re, sys, zipfile, collections, subprocess, os, urllib.request, unicodedata
if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): print(__doc__); sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
for _f in sys.argv[1:2]:
    if not _f.startswith("-") and not __import__("os").path.exists(_f): sys.exit(f"File not found: {_f}")
VI_TEST = "".join(sorted({unicodedata.normalize("NFC", b + m) for b in "aăâeêioôơuưyAĂÂEÊIOÔƠUƯY"
          for m in ("", "̀", "́", "̉", "̃", "̣")} | set("đĐ")))
GF_RAW = "https://raw.githubusercontent.com/google/fonts/main/{d}/{slug}/METADATA.pb"
SYSTEM_FONTS_VI = {"Arial", "Calibri", "Cambria", "Times New Roman", "Tahoma", "Verdana",
    "Segoe UI", "Aptos", "Georgia", "Trebuchet MS", "Candara", "Corbel", "Consolas"}
SKIP = {"+mj-lt", "+mn-lt", "+mj-ea", "+mn-ea", "+mj-cs", "+mn-cs", ""}

def read(z, n):
    try: return z.read(n).decode("utf8", "ignore")
    except KeyError: return ""

def gf_meta(family):
    slug = re.sub(r"[^a-z0-9]", "", family.lower())
    for d in ("ofl", "apache", "ufl"):
        try:
            t = urllib.request.urlopen(GF_RAW.format(d=d, slug=slug), timeout=10).read().decode()
            return {"dir": d, "slug": slug, "subsets": re.findall(r'subsets:\s*"([^"]+)"', t),
                    "files": re.findall(r'filename:\s*"([^"]+)"', t)}
        except Exception: continue
    return None

def missing_glyphs(family):
    try:
        out = subprocess.run(["fc-match", "-f", "%{family}|%{file}", family],
                             capture_output=True, text=True, timeout=10).stdout
        fam, path = out.split("|", 1)
        if family.lower() not in fam.lower(): return None
        from fontTools.ttLib import TTFont
        cmap = TTFont(path, fontNumber=0).getBestCmap()
        return sum(ord(c) not in cmap for c in VI_TEST)
    except Exception: return None

def install(meta):
    dest = os.path.expanduser("~/.fonts"); os.makedirs(dest, exist_ok=True)
    for f in meta["files"]:
        try: urllib.request.urlretrieve(f"https://raw.githubusercontent.com/google/fonts/main/{meta['dir']}/{meta['slug']}/{f}", os.path.join(dest, f))
        except Exception as e: print(f"! không tải được {f}: {e}")
    subprocess.run(["fc-cache", "-f"], capture_output=True)

def main():
    path, do_install = sys.argv[1], "--install-fonts" in sys.argv
    z = zipfile.ZipFile(path); names = z.namelist()
    theme = read(z, next((n for n in names if re.match(r"ppt/theme/theme\d+\.xml", n)), ""))
    print(f"# Inventory: {os.path.basename(path)}\n\n## Theme colors")
    for s in ["dk1","lt1","dk2","lt2","accent1","accent2","accent3","accent4","accent5","accent6","hlink","folHlink"]:
        m = re.search(rf"<a:{s}>.*?(?:srgbClr val|lastClr)=\"([0-9A-Fa-f]{{6}})\"", theme, re.S)
        print(f"- {s}: #{m.group(1).upper()}" if m else f"- {s}: ?")
    maj = re.search(r"<a:majorFont>\s*<a:latin typeface=\"([^\"]*)\"", theme)
    mnr = re.search(r"<a:minorFont>\s*<a:latin typeface=\"([^\"]*)\"", theme)
    print(f"\n## Theme fonts\n- major: {maj.group(1) if maj else '?'}\n- minor: {mnr.group(1) if mnr else '?'}")
    fonts = collections.Counter(); trans = anim = 0
    slides = [n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n)]
    for n in names:
        if re.match(r"ppt/(slides|slideLayouts|slideMasters)/[^/]+\.xml$", n):
            x = read(z, n)
            for f in re.findall(r"<a:(?:latin|ea|cs|sym) typeface=\"([^\"]*)\"", x): fonts[f] += 1
            if "/slides/" in n:
                trans += bool(re.search(r"<p:transition", x)); anim += bool(re.search(r"<p:timing", x))
    for f in (maj, mnr):
        if f: fonts[f.group(1)] += 1
    layouts = [n for n in names if re.match(r"ppt/slideLayouts/slideLayout\d+\.xml$", n)]
    print(f"\n## Cấu trúc\n- slides: {len(slides)} | layouts: {len(layouts)} | có transition: {trans} | có animation: {anim}")
    ln = [re.search(r'<p:cSld name="([^"]*)"', read(z, l)) for l in layouts]
    print("- layout: " + ", ".join(m.group(1) for m in ln if m))
    media = [n for n in names if n.startswith("ppt/media/")]
    print(f"- media: {len(media)} " + str(dict(collections.Counter(os.path.splitext(m)[1].lower() for m in media))))
    print("\n## Font & tiếng Việt\n| Font | Lượt | GF có 'vietnamese' | Glyph local | Kết luận |\n|---|---|---|---|---|")
    for f, c in fonts.most_common():
        if f in SKIP: continue
        base = re.sub(r"(\s+(Bold|Italics?|Light|Medium|SemiBold|ExtraBold|Black|Thin|Regular))+$", "", f)  # Canva ghi "Roboto Bold"
        meta = gf_meta(f) or (gf_meta(base) if base != f else None)
        gf = ("có" if "vietnamese" in meta["subsets"] else "KHÔNG") if meta else "không phải GF"
        if do_install and meta: install(meta)
        miss = missing_glyphs(f)
        if miss is None and base != f: miss = missing_glyphs(base)
        loc = "không cài" if miss is None else ("đủ 146/146" if miss == 0 else f"THIẾU {miss}/{len(VI_TEST)}")
        if miss: v = "THAY FONT"
        elif miss == 0 or gf == "có": v = "OK"
        elif f in SYSTEM_FONTS_VI and not meta: v = "OK (font hệ thống)"
        elif gf == "KHÔNG": v = "THAY FONT"
        else: v = "KIỂM TRA TAY"
        print(f"| {f} | {c} | {gf} | {loc} | {v} |")

if __name__ == "__main__": main()
