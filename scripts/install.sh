#!/usr/bin/env bash
# install.sh — install the agentic skills into an AI system or a custom directory.
#
# Usage:
#   ./scripts/install.sh --target claude [--scope personal|project] [--dest DIR]
#   ./scripts/install.sh --target codex|copilot|cursor|gemini|custom --dest DIR
#   ./scripts/install.sh --skills skill-a,skill-b ...      (subset, default: all)
#
# Targets:
#   claude   -> copy skill folders to ~/.claude/skills (personal) or .claude/skills (project)
#   codex    -> ensure AGENTS.md (already at repo root) is present in --dest (default: .)
#   copilot  -> generate .github/copilot-instructions.md from the registry
#   cursor   -> generate .cursor/rules/agentic-skills.mdc
#   gemini   -> append a skills section to GEMINI.md in --dest (default: .)
#   custom   -> copy skill folders to --dest (default: ./installed-skills)

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="claude"
SCOPE="personal"
DEST=""
SKILLS=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="$2"; shift 2 ;;
    --scope)  SCOPE="$2"; shift 2 ;;
    --dest)   DEST="$2"; shift 2 ;;
    --skills) SKILLS="$2"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

SKILL_DIRS=()
if [[ -n "$SKILLS" ]]; then
  IFS=',' read -ra NAMES <<< "$SKILLS"
  for n in "${NAMES[@]}"; do
    [[ -d "$ROOT/skills/$n" ]] || { echo "Skill not found: $n" >&2; exit 1; }
    SKILL_DIRS+=("$ROOT/skills/$n")
  done
else
  for d in "$ROOT"/skills/*/; do [[ -f "$d/SKILL.md" ]] && SKILL_DIRS+=("$d"); done
fi

copy_skills() {  # $1 = destination
  mkdir -p "$1"
  for d in "${SKILL_DIRS[@]}"; do
    name="$(basename "$d")"
    rm -rf "$1/$name"
    cp -R "$d" "$1/$name"
    echo "installed $name -> $1"
  done
}

registry_lines() {  # "name|description" pairs from SKILL.md frontmatter
  python3 - <<'PY'
import re, pathlib, sys
# run from the repository root (this script cds there before calling)
root = pathlib.Path(".")
for d in sorted((root / "skills").iterdir()):
    f = d / "SKILL.md"
    if not f.exists():
        continue
    text = f.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        continue
    fm = m.group(1)
    name = re.search(r"^name:\s*\|?\s*\n?\s*([\w-]+)", fm, re.M)
    desc = re.search(r"description:\s*\|?\s*\n?\s*(.+?)(?=\n\w+:|\Z)", fm, re.M | re.S)
    if name:
        print(name.group(1) + "\t" + (desc.group(1).strip().replace("\n", " ") if desc else ""))
PY
}

case "$TARGET" in
  claude)
    if [[ "$SCOPE" == "project" ]]; then DEST="${DEST:-$PWD}/.claude/skills"; else DEST="${DEST:-$HOME}/.claude/skills"; fi
    copy_skills "$DEST"
    echo "Claude Code: skills installed to $DEST (restart the session to pick them up)."
    ;;
  codex)
    DEST="${DEST:-$PWD}"
    [[ -f "$DEST/AGENTS.md" ]] || cp "$ROOT/AGENTS.md" "$DEST/AGENTS.md"
    echo "Codex: AGENTS.md present in $DEST; skill folders stay in $ROOT/skills."
    ;;
  copilot)
    DEST="${DEST:-$PWD}"
    mkdir -p "$DEST/.github"
    { echo "# Copilot instructions — agentic skills"; echo
      echo "This repository ships a library of LLM agent skills in \`skills/\`."
      echo "When a task matches a skill description below, read \`skills/<name>/SKILL.md\` and follow it."; echo
      ( cd "$ROOT" && registry_lines ) | while IFS=$'\t' read -r n d; do
          echo "- **$n** — $d"
        done
    } > "$DEST/.github/copilot-instructions.md"
    echo "Copilot: generated $DEST/.github/copilot-instructions.md"
    ;;
  cursor)
    DEST="${DEST:-$PWD}"
    mkdir -p "$DEST/.cursor/rules"
    { echo "---"; echo "description: Agentic skills router"; echo "alwaysApply: true"; echo "---"; echo
      echo "This repository ships a library of LLM agent skills in \`skills/\`."
      echo "When a task matches a skill description below, read \`skills/<name>/SKILL.md\` and follow it."; echo
      ( cd "$ROOT" && registry_lines ) | while IFS=$'\t' read -r n d; do
          echo "- **$n** — $d"
        done
    } > "$DEST/.cursor/rules/agentic-skills.mdc"
    echo "Cursor: generated $DEST/.cursor/rules/agentic-skills.mdc"
    ;;
  gemini)
    DEST="${DEST:-$PWD}"
    { echo; echo "## Agentic skills"; echo
      echo "This repository ships a library of LLM agent skills in \`skills/\`. When a task matches a description below, read \`skills/<name>/SKILL.md\` and follow it."; echo
      ( cd "$ROOT" && registry_lines ) | while IFS=$'\t' read -r n d; do
          echo "- **$n** — $d"
        done
    } >> "$DEST/GEMINI.md"
    echo "Gemini: appended skills section to $DEST/GEMINI.md"
    ;;
  custom)
    DEST="${DEST:-$PWD/installed-skills}"
    copy_skills "$DEST"
    ;;
  *) echo "Unknown target: $TARGET" >&2; exit 1 ;;
esac
