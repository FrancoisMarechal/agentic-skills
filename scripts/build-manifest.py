#!/usr/bin/env python3
"""build-manifest.py — regenerate skills.json from skills/ frontmatter.

Usage: python3 scripts/build-manifest.py  (from the repository root)
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"


def parse_frontmatter(text: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return {}
    fm = {}
    for block in re.split(r"\n(?=\w+:)", m.group(1)):
        km = re.match(r"(\w+):\s*\|?\s*\n?\s*(.*)", block, re.S)
        if km:
            fm[km.group(1)] = " ".join(km.group(2).split())
    return fm


def main() -> int:
    manifest = {
        "name": "agentic-skills",
        "version": "0.1.0",
        "format": "SKILL.md (YAML frontmatter + Markdown body, progressive disclosure)",
        "license": "MIT",
        "skills": [],
    }
    for d in sorted(SKILLS.iterdir()):
        skill_md = d / "SKILL.md"
        if not skill_md.is_file():
            continue
        fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        manifest["skills"].append({
            "name": fm.get("name", d.name),
            "description": fm.get("description", ""),
            "contributors": fm.get("contributors", ""),
            "path": f"skills/{d.name}/SKILL.md",
            "files": sorted(str(p.relative_to(ROOT)) for p in d.rglob("*") if p.is_file()),
        })
    if not manifest["skills"]:
        print("No skills found; run from the repository root.", file=sys.stderr)
        return 1
    out = ROOT / "skills.json"
    out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(manifest['skills'])} skills -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
