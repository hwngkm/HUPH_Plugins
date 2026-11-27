#!/usr/bin/env python3
"""Register or remove the house-rule hook in Antigravity's global hooks file (~/.gemini/config/hooks.json).

  python agy_install_hooks.py install [--python CMD] [--session]
  python agy_install_hooks.py uninstall

Why: Antigravity runs a hooks.json packaged inside a plugin only in the App and CLI; Antigravity IDE
(agy 1.4.8, Windows 11, tested 26/11/2026) loaded it but never ran it. The global file applies to App, CLI
and IDE. The hook (agy_hooks.py, next to this file) denies writes of .md .txt .html .csv whose new text
has AI-typical glyphs. House rules reach the agent through the plugin rule rules/AGENTS.md; --session also
injects them at session start (they are then sent twice).

Keeps every other hook in the file, backs the old file up as hooks.json.bak-YYYYMMDD-HHMMSS, writes UTF-8
without BOM, and only touches the entry named "vn-house-rules".
"""
# Windows: pipes default to the ANSI code page; force UTF-8 so Vietnamese output never crashes
import sys as _sys
for _s in (_sys.stdout, _sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import argparse
import datetime
import json
import os
import pathlib
import shutil
import sys

KEY = "vn-house-rules"
CFG = pathlib.Path.home() / ".gemini" / "config" / "hooks.json"
HOOK = pathlib.Path(__file__).resolve().parent / "agy_hooks.py"
WRITE_TOOLS = "write_file|edit_file|write_to_file|replace_file_content|multi_replace_file_content"


def load():
    if not CFG.exists():
        return {}
    try:
        return json.loads(CFG.read_text(encoding="utf-8-sig") or "{}")
    except ValueError as e:
        sys.exit(f"{CFG} is not valid JSON ({e}); fix or move it, then run again. Nothing was changed.")


def save(data):
    CFG.parent.mkdir(parents=True, exist_ok=True)
    if CFG.exists():
        shutil.copy2(CFG, CFG.with_name("hooks.json.bak-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")))
    CFG.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["install", "uninstall"])
    ap.add_argument("--python", default="python" if os.name == "nt" else "python3",
                    help="command that starts Python 3 (default python on Windows, python3 elsewhere)")
    ap.add_argument("--session", action="store_true", help="also inject the house rules at session start")
    a = ap.parse_args()
    data = load()
    if a.action == "uninstall":
        if data.pop(KEY, None) is None:
            print(f"No {KEY} hook in {CFG}; nothing to do.")
            return
        save(data)
        print(f"Removed {KEY} from {CFG}.")
        return
    if not HOOK.exists():
        sys.exit(f"missing {HOOK}")
    py = f'"{a.python}"' if (" " in a.python and os.path.exists(a.python)) else a.python  # a path with spaces, not "py -3"
    cmd = f'{py} "{HOOK}"'
    entry = {"PreToolUse": [{"matcher": WRITE_TOOLS, "hooks": [{"type": "command", "command": cmd + " pre", "timeout": 30}]}]}
    if a.session:
        entry["SessionStart"] = [{"type": "command", "command": cmd + " session", "timeout": 10}]
    data[KEY] = entry
    save(data)
    print(f"Registered {KEY} in {CFG}: {cmd} pre" + (" and session" if a.session else ""))
    print("Reload the Antigravity window and start a new conversation.")


if __name__ == "__main__":
    main()
