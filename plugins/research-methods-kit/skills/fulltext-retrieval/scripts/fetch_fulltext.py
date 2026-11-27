#!/usr/bin/env python3
"""Find and download legal open-access full text for a list of references, then extract text to read.

Usage:
  fetch_fulltext.py REFS OUTDIR [--email you@uni.edu] [--max N] [--no-pdf]
  fetch_fulltext.py --ids 10.1136/bmj.n71 PMID:33782057 arXiv:2205.01833 OUTDIR

REFS: .txt (one reference per line), .ris, .bib or PubMed/MEDLINE .nbib. Each line may carry a DOI,
PMID, PMCID or arXiv id; lines with none are matched by title on OpenAlex (kept only if the found
title is contained in the line).

Sources, legal open access only (never Sci-Hub, LibGen or similar):
  1. Europe PMC: PMCID, open-access flag and full-text JATS XML (best text for reading)
  2. Unpaywall oa_locations (needs --email or env MAILTO / UNPAYWALL_EMAIL)
  3. OpenAlex locations with a pdf_url
  4. arXiv PDF for arXiv ids
Candidates are tried in order: published version, then accepted, then submitted; publisher before
repository. A download counts only if the bytes start with %PDF.

Writes to OUTDIR: one PDF and one .txt per paper (text from Europe PMC XML when available, else from
the PDF), and manifest.csv with: status, version, licence, source URL and the reason for any gap.
Status: fulltext (PDF and text), text_only (XML text, no PDF), oa_blocked (open-access copy exists
but every host refused the script; open the listed URL in a browser), link_broken (the publisher's own PDF links return 404, or the DOI of an open-access paper is dead), short_document (a PDF of 2 pages or fewer with under 4,000 characters: record sheet, abstract or cover, not the article), closed (no legal open copy:
use library access or ask the author); "+abstract" is appended when the abstract was saved as
NAME.abstract.txt (read it as abstract only, never as the paper), not_found (identifier not resolved), lookup_error (a service
failed, so nothing can be concluded; rerun). Exit 0 if every paper has text, 1 otherwise.
Licence note: open access is not always reuse permission; the licence column says what applies.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse
import csv
import difflib
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

MAILTO = os.environ.get("UNPAYWALL_EMAIL") or os.environ.get("MAILTO") or ""
UA = "fetch-fulltext/0.1 (open-access retrieval for personal reading; mailto:%s)" % (MAILTO or "none")
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"<>\]]+", re.I)
PMID_RE = re.compile(r"(?:PMID[:\-\s]*|pubmed\.ncbi\.nlm\.nih\.gov/)(\d{5,9})", re.I)
PMCID_RE = re.compile(r"\b(PMC\d{5,9})\b", re.I)
ARXIV_RE = re.compile(r"(?:arXiv:\s*|arxiv\.org/(?:abs|pdf)/)(\d{4}\.\d{4,5})(?:v\d+)?", re.I)
ERRORS = []  # service failures for the current paper
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vn_legacy  # noqa: E402  TCVN3 / VNI repair and Vietnamese syllable check


def ocr_pdf(path, max_pages=40, dpi=300):
    """OCR with Tesseract (Vietnamese + English) when the text layer is missing or unrecoverable.
    Returns text, or None if tesseract or its 'vie' data is not installed."""
    import shutil
    import subprocess
    import tempfile
    if not shutil.which("tesseract"):
        return None
    langs = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout.split()
    lang = "+".join(x for x in ("vie", "eng") if x in langs) or None
    if not lang or "vie" not in lang:
        return None
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    out = []
    with pymupdf.open(path) as doc, tempfile.TemporaryDirectory() as td:
        for i, pg in enumerate(doc):
            if i >= max_pages:
                out.append("[OCR stopped after %d pages]" % max_pages)
                break
            img = os.path.join(td, "p.png")
            pg.get_pixmap(dpi=dpi).save(img)
            r = subprocess.run(["tesseract", img, "stdout", "-l", lang, "--psm", "3"], capture_output=True, text=True)
            out.append(r.stdout)
    return "\n\n".join(out)


def http(url, accept="application/json", timeout=40, raw=False, cap=60_000_000, tries=2):
    """Return (status, body). status None means network failure."""
    url = urllib.parse.quote(url, safe=":/?&=%#~+,;@!$'*()[]")  # spaces and non-ASCII in publisher paths
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read(cap + 1)
                if len(body) > cap:
                    return 413, None
                return r.status, (body if raw else body.decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if (e.code == 429 or e.code >= 500) and i + 1 < tries:
                time.sleep(4 * (i + 1))
                continue
            return e.code, None
        except Exception:
            if i + 1 < tries:
                time.sleep(2 * (i + 1))
                continue
            return None, None
    return None, None


def get_json(url):
    st, body = http(url)
    if st is None or st == 429 or (st or 0) >= 500:
        ERRORS.append("%s at %s" % (st or "network error", url.split("?")[0][:70]))
    if st != 200 or not body:
        return None
    try:
        return json.loads(body)
    except ValueError:
        return None


def norm(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return " ".join(re.sub(r"[^\w\s]", " ", "".join(c for c in s if not unicodedata.combining(c))).split())


# ---------- input ----------
def parse_refs(path):
    raw = open(path, encoding="utf-8-sig").read()
    ext = os.path.splitext(path)[1].lower()
    if ext == ".ris":
        lines = []
        for r in re.split(r"(?m)^ER\s+-.*$", raw):
            if r.strip():
                lines.append(" ".join(v for k, v in re.findall(r"(?m)^([A-Z][A-Z0-9])\s+-\s+(.*)$", r) if k in ("TI", "T1", "PY", "DO", "AN", "AU")))
    elif ext == ".bib":
        lines = []
        for r in re.split(r"(?m)^\s*@", raw)[1:]:
            f = dict((k.lower(), v) for k, v in re.findall(r"(\w+)\s*=\s*[{\"](.+?)[}\"]\s*,?\s*$", r, re.M))
            lines.append(" ".join(x for x in (f.get("title", ""), f.get("year", ""), "DOI " + f["doi"] if f.get("doi") else "", "PMID " + f["pmid"] if f.get("pmid") else "", "arXiv:" + f["eprint"] if f.get("eprint") else "") if x))
    elif ext == ".nbib" or re.search(r"(?m)^PMID- \d+", raw):
        lines = []
        for r in re.split(r"\n\s*\n", raw):
            pm = re.search(r"(?m)^PMID- (\d+)", r)
            if not pm:
                continue
            ti = " ".join(re.findall(r"(?m)^(?:TI  - |      )(.*)$", r.split("\nPG  -")[0]))[:300]
            doi = re.search(r"(?m)^(?:LID|AID) - (10\.\S+) \[doi\]", r)
            lines.append("PMID %s %s %s" % (pm.group(1), ("DOI " + doi.group(1)) if doi else "", ti))
    else:
        lines = [l.strip() for l in raw.splitlines()]
    return [l for l in lines if l and not l.startswith("#")]


URL_RE = re.compile(r"https?://\S+")


def ids_of(line):
    it = {"line": line}
    u = URL_RE.search(line)
    if u and not DOI_RE.search(u.group(0)):
        it["url"] = u.group(0).rstrip(".,;)")
    m = DOI_RE.search(line)
    if m:
        it["doi"] = m.group(0).rstrip(".,;)").lower()
    for rx, k in ((PMCID_RE, "pmcid"), (PMID_RE, "pmid"), (ARXIV_RE, "arxiv")):
        m = rx.search(line)
        if m:
            it[k] = m.group(1).upper() if k == "pmcid" else m.group(1)
    if it.get("doi", "").startswith("10.48550/arxiv."):
        it["arxiv"] = it["doi"].split("arxiv.", 1)[1]
    if it.get("arxiv") and not it.get("doi"):
        it["doi"] = "10.48550/arxiv." + it["arxiv"]  # DataCite DOI, indexed by OpenAlex
    return it


# ---------- lookups ----------
def europepmc(it):
    if it.get("pmcid"):
        q = "PMCID:" + it["pmcid"]
    elif it.get("doi"):
        q = 'DOI:"%s"' % it["doi"]
    elif it.get("pmid"):
        q = "EXT_ID:%s AND SRC:MED" % it["pmid"]
    else:
        return None
    d = get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&pageSize=1&query=" + urllib.parse.quote(q))
    res = ((d or {}).get("resultList") or {}).get("result") or []
    return res[0] if res else None


def openalex_by_title(line):
    body = re.sub(r"https?://\S+", "", re.sub(r"^\s*\d+[.)]\s*", "", line))
    segs = [x.strip() for x in re.split(r"\.\s+", body) if len(x.strip()) > 15]
    q = max(segs[:3], key=len) if segs else body
    d = get_json("https://api.openalex.org/works?per-page=5&search=" + urllib.parse.quote(q[:300]) + ("&mailto=" + MAILTO if MAILTO else ""))
    ln = norm(line)
    for w in (d or {}).get("results", []):
        t = norm(w.get("display_name"))
        if len(t) > 15 and (t in ln or difflib.SequenceMatcher(None, t, ln, autojunk=False).find_longest_match(0, len(t), 0, len(ln)).size / len(t) >= 0.9):
            return w
    return None


def openalex_by_doi(doi):
    return get_json("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi) + ("?mailto=" + MAILTO if MAILTO else ""))


def crossref_links(doi):
    """Full-text links the publisher registered with Crossref (many Vietnamese OJS journals do)."""
    d = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi) + ("?mailto=" + MAILTO if MAILTO else ""))
    m = (d or {}).get("message") or {}
    lic = ((m.get("license") or [{}])[0]).get("URL", "")
    return [(l["URL"], "publishedVersion", lic, "crossref link") for l in m.get("link") or []
            if l.get("URL") and l.get("content-type") in ("application/pdf", "unspecified")], m


def page_meta(page):
    def meta(name):
        m = re.search(r'<meta[^>]+name=["\']%s["\'][^>]+content=["\']([^"\']*)' % name, page, re.I) or \
            re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]+name=["\']%s["\']' % name, page, re.I)
        return html.unescape(m.group(1)).strip() if m else ""
    return {"title": meta("citation_title"), "year": (meta("citation_date") or meta("citation_publication_date"))[:4],
            "author": meta("citation_author"), "pdf": meta("citation_pdf_url"), "doi": meta("citation_doi")}


def from_url(url):
    """A landing page or PDF URL for papers without DOI (common for Vietnamese journals before 2012).
    Returns (meta, candidates)."""
    st, body = http(url, accept="text/html,application/pdf,*/*", raw=True, timeout=40, tries=2)
    if st != 200 or not body:
        ERRORS.append("%s at %s" % (st or "network error", url[:70]))
        return {}, []
    if body[:5] == b"%PDF-":
        return {}, [(url, "", "", "given URL")]
    page = body.decode("utf-8", "replace")
    m = page_meta(page)
    c = [(m["pdf"], "publishedVersion", "", "landing page")] if m["pdf"] else []
    # OJS article pages without the meta tag: galley links (article/view/ID/GALLEY), turned into download links
    for g in re.findall(r'href="([^"]+/article/view/\d+/\d+)"', page)[:3]:
        c.append((html.unescape(g).replace("/article/view/", "/article/download/"), "publishedVersion", "", "OJS galley"))
    return m, c


def landing_pdf(doi):
    """Resolve the DOI and read the citation_pdf_url meta tag (Google Scholar convention, used by OJS)."""
    st, page = http("https://doi.org/" + urllib.parse.quote(doi, safe="/:()"), accept="text/html", timeout=30, tries=1)
    if st != 200 or not page:
        return []
    m = re.search(r'<meta[^>]+name=["\']citation_pdf_url["\'][^>]+content=["\']([^"\']+)', page, re.I) or \
        re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']citation_pdf_url', page, re.I)
    return [(html.unescape(m.group(1)), "publishedVersion", "", "landing page")] if m else []


def drive_pdf(body):
    """Some OJS journals (Tạp chí Nghiên cứu Y học) publish the galley as a remote link to a public Google
    Drive file, so the download URL returns the Drive viewer page. Fetch the file itself through Drive's
    public export link, following the virus-scan confirmation form that Drive shows for large files."""
    page = body.decode("utf-8", "replace") if isinstance(body, bytes) else (body or "")
    m = re.search(r"drive\.google\.com/file/d/([\w-]{20,})", page)
    if not m:
        return None, None
    u = "https://drive.google.com/uc?export=download&id=" + m.group(1)
    st, b = http(u, accept="application/pdf,*/*", raw=True, timeout=120, tries=1)
    if st == 200 and b and b[:5] != b"%PDF-":
        t = b.decode("utf-8", "replace")
        f = re.search(r'<form[^>]+action="([^"]+)"', t)
        if f:
            q = dict(re.findall(r'<input[^>]+name="([^"]+)"[^>]+value="([^"]*)"', t))
            st, b = http(html.unescape(f.group(1)) + "?" + urllib.parse.urlencode(q), accept="application/pdf,*/*",
                         raw=True, timeout=180, tries=1)
    return (u, b) if st == 200 and b and b[:5] == b"%PDF-" else (None, None)


def doi_dead_end(doi):
    """Return the URL the DOI lands on when that page is not about the article (no citation meta, no DOI), else ''.
    Old Vietnamese DOIs (prefix 10.3125, early VJOL) now land on the PKP home page."""
    try:
        r = urllib.request.urlopen(urllib.request.Request("https://doi.org/" + urllib.parse.quote(doi, safe="/:()"),
                                                          headers={"User-Agent": UA}), timeout=30)
        page = r.read(400_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return "doi.org %d (DOI not resolvable)" % e.code if e.code in (404, 410) else ""
    except Exception:
        return ""
    if re.search(r'name=["\']citation_(title|doi)', page, re.I) or doi.lower() in page.lower():
        return ""
    return r.url


def text_quality(t):
    """(share of word tokens made only of Vietnamese or ASCII letters, share carrying Vietnamese marks).
    Strict: Latin-1 letters that are not Vietnamese (ö, ä, µ, «) count as bad, so legacy-font text fails."""
    return vn_legacy.quality(t)


def unpaywall(doi):
    if not MAILTO:
        return None
    return get_json("https://api.unpaywall.org/v2/%s?email=%s" % (urllib.parse.quote(doi), urllib.parse.quote(MAILTO)))


VER = {"publishedVersion": 0, "acceptedVersion": 1, "submittedVersion": 2}


def candidates(it, up, oa, extra=()):
    c = list(extra)
    if it.get("arxiv"):
        c.append(("https://arxiv.org/pdf/" + it["arxiv"], "submittedVersion", "arXiv (see arXiv licence)", "arXiv"))
    for l in (up or {}).get("oa_locations") or []:
        if l.get("url_for_pdf"):
            c.append((l["url_for_pdf"], l.get("version") or "", l.get("license") or "", l.get("host_type") or "unpaywall"))
    for l in (oa or {}).get("locations") or []:
        if l.get("pdf_url"):
            c.append((l["pdf_url"], l.get("version") or "", l.get("license") or "", ((l.get("source") or {}).get("display_name") or "openalex")))
    seen, out = set(), []
    for u, v, lic, host in sorted(c, key=lambda x: (VER.get(x[1], 3), x[3] not in ("publisher", "arXiv"))):
        if u not in seen:
            seen.add(u)
            out.append((u, v, lic, host))
    return out


def jats_to_text(xml):
    """JATS to readable text: title, abstract, body with tables as pipe rows, figure captions, references."""
    xml = re.sub(r"(?s)<tex-math\b.*?</tex-math>", " ", xml)          # LaTeX duplicates of formulas
    # typeset convention: an underlined > or < means >= or <=; dropping the tag would change the meaning
    xml = re.sub(r"<underline>\s*&gt;\s*</underline>", "≥", xml)
    xml = re.sub(r"<underline>\s*&lt;\s*</underline>", "≤", xml)
    xml = re.sub(r"(?s)<mml:annotation\b.*?</mml:annotation>", " ", xml)
    title = re.search(r"(?s)<article-title>(.*?)</article-title>", xml)
    abstract = re.search(r"(?s)<abstract\b[^>]*>(.*?)</abstract>", xml)
    body = re.search(r"(?s)<body>(.*?)</body>", xml)
    refs = re.search(r"(?s)<ref-list\b[^>]*>(.*?)</ref-list>", xml)
    def tables(x):
        def one(m):
            t = m.group(0)
            t = re.sub(r"(?s)<label>(.*?)</label>", r"\n\n\1. ", t)
            t = re.sub(r"</t[dh]>", " | ", t)
            t = re.sub(r"</tr>", "\n", t)
            return "\n" + t + "\n"
        x = re.sub(r"(?s)<table-wrap\b.*?</table-wrap>", one, x)
        x = re.sub(r"(?s)<fig\b.*?<caption>(.*?)</caption>.*?</fig>", lambda m: "\n[Figure] " + m.group(1) + "\n", x)
        x = re.sub(r"(?s)<fig\b.*?</fig>", "\n[Figure without caption]\n", x)
        return x
    parts = []
    if title:
        parts.append("# " + title.group(1))
    if abstract:
        parts.append(("" if "<title>" in abstract.group(1) else "## Abstract\n") + abstract.group(1))
    parts.append(tables(body.group(1)) if body else tables(xml))
    if refs:
        parts.append("## References\n" + re.sub(r"</ref>", "\n", refs.group(1)))
    x = "\n\n".join(parts)
    x = re.sub(r"(?s)<title>(.*?)</title>", lambda m: "\n\n## " + m.group(1) + "\n", x)
    x = re.sub(r"</p>|<break/>", "\n\n", x)
    t = html.unescape(re.sub(r"<[^>]+>", " ", x))
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n\s*\n+", "\n\n", t).strip()


def _plain(s_):
    s_ = unicodedata.normalize("NFKD", s_.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in s_ if not unicodedata.combining(c)))


def trim_issue_pdf(text, title):
    """Vietnamese journal PDFs often hold a whole page range of the issue: the end of the previous article,
    this article, the start of the next. Each article opens with an upper-case title block followed by
    'TÓM TẮT'. Keep only the block whose title matches. Returns (text, trimmed?)."""
    lines = text.split("\n")
    tt = [i for i, l in enumerate(lines) if re.fullmatch(r"T[ÓO]M\s*T[ẮA]T\s*\d{0,3}\*?", l.strip(), re.I)]
    if not tt or not title:
        return text, False
    def is_upper(l):
        letters = [c for c in l if c.isalpha()]
        return len(letters) >= 6 and sum(c.isupper() for c in letters) / len(letters) >= 0.7
    def head_start(i):
        # first line of the upper-case title run within 30 lines before a TÓM TẮT line
        j, best = i - 1, None
        while j >= max(0, i - 30):
            if is_upper(lines[j]):
                best = j
                while best - 1 >= max(0, i - 30) and is_upper(lines[best - 1]):
                    best -= 1
                break
            j -= 1
        return best if best is not None else i
    want = _plain(title)
    scored = []
    for k, i in enumerate(tt):
        h = head_start(i)
        block = _plain(" ".join(lines[h:i]))
        scored.append((difflib.SequenceMatcher(None, want, block[:len(want) + 80]).ratio(), k, h))
    sc, k, h = max(scored)
    if sc < 0.45:
        return text, False
    end = len(lines)
    if k + 1 < len(tt):
        end = head_start(tt[k + 1])
    return "\n".join(lines[h:end]).strip(), (h > 0 or end < len(lines))


def pdf_to_text(path):
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    with pymupdf.open(path) as doc:
        return "\n\n".join(vn_legacy.page_text(p) for p in doc)


def slug(meta, it, n):
    au = (meta.get("author") or "").split(" ")[-1] or "ref"
    base = "%02d_%s_%s_%s" % (n, meta.get("year") or "nd", norm(au)[:20], norm(meta.get("title") or it["line"])[:40])
    return re.sub(r"\s+", "-", base).strip("-")


# ---------- main ----------
def process(n, it, out, want_pdf):
    ERRORS.clear()
    row = {"n": n, "input": it["line"][:200], "doi": it.get("doi", ""), "pmid": it.get("pmid", ""), "pmcid": it.get("pmcid", ""),
           "arxiv": it.get("arxiv", ""), "title": "", "year": "", "oa_status": "", "status": "", "version": "", "licence": "",
           "source_url": "", "pdf_file": "", "text_file": "", "text_source": "", "text_ok": "", "text_vi": "", "text_syllables": "", "abstract_file": "", "note": ""}
    url_meta, url_cands = from_url(it["url"]) if it.get("url") else ({}, [])
    if url_meta.get("doi") and not it.get("doi"):
        it["doi"] = url_meta["doi"].lower()
    ep = europepmc(it)
    if ep:
        it.setdefault("doi", (ep.get("doi") or "").lower())
        it.setdefault("pmid", ep.get("pmid") or "")
        it.setdefault("pmcid", ep.get("pmcid") or "")
    oa = openalex_by_doi(it["doi"]) if it.get("doi") else None
    if not oa and not it.get("doi") and not it.get("pmid") and not it.get("arxiv") and not it.get("pmcid") and not it.get("url"):
        oa = openalex_by_title(it["line"])
        if oa and oa.get("doi"):
            it["doi"] = oa["doi"].replace("https://doi.org/", "").lower()
    up = unpaywall(it["doi"]) if it.get("doi") else None
    cr_links, cr = crossref_links(it["doi"]) if it.get("doi") else ([], {})
    if not oa and cr:
        oa = {"display_name": (cr.get("title") or [""])[0], "publication_year": ((cr.get("issued") or {}).get("date-parts") or [[None]])[0][0],
              "authorships": [{"author": {"display_name": " ".join(x for x in ((cr.get("author") or [{}])[0].get("given", ""), (cr.get("author") or [{}])[0].get("family", "")) if x)}}]}
    if url_meta and not oa:
        oa = {"display_name": url_meta.get("title"), "publication_year": url_meta.get("year"),
              "authorships": [{"author": {"display_name": url_meta.get("author", "")}}]}
    au = ((oa or {}).get("authorships") or [{}])[0].get("author", {}).get("display_name", "") if oa else ""
    meta = {"title": (oa or {}).get("display_name") or (ep or {}).get("title") or (up or {}).get("title") or "",
            "year": (oa or {}).get("publication_year") or (ep or {}).get("pubYear") or (up or {}).get("year") or "",
            "author": au or ((ep or {}).get("authorString") or "").split(",")[0]}
    row.update(doi=it.get("doi", ""), pmid=it.get("pmid", ""), pmcid=it.get("pmcid", ""), title=meta["title"][:200], year=meta["year"],
               oa_status=(up or {}).get("oa_status") or ((oa or {}).get("open_access") or {}).get("oa_status") or "")
    if not (ep or oa or up or cr or url_cands or it.get("arxiv")):
        row["status"] = "lookup_error" if ERRORS else "not_found"
        row["note"] = "; ".join(ERRORS[:2]) if ERRORS else "identifier or title not found in Europe PMC, OpenAlex or Unpaywall"
        return row
    name = slug(meta, it, n)
    text = None
    # 1. Europe PMC full-text XML (open-access subset)
    if it.get("pmcid") and (ep or {}).get("isOpenAccess") == "Y":
        st, xml = http("https://www.ebi.ac.uk/europepmc/webservices/rest/%s/fullTextXML" % it["pmcid"], accept="application/xml", tries=4)
        if st != 200 or not xml:
            ERRORS.append("Europe PMC full text %s" % (st or "network error"))
            row["note"] = "Europe PMC has open full text but the download failed (%s); rerun" % (st or "network error")
        if st == 200 and xml and "<body" in xml:
            open(os.path.join(out, name + ".xml"), "w", encoding="utf-8").write(xml)
            text, row["text_source"] = jats_to_text(xml), "Europe PMC JATS XML"
            row["licence"] = (ep or {}).get("license") or ""
    # 2. PDF candidates
    tried = []
    if want_pdf:
        hosts_tried = set()
        cands = url_cands + candidates(it, up, oa)
        # publisher landing page (citation_pdf_url) before Crossref links: some OJS journals registered
        # truncated download URLs with Crossref (seen on tapchiyhocvietnam.vn, 25/11/2026)
        if it.get("doi") and not it.get("arxiv"):
            cands += landing_pdf(it["doi"])
        seen_u = {c[0] for c in cands}
        cands += [c for c in cr_links if c[0] not in seen_u]
        for u, ver, lic, host in cands[:8]:
            h = urllib.parse.urlsplit(u).netloc
            if h in hosts_tried and len(hosts_tried) > 1:
                continue  # one attempt per host is enough to learn it refuses scripts
            hosts_tried.add(h)
            time.sleep(0.5)
            st, body = http(u, accept="application/pdf,*/*", raw=True, timeout=30, tries=2)  # 2nd try only on 429/5xx or network error
            if st is None and h.startswith("www."):
                # some Vietnamese journal sites serve a bad certificate on www. but a valid one without it
                u = u.replace("://www.", "://", 1)
                st, body = http(u, accept="application/pdf,*/*", raw=True, timeout=30, tries=1)
            if st == 200 and body and body[:5] != b"%PDF-" and b"drive.google.com/file/d/" in body:
                du, db = drive_pdf(body)
                if db:
                    u, body = du, db
                    row["note"] = "; ".join(x for x in (row["note"], "galley is a public Google Drive file linked by the journal") if x)
            if st == 200 and body and body[:5] == b"%PDF-" and len(body) > 10_000:
                p = os.path.join(out, name + ".pdf")
                open(p, "wb").write(body)
                row.update(pdf_file=os.path.basename(p), source_url=u, version=ver, licence=row["licence"] or lic)
                if text is None:
                    try:
                        text, row["text_source"] = pdf_to_text(p), "PDF text layer"
                        text, enc, q0, q1 = vn_legacy.repair(text)
                        if enc != "unicode":
                            row["text_source"] += ", converted from %s font encoding (score %.2f to %.2f)" % (enc.upper(), q0, q1)
                        ok = vn_legacy.quality(text)[0]
                        syl = vn_legacy.syllable_score(text)
                        if len(text.strip()) < 500 or ok < 0.85 or (syl is not None and syl < 0.85) or vn_legacy.looks_stripped(text):
                            o = ocr_pdf(p)
                            better = o and len(o.strip()) > 500 and (len(text.strip()) < 500 or vn_legacy.looks_stripped(text) or vn_legacy.quality(o)[0] > ok)
                            if better:
                                text, row["text_source"] = o, "OCR (Tesseract vie+eng): text layer missing or unreadable"
                            elif o is None:
                                row["note"] = "text layer unreadable and Tesseract with Vietnamese data is not installed: read the PDF pages as images"
                        text, cut = trim_issue_pdf(text, meta.get("title") or "")
                        if cut:
                            row["text_source"] += ", trimmed to this article (PDF holds an issue page range)"
                    except Exception as e:
                        row["note"] = "PDF saved but text extraction failed: %s" % e
                break
            why = "not a PDF (HTML page)" if st == 200 else (st or "network error")
            tried.append("%s %s" % (why, u[:90]))
    if text and len(text.strip()) > 500:
        open(os.path.join(out, name + ".txt"), "w", encoding="utf-8").write(text)
        row["text_file"] = name + ".txt"
        row["text_ok"], row["text_vi"] = text_quality(text)
        row["text_syllables"] = vn_legacy.syllable_score(text) if vn_legacy.syllable_score(text) is not None else ""
        if row["text_ok"] < 0.85:
            row["note"] = "; ".join(x for x in (row["note"], "text looks garbled (legacy font or glyph codes): read the PDF pages instead") if x)
    if row["pdf_file"] and row["text_file"]:
        row["status"] = "fulltext"
        try:
            import pymupdf
        except ImportError:
            import fitz as pymupdf
        with pymupdf.open(os.path.join(out, row["pdf_file"])) as _d:
            npages = _d.page_count
        if npages >= 60:
            row["note"] = "; ".join(x for x in (row["note"], "PDF has %d pages: likely a whole issue or supplement, not one article; find the article in its table of contents (first pages) and read only those pages" % npages) if x)
        if npages <= 2 and len(text or "") < 4000:
            row["status"] = "short_document"
            row["note"] = "; ".join(x for x in (row["note"], "PDF has %d page(s) and %d characters: likely a record sheet, abstract or cover, not the full article; check before citing it as full text" % (npages, len(text or ""))) if x)
    elif row["text_file"]:
        row["status"] = "text_only"
        if tried:
            row["note"] = "; ".join(x for x in (row["note"], "no PDF host allowed the download: " + "; ".join(tried[:3])) if x)
    elif row["pdf_file"]:
        row["status"] = "fulltext"
        row["note"] = (row["note"] + "; " if row["note"] else "") + "PDF has no usable text layer (scanned?): OCR needed"
    if not row["text_file"]:
        ab = re.sub(r"<[^>]+>", " ", (ep or {}).get("abstractText") or "")
        inv = (oa or {}).get("abstract_inverted_index") or {}
        if not ab.strip() and inv:
            pos = sorted((i, w) for w, ii in inv.items() for i in ii)
            ab = " ".join(w for _, w in pos)
        if len(ab.strip()) > 200:
            open(os.path.join(out, name + ".abstract.txt"), "w", encoding="utf-8").write(
                "# " + meta["title"] + "\n\nABSTRACT ONLY, full text not obtained\n\n" + html.unescape(ab).strip() + "\n")
            row["abstract_file"] = name + ".abstract.txt"
    if row["text_file"] or row["pdf_file"]:
        pass
    elif tried and all(t.startswith("404 ") for t in tried):
        row["status"] = "link_broken"
        row["note"] = "every PDF link returns 404 (file missing on the publisher site): " + "; ".join(tried[:2]) + "; ask the journal or look for another copy"
    elif tried and row["oa_status"] == "closed":
        row["status"] = "closed"
        row["note"] = "indexes mark it closed; publisher links refused without a subscription: " + "; ".join(tried[:2])
    elif tried:
        row["status"] = "oa_blocked"
        row["source_url"] = tried[0].rsplit(" ", 1)[1]
        row["note"] = "; ".join(x for x in (row["note"], "open copy exists but hosts refused the script; open in a browser: " + "; ".join(tried[:3])) if x)
        if any(t.startswith("429 ") for t in tried):
            row["note"] += "; a host rate-limited the script (429): rerun later before concluding"
    elif ERRORS:
        row["status"], row["note"] = "lookup_error", "; ".join(ERRORS[:2])
    elif row["oa_status"] in ("gold", "diamond", "green", "hybrid", "bronze") and row["doi"] and (dead := doi_dead_end(row["doi"])):
        row["status"] = "link_broken"
        row["note"] = ("indexes mark it open access (%s) but the DOI lands on %s, not the article (dead DOI, common for old "
                       "Vietnamese journals that moved platform); search the journal's current site by title"
                       % (row["oa_status"], dead))
    else:
        row["status"] = "closed"
        row["note"] = "no legal open-access copy found" + ("" if MAILTO else " (Unpaywall skipped: set --email or MAILTO)")
    if row["status"] in ("closed", "oa_blocked", "link_broken") and row["abstract_file"]:
        row["status"] += "+abstract"
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("args", nargs="+", help="REFS OUTDIR, or with --ids: the ids then OUTDIR")
    ap.add_argument("--ids", action="store_true", help="treat all but the last argument as ids (DOI, PMID:n, PMCn, arXiv:id)")
    ap.add_argument("--email", help="contact email for Unpaywall (or set MAILTO)")
    ap.add_argument("--max", type=int, default=200, help="stop after N references")
    ap.add_argument("--no-pdf", action="store_true", help="only fetch Europe PMC text, no PDF downloads")
    a = ap.parse_args()
    global MAILTO, UA
    if a.email:
        MAILTO = a.email
        UA = "fetch-fulltext/0.1 (open-access retrieval for personal reading; mailto:%s)" % MAILTO
    if len(a.args) < 2:
        ap.error("give REFS OUTDIR, or --ids ID [ID...] OUTDIR")
    out = a.args[-1]
    if a.ids:
        lines = a.args[:-1]
    else:
        if not os.path.isfile(a.args[0]):
            ap.error("reference file not found: " + a.args[0])
        lines = parse_refs(a.args[0])
    os.makedirs(out, exist_ok=True)
    if not MAILTO:
        print("note: no --email/MAILTO, so Unpaywall is skipped; coverage will be lower", file=sys.stderr)
    rows = []
    for n, line in enumerate(lines[:a.max], 1):
        r = process(n, ids_of(line), out, not a.no_pdf)
        rows.append(r)
        print("%2d %-12s %s" % (n, r["status"], (r["title"] or r["input"])[:80]), flush=True)
        if r["note"] and r["status"] != "fulltext":
            print("   " + r["note"][:220], flush=True)
    with open(os.path.join(out, "manifest.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["n"])
        w.writeheader()
        w.writerows(rows)
    c = {}
    for r in rows:
        c[r["status"]] = c.get(r["status"], 0) + 1
    print("\nSummary:", ", ".join("%s %d" % kv for kv in sorted(c.items())), "| manifest:", os.path.join(out, "manifest.csv"))
    return 0 if rows and all(r["text_file"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
