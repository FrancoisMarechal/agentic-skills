# Skill Genome Contract v2 — Executable Skills

Evolution of the standard formulation (see SKILL.md) towards the executable-skills
vision: skills progressively compile from prose (subjective execution) into
verified programs (reproducible execution). v2 is a strict superset of v1:
every v1 skill is a valid v2 skill at layer 0.

## Design rule

No skill is ever *required* to be executable. A skill enters at layer 0 and
earns executability as validated examples accumulate, the same promotion logic
as `proposed` → `expert-validated`. This keeps the contribution cost near zero
(the Wikipedia property) while allowing progressive compilation.

## Layers

| Layer | What it is | How it is validated |
|---|---|---|
| 0 — prose | v1 skill: prose SKILL.md + prose examples | expert review (today's process) |
| 1 — contract | + machine-readable frontmatter: inputs, outputs, tools, permissions, exit criteria; examples carry assertions | schema validation (CI) |
| 2 — literate program | + scripts tangled from prose sections; assertions become executable checks replayed by the runner | `skill test` (CI replay) |
| 3 — community | + neutral packaging: license, contribution guide, registry entry; runs in any agent via the runner | public registry + CI on PRs |

## Frontmatter schema (v2 additions)

```yaml
---
name: my-skill
description: Load this skill when ...          # unchanged, activation trigger
layer: 2                                       # 0 | 1 | 2 | 3, default 0
inputs:                                        # what the skill consumes
  - name: population
    type: string
    required: true
    default: Switzerland
outputs:                                       # artifacts it must produce
  - name: report
    type: markdown
    check: contains-section("Interpretation")
  - name: figures
    type: json
    check: schema(schemas/figures.schema.json)
tools: [web_search, rich-ui]                   # capabilities it may use
permissions: [read:skills/, write:canvases/]   # fs/connector perimeter
tests: scripts/test_skill.py                   # replayable assertions (layer >= 2)
---
```

Validation of the frontmatter itself is a layer-1 gate: malformed `inputs`/
`outputs`/`permissions` block the promotion, exactly like the routing test
blocks a bad description today.

## Example format v2 (assertions)

Examples in `skills/<name>/examples/YYYY-MM-DD-<short-slug>.md` keep the shared
format (Situation / Steps / Outcome / Why this is a good example) and gain an
`assertions` block: the Outcome expressed as machine-checkable statements.

```markdown
---
status: proposed          # proposed | expert-validated (unchanged promotion)
skill: my-skill
layer: 2
---
## Situation
...
## Steps
...
## Outcome
...
## Assertions
- scenario: swiss_energy_2024
  checks:
    - out.power_per_cap_w == 3146
    - out.emissions_chf_per_year >= 400
```

Promotion to `expert-validated` at layer >= 2 additionally requires the
runner to replay all example assertions successfully (`skill test` green).

## Runner contract (layer >= 2)

- `skill build` — tangles scripts and schemas out of the skill folder.
- `skill test` — runs `tests:` and replays every example's `assertions`.
- `skill validate` — frontmatter schema + registry consistency + link check.

Exit code 0 is the objective counterpart of "at least one successful run"
in the v1 quality gates. Quality gate 3 becomes: layer 0/1 skill, one
successful execution or declared pilot; layer 2/3 skill, `skill test` green.

## Registry additions

One column per skill: `layer` next to tier, topic, status, date, links.
