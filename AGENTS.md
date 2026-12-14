# AGENTS.md

This repository is a portable library of LLM agent skills. You are likely a coding agent (Codex, Cursor, Copilot, Gemini CLI, or another) working in a repository that loaded these skills.

## How to use the skills

1. Read `skills.json` (manifest) or `skills/personal-assistant/skills-registry.md` (registry) to see the available skills: each has a `name` and an activation-trigger `description`.
2. When a task matches a skill's description, open `skills/<name>/SKILL.md` and follow its instructions, including its domain-specific language and any support files in the same folder.
3. Skills reference each other in `Related skills` sections; follow those links when the task spans several skills.
4. For a human-readable explanation of any skill, read `skills-wiki/skills/<name>.qmd`.

## Routing shortcuts

- Cross-topic task, unsure which skill applies: start with `skills/personal-assistant/SKILL.md` (tier 1 router).
- Task clearly in one domain: start from its topic master, e.g. `skills/master-ai-llm/SKILL.md` (AI & LLM), `skills/master-energy-climate/SKILL.md` (energy & climate), `skills/master-process-engineering/SKILL.md` (process engineering), `skills/master-publishing-digital/SKILL.md` (publishing), `skills/master-research-practice/SKILL.md` (research practice), `skills/master-activities-lab/SKILL.md` (lab activities).
- Creating or editing a skill: `skills/skill-creator/SKILL.md`.

## Conventions

- The `description` frontmatter is an activation trigger (when to load), max 1024 characters.
- Examples live in `skills/<name>/examples/YYYY-MM-DD-<slug>.md` with `status: proposed | expert-validated`.
- After adding or editing a skill, run `python3 scripts/build-manifest.py` to regenerate `skills.json`.
