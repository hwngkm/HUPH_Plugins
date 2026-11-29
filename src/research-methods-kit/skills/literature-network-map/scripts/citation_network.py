#!/usr/bin/env python3
"""Map how the papers of a literature review cite each other, how similar they are, and how
influential each is, from open scholarly data. Output: an interactive self-contained HTML map,
CSV node and edge tables, GraphML (Gephi), VOSviewer map and network files, and a Markdown report.

Usage
  citation_network.py - OUTDIR --query "dengue knowledge attitude practice Vietnam" --n 30
  citation_network.py - OUTDIR --origin 10.1136/bmj.n71 [--origin-n 40]   (Connected Papers style)
  citation_network.py refs.txt OUTDIR [--resolve-titles] [--top 15] [--max-citing 2000]
                      [--no-s2] [--no-icite] [--sim-floor 0.80] [--sim-k 3] [--title "..."]
Input: one reference per line (any style) with a DOI, a PMID ("PMID: 123"), an OpenAlex id
("W123") or, with --resolve-titles, only a title (matched in OpenAlex and accepted only when
the OpenAlex title is found almost verbatim in the line). Unmatched lines are listed, never guessed.

Sources (all open)
  OpenAlex (CC0): metadata, references, citing works, cited_by_count, FWCI, citation percentile,
    retraction flag. Requires a free API key since 13 Feb 2026: set OPENALEX_API_KEY (and optionally
    OPENALEX_MAILTO). Batch lookups cost few credits; citing-work pages cost one list call each.
  Semantic Scholar: influential citation count, TLDR and SPECTER2 embeddings for content similarity.
    Optional key: S2_API_KEY. Credit Semantic Scholar when the map is shown publicly.
  NIH iCite (public domain): Relative Citation Ratio (RCR) and NIH percentile for PubMed papers.

Edges
  cites       A cites B (both in the map), from OpenAlex referenced_works.
  coupling    bibliographic coupling: A and B share references; weight = shared / sqrt(refsA * refsB).
  cocitation  A and B are cited together by the same later works (from up to --max-citing citing
              works of the seeds); weight = co-citing works / sqrt(citingA * citingB).
  similar     content similarity: cosine of SPECTER2 embeddings, kept for each paper's --sim-k
              nearest neighbours above --sim-floor.
Nodes: seeds (the input) plus suggestions: "top cited" (works most often cited by the seeds) and
"top citing" (later works citing the most seeds), --top of each, as in Local Citation Network.
Clusters: Louvain communities (seed 42) on the combined undirected graph.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, csv, difflib, html, json, math, os, re, sys, time, unicodedata
import urllib.parse, urllib.request
from collections import Counter, defaultdict

import networkx as nx

OA = "https://api.openalex.org"
S2 = "https://api.semanticscholar.org/graph/v1/paper/batch"
ICITE = "https://icite.od.nih.gov/api/pubs"
SELECT = ("id,doi,ids,display_name,publication_year,type,authorships,primary_location,cited_by_count,fwci,"
          "citation_normalized_percentile,referenced_works,referenced_works_count,is_retracted,open_access,primary_topic")
UA = "citation_network.py (research-methods-kit)"


def log(*a):
    print(*a, file=sys.stderr)


CACHE = None  # set to OUTDIR/.cache in main(); reruns reuse answers


def get(url, data=None, headers=None, tries=5):
    import hashlib
    key = hashlib.sha1((url.split("api_key=")[0] + json.dumps(data)).encode()).hexdigest()
    if CACHE:
        fp = os.path.join(CACHE, key + ".json")
        if os.path.exists(fp):
            return json.load(open(fp, encoding="utf-8"))
    h = {"User-Agent": UA, **(headers or {})}
    body = json.dumps(data).encode() if data is not None else None
    if body:
        h["Content-Type"] = "application/json"
    optional = "semanticscholar" in url or "icite" in url  # enrichment only: never fatal
    res = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=body, headers=h)
            with urllib.request.urlopen(req, timeout=60) as r:
                res = json.loads(r.read().decode())
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                wait = float(e.headers.get("Retry-After") or 0) or 2 ** i * 2
                log(f"  HTTP {e.code}, retry in {wait:.0f}s")
                time.sleep(min(wait, 60))
                continue
            if e.code == 404:
                return None
            log(f"  HTTP {e.code} for {url.split('?')[0]}")
            if optional:
                log("  optional source unavailable (key, quota or outage); continuing without it")
                return None
            raise
        except urllib.error.URLError:
            if i < tries - 1:
                time.sleep(2 ** i)
                continue
            if optional:
                return None
            raise
    if CACHE and res is not None:
        os.makedirs(CACHE, exist_ok=True)
        json.dump(res, open(os.path.join(CACHE, key + ".json"), "w", encoding="utf-8"))
    return res


def oa_url(path, **params):
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    if os.environ.get("OPENALEX_MAILTO"):
        params["mailto"] = os.environ["OPENALEX_MAILTO"]
    return f"{OA}{path}?{urllib.parse.urlencode(params, safe=':|,')}"


GLYPH_FIX = {"\u2014": "-", "\u2013": "-", "\u2010": "-", "\u2011": "-", "\u2026": "...", "\u00b7": ",", "\u2022": ",",
             "\u2192": "->", "\u2190": "<-"}


def clean(s):
    """House style: no dash or arrow glyphs in output text, even inside source titles."""
    if not s:
        return s
    for k, v in GLYPH_FIX.items():
        s = s.replace(k, v)
    return s


def short(wid):
    return wid.rsplit("/", 1)[-1] if wid else wid


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


# ---------- input ----------
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"<>]+", re.I)
PMID_RE = re.compile(r"PMID[:\-]?\s*(\d{5,9})", re.I)
OAID_RE = re.compile(r"\b(W\d{6,12})\b")


def parse_input(path):
    """Plain text (one reference per line), RIS (records end with 'ER  -'), BibTeX (records start with '@')
    or PubMed/MEDLINE export (.nbib or .txt with 'PMID- ' lines)."""
    raw = open(path, encoding="utf-8-sig").read()
    ext = os.path.splitext(path)[1].lower()
    if ext == ".nbib" or re.search(r"(?m)^PMID- \d+", raw):
        lines = []
        for r in re.split(r"\n\s*\n", raw):
            pm = re.search(r"(?m)^PMID- (\d+)", r)
            if pm:
                ti = " ".join(re.findall(r"(?m)^(?:TI  - |      )(.*)$", r.split("\nPG  -")[0]))[:300]
                doi = re.search(r"(?m)^(?:LID|AID) - (10\.\S+) \[doi\]", r)
                lines.append("PMID %s %s %s" % (pm.group(1), ("DOI " + doi.group(1)) if doi else "", ti))
    elif ext == ".ris":
        recs = [r for r in re.split(r"(?m)^ER\s+-.*$", raw) if r.strip()]
        lines = []
        for r in recs:
            f = dict(re.findall(r"(?m)^([A-Z][A-Z0-9])\s+-\s+(.*)$", r))
            ti = f.get("TI") or f.get("T1") or ""
            lines.append(" ".join(x for x in (f.get("AU", ""), ti, f.get("PY", ""), "DOI " + f["DO"] if f.get("DO") else "", f.get("AN", "")) if x))
    elif ext == ".bib":
        lines = []
        for r in re.split(r"(?m)^\s*@", raw)[1:]:
            get_ = lambda k: (re.search(k + r"\s*=\s*[{\"](.+?)[}\"]\s*,?\s*$", r, re.I | re.M) or [None, ""])[1]
            lines.append(" ".join(x for x in (get_("author"), get_("title"), get_("year"), "DOI " + get_("doi") if get_("doi") else "", "PMID " + get_("pmid") if get_("pmid") else "") if x))
    else:
        lines = [l.strip() for l in raw.splitlines()]
    items = []
    for line in lines:
        if not line or line.startswith("#"):
            continue
        it = {"n": len(items) + 1, "line": line}
        m = DOI_RE.search(line)
        if m:
            it["doi"] = m.group(0).rstrip(".,;)]}").lower()
        m = PMID_RE.search(line)
        if m:
            it["pmid"] = m.group(1)
        m = OAID_RE.search(line)
        if m:
            it["oa"] = m.group(1)
        items.append(it)
    return items


def fetch_works(key, values):
    """Batch fetch OpenAlex works by filter key (openalex, doi, pmid), 50 per call."""
    out = []
    values = [v for v in values if v]
    for i in range(0, len(values), 50):
        chunk = values[i:i + 50]
        r = get(oa_url("/works", filter=f"{key}:" + "|".join(chunk), select=SELECT, per_page=200))
        out += (r or {}).get("results", [])
    return out


def resolve(items, resolve_titles):
    by_doi = {w["doi"].replace("https://doi.org/", "").lower(): w for w in fetch_works("doi", [i.get("doi") for i in items]) if w.get("doi")}
    by_pmid = {}
    for w in fetch_works("pmid", [i["pmid"] for i in items if i.get("pmid") and not i.get("doi")]):
        p = (w.get("ids") or {}).get("pmid", "")
        by_pmid[p.rsplit("/", 1)[-1]] = w
    by_oa = {short(w["id"]): w for w in fetch_works("openalex", [i.get("oa") for i in items if i.get("oa")])}
    for it in items:
        w = by_doi.get(it.get("doi", "")) or by_pmid.get(it.get("pmid", "")) or by_oa.get(it.get("oa", ""))
        if w:
            it["work"], it["how"] = w, "id"
        elif resolve_titles:
            line_n = norm(it["line"])
            body = re.sub(r"^\s*\d+[.)]\s*", "", it["line"])
            body = re.sub(r"https?://\S+", "", body)
            segs = [x.strip() for x in re.split(r"\.\s+", body) if x.strip()]
            guess = max(segs[:3], key=len) if segs else body  # Vancouver: authors. Title. Journal...
            for q in (guess, body[:300]):
                r = get(oa_url("/works", search=q[:300], select=SELECT, per_page=8)) or {}
                for cand in r.get("results", []):
                    t = norm(cand.get("display_name"))
                    if len(t) < 15:
                        continue
                    sm = difflib.SequenceMatcher(None, t, line_n, autojunk=False)
                    blk = sm.find_longest_match(0, len(t), 0, len(line_n))
                    if t in line_n or blk.size / len(t) >= 0.9:
                        it["work"], it["how"] = cand, "title"
                        break
                if it.get("work"):
                    break
    return items


# ---------- origin mode (Connected Papers style) ----------
def origin_items(args):
    """One origin paper: rank the papers around it by similarity to it (co-citation plus
    bibliographic coupling, as Connected Papers describes its graph) and return the origin and the
    top --origin-n as the input set. Writes origin_candidates.csv with every scored candidate."""
    v = args.origin.strip()
    m_doi, m_pm, m_oa = DOI_RE.search(v), PMID_RE.search(v) or re.fullmatch(r"\d{5,9}", v), OAID_RE.search(v)
    if m_oa:
        found = fetch_works("openalex", [m_oa.group(1)])
    elif m_doi:
        found = fetch_works("doi", [m_doi.group(0).rstrip(".,;)]}").lower()])
    elif m_pm:
        found = fetch_works("pmid", [m_pm.group(1) if m_pm.groups() else m_pm.group(0)])
    else:
        sys.exit("--origin needs a DOI, a PMID or an OpenAlex id (W...)")
    if not found:
        sys.exit("origin paper not found in OpenAlex: " + v)
    o = found[0]
    oid = o["id"]
    R = set(o.get("referenced_works") or [])
    C = fetch_citing([oid], args.max_citing)
    log(f"origin: {clean(o.get('display_name'))[:80]} ({o.get('publication_year')}); {len(R)} references, "
        f"{len(C)} citing works scanned (cap {args.max_citing}, OpenAlex counts {o.get('cited_by_count')})")
    # co-citation with the origin: how many citing works also cite x (reaches second-order papers)
    cocit = Counter(r for c in C for r in (c.get("referenced_works") or []) if r != oid)
    pool = {c["id"]: c for c in C}
    need = [x for x in list(R) + [k for k, _ in cocit.most_common(args.origin_pool)] if x not in pool and x != oid]
    for w in fetch_works("openalex", [short(x) for x in dict.fromkeys(need)]):
        pool[w["id"]] = w
    rows = []
    for k, w in pool.items():
        refs = set(w.get("referenced_works") or [])
        cp, co = len(R & refs), cocit.get(k, 0)
        if cp + co < args.min_shared:
            continue
        cpn = cp / math.sqrt(len(R) * len(refs)) if cp else 0.0
        con = co / math.sqrt(len(C) * max(w.get("cited_by_count") or 0, co)) if co else 0.0
        rel = "cites origin" if oid in refs else "cited by origin" if k in R else "second order"
        rows.append({"id": k, "work": w, "coupling": cp, "cocitation": co, "coupling_w": round(cpn, 4),
                     "cocitation_w": round(con, 4), "score": round(cpn + con, 4), "relation": rel})
    rows.sort(key=lambda r: (-r["score"], -(r["coupling"] + r["cocitation"])))
    chosen = rows[:args.origin_n]
    log(f"origin pool: {len(pool)} works with reference lists, {len(rows)} share at least {args.min_shared} "
        f"references or co-citations with the origin; kept {len(chosen)}")
    with open(os.path.join(args.out, "origin_candidates.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["rank", "kept", "openalex", "year", "title", "doi", "relation", "shared_refs", "co_cited", "coupling_w", "cocitation_w", "score"])
        for i, r in enumerate(rows, 1):
            w = r["work"]
            wr.writerow([i, int(i <= args.origin_n), short(r["id"]), w.get("publication_year"), clean(w.get("display_name") or ""),
                         (w.get("doi") or "").replace("https://doi.org/", ""), r["relation"], r["coupling"], r["cocitation"],
                         r["coupling_w"], r["cocitation_w"], r["score"]])
    args._origin = {"id": oid, "refs": len(R), "citing": len(C), "pool": len(pool), "scored": len(rows),
                    "scores": {r["id"]: r for r in chosen}}
    items = [{"n": 1, "line": o.get("display_name") or "", "work": o, "how": "origin"}]
    # citing works were fetched with few fields; fetch the kept ones in full
    full = {w["id"]: w for w in fetch_works("openalex", [short(r["id"]) for r in chosen if "authorships" not in r["work"]])}
    for i, r in enumerate(chosen, 2):
        w = full.get(r["id"], r["work"])
        items.append({"n": i, "line": w.get("display_name") or "", "work": w, "how": "origin-similar"})
    return items


# ---------- enrichment ----------
def fetch_citing(seed_ids, cap, newest_first=False):
    """Works citing any seed: id, year, title, references. Cursor paging, capped."""
    out, seen = [], set()
    for i in range(0, len(seed_ids), 50):
        chunk = [short(s) for s in seed_ids[i:i + 50]]
        # cursor paging needs an API key; page paging (up to 10,000 results) works without one
        keyed = bool(os.environ.get("OPENALEX_API_KEY"))
        cursor, page = "*", 1
        while len(out) < cap:
            params = dict(filter="cites:" + "|".join(chunk), per_page=200,
                          select="id,display_name,publication_year,cited_by_count,referenced_works,doi")
            if newest_first:
                params["sort"] = "publication_date:desc"  # monitor: the cap must keep the newest works
            if keyed:
                params["cursor"] = cursor
            else:
                params["page"] = page
            r = get(oa_url("/works", **params))
            if not r or not r.get("results"):
                break
            for w in r["results"]:
                if w["id"] not in seen:
                    seen.add(w["id"]); out.append(w)
            cursor = r.get("meta", {}).get("next_cursor")
            page += 1
            if (keyed and not cursor) or (not keyed and (page - 1) * 200 >= min(r["meta"].get("count", 0), 10000)):
                break
    return out[:cap]


def s2_enrich(works):
    ids, keys = [], []
    for w in works:
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        pmid = ((w.get("ids") or {}).get("pmid") or "").rsplit("/", 1)[-1]
        if doi:
            ids.append("DOI:" + doi); keys.append(w["id"])
        elif pmid:
            ids.append("PMID:" + pmid); keys.append(w["id"])
    hdr = {"x-api-key": os.environ["S2_API_KEY"]} if os.environ.get("S2_API_KEY") else {}
    out = {}
    for i in range(0, len(ids), 400):
        r = get(f"{S2}?fields=paperId,citationCount,influentialCitationCount,tldr,embedding.specter_v2",
                data={"ids": ids[i:i + 400]}, headers=hdr) or []
        for k, p in zip(keys[i:i + 400], r):
            if p:
                out[k] = p
        time.sleep(1.1)
    return out


def icite_enrich(works):
    pm = {}
    for w in works:
        p = ((w.get("ids") or {}).get("pmid") or "").rsplit("/", 1)[-1]
        if p:
            pm[p] = w["id"]
    out = {}
    keys = list(pm)
    for i in range(0, len(keys), 200):
        r = get(f"{ICITE}?pmids={','.join(keys[i:i + 200])}&fl=pmid,relative_citation_ratio,nih_percentile,citation_count,year") or {}
        for d in r.get("data", []):
            out[pm.get(str(d.get("pmid")))] = d
    return out


def crossref_notices(works):
    """Retractions, expressions of concern, corrections and withdrawals that Crossref links to each work
    ("updated-by"; includes Retraction Watch data). Same source as claim-verification's verify_refs.py."""
    dois = {}
    for w in works:
        d = (w.get("doi") or "").replace("https://doi.org/", "").lower()
        if d:
            dois[d] = w["id"]
    out, keys = {}, list(dois)
    mt = os.environ.get("MAILTO") or os.environ.get("OPENALEX_MAILTO")
    mail = ("&mailto=" + mt) if mt else ""
    for i in range(0, len(keys), 20):
        flt = ",".join("doi:" + urllib.parse.quote(k, safe="/:()") for k in keys[i:i + 20])
        try:
            r = get(f"https://api.crossref.org/works?filter={flt}&rows=20{mail}", tries=3) or {}
        except Exception as e:  # enrichment only
            log(f"  Crossref notices unavailable ({e}); continuing without them")
            return out
        for m in (r.get("message") or {}).get("items", []):
            seen, ups = set(), []
            for u in m.get("updated-by") or []:
                key = (u.get("type"), (u.get("DOI") or "").lower())
                if key in seen:
                    continue
                seen.add(key)
                dp = ((u.get("updated") or {}).get("date-parts") or [[None]])[0]
                ups.append({"type": u.get("type"), "label": u.get("label") or u.get("type"), "doi": u.get("DOI"),
                            "date": "-".join("%02d" % x if j else str(x) for j, x in enumerate(dp) if x)})
            if ups:
                out[dois.get((m.get("DOI") or "").lower())] = sorted(ups, key=lambda u: u["date"])
        time.sleep(0.2)
    return out


