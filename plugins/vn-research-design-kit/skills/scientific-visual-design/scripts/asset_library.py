#!/usr/bin/env python3
"""Search and fetch free, licence-checked illustrations for figures.

Sources and how they are reached (terms checked 2026-11-24, see
references/asset-sourcing-and-composition.md):
  bioart      NIH NIAID BioArt Source. Offline index (data/bioart_index.json.gz, 964 entries:
              936 public domain, 28 CC BY), downloads through bioart.niaid.nih.gov/api.
  healthicons Health Icons (CC0). npm package @iconify-json/healthicons, cached on first use.
  bioicons    Bioicons (per-icon licence). GitHub index, cached on first use.
  phil        CDC Public Health Image Library. No search API: find a PID with WebSearch
              "site:phil.cdc.gov <term>" or the PHIL site in a browser, then `phil PID`.
              Licence is read from the item page; only items stating public domain pass.
  servier     Servier Medical Art (CC BY 4.0). Its terms forbid bots and scrapers, so this
              tool never contacts it: `servier QUERY` prints the search link for the user to
              open and download by hand; then `add` records the file.

Commands:
  asset_library.py search QUERY [--source bioart,healthicons,bioicons] [--limit 12]
  asset_library.py fetch bioart ID [--variant grey|bw|blue|...|svg] --out DIR
  asset_library.py fetch healthicons NAME --out DIR          (outline names end in -outline)
  asset_library.py fetch bioicons CATEGORY/AUTHOR/NAME --out DIR   (as printed by search)
  asset_library.py phil PID --out DIR [--hires]
  asset_library.py servier QUERY
  asset_library.py add FILE --title T --author A --source URL --license LIC --out DIR
Every fetch writes the asset into DIR/assets/ and appends an entry (slot left empty) to
DIR/manifest.json, ready for svg_place.py and asset_manifest.py.
Polite use: one request at a time, a pause between downloads, no bulk mirroring.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, gzip, html, io, json, os, re, sys, tarfile, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
CACHE = os.path.expanduser("~/.cache/kim-asset-library")
UA = {"User-Agent": "vn-research-design-kit asset_library (figure composition; polite)"}


def get(url, binary=False, timeout=60):
    # icon paths contain spaces and accented names; quote them but keep the URL structure
    url = urllib.parse.quote(url, safe=":/?=&%#+,;@~")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
    time.sleep(0.5)
    return b if binary else b.decode("utf-8", "ignore")


# ---------- indexes ----------
def bioart_index():
    with gzip.open(os.path.join(DATA, "bioart_index.json.gz"), "rt", encoding="utf-8") as f:
        return json.load(f)


def healthicons_index():
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, "healthicons.json")
    if not os.path.exists(p):
        meta = json.loads(get("https://registry.npmjs.org/@iconify-json/healthicons/latest"))
        tgz = get(meta["dist"]["tarball"], binary=True)
        with tarfile.open(fileobj=io.BytesIO(tgz)) as t:
            data = t.extractfile("package/icons.json").read()
        open(p, "wb").write(data)
    return json.load(open(p, encoding="utf-8"))


def bioicons_index():
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, "bioicons.json")
    if not os.path.exists(p):
        _data = get("https://raw.githubusercontent.com/duerrsimon/bioicons/main/static/icons/icons.json")
        open(p, "w").write(_data)
    return json.load(open(p, encoding="utf-8"))


BIOICON_LIC = {"cc-0": "CC0", "cc-by-3.0": "CC-BY-3.0", "cc-by-4.0": "CC-BY-4.0", "mit": "MIT",
               "bsd": "BSD", "cc-by-sa-4.0": "CC-BY-SA-4.0", "cc-by-sa-3.0": "CC-BY-SA-3.0"}
LIC_URL = {"CC-BY-3.0": "https://creativecommons.org/licenses/by/3.0/", "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
           "CC-BY-SA-3.0": "https://creativecommons.org/licenses/by-sa/3.0/", "CC-BY-SA-4.0": "https://creativecommons.org/licenses/by-sa/4.0/"}


def needs_credit(lic):
    """Licences whose terms require attribution (CC BY family, MIT and BSD notices)."""
    return "BY" in (lic or "").upper() or (lic or "").upper() in ("MIT", "BSD")


def score(text, terms):
    t = (text or "").lower()
    return sum((2 if re.search(r"\b" + re.escape(w), t) else 0) + (1 if w in t else 0) for w in terms)


def cmd_search(a):
    terms = [w.lower() for w in a.query.split()]
    srcs = a.source.split(",")
    if "bioart" in srcs:
        hits = sorted(((score(e["title"], terms), e) for e in bioart_index()), key=lambda x: -x[0])
        hits = [e for s, e in hits if s > 0][: a.limit]
        print(f"## bioart ({len(hits)} shown)")
        for e in hits:
            fmts = sorted({f["format"] for f in e["files"]})
            print(f"  bioart {e['id']:<4} {e['title'][:48]:<48} {e['license'] or '?':<13} {','.join(fmts):<9} {e['page']}")
    if "healthicons" in srcs:
        d = healthicons_index()
        names = [k for k in d["icons"] if not k.endswith("-24px")]
        hits = sorted(((score(k.replace("-", " "), terms), k) for k in names), key=lambda x: -x[0])
        hits = [k for s, k in hits if s > 0][: a.limit]
        print(f"## healthicons CC0 ({len(hits)} shown)")
        for k in hits:
            print(f"  healthicons {k}")
    if "bioicons" in srcs:
        d = bioicons_index()
        hits = sorted(((score(x["name"].replace("_", " ").replace("-", " ") + " " + x["category"], terms), x) for x in d), key=lambda x: -x[0])
        hits = [x for s, x in hits if s > 0][: a.limit]
        print(f"## bioicons ({len(hits)} shown)")
        for x in hits:
            print(f"  bioicons {x['category']}/{x['author']}/{x['name']}  {BIOICON_LIC.get(x['license'], x['license'])}")
    print("\nAlso: CDC PHIL (WebSearch 'site:phil.cdc.gov " + a.query + "', then `phil PID`); "
          "Servier Medical Art (`servier " + a.query + "`, manual download).")


# ---------- manifest ----------
def record(out, entry):
    if needs_credit(entry.get("license")) and not (entry.get("credit") or "").strip():
        sys.exit("refusing to record %s: licence %s requires attribution but no credit line was given" % (entry["file"], entry["license"]))
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    mp = os.path.join(out, "manifest.json")
    m = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {"assets": []}
    m["assets"] = [x for x in m["assets"] if x["file"] != entry["file"]] + [entry]
    json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"saved {entry['file']}  [{entry['license']}]  credit: {entry.get('credit','')}")


def slug(s):
    return re.sub(r"[^A-Za-z0-9_-]+", "_", s).strip("_")[:60]


def cmd_fetch(a):
    if a.source == "bioart":
        e = next((x for x in bioart_index() if str(x["id"]) == a.id), None)
        if not e:
            sys.exit("no such bioart id in index; check the page or refresh the index")
        files = e["files"]
        f = files[0]
        if a.variant:
            v = a.variant.lower()
            cand = [x for x in files if v == x["format"].lower() or v in (x["caption"] or "").lower()]
            if not cand:
                sys.exit("variants: " + ", ".join(sorted({x['caption'] or x['format'] for x in files})))
            f = cand[0]
        ext = f["format"].lower()
        name = f"bioart_{e['id']}_{slug(f['caption'] or e['title'])}.{ext}"
        os.makedirs(os.path.join(a.out, "assets"), exist_ok=True)
        _data = get(f["url"], binary=True)
        open(os.path.join(a.out, "assets", name), "wb").write(_data)
        lic = "PD" if e["license"] == "Public Domain" else ("CC-BY-4.0" if e["license"] == "CC-BY" else "UNKNOWN")
        record(a.out, {"slot": "", "file": "assets/" + name, "recolor": None, "title": e["title"],
                       "author": e.get("creator") or "NIAID", "source": e["page"], "license": lic, "modified": False,
                       "credit": f"Illustration from NIAID NIH BioArt Source ({e['page'].replace('https://', '')})"})
    elif a.source == "healthicons":
        d = healthicons_index()
        ic = d["icons"].get(a.id)
        if not ic:
            sys.exit("unknown icon; run search")
        w = ic.get("width", d.get("width", 48)); h = ic.get("height", d.get("height", 48))
        name = f"hi_{a.id}.svg"
        os.makedirs(os.path.join(a.out, "assets"), exist_ok=True)
        open(os.path.join(a.out, "assets", name), "w").write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{ic["body"]}</svg>')
        record(a.out, {"slot": "", "file": "assets/" + name, "recolor": "#0e6ba8", "title": a.id,
                       "author": "Resolve to Save Lives", "source": "https://healthicons.org", "license": "CC0",
                       "modified": True, "credit": ""})
    elif a.source == "bioicons":
        cat, author, name = a.id.split("/", 2)
        x = next((i for i in bioicons_index() if i["category"] == cat and i["author"] == author and i["name"] == name), None)
        if not x:
            sys.exit("not found; copy the id from search")
        u_ = lambda t: t.replace(" ", "_")  # the repo stores folders with underscores where the index has spaces
        url = f"https://raw.githubusercontent.com/duerrsimon/bioicons/main/static/icons/{x['license']}/{u_(cat)}/{u_(author)}/{u_(name)}.svg"
        fn = f"bi_{slug(name)}.svg"
        os.makedirs(os.path.join(a.out, "assets"), exist_ok=True)
        _data = get(url, binary=True)
        open(os.path.join(a.out, "assets", fn), "wb").write(_data)
        lic = BIOICON_LIC.get(x["license"], x["license"].upper())
        who = author.replace("_", " ")
        credit = ""
        if needs_credit(lic):
            credit = "%s by %s, via Bioicons (bioicons.com), licensed under %s%s" % (
                name.replace("_", " "), who, lic.replace("-", " ", 2), (" (" + LIC_URL[lic] + ")") if lic in LIC_URL else "")
        record(a.out, {"slot": "", "file": "assets/" + fn, "recolor": None, "title": name,
                       "author": who, "source": "https://bioicons.com", "license": lic,
                       "modified": False, "credit": credit})


def cmd_phil(a):
    pid = re.sub(r"\D", "", a.pid)
    page = f"https://wwwn.cdc.gov/phil/Details.aspx?pid={pid}"
    s = get(page)
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    t = re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", t))
    def between(a_, b_):
        m = re.search(re.escape(a_) + r"\s*(.*?)\s*" + re.escape(b_), t, re.S)
        return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    caption = between("Caption:", "High Resolution:") or between("Caption:", "Content Provider")
    provider = between("Content Provider(s):", "Creation Date:")
    photo = between("Photo Credit:", "Links:")
    rights = between("Copyright Restrictions:", "Add to My Pictures") or between("Copyright Restrictions:", "PHIL Home")
    pd = "public domain" in rights.lower() and "copyright protected" not in rights.lower()
    print(f"PHIL {pid}: {caption[:160]}\nProvider: {provider} | Photo credit: {photo or '-'}\nRights: {rights[:300]}")
    if not pd:
        print("BLOCKED: not stated as public domain; needs permission from the content provider.")
        return 1
    url = f"https://wwwn.cdc.gov/phil/PHIL_Images/{pid}/{pid}" + (".tif" if a.hires else "_lores.jpg")
    os.makedirs(os.path.join(a.out, "assets"), exist_ok=True)
    data = get(url, binary=True, timeout=180)
    fn = f"phil_{pid}.png" if a.hires else f"phil_{pid}_lores.jpg"
    if a.hires:
        from PIL import Image
        Image.open(io.BytesIO(data)).save(os.path.join(a.out, "assets", fn))
    else:
        open(os.path.join(a.out, "assets", fn), "wb").write(data)
    who = photo or provider.replace("CDC/", "").strip() or "CDC"
    record(a.out, {"slot": "", "file": "assets/" + fn, "recolor": None, "title": f"PHIL {pid}",
                   "author": who, "source": page, "license": "CDC-PD", "modified": False,
                   "credit": f"Source: CDC/{who}, Public Health Image Library (PHIL {pid}), available free at phil.cdc.gov"})
    return 0


def cmd_servier(a):
    print("Servier Medical Art terms forbid bots and scrapers: this tool does not contact the site.")
    print("Open and download by hand (PNG per image, or the PPTX kit with editable shapes):")
    print("  https://smart.servier.com/?s=" + urllib.parse.quote_plus(a.query))
    print("Then record it: asset_library.py add FILE --title '<image title>' --author 'Servier Medical Art' "
          "--source '<image page URL>' --license CC-BY-4.0 --out DIR")
    print("Credit (unmodified): Image provided by Servier Medical Art (https://smart.servier.com/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).")
    print("Credit (changed colours or text): Image adapted from Servier Medical Art (https://smart.servier.com/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).")


def cmd_add(a):
    os.makedirs(os.path.join(a.out, "assets"), exist_ok=True)
    fn = os.path.basename(a.file)
    dst = os.path.join(a.out, "assets", fn)
    if os.path.abspath(a.file) != os.path.abspath(dst):
        open(dst, "wb").write(open(a.file, "rb").read())
    credit = a.credit or ""
    if not credit and "servier" in a.source.lower():
        credit = "Image provided by Servier Medical Art (https://smart.servier.com/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)"
    record(a.out, {"slot": "", "file": "assets/" + fn, "recolor": None, "title": a.title, "author": a.author,
                   "source": a.source, "license": a.license, "modified": False, "credit": credit})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("search"); s.add_argument("query"); s.add_argument("--source", default="bioart,healthicons,bioicons"); s.add_argument("--limit", type=int, default=12)
    f = sp.add_parser("fetch"); f.add_argument("source", choices=["bioart", "healthicons", "bioicons"]); f.add_argument("id"); f.add_argument("--variant"); f.add_argument("--out", required=True)
    p = sp.add_parser("phil"); p.add_argument("pid"); p.add_argument("--out", required=True); p.add_argument("--hires", action="store_true")
    v = sp.add_parser("servier"); v.add_argument("query")
    d = sp.add_parser("add"); d.add_argument("file"); d.add_argument("--title", required=True); d.add_argument("--author", required=True)
    d.add_argument("--source", required=True); d.add_argument("--license", required=True); d.add_argument("--credit"); d.add_argument("--out", required=True)
    a = ap.parse_args()
    return {"search": cmd_search, "fetch": cmd_fetch, "phil": cmd_phil, "servier": cmd_servier, "add": cmd_add}[a.cmd](a) or 0


if __name__ == "__main__":
    sys.exit(main())
