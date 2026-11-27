#!/usr/bin/env python3
"""Flag AI-typical characters in a deliverable before it ships.
Usage: check_ai_chars.py FILE [FILE...] [--curly] [--allow "→,…"]
Reads .md .txt .html .csv directly; .docx/.pptx via XML text runs, including headers, footers, footnotes, endnotes, comments, notes, charts and SmartArt. Exit 1 if anything is flagged.
Not flagged: plain hyphen "-" (incl. the official motto "Độc lập - Tự do - Hạnh phúc"), code fences/inline code in .md, URLs.
--curly also flags curly quotes (off by default: Vietnamese administrative texts use “ ”)."""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import re, sys, zipfile, html
RULES = [
    ("—", "em dash —"), ("–", "en dash –"), ("―", "horizontal bar ―"),
    ("→", "arrow →"), ("←", "arrow ←"), ("⇒", "arrow ⇒"), ("➜", "arrow ➜"), ("➡", "arrow ➡"),
    ("•", "bullet • inside text"), ("·", "middle dot ·"), ("…", "ellipsis …"),
    ("✓", "check ✓"), ("✔", "check ✔"), ("★", "star ★"), ("✨", "sparkles ✨"),
]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U0000260F\U00002613-\U000026FF\U0001F000-\U0001F2FF\U00002700-\U000027BF\U00002B50-\U00002B55\uFE0F]")
# whole Unicode blocks, so variants such as ↑ ↓ ↔ ➔ ⟶ ⤴ are caught without listing each one
RANGES = [
    (re.compile("[\u2190-\u21FF\u27F0-\u27FF\u2900-\u297F\u2B00-\u2B4F]"), "arrow"),
    (re.compile("[\u25AA\u25AB\u25CF\u25E6\u2023\u2043\u25A0\u25C6\u25C7\u2219]"), "decorative bullet"),
]


def scan_line(line, rules=None, allow=()):
    """Names of AI-typical glyph problems on one line (shared with the PostToolUse hook)."""
    rules = RULES if rules is None else rules
    hits = [name for ch, name in rules if ch in line and ch not in allow]
    for rx, name in RANGES:
        for ch in set(rx.findall(line)):
            if ch not in allow and not any(ch == r[0] for r in rules):
                hits.append("%s %s" % (name, ch))
    if EMOJI.search(line):
        bad = [ch for ch in set(EMOJI.findall(line)) if ch not in allow and not any(ch == r[0] for r in rules)]
        if bad:
            hits.append("emoji or dingbat " + "".join(sorted(bad)))
    return hits
MD = [(re.compile(r"\*\*[^*\n]+\*\*"), "leftover **bold** markdown"), (re.compile(r"^#{1,6} ", re.M), "leftover # heading")]
CURLY = [("“", "curly quote “"), ("”", "curly quote ”"), ("‘", "curly quote ‘"), ("’", "curly quote ’")]

def text_of(path):
    if path.endswith((".docx", ".pptx")):
        z = zipfile.ZipFile(path)
        parts = [n for n in z.namelist() if re.match(r"(word/document|word/footnotes|word/endnotes|word/comments|word/header\d*|word/footer\d*|ppt/slides/slide\d+|ppt/notesSlides/notesSlide\d+|ppt/charts/chart\d+|ppt/diagrams/data\d+|word/charts/chart\d+)\.xml$", n)]
        out = []
        for n in sorted(parts):
            x = z.read(n).decode("utf8", "ignore")
            for p in re.findall(r"<(?:w|a):p[ >].*?</(?:w|a):p>", x, re.S):
                out.append(html.unescape("".join(re.findall(r"<(?:w|a):t(?: [^>]*)?>([^<]*)</(?:w|a):t>", p))))
        return "\n".join(out), False
    t = open(path, encoding="utf8").read()
    if path.endswith((".html", ".htm")):
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", t, flags=re.S); t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return t, path.endswith(".md")

def main():
    args = sys.argv[1:]; curly = "--curly" in args
    allow = set(args[args.index("--allow") + 1].split(",")) if "--allow" in args else set()
    files = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--allow")]
    if not files or "-h" in args or "--help" in args:
        print(__doc__ or "Usage: check_ai_chars.py FILE [FILE...] [--curly] [--allow CHARS]"); sys.exit(0 if ("-h" in args or "--help" in args) else 2)
    rules = RULES + (CURLY if curly else [])
    bad = 0
    for f in files:
        t, is_md = text_of(f)
        if is_md: t = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S); t = re.sub(r"`[^`\n]*`", "", t)
        t = re.sub(r"https?://\S+", "", t)
        for ln, line in enumerate(t.split("\n"), 1):
            hits = scan_line(line, rules, allow)
            if not is_md: hits += [name for rx, name in MD if rx.search(line)]
            for h in hits:
                bad += 1; print(f"{f}:{ln}: {h}: {line.strip()[:90]}")
    print(f"{bad} flagged" if bad else "clean"); sys.exit(1 if bad else 0)

if __name__ == "__main__": main()