NOTICE_VI = {"retraction": "thu hồi", "expression_of_concern": "expression of concern", "correction": "đính chính",
             "erratum": "đính chính", "corrigendum": "đính chính", "withdrawal": "rút bài", "removal": "gỡ bài"}


def notice_text(ups):
    seen, out = set(), []
    for u in ups:  # Correction and Erratum records for the same notice read the same in Vietnamese
        t = f"{NOTICE_VI.get(u['type'], u['label'])} {u['date']} ({(u['doi'] or '').lower()})"
        if t not in seen:
            seen.add(t)
            out.append(t)
    return "; ".join(out)


# ---------- graph ----------
STOP = set("dengue fever sot xuat huyet a an the of and or in on for to with by from at as is are was were be among using use based study studies "
           "analysis review systematic meta new its their into than vs versus between during after before "
           "va cua cac nhung trong tai cho voi mot den nguoi va ve theo nam".split())


def _terms(title):
    """Unigrams and bigrams, accents kept; Vietnamese meaning sits in two-syllable words."""
    w = [x for x in re.findall(r"\w+", (title or "").lower()) if not x.isdigit()]
    ok = lambda x: norm(x) not in STOP and len(norm(x)) > 2
    uni = [x for x in w if ok(x)]
    bi = [f"{a} {b}" for a, b in zip(w, w[1:]) if ok(a) and ok(b) or (len(norm(a)) > 1 and len(norm(b)) > 1 and norm(a) not in STOP and norm(b) not in STOP)]
    return uni, bi


