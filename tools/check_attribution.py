#!/usr/bin/env python3
"""Fail when AI is credited as author, co-author or contributor (house rule 6).

Usage
  check_attribution.py [PATH ...]          scan files (default: src/ tools/ docs/ and top-level docs)
  check_attribution.py --commits RANGE     also scan commit authors and messages, e.g. origin/main..HEAD
Exit 0 clean, 1 when a credit line is found. Licence texts and this script are skipped.
"""
import argparse, pathlib, re, subprocess, sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

AI = r"(claude|anthropic|chatgpt|openai|gpt-?\d|gemini|copilot|codex|cursor|llm|ai|agent)"
PATTERNS = [
    re.compile(r"co-authored-by:.*" + AI, re.I),
    re.compile(r"generated (with|by) \[?" + AI, re.I),
    re.compile(r"claude-session:", re.I),
    re.compile(r"noreply@anthropic\.com", re.I),
    re.compile(r"\"(author|contributors?)\"\s*:\s*[\[{]?\s*(\{\s*\"name\"\s*:\s*)?\"[^\"]*" + AI + r"\b", re.I),
]
SKIP_NAMES = {"check_attribution.py"}
TEXT = {".md", ".txt", ".json", ".yaml", ".yml", ".py", ".sh", ".ps1", ".bat", ".html", ".toml"}


def scan_text(label, text):
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        for p in PATTERNS:
            if p.search(line):
                hits.append(f"{label}:{i}: {line.strip()[:160]}")
                break
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--commits", help="git revision range to check, e.g. origin/main..HEAD")
    a = ap.parse_args()
    root = pathlib.Path(__file__).resolve().parent.parent
    paths = [pathlib.Path(p) for p in a.paths] or [root / d for d in ("src", "tools", "docs", ".claude-plugin")] + \
        [root / f for f in ("README.md", "HUONG-DAN-CAI-DAT.md", "AGENTS.md")]
    hits = []
    for base in paths:
        files = [base] if base.is_file() else sorted(base.rglob("*")) if base.exists() else []
        for f in files:
            if not f.is_file() or f.name in SKIP_NAMES or f.suffix.lower() not in TEXT or "licens" in f.name.lower():
                continue
            hits += scan_text(str(f), f.read_text(encoding="utf-8", errors="replace"))
    if a.commits:
        log = subprocess.run(["git", "-C", str(root), "log", "--format=%h%x00%an <%ae>%x00%cn <%ce>%x00%B%x01", a.commits],
                             capture_output=True, text=True, encoding="utf-8")
        if log.returncode != 0:
            print("git log failed: " + log.stderr.strip())
            return 2
        for rec in log.stdout.split("\x01"):
            parts = rec.strip("\n").split("\x00")
            if len(parts) < 4:
                continue
            h, author, committer, body = parts
            for who in (author, committer):
                if re.search(r"noreply@anthropic\.com|\b" + AI + r"\b", who, re.I):
                    hits.append(f"commit {h}: author or committer {who}")
            hits += scan_text(f"commit {h} message", body)
    for h in hits:
        print(h)
    print("clean" if not hits else f"{len(hits)} AI credit line(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
