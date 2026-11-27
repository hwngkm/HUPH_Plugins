#!/usr/bin/env bash
# Install the kits for one agent client.
#   bash install.sh TARGET            TARGET: antigravity | gemini | agents | claude | codex | cursor |
#                                             copilot | windsurf | kiro | cline | all | remove-hooks
#   KITS="research-methods-kit vn-research-design-kit" bash install.sh codex   (install only some kits)
#   SESSION_RULES=1 bash install.sh antigravity   (also inject house rules at session start)
#   bash install.sh update TARGET        (git pull this clone, then install TARGET again)
#   bash install.sh auto-update TARGET   (daily cron job that runs update TARGET; auto-update off removes it)
# all = antigravity + agents. Skill-only targets copy skills/<name>/ into the client's user skills folder.
set -euo pipefail
TARGET="${1:-antigravity}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UNPACKED="$ROOT/plugins"; [[ -d "$UNPACKED" ]] || UNPACKED="$ROOT/unpacked"
ALL_KITS="ai-leadership-governance-kit architecture-design-kit eng-product-kit research-methods-kit vn-research-design-kit"
read -r -a KIT_LIST <<< "${KITS:-$ALL_KITS}"
[[ -d "$UNPACKED" ]] || { echo "Error: missing $UNPACKED" >&2; exit 1; }
for k in "${KIT_LIST[@]}"; do [[ -d "$UNPACKED/$k" ]] || { echo "Error: unknown kit $k" >&2; exit 1; }; done
PY="$(command -v python3 || command -v python || true)"
[[ -n "$PY" ]] || echo "Warning: Python 3 not found: the Antigravity hook and the scripts need it." >&2
HOOK_INSTALLER="$HOME/.gemini/config/plugins/vn-research-design-kit/hooks/agy_install_hooks.py"

copy_kits() {  # $1 destination folder, $2 label: whole kit folders
  mkdir -p "$1"
  for k in "${KIT_LIST[@]}"; do rm -rf "${1:?}/$k"; cp -R "$UNPACKED/$k" "$1/$k"; echo "[$2] $k -> $1/$k"; done
}
copy_skills() {  # $1 destination folder, $2 label: skills only
  mkdir -p "$1"
  for k in "${KIT_LIST[@]}"; do
    for s in "$UNPACKED/$k/skills/"*/; do n="$(basename "$s")"; rm -rf "${1:?}/$n"; cp -R "$s" "$1/$n"; done
    echo "[$2] skills of $k -> $1"
  done
  echo "[$2] Skills carry no hooks: add AGENTS.md (house rules) to the project or the client's global rules."
}

case "$TARGET" in
  update)
    [[ -d "$ROOT/.git" ]] || { echo "Error: update needs a git clone of the repo, not the zip" >&2; exit 1; }
    git -C "$ROOT" pull --ff-only -q
    exec bash "$ROOT/install.sh" "${2:?usage: install.sh update TARGET}" ;;
  auto-update)
    [[ -d "$ROOT/.git" ]] || { echo "Error: auto-update needs a git clone of the repo, not the zip" >&2; exit 1; }
    T2="${2:?usage: install.sh auto-update TARGET|off}"
    CUR="$(crontab -l 2>/dev/null | grep -v '# vn-agent-kits' || true)"
    if [[ "$T2" == off ]]; then printf '%s\n' "$CUR" | crontab -; echo "Auto-update removed."; exit 0; fi
    LINE="17 9 * * * PATH=\"$PATH\" KITS=\"${KITS:-}\" bash \"$ROOT/install.sh\" update $T2 >/dev/null 2>&1 # vn-agent-kits"
    printf '%s\n%s\n' "$CUR" "$LINE" | sed '/^$/d' | crontab -
    echo "Auto-update: daily at 09:17 runs: install.sh update $T2"; exit 0 ;;
  remove-hooks)
    if [[ -n "$PY" && -f "$HOOK_INSTALLER" ]]; then "$PY" "$HOOK_INSTALLER" uninstall; else echo "Nothing to remove or Python not found."; fi
    exit 0 ;;
  antigravity|all)
    copy_kits "$HOME/.gemini/config/plugins" Antigravity
    # Antigravity IDE does not run hooks packaged in a plugin: register the house-rule hook globally
    if [[ -n "$PY" && " ${KIT_LIST[*]} " == *" vn-research-design-kit "* ]]; then
      "$PY" "$HOOK_INSTALLER" install --python "$PY" ${SESSION_RULES:+--session}
    fi
    echo "Reload the Antigravity window (Developer: Reload Window) and start a new conversation."
    [[ "$TARGET" == all ]] && copy_skills "$HOME/.agents/skills" "Agent Skills" ;;
  gemini)   copy_kits "$HOME/.gemini/extensions" "Gemini CLI"; echo "Check with: gemini extensions list" ;;
  agents)   copy_skills "$HOME/.agents/skills" "Agent Skills" ;;
  claude)   copy_skills "$HOME/.claude/skills" "Claude Code"; echo "Prefer the .plugin files: they also carry the hooks." ;;
  codex)    copy_skills "$HOME/.codex/skills" Codex ;;
  cursor)   copy_skills "$HOME/.cursor/skills" Cursor ;;
  copilot)  copy_skills "$HOME/.copilot/skills" Copilot ;;
  windsurf) copy_skills "$HOME/.codeium/windsurf/skills" Windsurf ;;
  kiro)     copy_skills "$HOME/.kiro/skills" Kiro ;;
  cline)    copy_skills "$HOME/.cline/skills" Cline ;;
  *) echo "Unknown target $TARGET" >&2; exit 2 ;;
esac
echo "Python packages: python3 -m pip install -r \"$ROOT/requirements.txt\""