def cluster_terms(titles, all_titles, k=3):
    df = Counter()
    for ti in all_titles:
        u, b = _terms(ti)
        df.update(set(u) | set(b))
    tf = Counter()
    for ti in titles:
        u, b = _terms(ti)
        tf.update(u)
        tf.update({x: 1.5 for x in b})  # prefer phrases
    N = len(all_titles)
    sc = {t: c * math.log(1 + N / df[t]) for t, c in tf.items() if df[t] >= 1}
    out = []
    for t, _ in sorted(sc.items(), key=lambda x: -x[1]):
        if any(t in o or o in t for o in out):
            continue
        out.append(t)
        if len(out) == k:
            break
    return out


def layout(G):
    """Giant component in the main area (x 0..0.8), smaller components stacked in a right column."""
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    pos = {}

    def fit(nodes, x0, y0, w, h):
        H = G.subgraph(nodes)
        if len(nodes) == 1:
            p = {next(iter(nodes)): (0.5, 0.5)}
        else:
            try:  # kamada_kawai needs scipy; without it fall back to a seeded spring layout
                p = nx.kamada_kawai_layout(H, weight=None) if len(nodes) <= 120 else nx.spring_layout(H, seed=42)
            except ImportError:
                p = nx.spring_layout(H, seed=42)
            p = nx.spring_layout(H, pos=p, weight="weight", seed=42, iterations=60, k=1.2 / math.sqrt(len(nodes)))
        xs = [v[0] for v in p.values()]; ys = [v[1] for v in p.values()]
        sx = (max(xs) - min(xs)) or 1; sy = (max(ys) - min(ys)) or 1
        for n, (x, y) in p.items():
            pos[n] = (x0 + w * ((x - min(xs)) / sx if len(nodes) > 1 else 0.5), y0 + h * ((y - min(ys)) / sy if len(nodes) > 1 else 0.5))
    if not comps:
        return pos
    rest = comps[1:]
    fit(comps[0], 0.0, 0.0, 0.8 if rest else 1.0, 1.0)
    if rest:
        tot = sum(len(c) for c in rest)
        y = 0.0
        for c in rest:
            h = max(0.06, 0.9 * len(c) / tot) if len(rest) > 1 else 0.3
            fit(c, 0.88, y, 0.1, min(h, 1 - y))
            y += h + 0.04
    return pos


def layout3d(G, scale=180.0):
    """3D start positions: giant component at the centre, small components on an outer ring."""
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    pos = {}
    for i, c in enumerate(comps):
        H = G.subgraph(c)
        p = nx.spring_layout(H, dim=3, weight="weight", seed=42, iterations=200,
                             k=1.4 / math.sqrt(max(len(c), 1))) if len(c) > 1 else {next(iter(c)): (0.0, 0.0, 0.0)}
        if i == 0:
            off, sc = (0.0, 0.0, 0.0), scale
        else:
            a = 2 * math.pi * (i - 1) / max(1, len(comps) - 1)
            off, sc = (1.15 * scale * math.cos(a), 0.3 * scale * math.sin(3 * a), 1.15 * scale * math.sin(a)), scale * 0.25 * math.sqrt(len(c))
        for n, v in p.items():
            pos[n] = tuple(round(float(off[j] + sc * v[j]), 2) for j in range(3))
    return pos


