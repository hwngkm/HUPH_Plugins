#!/usr/bin/env python3
"""Check that references exist and match what they claim to be.

Usage:
  python3 verify_refs.py refs.txt            # one reference per line or numbered list (.txt/.md)
  python3 verify_refs.py refs.bib            # BibTeX
  python3 verify_refs.py refs.json           # [{"title":..., "doi":..., "pmid":..., "arxiv":..., "year":..., "author":...}]
  options: --json out.json   --min-title 0.85

For each reference: resolve DOI (Crossref, then DataCite), PMID (NCBI E-utilities), arXiv id
(DataCite 10.48550), and search the title (OpenAlex, then Crossref). Compare the found title,
year and first author with the reference.

Verdicts
  VERIFIED        identifier or title resolves and title matches (and year within 1 if given)
  RESOLVES        identifier exists but no title in the reference to compare
  FOUND_BY_TITLE  no identifier given; a record with a matching title exists (DOI reported)
  PARTIAL         record found but title, year or author only partly match: check by hand
  ID_MISMATCH     identifier exists but points to a different work (wrong or hijacked id)
  NOT_FOUND       nothing found in Crossref, DataCite, PubMed or OpenAlex. Not proof of
                  fabrication: Vietnamese journals, theses, reports and books are often
                  missing; check the journal site, VJOL or the publisher before deciding.
  UNCHECKED       a lookup failed (network, timeout, rate limit or server error), so a
                  negative result cannot be trusted; rerun later. Never report it as fake.
Notices (printed under the verdict, saved in --json): retraction, expression of concern, correction,
withdrawal and similar updates that Crossref links to the work (field "updated-by", which includes
Retraction Watch data). A verdict says the reference exists; a notice says whether it is still sound.
Exit code 1 if any ID_MISMATCH, NOT_FOUND, retraction or expression of concern, else 2 if any UNCHECKED, else 0. Network: GET only. Set MAILTO=you@example.org
to join the Crossref and OpenAlex polite pools.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse
import difflib
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

UA = "verify-refs/0.1 (reference existence check; mailto:%s)" % os.environ.get("MAILTO", "none")
MAILTO = os.environ.get("MAILTO")
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"<>]+", re.I)
PMID_RE = re.compile(r"PMID:?\s*(\d{5,9})", re.I)
ARXIV_RE = re.compile(r"(?:arXiv:\s*|arxiv\.org/(?:abs|pdf)/)(\d{4}\.\d{4,5})", re.I)


NET_ERRORS = []  # lookups that failed for reasons other than "not found"


def get_json(url, timeout=20, tries=2):
    st, d = _get_json(url, timeout, tries)
    if st is None or st == 429 or st >= 500:
        NET_ERRORS.append((st, url.split("?")[0][:80]))
    return st, d


def _get_json(url, timeout=20, tries=2):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and i + 1 < tries:
                time.sleep(3)
                continue
            return e.code, None
        except Exception:
            if i + 1 < tries:
                time.sleep(1)
                continue
            return None, None
    return None, None


def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s).split()


def sim(a, b):
    a, b = " ".join(norm(a)), " ".join(norm(b))
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def contained(found_title, text):
    """Share of the found title's words that appear, in order, in the reference text."""
    ft, tx = norm(found_title), norm(text)
    if len(ft) < 4 or not tx:
        return 0.0
    m = difflib.SequenceMatcher(None, ft, tx)
    return sum(b.size for b in m.get_matching_blocks()) / len(ft)


def polite(url):
    return url + (("&" if "?" in url else "?") + "mailto=" + urllib.parse.quote(MAILTO) if MAILTO else "")


def crossref_doi(doi):
    st, d = get_json(polite("https://api.crossref.org/works/" + urllib.parse.quote(doi)))
    if st != 200 or not d:
        return None
    m = d["message"]
    yr = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
    au = (m.get("author") or [{}])[0].get("family")
    return {"source": "Crossref", "title": (m.get("title") or [""])[0], "year": yr, "author": au, "doi": m.get("DOI"),
            "updates": updates_of(m)}


