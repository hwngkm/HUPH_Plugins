#!/usr/bin/env python3
"""PostToolUse hook: after Write/Edit/MultiEdit, scan the written file for AI-typical glyphs (house rule 5).
Deliverable types only (.md .txt .html .htm .csv .docx .pptx); skips skill/plugin/config files and code.
Prints {"decision":"block","reason":...} so Claude fixes the file; prints nothing when clean."""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
if hasattr(_sys.stdin, "reconfigure"):
    _sys.stdin.reconfigure(encoding="utf-8", errors="replace")
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "vn-output-hygiene", "scripts"))
try:
    data = json.load(sys.stdin)
    path = (data.get("tool_input") or {}).get("file_path") or ""
except Exception:
    sys.exit(0)
if not path.lower().endswith((".md", ".txt", ".html", ".htm", ".csv", ".docx", ".pptx")) or not os.path.isfile(path):
    sys.exit(0)
if re.search(r"(/|^)(\.claude|skills|node_modules|\.git)(/|$)|SKILL\.md$|CLAUDE\.md$|AGENTS\.md$|CHANGELOG", path):
    sys.exit(0)
import check_ai_chars as c
try:
    text, is_md = c.text_of(path)
except Exception:
    sys.exit(0)
if is_md:
    text = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S); text = re.sub(r"`[^`\n]*`", "", text)
text = re.sub(r"https?://\S+", "", text)
hits = []
for ln, line in enumerate(text.split("\n"), 1):
    names = c.scan_line(line)
    if not is_md:
        names += [n for rx, n in c.MD if rx.search(line)]
    hits += [f"line {ln}: {n}" for n in names]
if hits:
    print(json.dumps({"decision": "block", "reason": f"House rule 5 (no AI-typical glyphs): {os.path.basename(path)} has AI-typical glyphs ({len(hits)}): " + "; ".join(hits[:12]) + ". Replace them with plain punctuation (see vn-output-hygiene), or keep only if the user's sample or an official text uses them."}, ensure_ascii=False))
sys.exit(0)