def build(args):
    if getattr(args, "origin", None):
        items = origin_items(args)
    elif args.query:
        r = get(oa_url("/works", search=args.query, filter="type:article|review", select=SELECT, per_page=min(args.n, 100))) or {}
        items = [{"n": i + 1, "line": w.get("display_name") or "", "work": w, "how": "query"} for i, w in enumerate(r.get("results", []))]
        log(f"query seeds: {len(items)} works for '{args.query}' (OpenAlex relevance order)")
    else:
        items = resolve(parse_input(args.refs), args.resolve_titles)
    seeds = {}
    for it in items:
        if it.get("work"):
            seeds[it["work"]["id"]] = it["work"]
    unmatched = [it for it in items if not it.get("work")]
    log(f"seeds matched {len(seeds)}/{len(items)}")
    if not seeds:
        sys.exit("no input reference matched OpenAlex")
    citing = fetch_citing(list(seeds), args.max_citing, newest_first=bool(getattr(args, "since", None)))
    log(f"citing works fetched {len(citing)} (cap {args.max_citing})")

    # suggestions
    ref_count = Counter(r for w in seeds.values() for r in (w.get("referenced_works") or []) if r not in seeds)
    citing_count = {w["id"]: sum(1 for r in w.get("referenced_works") or [] if r in seeds) for w in citing if w["id"] not in seeds}
    top_cited = [k for k, c in ref_count.most_common(args.top) if c >= 2]
    top_citing = [k for k, c in sorted(citing_count.items(), key=lambda x: -x[1])[:args.top] if c >= 2]
    extra = fetch_works("openalex", [short(x) for x in top_cited + top_citing if x not in seeds])
    works = dict(seeds)
    for w in extra:
        works[w["id"]] = w
    # drop suggestions that share no content word with any seed title (citation noise such as
    # a packaging-design paper that cites one seed); listed in the log, kept with --keep-offtopic
    STOP = {"study", "studies", "among", "using", "based", "analysis", "review", "between", "within", "their",
            "towards", "toward", "about", "after", "before", "under", "through", "results", "effect", "effects"}
    def words(t):
        return {w for w in re.findall(r"[^\W\d_]{5,}", (t or "").lower()) if w not in STOP}
    vocab = set().union(*(words(w.get("title") or w.get("display_name")) for w in seeds.values())) if seeds else set()
    if not getattr(args, "keep_offtopic", False) and vocab:
        off = [k for k in top_cited + top_citing if k in works and not (words(works[k].get("title") or works[k].get("display_name")) & vocab)]
        if off:
            log("suggestions dropped as off-topic (no shared title word with the input): " +
                "; ".join((works[k].get("title") or works[k].get("display_name") or k)[:70] for k in off))
            top_cited = [k for k in top_cited if k not in off]
            top_citing = [k for k in top_citing if k not in off]
    # co-authorship suggestions (Litmaps "Co-authorship Search"): authors on >= 2 input works,
    # their other works ranked by how many of those shared authors they carry
    top_coauthor, coauthor_count = [], {}
    if getattr(args, "coauthor", 0):
        a_seen = Counter(a["author"]["id"] for w in seeds.values() for a in (w.get("authorships") or []) if (a.get("author") or {}).get("id"))
        shared = [a for a, c in a_seen.most_common(25) if c >= 2]
        if shared:
            cand = Counter()
            for i in range(0, len(shared), 25):
                r = get(oa_url("/works", filter="author.id:" + "|".join(short(x) for x in shared[i:i + 25]), select=SELECT, per_page=200, sort="cited_by_count:desc")) or {}
                for w in r.get("results", []):
                    if w["id"] in seeds or w["id"] in works:
                        continue
                    n_sh = sum(1 for a in (w.get("authorships") or []) if (a.get("author") or {}).get("id") in shared)
                    cand[w["id"]] = n_sh
                    works.setdefault(w["id"], w)
            ranked = [k for k, c in cand.most_common() if not vocab or words(works[k].get("display_name")) & vocab]
            top_coauthor = ranked[:args.coauthor]
            coauthor_count = {k: cand[k] for k in top_coauthor}
            log(f"co-author suggestions: {len(top_coauthor)} works by {len(shared)} authors who appear on 2 or more inputs")
        else:
            log("co-author suggestions: no author appears on 2 or more inputs")
    role = {k: "seed" for k in seeds}
    for k in top_cited:
        role.setdefault(k, "top-cited")
    for k in top_citing:
        role.setdefault(k, "top-citing")
    for k in top_coauthor:
        role.setdefault(k, "co-author")
    works = {k: w for k, w in works.items() if k in role}

    s2 = {} if args.no_s2 else s2_enrich(list(works.values()))
    ic = {} if args.no_icite else icite_enrich(list(works.values()))
    cr = {} if getattr(args, "no_crossref", False) else crossref_notices(list(works.values()))
    log(f"Crossref notices on {len(cr)} works")

    ids = list(works)
    G = nx.Graph()
    G.add_nodes_from(ids)
    edges = []
    # cites
    for a in ids:
        for r in works[a].get("referenced_works") or []:
            if r in works and r != a:
                edges.append((a, r, "cites", 1.0, 1))
    # coupling
    refs = {a: set(works[a].get("referenced_works") or []) for a in ids}
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            sh = len(refs[a] & refs[b])
            if sh >= args.min_shared:
                edges.append((a, b, "coupling", sh / math.sqrt(len(refs[a]) * len(refs[b])), sh))
    # co-citation, from citing works' reference lists
    cit_by = defaultdict(set)
    for w in citing:
        for r in w.get("referenced_works") or []:
            if r in works:
                cit_by[r].add(w["id"])
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            co = len(cit_by[a] & cit_by[b])
            if co >= args.min_shared:
                edges.append((a, b, "cocitation", co / math.sqrt(len(cit_by[a]) * len(cit_by[b])), co))
    # content similarity
    vec = {k: (s2[k].get("embedding") or {}).get("vector") for k in ids if k in s2}
    vec = {k: v for k, v in vec.items() if v}
    if vec:
        import numpy as np
        keys = list(vec)
        M = np.array([vec[k] for k in keys], dtype=float)
        M /= np.linalg.norm(M, axis=1, keepdims=True)
        S = M @ M.T
        seen = set()
        for i, a in enumerate(keys):
            order = [j for j in np.argsort(-S[i]) if j != i][:args.sim_k]
            for j in order:
                if S[i, j] >= args.sim_floor:
                    pair = tuple(sorted((a, keys[j])))
                    if pair not in seen:
                        seen.add(pair)
                        edges.append((pair[0], pair[1], "similar", float(S[i, j]), round(float(S[i, j]), 3)))
    # clusters
    for a, b, t, w, _ in edges:
        wt = {"cites": 1.0, "coupling": 2 * w, "cocitation": 2 * w, "similar": 0.1 + (w - args.sim_floor) / (1 - args.sim_floor)}[t]
        if G.has_edge(a, b):
            G[a][b]["weight"] += wt
        else:
            G.add_edge(a, b, weight=wt)
    comms = nx.community.louvain_communities(G, weight="weight", seed=42) if G.number_of_edges() else [set(ids)]
    comms = sorted(comms, key=len, reverse=True)
    cl = {n: i + 1 for i, c in enumerate(comms) for n in c}
    pos = layout(G)
    pos3 = layout3d(G)
    # Connected Papers highlights the shortest path from each paper to the origin in similarity
    # space; here the distance of an edge is 1 / combined weight
    org = getattr(args, "_origin", None)
    paths = {}
    if org and org["id"] in G:
        H = nx.Graph()
        H.add_weighted_edges_from(((a, b, 1.0 / d["weight"]) for a, b, d in G.edges(data=True) if d["weight"] > 0), weight="dist")
        if org["id"] in H:
            paths = nx.single_source_dijkstra_path(H, org["id"], weight="dist")
    local_in = Counter(b for a, b, t, *_ in edges if t == "cites")
    local_in_seed = Counter(b for a, b, t, *_ in edges if t == "cites" and a in seeds)
    local_out = Counter(a for a, b, t, *_ in edges if t == "cites")

    nodes = []
    for k in ids:
        w = works[k]
        au = w.get("authorships") or []
        first = (au[0].get("author") or {}).get("display_name", "") if au else ""
        venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
        pct = w.get("citation_normalized_percentile") or {}
        sp, icd = s2.get(k, {}), ic.get(k, {})
        seed_n = next((it["n"] for it in items if it.get("work", {}).get("id") == k), None)
        nodes.append({
            "id": short(k), "ref": seed_n, "role": role[k], "cluster": cl.get(k, 0),
            "title": clean(w.get("display_name") or ""), "year": w.get("publication_year"), "first_author": clean(first),
            "n_authors": len(au), "venue": clean(venue), "type": w.get("type"),
            "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
            "pmid": ((w.get("ids") or {}).get("pmid") or "").rsplit("/", 1)[-1],
            "cited_by": w.get("cited_by_count"), "fwci": w.get("fwci"),
            "pct": round(pct["value"] * 100, 1) if pct.get("value") is not None else None,
            "top1": pct.get("is_in_top_1_percent"), "top10": pct.get("is_in_top_10_percent"),
            "rcr": icd.get("relative_citation_ratio"), "nih_pct": icd.get("nih_percentile"), "icite_cites": icd.get("citation_count"),
            "s2_cites": sp.get("citationCount"), "s2_influential": sp.get("influentialCitationCount"),
            "tldr": clean((sp.get("tldr") or {}).get("text")),
            "retracted": bool(w.get("is_retracted")) or any(u["type"] in ("retraction", "withdrawal", "removal") for u in cr.get(k, [])),
            "concern": any(u["type"] == "expression_of_concern" for u in cr.get(k, [])),
            "corrected": any(u["type"] in ("correction", "erratum", "corrigendum") for u in cr.get(k, [])),
            "notices": notice_text(cr.get(k, [])), "oa": (w.get("open_access") or {}).get("is_oa"),
            "topic": clean((w.get("primary_topic") or {}).get("display_name")),
            "refs_n": w.get("referenced_works_count"), "local_in": local_in[k], "local_in_seeds": local_in_seed[k], "local_out": local_out[k],
            "suggest_score": ref_count.get(k) if role[k] == "top-cited" else citing_count.get(k) if role[k] == "top-citing" else coauthor_count.get(k) if role[k] == "co-author" else None,
            "cites_per_year": round(w.get("cited_by_count", 0) / max(1, int(time.strftime("%Y")) - (w.get("publication_year") or int(time.strftime("%Y"))) + 1), 1) if w.get("publication_year") else None,
            "origin": bool(org) and k == org["id"],
            "origin_score": (org["scores"].get(k) or {}).get("score") if org else None,
            "origin_shared_refs": (org["scores"].get(k) or {}).get("coupling") if org else None,
            "origin_co_cited": (org["scores"].get(k) or {}).get("cocitation") if org else None,
            "path_to_origin": [short(x) for x in reversed(paths[k])] if k in paths and k != (org or {}).get("id") else [],
            "x": round(float(pos[k][0]), 4), "y": round(float(pos[k][1]), 4),
            "x3": pos3[k][0], "y3": pos3[k][1], "z3": pos3[k][2],
        })
    nb = {n["id"]: n for n in nodes}
    clusters = []
    for i, c in enumerate(comms):
        ts = [works[k].get("display_name") or "" for k in c]
        clusters.append({"cluster": i + 1, "size": len(c), "terms": cluster_terms(ts, [w.get("display_name") or "" for w in works.values()])})
    E = [{"source": short(a), "target": short(b), "type": t, "weight": round(w, 4), "value": v} for a, b, t, w, v in edges]
    meta = {"title": args.title, "generated": time.strftime("%Y-%m-%d"), "n_input": len(items), "n_seeds": len(seeds),
            "n_citing": len(citing), "max_citing": args.max_citing,
            "crossref_notices": not getattr(args, "no_crossref", False),
            "citing_order": "newest" if getattr(args, "since", None) else "default",
            "citing": [{"id": short(w["id"]), "title": clean(w.get("display_name") or ""), "year": w.get("publication_year"),
                        "doi": (w.get("doi") or "").replace("https://doi.org/", ""),
                        "n_inputs_cited": sum(1 for r in w.get("referenced_works") or [] if r in seeds)} for w in citing], "s2": bool(s2), "icite": bool(ic),
            "unmatched": [clean(it["line"]) for it in unmatched],
            "matched_by_title": [it["n"] for it in items if it.get("how") == "title"]}
    if org:
        meta["origin"] = {"id": short(org["id"]), "refs": org["refs"], "citing": org["citing"], "pool": org["pool"],
                          "scored": org["scored"], "kept": len(org["scores"])}
    return {"meta": meta, "nodes": nodes, "edges": E, "clusters": clusters}, nb


