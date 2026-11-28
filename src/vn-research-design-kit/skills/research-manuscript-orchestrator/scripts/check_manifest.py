#!/usr/bin/env python3
"""Check that one run produced every file it declared, before the work is called done.

  python3 check_manifest.py run-manifest.json [--root DIR]
  python3 check_manifest.py --new RUN_ID [--out run-manifest.json]   write an empty manifest with a start time

Manifest (JSON, written BEFORE the work starts):
{
  "runId": "draft-2",                       # new id for every run that changes content
  "started": "2026-11-28T10:00:00+07:00",   # files older than this are stale evidence
  "outputs": [
    {"path": "ms/outline.json", "why": "stage 1"},
    {"path": "ms/draft_v2.docx"},
    {"path": "ms/review/scores.json", "contains": "draft-2"},   # file must mention the run id
    {"path": "out/slide-03.png", "minBytes": 4096}
  ]
}
Paths are relative to --root (default: the manifest's folder). For each output: the file exists,
was modified after "started", is larger than a floor for its type (an empty or truncated write is
not evidence), and, if "contains" is set, holds that text. JSON outputs must parse.

What this does NOT prove: that the content is correct, the numbers match their source, or the
slides look right. It proves coverage and freshness only; quality needs its own check (claim-
verification, phan-bien-doc-lap-slide, check_ai_chars.py). Idea from the evidence manifest of
majidmanzarpour/threejs-game-skills (MIT); no code copied.
Exit 0 when every output passes, 1 otherwise, 2 on a bad manifest.
"""
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse, datetime, json, pathlib, sys

# bytes below which a file of this type is a stub, not a deliverable
FLOORS = {".png": 1024, ".jpg": 1024, ".jpeg": 1024, ".webp": 512, ".svg": 200, ".pdf": 1024,
          ".docx": 2048, ".pptx": 4096, ".xlsx": 2048, ".mp4": 4096, ".webm": 4096, ".mp3": 512,
          ".wav": 512, ".json": 2, ".bib": 50, ".csv": 10, ".md": 20, ".txt": 10, ".html": 100}


def parse_time(s):
    t = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.astimezone()


def check(manifest_path, root=None):
    try:
        m = json.loads(pathlib.Path(manifest_path).read_text(encoding="utf-8"))
        run_id, started, outputs = m["runId"], parse_time(m["started"]), m["outputs"]
        if not run_id or not isinstance(outputs, list) or not outputs:
            raise ValueError("runId must be non-empty and outputs a non-empty list")
        paths = [o["path"] for o in outputs]
        if len(set(paths)) != len(paths):
            raise ValueError("duplicate output paths")
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None, [f"bad manifest: {e}"]
    base = pathlib.Path(root) if root else pathlib.Path(manifest_path).resolve().parent
    rows, bad = [], []
    for o in outputs:
        p = base / o["path"]
        problems = []
        if not p.is_file():
            problems.append("missing")
        else:
            st = p.stat()
            mtime = datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc)
            if mtime < started:
                problems.append(f"stale (modified {mtime.astimezone().isoformat(timespec='seconds')}, before the run started)")
            floor = o.get("minBytes", FLOORS.get(p.suffix.lower(), 1))
            if st.st_size < floor:
                problems.append(f"{st.st_size} bytes, below the {floor}-byte floor for {p.suffix or 'this type'}")
            if p.suffix.lower() == ".json" and st.st_size:
                try:
                    json.loads(p.read_text(encoding="utf-8"))
                except ValueError as e:
                    problems.append(f"invalid JSON ({e})")
            if o.get("contains"):
                try:
                    txt = p.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    txt = ""
                if o["contains"] not in txt:
                    problems.append(f"does not contain {o['contains']!r}")
        rows.append((o["path"], problems))
        if problems:
            bad.append(o["path"] + ": " + "; ".join(problems))
    return (run_id, rows), bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", nargs="?")
    ap.add_argument("--root")
    ap.add_argument("--new", metavar="RUN_ID", help="write a manifest skeleton with the start time now")
    ap.add_argument("--out", default="run-manifest.json")
    a = ap.parse_args()
    if a.new:
        out = pathlib.Path(a.out)
        if out.exists():
            sys.exit(f"{out} exists; use a new file or a new run id")
        now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        out.write_text(json.dumps({"runId": a.new, "started": now, "outputs": []}, indent=2), encoding="utf-8")
        print(f"wrote {out}; add the outputs this run must produce before starting the work")
        return
    if not a.manifest:
        ap.error("give a manifest, or --new RUN_ID")
    res, bad = check(a.manifest, a.root)
    if res is None:
        print(bad[0])
        sys.exit(2)
    run_id, rows = res
    for path, problems in rows:
        print(("OK   " if not problems else "FAIL ") + path + ("" if not problems else ": " + "; ".join(problems)))
    print(f"run {run_id}: {len(rows) - len(bad)}/{len(rows)} outputs present and fresh"
          + ("" if not bad else "; coverage only, not quality"))
    print("clean (coverage and freshness only; check quality separately)" if not bad else f"{len(bad)} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
