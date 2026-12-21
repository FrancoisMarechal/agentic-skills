---
name: "skill-creator"
description: "Load this skill before creating, updating, or deleting Skills, or whenever you plan to modify your own Skill files under skills/. It explains Skill frontmatter, editable files, and validation proposals."
---
# Skill Creator

Use this when the user asks you to create, update, delete, or otherwise modify a Skill.

## Before Editing

- Read the existing `skills/<name>/SKILL.md` and any support files you need.
- Keep Skills concise. Put durable instructions in `SKILL.md`; add Markdown, plain text, CSV, JSON, or YAML support files only when they help.
- First-party Skills may be read-only. Editable registry Skills and newly created Skill directories can be changed.

## SKILL.md Format

User-created registry Skills must have YAML frontmatter followed by Markdown instructions:

```markdown
---
name: my-skill
description: Load this skill when ...
---

# My Skill

Instructions go here.
```

The `description` is always visible for routing, so make it say when to load the Skill. Keep it non-empty and at most 1024 characters. The body is loaded only after the Skill is selected.

First-party built-in Skills are defined in code and are read-only. Do not add `visibility` or `defaultEnabled` frontmatter to user-created registry Skills.

## Create, Update, Delete

- Create: add `skills/<slug>/SKILL.md` with valid frontmatter. Add support files under the same directory only when useful.
- Update: edit `SKILL.md` or editable support files in place. Preserve useful existing guidance.
- Delete: remove the whole Skill directory when the user asks to delete a Skill. Do not delete only `SKILL.md`.

## Final Answer

Skill changes are shown to the user as creation, update, or deletion proposals for validation before they become active. Keep the final answer brief; do not paste full diffs or exact file contents unless the user asks.
## Skill Validation Procedure

Quality tracking runs FIRST in the chat interface (skills-ui), BEFORE any push
to the shared system. The `validate_skill` action is the standard next command
after any skill change (create, update, new example, new data file).

### Rules checked by `validate_skill`

1. **SKILL.md frontmatter**: must have `name` and `description`; `name` must
   match the folder name.
2. **Body**: substantial (>100 chars) with Markdown section headings.
3. **Registry**: the skill must appear in `skills.json` with a matching
   description.
4. **Examples**: each file in `examples/` must have frontmatter with `title`,
   `date` and `status` (`proposed` or `expert-validated`), and the sections
   `## Situation`, `## Steps`, `## Outcome`. Validation counts validated vs
   proposed examples; a skill is mature when its examples are
   `expert-validated`.
5. **Data files**: presence of `data/` is informational (not required).
6. **Wiki page**: `skills-wiki/skills/<name>.qmd` should exist (warning if
   missing).

Verdict: **PASS** when no failure; otherwise **FAIL** with the list of issues
to fix.

### Push procedure to the shared system

Pushing is FORBIDDEN until validation passes. The procedure is:

1. Run `validate_skill` → fix failures until PASS.
2. **Git**: commit and push the skills repository
   (`skills/<name>/`, `skills.json`) with a message referencing the change
   (`skill: <change summary>`).
3. **Wiki**: regenerate the skills wiki (skill-wiki-publisher flow) so the
   skill page, registry table and example statuses are up to date.
4. **Verify**: check that the wiki page of the skill is live and shows the
   new content and example statuses.

These steps are the standard suggested commands after a skill change:
`Validate the skill <name>` → `Commit and push the skills repository` →
`Regenerate the skills wiki`.
