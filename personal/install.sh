#!/usr/bin/env bash
# Links the personal Mac's setup. Use this there instead of scripts/install-claude.sh, which installs the work setup.
# Usage: personal/install.sh [skills|rules|all]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
SHARED=(blast-radius bruh create-verification-skill handoff maintain-verification-skill review show-me software-design-philosophy tech-sheet why)

link() { mkdir -p "$(dirname "$2")"; [[ ! -d "$2" || -L "$2" ]] || { echo "real folder in the way: $2" >&2; exit 1; }; ln -sfn "$1" "$2"; echo "$2"; }

skills() {
  local src
  for src in "${SHARED[@]/#/$ROOT/skills/}" "$HERE"/skills/*; do
    link "$src" "$HOME/.agents/skills/${src##*/}"
    link "../../.agents/skills/${src##*/}" "$HOME/.claude/skills/${src##*/}"
  done
  for src in "$ROOT"/config/claude/agents/*.md; do link "$src" "$HOME/.claude/agents/${src##*/}"; done
  link "$ROOT/config/claude/hooks/guards.sh" "$HOME/.claude/hooks/guards.sh"
  link "$HERE/claude-settings.json" "$HOME/.claude/settings.json"
}

rules() {
  link "$HERE/CLAUDE.md" "$HOME/.claude/CLAUDE.md"
  local dest
  for dest in .config/pi .pi/agent .codex; do link "$HERE/AGENTS.md" "$HOME/$dest/AGENTS.md"; done
}

case "${1:-all}" in skills) skills ;; rules) rules ;; all) skills; rules ;; *) sed -n 3p "$0" >&2; exit 1 ;; esac