def updates_of(m):
    """Retractions, expressions of concern, corrections and other notices that Crossref links to a work
    ("updated-by"; includes the Retraction Watch database since 2023)."""
    out, seen = [], set()
    for u in m.get("updated-by") or []:
        key = (u.get("type"), (u.get("DOI") or "").lower())
        if key in seen:  # the publisher and Retraction Watch often list the same notice
            continue
        seen.add(key)
        dp = ((u.get("updated") or {}).get("date-parts") or [[None]])[0]
        out.append({"type": u.get("type"), "label": u.get("label") or u.get("type"), "doi": u.get("DOI"),
                    "date": "-".join("%02d" % x if i else str(x) for i, x in enumerate(dp) if x), "source": u.get("source")})
    return sorted(out, key=lambda u: u["date"])


def notices(found):
    """Crossref notices for a found record; looks the DOI up when the record came from elsewhere."""
    if not found or not found.get("doi"):
        return []
    if "updates" in found:
        return found["updates"]
    st, d = get_json(polite("https://api.crossref.org/works/" + urllib.parse.quote(found["doi"])))
    return updates_of(d["message"]) if st == 200 and d else []


def datacite_doi(doi):
    st, d = get_json("https://api.datacite.org/dois/" + urllib.parse.quote(doi.lower()))
    if st != 200 or not d:
        return None
    a = d["data"]["attributes"]
    return {"source": "DataCite", "title": (a.get("titles") or [{}])[0].get("title", ""), "year": a.get("publicationYear"),
            "author": (a.get("creators") or [{}])[0].get("familyName"), "doi": a.get("doi")}


def pubmed(pmid):
    st, d = get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid)
    if st != 200 or not d or pmid not in d.get("result", {}):
        return None
    r = d["result"][pmid]
    if r.get("error"):
        return None
    yr = re.match(r"\d{4}", r.get("pubdate", "") or "")
    au = (r.get("authors") or [{}])[0].get("name", "").split(" ")[0]
    doi = next((x["value"] for x in r.get("articleids", []) if x.get("idtype") == "doi"), None)
    return {"source": "PubMed", "title": r.get("title", ""), "year": int(yr.group()) if yr else None, "author": au, "doi": doi}


def search_title(title):
    q = urllib.parse.quote(title[:300])
    st, d = get_json(polite("https://api.openalex.org/works?per-page=5&search=" + q))
    best = None
    if st == 200 and d:
        for w in d.get("results", []):
            s = sim(title, w.get("display_name", ""))
            if not best or s > best[0]:
                au = ((w.get("authorships") or [{}])[0].get("author") or {}).get("display_name", "")
                best = (s, {"source": "OpenAlex", "title": w.get("display_name", ""), "year": w.get("publication_year"),
                            "author": au.split(" ")[-1] if au else None, "doi": (w.get("doi") or "").replace("https://doi.org/", "")})
    if not best or best[0] < 0.9:
        st, d = get_json(polite("https://api.crossref.org/works?rows=5&query.bibliographic=" + q))
        if st == 200 and d:
            for m in d["message"].get("items", []):
                t = (m.get("title") or [""])[0]
                s = sim(title, t)
                if not best or s > best[0]:
                    yr = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
                    best = (s, {"source": "Crossref search", "title": t, "year": yr,
                                "author": (m.get("author") or [{}])[0].get("family"), "doi": m.get("DOI")})
    return best


def looks_like_authors(p):
    """Author list or corporate author: mostly capitalised words, no sentence-case run."""
    words = [w for w in re.split(r"[\s,;]+", p) if w]
    if not words:
        return True
    if re.search(r"\bet al\b|\bvà (cộng sự|cs)\b|\bvà CS\b", p, re.I):
        return True
    caps = sum(1 for w in words if w[0].isupper() or re.fullmatch(r"[A-Z]{1,3}\.?", w))
    initials = sum(1 for w in words if re.fullmatch(r"[A-Z]{1,3}\.?", w))
    if initials >= len(words) / 3:
        return True
    # Title Case titles are mostly capitalised too: an author list is short comma groups, no colon
    groups = [g.split() for g in p.split(",") if g.strip()]
    return caps / len(words) >= 0.85 and ":" not in p and all(len(g) <= 4 for g in groups)


