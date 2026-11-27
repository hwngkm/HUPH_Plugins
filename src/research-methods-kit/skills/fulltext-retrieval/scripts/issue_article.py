#!/usr/bin/env python3
"""List the articles inside a whole-issue PDF, or cut one article out of it.

Older Vietnamese journals (for example Tạp chí Nghiên cứu Y học before 2015) publish one PDF and one
DOI per issue. This finds where each article starts by its upper-case Vietnamese title, found after the previous
article's references and before its own "ĐẶT VẤN ĐỀ" or "TÓM TẮT" heading, so one article can be read on its own pages.

Usage:
  issue_article.py ISSUE.pdf --list                 list articles: PDF page, printed page, title
  issue_article.py ISSUE.pdf "words of the title"   write ISSUE.artNN.txt and ISSUE.artNN.pdf

The match is on title words without diacritics; check the printed title in the output. Text is
repaired like fetch_fulltext.py (TCVN3/VNI, ư shown as ƣ). Pages with no text layer are reported,
not OCRed: run fetch_fulltext.py first or OCR those pages.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vn_legacy  # noqa: E402

try:
    import pymupdf
except ImportError:  # older PyMuPDF
    import fitz as pymupdf

DVD = re.compile(r"^\s*(?:I\.?\s*)?Đ[ẶA]T\s+V[ẤA]N\s+Đ[ỀE]\b|^\s*T[ÓO]M\s*T[ẮA]T\b", re.M)
REFS = re.compile(r"^\s*T[ÀA]I\s+LI[ỆE]U\s+THAM\s+KH[ẢA]O", re.M)
VI_ONLY = re.compile(r"[ĂÂĐÊÔƠƯÁÀẢÃẠẮẰẲẴẶẤẦẨẪẬÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ]")
STOP = re.compile(r"^(?:T[ẠA]P CH[ÍI]|[IVX]+\.|\d+\.|B[ẢA]NG \d|BI[ỂE]U Đ[ỒO]|H[ÌI]NH \d|T[ÓO]M T[ẮA]T|SUMMARY|"
                  r"K[ẾE]T LU[ẬA]N|K[ẾE]T QU[ẢA]\s*$|B[ÀA]N LU[ẬA]N|T[ÀA]I LI[ỆE]U|Đ[ẶA]T V[ẤA]N|Đ[ỐO]I T[ƯỢ]|"
                  r"PH[ƯƠ]+NG PH[ÁA]P\s*$|M[ỤU]C L[ỤU]C|L[ỜO]I (?:C[ẢA]M|N[ÓO]I))")
SUMMARY = re.compile(r"^\s*Summary\s*$.*?^\s*Key\s*words?\s*:[^\n]*(?:\n[^\n]+)?\n", re.M | re.S | re.I)


def plain(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def printed_page(text):
    """Printed page number: a short numeric line among the first or last 4 lines of the page."""
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    for x in lines[:4] + lines[-4:]:
        m = re.match(r"^(\d{1,4})\s{3,}\S", x) or re.search(r"\S\s{3,}(\d{1,4})$", x)  # running header with page no.
        if m:
            return int(m.group(1))
        if re.fullmatch(r"(?:\d ?){1,4}", x):  # "7 1 3" when spaces were rebuilt from word boxes
            return int(x.replace(" ", ""))
    return None


def _caps_title(lines):
    """First run of upper-case lines that reads as a Vietnamese title (has Vietnamese letters)."""
    run, best = [], None
    for x in lines + [""]:
        x = x.strip()
        if len(x) > 3 and x == x.upper() and sum(c.isupper() for c in x) >= 3 and not STOP.match(x) and not re.fullmatch(r"[\d\W]+", x):
            run.append(x)
            continue
        t = " ".join(run)
        words = t.split()
        # an English summary title may hold a Vietnamese name (BẠCH MAI); a Vietnamese title is mostly marked words
        if len(t) >= 20 and words and sum(bool(VI_ONLY.search(w)) for w in words) / len(words) >= 0.25:
            return t
        run = []
    return best


def articles(doc):
    """An article starts at the upper-case Vietnamese title found after the previous article's
    references (or the issue start) and before its own ĐẶT VẤN ĐỀ or TÓM TẮT heading."""
    pages = [vn_legacy.repair(vn_legacy.page_text(p))[0] for p in doc]
    offs, full = [], ""
    for t in pages:
        offs.append(len(full))
        full += t + "\n"
    page_of = lambda pos: max(i for i, o in enumerate(offs) if o <= pos)
    toc_end = max([offs[i] + len(pages[i]) for i in range(min(15, len(pages))) if re.search(r"M[ỤU]C\s+L[ỤU]C", pages[i])] or [0])
    out, prev = [], toc_end
    for m in DVD.finditer(full, toc_end):
        if out and m.start() < out[-1]["_dvd"] + 1500:
            continue  # TÓM TẮT and ĐẶT VẤN ĐỀ of the same article
        refs = [r.end() for r in REFS.finditer(full, prev, m.start())]
        lo = refs[-1] if refs else prev
        seg = full[lo:m.start()]
        title = _caps_title(seg.splitlines())
        if title:
            pos = lo + seg.find(title.split(" ")[0])
            pg = page_of(pos)
        else:
            # two-column pages: the text layer may put the title block after ĐẶT VẤN ĐỀ
            pg = page_of(m.start())
            title = _caps_title(pages[pg].splitlines())
            if not title:
                continue
            pos = offs[pg] + pages[pg].find(title.split(" ")[0])
        out.append({"pdf_page": pg + 1, "printed": printed_page(pages[pg]), "title": re.sub(r"\s+", " ", title)[:200], "_dvd": m.start(), "_pos": pos})
        prev = m.end()
    seen = {}
    for t in pages:
        n = printed_page(t)
        seen[n] = seen.get(n, 0) + 1
    for a in out:  # a number printed on many pages is a running header or logo, not a page number
        if a["printed"] is not None and seen.get(a["printed"], 0) > 3:
            a["printed"] = None
    for k, a in enumerate(out):
        a["end_pdf_page"] = max(a["pdf_page"], out[k + 1]["pdf_page"] - (0 if k + 1 < len(out) and _starts_midpage(doc, out[k + 1]) else 1)) if k + 1 < len(out) else doc.page_count
    articles.full = full
    return out


def _starts_midpage(doc, a):
    """True when the next article's title is not near the top of its page (previous article ends on it)."""
    lines = [x.strip() for x in vn_legacy.page_text(doc[a["pdf_page"] - 1]).splitlines() if x.strip()]
    first = a["title"].split(" ")[0]
    idx = next((i for i, x in enumerate(lines) if x.startswith(first)), 0)
    return idx > 4


