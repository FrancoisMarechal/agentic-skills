# Skill runner (literate code block)

The block tagged `python:skill_runner` is the reference implementation of the
layer-2 runner contract: `build` (tangle), `test` (run skill tests), `validate`
(frontmatter + registry structure). Pure standard library. To be extracted
into the workspace repo as `skill-runner/skill.py` (M2: standalone CLI).

Usage:
```
python skill.py build    <skill_dir>   # tangle support/*.md code blocks to scripts/
python skill.py test     <skill_dir>   # run the tests declared in frontmatter
python skill.py validate <skill_dir>   # frontmatter schema + registry row check
```

```python:skill_runner
#!/usr/bin/env python3
"""Reference runner for executable skills (genome contract v2).

Pure standard library. Exit code 0 = green, 1 = failure, 2 = usage error.
"""
import re
import sys
from pathlib import Path

REQUIRED_FRONTMATTER = ("name", "description")
VALID_LAYERS = ("0", "1", "2", "3")
BLOCK_RE = re.compile(r"^```(\w+):([\w.-]+)\s*$")
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)


def parse_frontmatter(skill_md: str) -> dict:
    m = FRONTMATTER_RE.match(skill_md)
    if not m:
        raise ValueError("SKILL.md must start with YAML frontmatter")
    fm = {}
    lines = m.group(1).splitlines()
    for i, line in enumerate(lines):
        m2 = re.match(r"^(\w+):\s*(\|>?)?\s*$", line)
        if m2 and m2.group(2):  # YAML block scalar: value is next indented line
            if i + 1 < len(lines) and lines[i + 1].startswith((" ", "\t")):
                fm[m2.group(1)] = lines[i + 1].strip()
            continue
        m2 = re.match(r"^(\w+):\s*(.+?)\s*$", line)
        if m2:
            fm[m2.group(1)] = m2.group(2)
    for key in REQUIRED_FRONTMATTER:
        if key not in fm:
            raise ValueError(f"frontmatter missing required key: {key}")
    return fm


def tangle(skill_dir: Path) -> list:
    """Extract all tagged code blocks from support/*.md into scripts/."""
    scripts_dir = skill_dir / "scripts"
    scripts_dir.mkdir(exist_ok=True)
    written = []
    for md in sorted((skill_dir / "support").glob("*.md")):
        blocks, name = {}, None
        for line in md.read_text().splitlines():
            m = BLOCK_RE.match(line)
            if m:
                name = m.group(2) + "." + {"python": "py"}.get(m.group(1), m.group(1))
                blocks.setdefault(name, [])
            elif line.startswith("```"):
                name = None
            elif name:
                blocks[name].append(line)
        for fname, body in blocks.items():
            out = scripts_dir / fname
            out.write_text("\n".join(body) + "\n")
            written.append(out.name)
    return written


def test(skill_dir: Path) -> bool:
    """Run every tangled test_* file; import path = scripts/."""
    fm = parse_frontmatter((skill_dir / "SKILL.md").read_text())
    layer = fm.get("layer", "0")
    if layer not in VALID_LAYERS:
        print(f"FAIL invalid layer: {layer}")
        return False
    if int(layer) < 2:
        print(f"SKIP layer {layer} skill: no executable tests required")
        return True
    scripts = sorted((skill_dir / "scripts").glob("test_*.py"))
    if not scripts:
        print("FAIL layer >= 2 but no test_*.py found; run `skill build` first")
        return False
    import subprocess
    scripts_dir = skill_dir / "scripts"
    for s in scripts:
        r = subprocess.run([sys.executable, s.name], cwd=scripts_dir,
                           capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode != 0:
            print(r.stderr.strip())
            return False
    return True


def validate(skill_dir: Path, registry: Path) -> bool:
    fm = parse_frontmatter((skill_dir / "SKILL.md").read_text())
    ok = True
    if len(fm.get("description", "")) > 1024:
        print("FAIL description > 1024 chars"); ok = False
    if fm.get("layer", "0") not in VALID_LAYERS:
        print("FAIL invalid layer"); ok = False
    if registry.exists():
        rows = [l for l in registry.read_text().splitlines()
                if l.startswith(f"| {fm['name']} |")]
        if not rows:
            print(f"FAIL no registry row for {fm['name']}"); ok = False
    if ok:
        print(f"OK {fm['name']} (layer {fm.get('layer', '0')})")
    return ok


def main(argv):
    if len(argv) != 3 or argv[1] not in ("build", "test", "validate"):
        print(__doc__)
        return 2
    skill_dir = Path(argv[2]).resolve()
    if not (skill_dir / "SKILL.md").exists():
        print(f"FAIL {skill_dir} has no SKILL.md")
        return 1
    if argv[1] == "build":
        print("tangled:", ", ".join(tangle(skill_dir)) or "nothing")
        return 0
    if argv[1] == "test":
        return 0 if test(skill_dir) else 1
    registry = Path(__file__).resolve().parent.parent.parent / \
        "personal-assistant" / "skills-registry.md"
    return 0 if validate(skill_dir, registry) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
```
