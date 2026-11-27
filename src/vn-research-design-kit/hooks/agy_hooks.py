#!/usr/bin/env python3
"""House-rule hooks for Antigravity (IDE, App, CLI). Claude uses hooks/hooks.json and check_written.py instead.

  python hooks/agy_hooks.py session   SessionStart: inject HOUSE-RULES.md as a system message
  python hooks/agy_hooks.py pre       PreToolUse on file writes: deny a write whose new text has AI-typical glyphs

Payload format observed in Antigravity IDE on 26/11/2026 (agy 1.4.8, Windows 11): stdin is JSON with
toolCall.name ("write_file" with args Path, Content, Overwrite; "edit_file" with args Path, Target,
Replacement); the documented names write_to_file, replace_file_content and multi_replace_file_content are
accepted too. Antigravity IDE does not run hooks packaged in a plugin, so agy_install_hooks.py registers
this script in ~/.gemini/config/hooks.json with absolute paths. Only toolCall is read: lastUserInput also holds the
user's message and must not drive a decision. Deliverable text files only (.md .txt .html .htm .csv);
skill, plugin and agent files are skipped, and so is any file whose name contains ".verbatim." (copies of
official or user text that must keep their punctuation). Never fails closed: on any error it allows.
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
if hasattr(_sys.stdin, "reconfigure"):
    _sys.stdin.reconfigure(encoding="utf-8", errors="replace")
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "vn-output-hygiene", "scripts"))
TEXT_EXT = (".md", ".txt", ".html", ".htm", ".csv")
SKIP = re.compile(r"(^|[\\/])(\.claude|\.agents|\.gemini|skills|node_modules|\.git)([\\/]|$)|SKILL\.md$|CLAUDE\.md$|AGENTS\.md$|GEMINI\.md$|CHANGELOG|\.verbatim\.", re.I)
PATH_KEYS = ("Path", "TargetFile", "path", "file_path", "AbsolutePath")
NEW_TEXT_KEYS = ("Content", "CodeContent", "Replacement", "ReplacementContent", "content", "new_string")


def out(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    sys.exit(0)


def session():
    try:
        rules = open(os.path.join(HERE, "..", "HOUSE-RULES.md"), encoding="utf-8").read().strip()
    except OSError:
        out({})
    out({"injectSteps": [{"systemMessage": {"systemMessage": rules}}]})


def new_texts(args):
    texts = [args[k] for k in NEW_TEXT_KEYS if isinstance(args.get(k), str)]
    for v in args.values():  # multi-edit tools pass a list of chunks
        if isinstance(v, list):
            for ch in v:
                if isinstance(ch, dict):
                    texts += [ch[k] for k in NEW_TEXT_KEYS if isinstance(ch.get(k), str)]
    return texts


def pre():
    try:
        data = json.loads(sys.stdin.read() or "{}")
        args = ((data.get("toolCall") or {}).get("args")) or {}
        path = next((args[k] for k in PATH_KEYS if isinstance(args.get(k), str)), "")
    except Exception:
        out({"decision": "allow"})
    if not path.lower().endswith(TEXT_EXT) or SKIP.search(path):
        out({"decision": "allow"})
    try:
        import check_ai_chars as c
    except Exception:
        out({"decision": "allow"})
    is_md = path.lower().endswith(".md")
    hits = []
    for t in new_texts(args):
        if is_md:
            t = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)
            t = re.sub(r"`[^`\n]*`", "", t)
        t = re.sub(r"https?://\S+", "", t)
        for ln, line in enumerate(t.split("\n"), 1):
            names = c.scan_line(line)
            if not is_md:
                names += [n for rx, n in c.MD if rx.search(line)]
            hits += [f"line {ln} of the new text: {n}" for n in names]
    if hits:
        name = re.split(r"[\\/]", path)[-1]
        out({"decision": "deny", "reason": f"House rule 5 (no AI-typical glyphs): the text for {name} has "
             f"{len(hits)} AI-typical glyph(s): " + "; ".join(hits[:12]) + ". Replace them with plain punctuation "
             "(skill vn-output-hygiene) and write again. If the user's sample or an official text needs them, save it "
             "as NAME.verbatim.md and say so."})
    out({"decision": "allow"})


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "session":
        session()
    elif mode == "pre":
        pre()
    else:
        print(__doc__)
        sys.exit(0)