# ---------- outputs ----------
def write_tables(net, out):
    with open(os.path.join(out, "nodes.csv"), "w", newline="", encoding="utf-8") as f:
        cols = [k for k in net["nodes"][0] if k not in ("x", "y", "x3", "y3", "z3")]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows({k: (" ".join(v) if isinstance(v, list) else v) for k, v in n.items()} for n in net["nodes"])
    with open(os.path.join(out, "edges.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["source", "target", "type", "weight", "value"])
        w.writeheader(); w.writerows(net["edges"])
    G = nx.MultiDiGraph()
    for n in net["nodes"]:
        G.add_node(n["id"], **{k: ("" if v is None else " ".join(v) if isinstance(v, list) else v) for k, v in n.items() if k != "id"})
    for e in net["edges"]:
        G.add_edge(e["source"], e["target"], type=e["type"], weight=e["weight"])
    nx.write_graphml(G, os.path.join(out, "network.graphml"))
    idx = {n["id"]: i + 1 for i, n in enumerate(net["nodes"])}
    with open(os.path.join(out, "vosviewer_map.txt"), "w", encoding="utf-8") as f:
        f.write("id\tlabel\tdescription\tx\ty\tcluster\tweight<Citations>\tweight<Local citations>\tscore<Year>\n")
        for n in net["nodes"]:
            lab = f'{surname(n["first_author"])} {n["year"] or ""}'.strip()
            desc = html.escape(n["title"] + tags(n)).replace("\t", " ")
            f.write(f'{idx[n["id"]]}\t"{lab}"\t"{desc}"\t{n["x"]}\t{n["y"]}\t{n["cluster"]}\t{n["cited_by"] or 0}\t{n["local_in"]}\t{n["year"] or 0}\n')
    agg = defaultdict(float)
    for e in net["edges"]:
        a, b = sorted((idx[e["source"]], idx[e["target"]]))
        agg[(a, b)] += 1.0 if e["type"] == "cites" else e["weight"]
    with open(os.path.join(out, "vosviewer_network.txt"), "w", encoding="utf-8") as f:
        for (a, b), w in sorted(agg.items()):
            f.write(f"{a}\t{b}\t{w:.4f}\n")


def fmt_num(v, d=1):
    if v is None or v == "":
        return "[không có]"
    return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".") if isinstance(v, float) else f"{v:,}".replace(",", ".")


def tags(n):
    t = (" [THU HỒI]" if n.get("retracted") else "") + (" [EXPRESSION OF CONCERN]" if n.get("concern") else "")
    return t + (" [CÓ ĐÍNH CHÍNH]" if n.get("corrected") else "")


def write_report(net, out):
    m, N = net["meta"], net["nodes"]
    seeds = [n for n in N if n["role"] == "seed"]
    L = [f"# Bản đồ trích dẫn: {m['title'] or 'danh mục tài liệu'}", "",
         f"Tạo ngày {m['generated']}. Nguồn: OpenAlex (CC0){', Semantic Scholar' if m['s2'] else ''}{', NIH iCite' if m['icite'] else ''}. "
         f"Khớp {m['n_seeds']}/{m['n_input']} tài liệu đầu vào; {m['n_citing']} bài trích dẫn các tài liệu này được quét (giới hạn {m['max_citing']}).", ""]
    if m.get("origin"):
        og = m["origin"]
        on = next((n for n in N if n.get("origin")), None)
        L += ["## Đồ thị quanh một bài gốc (kiểu Connected Papers)", "",
              f"Bài gốc (TL 1): {on['first_author'] if on else ''} {on['year'] if on else ''}. {on['title'] if on else og['id']}.", "",
              f"Ứng viên: {og['refs']} tài liệu tham khảo của bài gốc, {og['citing']} bài trích bài gốc, và các bài hay được trích cùng bài gốc; "
              f"{og['pool']} bài có danh mục tham khảo, {og['scored']} bài chung từ 2 tài liệu tham khảo hoặc 2 lần được trích cùng trở lên, giữ {og['kept']} bài giống bài gốc nhất. "
              "Điểm giống = ghép cặp thư mục chuẩn hoá (chung / căn(TL bài gốc x TL bài kia)) cộng đồng trích dẫn chuẩn hoá (trích cùng / căn(bài trích bài gốc đã quét x tổng trích dẫn bài kia)). "
              "Connected Papers không công bố công thức và quét khoảng 50.000 bài mỗi đồ thị, nên danh sách sẽ khác của họ; toàn bộ ứng viên và điểm nằm trong origin_candidates.csv.", "",
              "| TL | Năm | Tác giả đầu | Tên bài | TL chung | Trích cùng | Điểm giống | Đường tới bài gốc |", "|---|---|---|---|---|---|---|---|"]
        byid = {n["id"]: n for n in N}
        for n in sorted([n for n in N if n.get("origin_score") is not None], key=lambda x: -x["origin_score"]):
            path = ", ".join(f"TL {byid[p]['ref']}" if byid.get(p, {}).get("ref") else p for p in n["path_to_origin"][1:-1]) or "trực tiếp"
            L.append(f"| {n['ref']} | {n['year']} | {n['first_author']} | {n['title'][:70]}{tags(n)} | {n['origin_shared_refs']} | {n['origin_co_cited']} | {n['origin_score']:.3f} | {path} |")
        L += ["", "Hai bảng gợi ý bên dưới tương ứng với Prior works (bài được nhiều bài trên đồ thị trích, thường là nền tảng) và Derivative works (bài trích nhiều bài trên đồ thị, thường là tổng quan) của Connected Papers.", ""]
    if m["matched_by_title"]:
        L.append(f"Khớp theo tên bài (không có DOI/PMID), cần kiểm lại: tài liệu số {', '.join(map(str, m['matched_by_title']))}.\n")
    if m["unmatched"]:
        L.append("Không tìm thấy trong OpenAlex (văn bản pháp quy, sách, tài liệu xám thường rơi vào đây):\n")
        L += [f"- {u[:160]}" for u in m["unmatched"]] + [""]
    L += ["## Tài liệu đầu vào xếp theo số lần được các tài liệu khác trong danh mục trích dẫn", "",
          "| TL | Năm | Tác giả đầu | Tên bài | Trích dẫn trong danh mục | Tổng trích dẫn (OpenAlex) | FWCI | Phân vị chuẩn hoá | RCR (iCite) | Ảnh hưởng (S2) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for n in sorted(seeds, key=lambda x: (-x["local_in_seeds"], -(x["cited_by"] or 0))):
        L.append(f"| {n['ref']} | {n['year']} | {n['first_author']} | {n['title'][:80]}{tags(n)} | {n['local_in_seeds']} | "
                 f"{fmt_num(n['cited_by'])} | {fmt_num(n['fwci'], 2)} | {fmt_num(n['pct'])} | {fmt_num(n['rcr'], 2)} | {fmt_num(n['s2_influential'])} |")
    for role, head, how in (("top-cited", "Có thể đã bỏ sót: bài được nhiều tài liệu đầu vào cùng trích dẫn", "số tài liệu đầu vào trích dẫn"),
                            ("top-citing", "Bài mới hơn trích dẫn nhiều tài liệu đầu vào (thường là tổng quan hoặc nghiên cứu cùng hướng)", "số tài liệu đầu vào được trích"),
                            ("co-author", "Bài khác của các tác giả xuất hiện trong từ 2 tài liệu đầu vào trở lên", "số tác giả chung")):
        S = [n for n in N if n["role"] == role]
        if S:
            L += ["", f"## {head}", "", f"| Năm | Tác giả đầu | Tên bài | {how} | Tổng trích dẫn | FWCI | DOI |", "|---|---|---|---|---|---|---|"]
            for n in sorted(S, key=lambda x: -(x["suggest_score"] or 0)):
                L.append(f"| {n['year']} | {n['first_author']} | {n['title'][:80]}{tags(n)} | {n['suggest_score']} | {fmt_num(n['cited_by'])} | {fmt_num(n['fwci'], 2)} | {n['doi']} |")
    flag = [n for n in N if n.get("notices")]
    L += ["", "## Thông báo sau khi đăng (Crossref, gồm dữ liệu Retraction Watch)", ""]
    if flag:
        L += ["Bài bị thu hồi hoặc có expression of concern không dùng làm bằng chứng vững; bài có đính chính thì trích bản đã đính chính.", "",
              "| Vai trò | Năm | Tác giả đầu | Tên bài | Thông báo |", "|---|---|---|---|---|"]
        L += [f"| {'TL ' + str(n['ref']) if n['ref'] else n['role']} | {n['year']} | {n['first_author']} | {n['title'][:70]} | {n['notices']} |" for n in flag]
    elif not m.get("crossref_notices", True):
        L.append("Đã bỏ qua tra Crossref (--no-crossref); chỉ có cờ thu hồi của OpenAlex trong bảng trên.")
    else:
        L.append("Không bài nào trên bản đồ có thông báo thu hồi, expression of concern hay đính chính trong Crossref (tra ngày " + m["generated"] + ").")
    L += ["", "## Cụm chủ đề (Louvain trên mạng kết hợp trích dẫn, ghép cặp thư mục, đồng trích dẫn, tương đồng nội dung)", ""]
    for c in net["clusters"]:
        mem = [n for n in N if n["cluster"] == c["cluster"]]
        L.append(f"- Cụm {c['cluster']} ({c['size']} bài), từ khoá trong tên bài: {', '.join(c['terms'])}. Ví dụ: " +
                 "; ".join(f"{surname(n['first_author'])} {n['year']}" for n in sorted(mem, key=lambda x: -(x['cited_by'] or 0))[:4]))
    cnt = Counter(e["type"] for e in net["edges"])
    L += ["", f"Số cạnh: trích dẫn trực tiếp {cnt['cites']}, ghép cặp thư mục {cnt['coupling']}, đồng trích dẫn {cnt['cocitation']}, tương đồng nội dung {cnt['similar']}.", "",
          "## Cách đọc chỉ số", "",
          "- Tổng trích dẫn: cited_by_count của OpenAlex; thường cao hơn Scopus hoặc Web of Science vì phủ rộng hơn.",
          "- FWCI (OpenAlex): trích dẫn nhận được chia cho trích dẫn kỳ vọng cùng loại bài, năm và lĩnh vực con; 1,0 là trung bình thế giới. Không so trực tiếp với FWCI của SciVal. Giá trị thay đổi theo thời gian và có thể lệch nhẹ giữa các điểm truy vấn của OpenAlex; ghi ngày truy xuất khi trích.",
          "- Ba nguồn đếm trích dẫn khác nhau vì độ phủ khác nhau (OpenAlex rộng nhất, iCite chỉ tính bài trong PubMed); khi viết, ghi rõ nguồn và ngày.",
          "- Phân vị chuẩn hoá: phân vị trích dẫn chuẩn hoá theo loại bài, năm và lĩnh vực con (OpenAlex citation_normalized_percentile).",
          "- RCR (NIH iCite): tỷ suất trích dẫn chuẩn hoá theo lĩnh vực (dựa trên mạng đồng trích dẫn) và thời gian; 1,0 bằng bài trung vị được NIH tài trợ. Chỉ có cho bài trong PubMed, không tính cho bài quá mới.",
          "- Ảnh hưởng (Semantic Scholar): số trích dẫn được mô hình của Semantic Scholar xếp là có ảnh hưởng lớn đến bài trích dẫn.",
          "- Các chỉ số đo mức được trích dẫn, không đo chất lượng hay nguy cơ sai lệch; đánh giá chất lượng dùng công cụ thẩm định (skill research-quality-appraisal).",
          "- Dữ liệu trích dẫn mở không đầy đủ: bài tiếng Việt, tạp chí trong nước, sách và văn bản pháp quy thường thiếu hoặc thiếu danh mục tham khảo, nên mạng của chúng bị đứt."]
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


HTML = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--ink:#1c2733;--muted:#5a6b7b;--line:#d5e1ec;--bg:#f7f9fb;--accent:#0e6ba8}
*{box-sizing:border-box}body{margin:0;font:15px/1.45 'Be Vietnam Pro','Segoe UI',system-ui,sans-serif;color:var(--ink);background:#fff}
header{padding:14px 20px;border-bottom:1px solid var(--line)}h1{font-size:20px;margin:0 0 4px}header p{margin:0;color:var(--muted)}
.wrap{display:grid;grid-template-columns:260px 1fr 360px;height:calc(100vh - 74px)}
aside,#panel{padding:14px 16px;overflow:auto;border-right:1px solid var(--line)}#panel{border-right:0;border-left:1px solid var(--line)}
fieldset{border:0;padding:0;margin:0 0 14px}legend{font-weight:600;margin-bottom:6px}label{display:block;margin:3px 0}
select,input[type=search]{width:100%;padding:6px;border:1px solid var(--line);border-radius:6px;font:inherit}
#map{width:100%;height:100%;background:var(--bg);cursor:grab}
.node{cursor:pointer;stroke:#fff;stroke-width:1.5}.node.seed{stroke:#0b2e4f;stroke-width:2}.node.dim{opacity:.15}.node.hit{stroke:#a8510d;stroke-width:4}
.edge{fill:none}.edge.dim{opacity:.04}.lab{font-size:12px;fill:var(--ink);pointer-events:none;paint-order:stroke;stroke:#fff;stroke-width:3px}
.sw{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px;vertical-align:-1px}
.ln{display:inline-block;width:22px;height:0;margin-right:6px;vertical-align:3px;border-top:2px solid}
table{border-collapse:collapse;width:100%}td{padding:3px 0;vertical-align:top;border-bottom:1px solid #eef2f5}td:first-child{color:var(--muted);width:46%}
.tip{position:fixed;pointer-events:none;background:#0b2e4f;color:#fff;padding:6px 8px;border-radius:6px;font-size:13px;max-width:340px;display:none}
.small{font-size:13px;color:var(--muted)}a{color:var(--accent)}
</style></head><body>
<header><h1>__TITLE__</h1><p id="sub"></p></header>
<div class="wrap">
<aside>
<fieldset><legend>Tìm</legend><input id="q" type="search" placeholder="tên bài, tác giả, số TL"></fieldset>
<fieldset><legend>Loại liên kết</legend>
<label><input type="checkbox" data-e="cites" checked><span class="ln" style="border-color:#0b2e4f"></span>Trích dẫn trực tiếp</label>
<label><input type="checkbox" data-e="coupling"><span class="ln" style="border-color:#4f93c9;border-top-style:dashed"></span>Cùng tài liệu tham khảo</label>
<label><input type="checkbox" data-e="cocitation"><span class="ln" style="border-color:#a8510d;border-top-style:dashed"></span>Thường được trích cùng nhau</label>
<label><input type="checkbox" data-e="similar"><span class="ln" style="border-color:#3f7d4e;border-top-style:dotted"></span>Nội dung tương đồng</label>
</fieldset>
<fieldset><legend>Hiện bài</legend>
<label><input type="checkbox" data-r="seed" checked>Trong danh mục</label>
<label><input type="checkbox" data-r="top-cited" checked>Gợi ý: được trích nhiều</label>
<label><input type="checkbox" data-r="top-citing" checked>Gợi ý: bài mới trích nhiều</label>
<label><input type="checkbox" data-r="co-author" checked>Gợi ý: cùng nhóm tác giả</label></fieldset>
<fieldset><legend>Cỡ nút theo</legend><select id="size">
<option value="cited_by">Tổng trích dẫn (OpenAlex)</option><option value="local_in_seeds">Trích dẫn trong danh mục</option>
<option value="fwci">FWCI</option><option value="rcr">RCR (iCite)</option><option value="s2_influential">Trích dẫn ảnh hưởng (S2)</option><option value="cites_per_year">Trích dẫn mỗi năm (đà tăng)</option></select></fieldset>
<fieldset><legend>Màu theo</legend><select id="color"><option value="cluster">Cụm chủ đề</option><option value="year">Năm xuất bản</option><option value="role">Vai trò</option></select></fieldset>
<fieldset><legend>Bố cục</legend><select id="layout"><option value="net">Mạng lưới</option><option value="time">Theo năm (trục ngang)</option></select></fieldset>
<div id="legend" class="small"></div>
<p class="small">Kéo để di chuyển, cuộn để phóng to. Bấm vào nút để xem chỉ số.</p>
</aside>
<svg id="map"></svg>
<div id="panel"><p class="small">Chọn một bài để xem chi tiết.</p></div>
</div>
<div class="tip" id="tip"></div>
<script>
const NET = __DATA__;
const PAL = ["#0e6ba8","#a8510d","#3f7d4e","#7a4a9c","#c9a227","#2a9d8f","#d1495b","#5a6b7b","#8c6d3f","#4f93c9"];
const ECOL = {cites:"#0b2e4f",coupling:"#4f93c9",cocitation:"#a8510d",similar:"#3f7d4e"};
const EDASH = {cites:"",coupling:"6 4",cocitation:"6 4",similar:"2 3"};
const svg = document.getElementById("map"), NS = "http://www.w3.org/2000/svg";
const byId = Object.fromEntries(NET.nodes.map(n => [n.id, n]));
const m = NET.meta;
document.getElementById("sub").textContent = `Khớp ${m.n_seeds}/${m.n_input} tài liệu; quét ${m.n_citing} bài trích dẫn; dữ liệu OpenAlex${m.s2?", Semantic Scholar":""}${m.icite?", NIH iCite":""}; tạo ngày ${m.generated}.`;
let W = 1000, H = 700, view = {x:0,y:0,k:1};
const g = document.createElementNS(NS,"g"); svg.appendChild(g);
const defs = document.createElementNS(NS,"defs");
defs.innerHTML = '<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="#0b2e4f"/></marker>';
svg.appendChild(defs);
function rng(a){const v=a.filter(x=>x!=null&&!isNaN(x));return [Math.min(...v),Math.max(...v)]}
const xr = rng(NET.nodes.map(n=>n.x)), yr = rng(NET.nodes.map(n=>n.y)), yrs = rng(NET.nodes.map(n=>n.year));
function P(n){
  const lay = document.getElementById("layout").value;
  const fx = lay==="time" && n.year ? (n.year-yrs[0])/Math.max(1,yrs[1]-yrs[0]) : (n.x-xr[0])/Math.max(1e-9,xr[1]-xr[0]);
  const fy = (n.y-yr[0])/Math.max(1e-9,yr[1]-yr[0]);
  return [60+fx*(W-120), 50+fy*(H-100)];
}
function radius(n){
  const k = document.getElementById("size").value, v = n[k];
  if (v==null) return 5;
  const mx = Math.max(...NET.nodes.map(x=>x[k]||0)) || 1;
  return 5 + 22*Math.sqrt(Math.max(0,v)/mx);
}
function colour(n){
  const c = document.getElementById("color").value;
  if (c==="cluster") return PAL[(n.cluster-1)%PAL.length];
  if (c==="role") return {seed:"#0e6ba8","top-cited":"#a8510d","top-citing":"#3f7d4e","co-author":"#6a4c93"}[n.role];
  if (!n.year) return "#a7b4c2";
  const t = (n.year-yrs[0])/Math.max(1,yrs[1]-yrs[0]);
  const a=[220,235,246], b=[11,46,79];
  return `rgb(${a.map((x,i)=>Math.round(x+(b[i]-x)*t)).join(",")})`;
}
function surname(s){s=(s||"").trim(); if(!s) return ""; const w=s.split(/\s+/); if(w.length===1||w.length>4||/organi[sz]ation|ministry|institute|council|group|consortium|association|bộ |viện|tổ chức|world health|sở y tế|trung tâm/i.test(s)) return s.length>26?s.slice(0,25).trimEnd()+".":s; if(VNF.has(w[0])&&/[^\x00-\x7f]/.test(s)) return w[0]; return w[w.length-1]}
const VNF=new Set("Nguyễn Trần Lê Phạm Hoàng Huỳnh Phan Vũ Võ Đặng Bùi Đỗ Hồ Ngô Dương Lý Cao Lâm Quản Đinh Trịnh Mai Tô Hà Đào Lương Trương Đoàn Vương Châu Thái Tạ Kiều Lưu Lại Tôn Chu Nông Triệu Hứa Tăng Mạc Khổng Âu Văn Từ La Giang Ninh Quách Thân Kim Đàm Đồng Hà Viên Cù Lục Doãn Khúc".split(" "));
function short(n){const a=surname(n.first_author)||(n.title||"").split(/\s+/).slice(0,3).join(" "); return `${a} ${n.year||""}`}
function draw(){
  const r = svg.getBoundingClientRect(); W = r.width||1000; H = r.height||700;
  g.innerHTML = "";
  const eOn = new Set([...document.querySelectorAll("[data-e]")].filter(x=>x.checked).map(x=>x.dataset.e));
  const rOn = new Set([...document.querySelectorAll("[data-r]")].filter(x=>x.checked).map(x=>x.dataset.r));
  const vis = n => rOn.has(n.role);
  for (const e of NET.edges){
    if (!eOn.has(e.type)) continue;
    const a = byId[e.source], b = byId[e.target]; if(!vis(a)||!vis(b)) continue;
    const [x1,y1]=P(a),[x2,y2]=P(b), p=document.createElementNS(NS,"path");
    let ex=x2, ey=y2;
    if (e.type==="cites"){const d=Math.hypot(x2-x1,y2-y1)||1, rr=radius(b)+3; ex=x2-(x2-x1)/d*rr; ey=y2-(y2-y1)/d*rr; p.setAttribute("marker-end","url(#arr)")}
    p.setAttribute("d",`M${x1},${y1}L${ex},${ey}`); p.setAttribute("class","edge");
    p.setAttribute("stroke",ECOL[e.type]); p.setAttribute("stroke-dasharray",EDASH[e.type]);
    p.setAttribute("stroke-width", e.type==="cites"?1.2:0.6+3*e.weight); p.setAttribute("stroke-opacity",.55);
    p.dataset.s=e.source; p.dataset.t=e.target; g.appendChild(p);
  }
  const q = document.getElementById("q").value.trim().toLowerCase();
  for (const n of NET.nodes){
    if (!vis(n)) continue;
    const [x,y]=P(n), c=document.createElementNS(NS,"circle");
    c.setAttribute("cx",x); c.setAttribute("cy",y); c.setAttribute("r",radius(n)); c.setAttribute("fill",colour(n));
    c.setAttribute("class","node "+n.role+(q && (`${n.title} ${n.first_author} ${n.ref||""}`.toLowerCase().includes(q))?" hit":""));
    if (n.role!=="seed") c.setAttribute("fill-opacity",.75);
    c.dataset.id=n.id; c.onclick=()=>show(n); c.onmouseenter=ev=>tip(ev,n); c.onmouseleave=()=>{document.getElementById("tip").style.display="none"; hl(null)};
    g.appendChild(c);
    if (n.role==="seed" || radius(n)>14){const t=document.createElementNS(NS,"text"); t.setAttribute("x",x+radius(n)+3); t.setAttribute("y",y+4); t.setAttribute("class","lab"); t.textContent=(n.ref?`[${n.ref}] `:"")+short(n); g.appendChild(t); let tw=0; try{tw=t.getComputedTextLength()}catch(e){} if(x+radius(n)+3+tw>W-8){t.setAttribute("x",x-radius(n)-3); t.setAttribute("text-anchor","end")}}
  }
  legend(); apply();
}
function hl(id){
  const nb = new Set([id]);
  if (id) for (const p of g.querySelectorAll(".edge")) if (p.dataset.s===id||p.dataset.t===id){nb.add(p.dataset.s);nb.add(p.dataset.t)}
  for (const c of g.querySelectorAll(".node")) c.classList.toggle("dim", !!id && !nb.has(c.dataset.id));
  for (const p of g.querySelectorAll(".edge")) p.classList.toggle("dim", !!id && p.dataset.s!==id && p.dataset.t!==id);
}
function tip(ev,n){const t=document.getElementById("tip"); t.innerHTML=`<b>${n.ref?"["+n.ref+"] ":""}${esc(short(n))}</b><br>${esc(n.title)}`; t.style.left=(ev.clientX+12)+"px"; t.style.top=(ev.clientY+12)+"px"; t.style.display="block"; hl(n.id)}
function esc(s){return String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
function num(v,d=0){return v==null?"không có":Number(v).toLocaleString("vi-VN",{maximumFractionDigits:d})}
function show(n){
  const rel = NET.edges.filter(e=>e.source===n.id||e.target===n.id);
  const nm = id => {const o=byId[id]; return `${o.ref?"["+o.ref+"] ":""}${esc(short(o))}`};
  const list = (t,lab) => {const r=rel.filter(e=>e.type===t); if(!r.length) return ""; return `<p><b>${lab}</b><br>`+r.map(e=>{const o=e.source===n.id?e.target:e.source; const dir=t==="cites"?(e.source===n.id?"trích ":"được trích bởi "):""; return dir+nm(o)+(t==="cites"?"":` (${t==="similar"?"cos "+e.value:e.value})`)}).join("<br>")+"</p>"};
  document.getElementById("panel").innerHTML = `
  <p class="small">${{seed:"Trong danh mục"+(n.ref?" (TL "+n.ref+")":""),"top-cited":"Gợi ý: được "+n.suggest_score+" tài liệu đầu vào trích","top-citing":"Gợi ý: trích "+n.suggest_score+" tài liệu đầu vào","co-author":"Gợi ý: có "+n.suggest_score+" tác giả chung với danh mục"}[n.role]}${n.retracted?' <b style="color:#d1495b">ĐÃ THU HỒI</b>':""}${n.concern?' <b style="color:#d1495b">EXPRESSION OF CONCERN</b>':""}${n.corrected?' <b>CÓ ĐÍNH CHÍNH</b>':""}</p>${n.notices?`<p class="small">Thông báo (Crossref): ${esc(n.notices)}</p>`:""}
  ${n.origin?'<p class="small"><b>Bài gốc</b> của đồ thị</p>':n.origin_score!=null?`<p class="small">Giống bài gốc: điểm ${num(n.origin_score,3)}, ${n.origin_shared_refs} TL chung, ${n.origin_co_cited} lần được trích cùng${n.path_to_origin.length>2?". Đường gần nhất tới bài gốc qua "+n.path_to_origin.slice(1,-1).map(nm).join(", "):""}</p>`:""}
  <h2 style="font-size:17px;margin:4px 0 8px">${esc(n.title)}</h2>
  <p>${esc(n.first_author)}${n.n_authors>1?" và cộng sự":""}, ${n.year||""}. ${esc(n.venue||"")}</p>
  ${n.tldr?`<p class="small">TLDR (Semantic Scholar): ${esc(n.tldr)}</p>`:""}
  <table>
  <tr><td>Tổng trích dẫn (OpenAlex)</td><td>${num(n.cited_by)}</td></tr>
  <tr><td>FWCI</td><td>${num(n.fwci,2)}</td></tr>
  <tr><td>Phân vị chuẩn hoá</td><td>${num(n.pct,1)}${n.top1?" (top 1%)":n.top10?" (top 10%)":""}</td></tr>
  <tr><td>RCR (NIH iCite)</td><td>${num(n.rcr,2)}${n.nih_pct!=null?" (phân vị NIH "+num(n.nih_pct,1)+")":""}</td></tr>
  <tr><td>Trích dẫn (iCite, PubMed)</td><td>${num(n.icite_cites)}</td></tr>
  <tr><td>Trích dẫn (Semantic Scholar)</td><td>${num(n.s2_cites)}; ảnh hưởng ${num(n.s2_influential)}</td></tr>
  <tr><td>Trong bản đồ</td><td>được trích ${n.local_in} (bởi tài liệu đầu vào ${n.local_in_seeds}), trích ${n.local_out}</td></tr>
  <tr><td>Chủ đề (OpenAlex)</td><td>${esc(n.topic||"")}</td></tr>
  <tr><td>Truy cập mở</td><td>${n.oa?"có":"không rõ hoặc không"}</td></tr></table>
  <p>${n.doi?`<a href="https://doi.org/${esc(n.doi)}" target="_blank" rel="noopener">DOI</a> | `:""}<a href="https://openalex.org/${n.id}" target="_blank" rel="noopener">OpenAlex</a>${n.pmid?` | <a href="https://pubmed.ncbi.nlm.nih.gov/${n.pmid}/" target="_blank" rel="noopener">PubMed</a>`:""}</p>
  ${list("cites","Trích dẫn trực tiếp")}${list("cocitation","Thường được trích cùng")}${list("coupling","Cùng tài liệu tham khảo")}${list("similar","Nội dung tương đồng")}`;
}
function legend(){
  const c=document.getElementById("color").value; let h="<b>Màu</b><br>";
  if (c==="cluster") h+=NET.clusters.map(k=>`<span class="sw" style="background:${PAL[(k.cluster-1)%PAL.length]}"></span>Cụm ${k.cluster}: ${esc(k.terms.join(", "))}`).join("<br>");
  else if (c==="role") h+=`<span class="sw" style="background:#0e6ba8"></span>Trong danh mục<br><span class="sw" style="background:#a8510d"></span>Gợi ý: được trích nhiều<br><span class="sw" style="background:#3f7d4e"></span>Gợi ý: bài mới trích nhiều`;
  else h+=`Nhạt: ${yrs[0]}, đậm: ${yrs[1]}`;
  if (m.unmatched.length) h+=`<p>${m.unmatched.length} tài liệu không có trong OpenAlex (xem report.md).</p>`;
  document.getElementById("legend").innerHTML=h;
}
function apply(){g.setAttribute("transform",`translate(${view.x},${view.y}) scale(${view.k})`)}
let drag=null; svg.onmousedown=e=>{drag=[e.clientX-view.x,e.clientY-view.y];svg.style.cursor="grabbing"};
window.onmouseup=()=>{drag=null;svg.style.cursor="grab"}; window.onmousemove=e=>{if(drag){view.x=e.clientX-drag[0];view.y=e.clientY-drag[1];apply()}};
svg.onwheel=e=>{e.preventDefault();const r=svg.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top,f=e.deltaY<0?1.15:1/1.15;view.x=mx-(mx-view.x)*f;view.y=my-(my-view.y)*f;view.k*=f;apply()};
document.querySelectorAll("input,select").forEach(el=>el.addEventListener("input",draw));
window.addEventListener("resize",draw); draw();
</script>
<p class="small" style="padding:6px 20px;margin:0;border-top:1px solid var(--line)">Dữ liệu: OpenAlex (CC0), Semantic Scholar (semanticscholar.org), NIH iCite (miền công cộng). Chỉ số trích dẫn không đo chất lượng nghiên cứu.</p>
</body></html>"""


def write_html(net, out, title):
    data = json.dumps(net, ensure_ascii=False).replace("</", "<\\/")
    page = HTML.replace("__TITLE__", html.escape(title or "Bản đồ trích dẫn")).replace("__DATA__", data)
    open(os.path.join(out, "network.html"), "w", encoding="utf-8").write(page)


def write_html3d(net, out, title, lib="inline"):
    """3D map (3d-force-graph, MIT, bundles three.js). lib: 'inline' embeds the library (works offline),
    otherwise a script URL or relative path such as '3d-force-graph.min.js'."""
    here = os.path.dirname(os.path.abspath(__file__))
    tpl = open(os.path.join(here, "network3d_template.html"), encoding="utf-8").read()
    if lib == "inline":
        code = open(os.path.join(here, "vendor", "3d-force-graph.min.js"), encoding="utf-8").read()
        tpl = tpl.replace("<script>__LIB__</script>", "<script>" + code.replace("</script", "<\\/script") + "</script>")
    else:
        tpl = tpl.replace("<script>__LIB__</script>", f'<script src="{html.escape(lib)}"></script>')
    data = json.dumps(net, ensure_ascii=False).replace("</", "<\\/")
    page = tpl.replace("__TITLE__", html.escape(title or "Bản đồ trích dẫn")).replace("__DATA__", data)
    open(os.path.join(out, "network3d.html"), "w", encoding="utf-8").write(page)


ORG_WORDS = ("organization", "organisation", "ministry", "institute", "council", "group", "consortium",
             "association", "world health", "bộ ", "viện", "tổ chức", "sở y tế", "trung tâm")


def surname(name):
    """Last word of a personal name; the whole (shortened) name for organisations."""
    s = (name or "").strip()
    if not s:
        return ""
    w = s.split()
    if len(w) == 1 or len(w) > 4 or any(k in s.lower() for k in ORG_WORDS):
        return s if len(s) <= 26 else s[:25].rstrip() + "."
    # Vietnamese names written with diacritics put the family name first (Nguyễn Văn A)
    if w[0] in VN_FAMILY and any(ord(c) > 127 for c in s):
        return w[0]
    return w[-1]


VN_FAMILY = set("Nguyễn Trần Lê Phạm Hoàng Huỳnh Phan Vũ Võ Đặng Bùi Đỗ Hồ Ngô Dương Lý Cao Lâm Quản Đinh Trịnh Mai Tô Hà Đào Lương Trương Đoàn Vương Châu Thái Tạ Kiều Lưu Lại Tôn Chu Nông Triệu Hứa Tăng Mạc Khổng Âu Văn Từ La Giang Ninh Quách Thân Kim Đàm Đồng Hà Viên Cù Lục Doãn Khúc".split())


def write_monitor(net, prev, out):
    """Litmaps-style Monitor: what is new since the previous run of the same input."""
    if "citing" not in prev.get("meta", {}):
        log("monitor: the previous run predates citing-work tracking; citing works cannot be compared, only map nodes")
    old_cit = {c["id"] for c in prev.get("meta", {}).get("citing", [])}
    old_nodes = {n["id"] for n in prev.get("nodes", [])}
    new_cit = [c for c in net["meta"]["citing"] if c["id"] not in old_cit] if "citing" in prev.get("meta", {}) else []
    new_nodes = [n for n in net["nodes"] if n["id"] not in old_nodes]
    new_cit.sort(key=lambda c: (-c["n_inputs_cited"], -(c["year"] or 0)))
    pm, cm = prev.get("meta", {}), net["meta"]
    caveat = ""
    if pm.get("citing_order", "default") != cm.get("citing_order"):
        log("monitor: the previous run scanned citing works in the default order, this one newest first; "
            "the first comparison overcounts, later monitor runs compare like with like")
    if pm.get("max_citing") != cm.get("max_citing") or pm.get("n_citing", 0) >= (pm.get("max_citing") or 10 ** 9) or pm.get("citing_order", "default") != cm.get("citing_order"):
        caveat = (f"Cảnh báo: lần trước quét {pm.get('n_citing')} bài trích dẫn (giới hạn {pm.get('max_citing')}), lần này "
                  f"{cm.get('n_citing')} (giới hạn {cm.get('max_citing')}). Khi giới hạn khác nhau hoặc lần trước chạm giới hạn, "
                  "một phần \"bài mới\" chỉ là bài lần trước chưa quét tới; xem cột năm. Chạy Monitor với cùng tham số và giới hạn đủ lớn.")
        log("monitor: " + caveat)
    L = [f"# Bài mới kể từ lần chạy {prev.get('meta', {}).get('generated', '?')}", "",
         f"Chạy lại ngày {net['meta']['generated']}. Bài mới trích dẫn ít nhất một tài liệu đầu vào: {len(new_cit)}. "
         f"Nút mới trên bản đồ (gợi ý mới): {len(new_nodes)}.", ""] + ([caveat, ""] if caveat else [])
    if new_nodes:
        L += ["## Gợi ý mới trên bản đồ", "", "| Vai trò | Năm | Tác giả đầu | Tên bài | DOI |", "|---|---|---|---|---|"]
        L += [f"| {n['role']} | {n['year']} | {n['first_author']} | {n['title'][:90]} | {n['doi']} |" for n in new_nodes]
    if new_cit:
        L += ["", "## Bài mới trích dẫn tài liệu đầu vào", "", "| Số tài liệu đầu vào được trích | Năm | Tên bài | DOI |", "|---|---|---|---|"]
        L += [f"| {c['n_inputs_cited']} | {c['year']} | {c['title'][:90]} | {c['doi']} |" for c in new_cit[:200]]
    open(os.path.join(out, "new_since_last.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    with open(os.path.join(out, "new_since_last.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kind", "id", "year", "title", "doi", "detail"])
        for n in new_nodes:
            w.writerow(["map_node", n["id"], n["year"], n["title"], n["doi"], n["role"]])
        for c in new_cit:
            w.writerow(["citing_work", c["id"], c["year"], c["title"], c["doi"], c["n_inputs_cited"]])
    log(f"monitor: {len(new_nodes)} new map nodes, {len(new_cit)} new citing works -> new_since_last.md")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("refs", help="reference file (.txt one per line, .ris, .bib), or '-' with --query")
    ap.add_argument("out")
    ap.add_argument("--query", help="start from an OpenAlex search instead of a reference list")
    ap.add_argument("--n", type=int, default=30, help="number of query seeds")
    ap.add_argument("--origin", help="Connected Papers style: one paper (DOI, PMID or OpenAlex id); the map is the papers most similar to it by co-citation and bibliographic coupling")
    ap.add_argument("--origin-n", type=int, default=40, help="papers kept around the origin (Connected Papers shows a few dozen)")
    ap.add_argument("--origin-pool", type=int, default=300, help="most co-cited papers whose reference lists are fetched as extra candidates")
    ap.add_argument("--resolve-titles", action="store_true")
    ap.add_argument("--top", type=int, default=15); ap.add_argument("--max-citing", type=int, default=2000)
    ap.add_argument("--min-shared", type=int, default=2)
    ap.add_argument("--sim-floor", type=float, default=0.80); ap.add_argument("--sim-k", type=int, default=3)
    ap.add_argument("--no-s2", action="store_true"); ap.add_argument("--no-icite", action="store_true")
    ap.add_argument("--no-crossref", action="store_true", help="skip Crossref retraction, expression-of-concern and correction notices")
    ap.add_argument("--title", default="")
    ap.add_argument("--keep-offtopic", action="store_true", help="keep suggestions that share no title word with the input list")
    ap.add_argument("--coauthor", type=int, default=0, help="add up to N works by authors who appear on 2 or more inputs (Litmaps-style co-authorship search)")
    ap.add_argument("--since", help="monitor mode: a previous output folder; lists works that are new since that run")
    ap.add_argument("--lib", default="inline", help="3D library: 'inline' (offline file) or a URL or relative path")
    a = ap.parse_args()
    if a.refs != "-" and a.origin:
        ap.error("--origin starts from one paper: give '-' instead of a reference file")
    if a.refs != "-" and not os.path.isfile(a.refs):
        ap.error("reference file not found: %s (give a .txt, .ris or .bib path, or '-' with --query)" % a.refs)
    if a.refs == "-" and not (a.query or a.origin):
        ap.error("'-' needs --query or --origin")
    os.makedirs(a.out, exist_ok=True)
    global CACHE
    CACHE = os.path.join(a.out, ".cache")
    prev = None
    if a.since:
        pj = os.path.join(a.since, "network.json")
        if not os.path.isfile(pj):
            ap.error("--since needs a previous output folder with network.json: " + a.since)
        prev = json.load(open(pj, encoding="utf-8"))
    net, _ = build(a)
    if prev is not None:
        write_monitor(net, prev, a.out)
    json.dump(net, open(os.path.join(a.out, "network.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_tables(net, a.out)
    write_report(net, a.out)
    write_html(net, a.out, a.title)
    write_html3d(net, a.out, a.title, a.lib)
    c = Counter(e["type"] for e in net["edges"])
    log(f"nodes {len(net['nodes'])}, edges {dict(c)}, clusters {len(net['clusters'])} -> {a.out}")


if __name__ == "__main__":
    main()