def guess_title(text):
    t = re.sub(r"^\s*(\[\d+\]|\d+[.)]|[-*])\s*", "", text)
    q = re.search(r"[\"\u201c](.{15,300}?)[\"\u201d]", t)
    if q:
        return q.group(1).strip(" .")
    t = DOI_RE.sub("", t)
    parts = [p.strip() for p in re.split(r"\.\s+", t) if p.strip()]
    for p in parts[:3]:
        if len(p.split()) >= 4 and not looks_like_authors(p) and not re.search(r"\b(19|20)\d{2}\b\s*;", p):
            return p.strip(" .")
    # no part long enough to be a title (only authors, journal, year): compare by identifier alone
    cand = [p for p in parts[:3] if not looks_like_authors(p) and len(p.split()) >= 3]
    return max(cand, key=len)[:300] if cand else ""


def guess_year(line):
    for pat in (r"\b((?:19|20)\d{2})\s*;", r"\b((?:19|20)\d{2})\s*\.\s*(?:doi|PMID|ISBN|Available|Report|$)", r"\b((?:19|20)\d{2})\b(?!.*\b(?:19|20)\d{2}\b)"):
        m = re.search(pat, line, re.I)
        if m:
            return m.group(1)
    return None


def parse(path):
    raw = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        return json.loads(raw)
    refs = []
    if path.endswith(".bib"):
        for e in re.findall(r"@\w+\s*\{[^@]+", raw):
            f = dict((k.lower(), v.strip().strip("{}\"")) for k, v in re.findall(r"(\w+)\s*=\s*[{\"](.+?)[}\"]\s*,?\s*\n", e))
            refs.append({"text": e.splitlines()[0], "title": f.get("title", ""), "doi": f.get("doi"), "pmid": f.get("pmid"),
                         "arxiv": f.get("eprint"), "year": f.get("year"), "author": (f.get("author", "").split(",")[0] or None)})
        return refs
    for line in raw.splitlines():
        line = line.strip()
        if len(line) < 25 or line.startswith("#"):
            continue
        doi = DOI_RE.search(line)
        pm = PMID_RE.search(line)
        ax = ARXIV_RE.search(line)
        yr = guess_year(line)
        au = re.match(r"\s*(?:\[\d+\]|\d+[.)]|[-*])?\s*([A-Z][A-Za-zÀ-ỹ'\-]+)", line)
        refs.append({"text": line, "title": guess_title(line),
                     "doi": doi.group().rstrip(".,;)") if doi else None,
                     "pmid": pm.group(1) if pm else None, "arxiv": ax.group(1) if ax else None,
                     "year": yr, "author": au.group(1) if au else None})
    return refs


