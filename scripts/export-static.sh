#!/usr/bin/env bash
# export-static.sh — regenerate the static adapter files for systems that do not
# read SKILL.md natively: AGENTS.md routing list, copilot instructions, cursor rules,
# GEMINI.md section. Thin wrapper around install.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:-$PWD}"
"$ROOT/scripts/install.sh" --target codex   --dest "$DEST"
"$ROOT/scripts/install.sh" --target copilot --dest "$DEST"
"$ROOT/scripts/install.sh" --target cursor  --dest "$DEST"
"$ROOT/scripts/install.sh" --target gemini  --dest "$DEST"
echo "Static adapter files regenerated in $DEST"