def main():
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
    path, query = sys.argv[1], sys.argv[2]
    if not os.path.exists(path):
        sys.exit("file not found: " + path)
    doc = pymupdf.open(path)
    arts = articles(doc)
    empty = [i + 1 for i, p in enumerate(doc) if len(vn_legacy.page_text(p).strip()) < 50]
    if query == "--list":
        for k, a in enumerate(arts, 1):
            print("%3d  pdf p%-4d printed p%-5s  %s" % (k, a["pdf_page"], a["printed"] or "?", a["title"][:110]))
        print("%d articles found (upper-case title before ĐẶT VẤN ĐỀ or TÓM TẮT); %d pages without text: %s" % (len(arts), len(empty), empty[:15]))
        return
    q = set(plain(query).split())
    best = max(arts, key=lambda a: len(q & set(plain(a["title"]).split())) / max(len(q), 1), default=None)
    score = len(q & set(plain(best["title"]).split())) / max(len(q), 1) if best else 0
    if not best or score < 0.6:
        sys.exit("no article title matches %.0f%% of the query words; run with --list" % (score * 100))
    k = arts.index(best) + 1
    first, last = best["pdf_page"], best["end_pdf_page"]
    # cut the text at the titles, not at page edges: articles often start mid-page
    full = articles.full
    nxt = arts[k]["_pos"] if k < len(arts) else len(full)
    text = full[best["_pos"]:nxt]
    # two-column pages: the text layer often puts the previous article's English summary just after the
    # next title. Move a summary found before this article's ĐẶT VẤN ĐỀ out, and take back its own
    # summary if it sits before the next article's ĐẶT VẤN ĐỀ.
    head = full[best["_pos"]:best["_dvd"]]
    moved = [m.group(0) for m in SUMMARY.finditer(head)]
    for x in moved:
        text = text.replace(x, "", 1)
    if k < len(arts):
        nhead = full[arts[k]["_pos"]:arts[k]["_dvd"]]
        own = [m.group(0) for m in SUMMARY.finditer(nhead)]
        if own:
            text = text.rstrip() + "\n\n" + "".join(own)
    text = text.strip() + "\n"
    base = re.sub(r"\.pdf$", "", path, flags=re.I) + ".art%02d" % k
    open(base + ".txt", "w", encoding="utf-8").write(text)
    sub = pymupdf.open()
    sub.insert_pdf(doc, from_page=first - 1, to_page=last - 1)
    sub.save(base + ".pdf")
    gaps = [p for p in empty if first <= p <= last]
    print("article %d: %s\nPDF pages %d to %d (printed from p%s), match %.0f%%%s\nwrote %s.txt (text cut at the titles) and %s.pdf (whole pages, may show neighbours)"
          % (k, best["title"][:150], first, last, best["printed"] or "?", score * 100,
             "; pages without text: %s (read as images)" % gaps if gaps else "", base, base))


if __name__ == "__main__":
    main()