def check(ref, min_title):
    found, how = None, None
    if ref.get("doi"):
        found = crossref_doi(ref["doi"]) or datacite_doi(ref["doi"])
        how = "doi"
    if not found and ref.get("pmid"):
        found, how = pubmed(ref["pmid"]), "pmid"
    if not found and ref.get("arxiv"):
        found, how = datacite_doi("10.48550/arXiv." + ref["arxiv"]), "arxiv"
    title = ref.get("title") or ""
    if found:
        if not title:
            return "RESOLVES", found, None
        s = max(sim(title, found["title"]), contained(found["title"], ref.get("text", "")))
        ft, tt = norm(found["title"]), norm(title)
        if len(ft) >= 2 and tt[:len(ft)] == ft:
            s = max(s, 0.95)  # database keeps the main title only (subtitle dropped)
        yr_ok = True
        try:
            yr_ok = not ref.get("year") or not found.get("year") or abs(int(ref["year"]) - int(found["year"])) <= 1
        except ValueError:
            pass
        if s >= min_title and yr_ok:
            return "VERIFIED", found, s
        if s < 0.6:
            alt = search_title(title) if len(title) > 15 else None
            if alt and alt[0] >= 0.9 and ref.get("doi") and (alt[1].get("doi") or "").lower() == ref["doi"].lower():
                return "VERIFIED", alt[1], alt[0]
            if alt and alt[0] >= 0.9:
                alt[1]["note"] = "title exists under a different identifier"
                return "ID_MISMATCH", alt[1], alt[0]
            return "ID_MISMATCH", found, s
        return "PARTIAL", found, s
    if ref.get("doi") or ref.get("pmid") or ref.get("arxiv"):
        idnote = "identifier did not resolve"
    else:
        idnote = None
    if len(title) > 15:
        best = search_title(title)
        if best:
            yr_ok = True
            try:
                yr_ok = not ref.get("year") or not best[1].get("year") or abs(int(ref["year"]) - int(best[1]["year"])) <= 1
            except ValueError:
                pass
            if not yr_ok:
                best[1]["note"] = "; ".join(x for x in (idnote, "year differs from the reference") if x)
        if best and best[0] >= 0.9:
            if idnote:
                best[1]["note"] = best[1].get("note") or idnote
                return "ID_MISMATCH", best[1], best[0]
            return ("FOUND_BY_TITLE" if yr_ok else "PARTIAL"), best[1], best[0]
        if best and best[0] >= 0.75:
            if idnote:
                # a dead identifier plus only a loose title match is a likely fabricated or mistyped reference
                best[1]["note"] = (best[1].get("note") or idnote) + "; nearest title is a different record"
                return "NOT_FOUND", best[1], best[0]
            return "PARTIAL", best[1], best[0]
    return "NOT_FOUND", {"note": idnote} if idnote else None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--json")
    ap.add_argument("--min-title", type=float, default=0.85)
    a = ap.parse_args()
    refs = parse(a.file)
    out, bad = [], 0
    for i, r in enumerate(refs, 1):
        NET_ERRORS.clear()
        v, f, s = check(r, a.min_title)
        dead_id = "identifier did not resolve" in ((f or {}).get("note") or "")
        if NET_ERRORS and (v == "NOT_FOUND" or dead_id):
            st, where = NET_ERRORS[0]
            f = dict(f or {}, note="lookup failed (%s at %s); result not trustworthy, rerun" % (st or "network error", where))
            v, s = "UNCHECKED", None
        bad += v in ("ID_MISMATCH", "NOT_FOUND") or (v == "PARTIAL" and "identifier did not resolve" in ((f or {}).get("note") or ""))
        # notices also under ID_MISMATCH: the cited identifier's work may itself be retracted
        ups = notices(f) if v in ("VERIFIED", "RESOLVES", "FOUND_BY_TITLE", "PARTIAL", "ID_MISMATCH") else []
        serious = [u for u in ups if u["type"] in ("retraction", "expression_of_concern", "withdrawal", "removal")]
        bad += bool(serious)
        out.append({"n": i, "verdict": v, "title_similarity": round(s, 2) if s is not None else None, "ref": r, "found": f,
                    "notices": ups})
        ft = (f or {}).get("title", "")
        print("%2d %-14s sim=%s  %s" % (i, v, "%.2f" % s if s is not None else " -- ", r.get("text", r.get("title", ""))[:90]))
        if f and v != "VERIFIED":
            print("   found: %s | %s | %s | doi %s %s" % (f.get("source"), ft[:80], f.get("year"), f.get("doi"),
                                                     "(" + f["note"] + ")" if f.get("note") else ""))
        for u in ups:
            print("   NOTICE %s %s (%s, source %s)" % (u["label"].upper() if u in serious else u["label"], u["date"], u["doi"], u["source"]))
        time.sleep(0.15)
    counts = {}
    for o in out:
        counts[o["verdict"]] = counts.get(o["verdict"], 0) + 1
    print("\nSummary:", ", ".join("%s %d" % kv for kv in sorted(counts.items())))
    partial = [o["n"] for o in out if o["verdict"] == "PARTIAL"]
    if partial:
        print("Check by hand before delivery (PARTIAL: identifier resolves but title differs): refs " + ", ".join(map(str, partial)))
    flagged = [(o["n"], u["label"]) for o in out for u in o["notices"]]
    if flagged:
        print("Notices linked to cited works (retraction or expression of concern: do not cite as sound evidence; "
              "correction: cite the corrected version): " + ", ".join("ref %d %s" % x for x in flagged))
    if a.json:
        json.dump(out, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    unchecked = [o["n"] for o in out if o["verdict"] == "UNCHECKED"]
    if unchecked:
        print("Not checked because a lookup failed, rerun before judging: refs " + ", ".join(map(str, unchecked)))
    return 1 if bad else (2 if unchecked else 0)


if __name__ == "__main__":
    sys.exit(main())
