#!/usr/bin/env python3
"""Fail when a personal detail is left in the shared sources (the repo is public).

Usage
  check_personal.py PATH [PATH ...]
Looks for: the owner's personal name or private kit name, personal e-mail addresses, Vietnamese phone
numbers, user home paths, private claude.ai links and artifact or session ids. Vendor code, licence texts
and Vietnamese surname lists in code are skipped. Exit 0 clean, 1 when something is found.
"""
import pathlib, re, sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

CHECKS = [
    ("personal name", re.compile(r"\bKim\b(?!\s*(Ngân|Liên|Sơn|Thoa|Anh|Chi|Oanh))|kim-research")),
    ("e-mail", re.compile(r"\b(?!you@|name@|user@)[\w.+-]+@(?!users\.noreply\.github\.com|example\.)[A-Za-z][\w-]*\.[A-Za-z]{2,}\b")),
    ("phone", re.compile(r"(?<![\w.])(0|\+84)(3|5|7|8|9)\d{8}(?![\w])")),
    ("home path", re.compile(r"C:\\\\?Users\\\\?(?!<|USER|%)\w+|/Users/(?!<)\w+")),
    ("private link", re.compile(r"claude\.ai/(artifact|project|code/session|code/project)/\w")),
    ("private id", re.compile(r"\b(trig|chan|session|cmsg|env)_[A-Za-z0-9]{12,}\b|artifact `[0-9a-f-]{36}`")),
]
TEXT = {".md", ".json", ".html", ".py", ".txt", ".yaml", ".yml", ".sh", ".ps1"}
SKIP_LINE = re.compile(r"Nguyễn|Trần|surname|family name|VN_FAMILY|VNF=")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    hits = []
    for base in map(pathlib.Path, sys.argv[1:]):
        files = [base] if base.is_file() else sorted(base.rglob("*")) if base.exists() else []
        for f in files:
            if (not f.is_file() or f.suffix.lower() not in TEXT or f.name == "check_personal.py"
                    or {"vendor", "licenses", ".git", "__pycache__"} & set(f.parts) or "licens" in f.name.lower()):
                continue
            for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if SKIP_LINE.search(line):
                    continue
                for what, rx in CHECKS:
                    m = rx.search(line)
                    if m:
                        hits.append(f"{f}:{i}: {what}: {m.group(0)}")
                        break
    for h in hits:
        print(h)
    print("clean" if not hits else f"{len(hits)} personal detail(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
