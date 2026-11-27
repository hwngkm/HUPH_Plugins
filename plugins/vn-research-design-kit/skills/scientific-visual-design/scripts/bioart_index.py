#!/usr/bin/env python3
"""Parse NIH BioArt detail pages and rebuild the offline index used by asset_library.py."""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import re,json,sys
def parse(html):
    chunks=re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)',html,re.S)
    t=''.join(c.encode().decode('unicode_escape','ignore') for c in chunks)
    t=t.encode('latin-1','ignore').decode('utf-8','ignore')
    def field(label):
        m=re.search(r'"children":"'+label+r'"\}\],\["\$","\$L\w+",null,\{[^{}]*"children":"([^"]+)"',t)
        return m.group(1) if m else None
    files=[{"name":f["name"],"url":"https://bioart.niaid.nih.gov"+f["srcImg"],"format":f["fileFormat"],"caption":f.get("caption")} for f in
           [json.loads(x) for x in re.findall(r'\{"fileId":\d+,"s3Location":"[^"]+","uploadDate":"[^"]+","name":"[^"]+","metadata":\{[^{}]*\},"fileType":"[^"]+","fileFormat":"[^"]+","fileSize":\d+,"downloadCount":\d+,"bioartFileGroupId":\d+,"caption":"[^"]*","srcImg":"[^"]+"\}',t)]]
    title=None
    if files: title=re.sub(r"\s+-\s+[A-Za-z]+$","",files[0]["caption"] or "")
    lic='CC-BY' if '/images/licenses/cc-by' in t else None
    lic=lic or ('Public Domain' if '"children":"Public Domain"' in t else None)
    licm=re.search(r'"children":"(CC[- ]BY[^"]*)"',t)
    cats=re.findall(r'"href":"/discover\?category=[^"]*","children":"([^"]+)"',t)
    return {"title":title,"license":lic,
            "credit":field('Credit'),"creator":field('Creator') or field('Artist'),"bioart_id":(re.search(r'BIOART-\d+',t) or [None])[0] if re.search(r'BIOART-\d+',t) else None,
            "categories":cats,"files":files}


def refresh(max_id, workers=2, out=None):
    """Rebuild data/bioart_index.json.gz from the public detail pages (polite: 2 workers)."""
    import urllib.request, concurrent.futures as cf, gzip, os, time
    def get(i):
        try:
            req = urllib.request.Request(f"https://bioart.niaid.nih.gov/bioart/{i}", headers={"User-Agent": "vn-research-design-kit bioart index refresh"})
            with urllib.request.urlopen(req, timeout=40) as r:
                d = parse(r.read().decode("utf-8", "ignore"))
            time.sleep(0.3)
            if d["files"]:
                d["id"] = i; d["page"] = f"https://bioart.niaid.nih.gov/bioart/{i}"
                return d
        except Exception:
            return None
    out = []
    with cf.ThreadPoolExecutor(workers) as ex:
        for d in ex.map(get, range(1, max_id + 1)):
            if d:
                out.append({k: d[k] for k in ("id", "bioart_id", "title", "license", "credit", "creator", "page")}
                           | {"files": [{"caption": f["caption"], "url": f["url"], "format": f["format"]} for f in d["files"]]})
    p = out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "bioart_index.json.gz")
    with gzip.open(p, "wt", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"{len(out)} entries written to {p}")


if __name__ == "__main__":
    # usage: bioart_index.py [max_id] [--out FILE]   (default 1100; raise when BioArt grows;
    # default output is this skill's data/bioart_index.json.gz, which asset_library.py reads)
    args = sys.argv[1:]
    if args[:1] in (["-h"], ["--help"]) or (args and not args[0].isdigit() and args[0] != "--out"):
        print("usage: bioart_index.py [max_id] [--out FILE]   (default max_id 1100; fetches NIH BioArt pages)"); sys.exit(0 if args[:1] in (["-h"], ["--help"]) else 2)
    out = None
    if "--out" in args:
        k = args.index("--out"); out = args[k + 1]; del args[k:k + 2]
    refresh(int(args[0]) if args else 1100, out=out)
