---
name: |
  skill-evolution
description: |
  Load when a skill should be created, updated, merged or deprecated following the continuous improvement loop of the skill platform, when a dialogue/task reveals a missing or recurring capability, or to run a periodic platform quality review. Coordinates with skill-creator (editing) and skill-wiki-publisher (wiki).
---

# skill-evolution

The continuous improvement and evolution loop of the skill platform (tier 3, topic 04). It is the meta-evolution engine announced by personal-assistant: the system grows its own agents.

## Standard formulation (the genome contract)

Every skill must satisfy: (1) YAML frontmatter with `name` and a `description` written as an activation trigger (when to load, not what it is), max 1024 chars; (2) concise body with durable instructions; (3) support files only when useful; (4) wiki links `[skill_name](../skill_name/SKILL.md)` to related skills; (5) registry entry in skills-registry.md (tier, topic, status, date, links); (6) **examples**: the skill organizer creates examples in `skills/<name>/examples/YYYY-MM-DD-<short-slug>.md` (shared format: Situation / Steps / Outcome / Why this is a good example, frontmatter `status: proposed | expert-validated`) so real uses increase the efficiency and human readability of the skill; examples start `proposed` and are promoted only by [skill-example-validator](../skill-example-validator/SKILL.md) after expert validation. Role skills for dialogues additionally follow the openagent structure (Purpose / Instruction / Examples / Data sources) inside their body.

## Evolution triggers

- **Create**: a dialogue or joint task hits a recurring capability not covered by any existing skill (task-coordination reports it as a missing role), OR a conversation pattern recurs across >= 2 journal topics.
- **Create an example**: a conversation exercised a skill particularly well. The assistant (as skill organizer) proposes recording a conversation summary as a skill example in `skills/<name>/examples/` (`status: proposed`), alongside the usual blog post proposal; a validated conversation is the ultimate realization of an example. Route validation to skill-example-validator.
- **Update**: an execution failure or user correction reveals a wrong/ambiguous instruction; AGIR promotion of a journal subject requires new procedures.
- **Merge**: two skills share most instructions and activate on overlapping triggers (routing ambiguity is the signal).
- **Deprecate**: a skill is superseded or its trigger never fires; keep the registry entry with status `deprecated` for traceability.

## Maturity model (AGIR mapping)

Skills evolve like journal subjects: a new skill starts as `ANALYSE` (draft, status `proposed`), becomes `GENERATE` when first executed (status `active`), `INTERPRET` after a first review cycle, `REPORT` when documented on the wiki. Regressions (repeated failures) demote one stage.

## Quality gates (before any registry status change)

1. Description is an activation trigger; routing test: would the router select it for the intended request?
2. No overlap with another skill's trigger (else merge or sharpen).
3. Execution trace: at least one successful run, or a declared pilot; **at least one `expert-validated` example** (proposed examples do not count) for skills whose maturity is INTERPRET or REPORT.
4. Links and registry row updated in the same change.
5. Wiki regenerated via skill-wiki-publisher after creation/update/deletion, and after any example creation or validation status change.

## Procedure

1. Detect trigger (from a dialogue report, user request, or periodic review).
2. Propose the change to the user (never silent skill edits): create/update/merge/deprecate + rationale.
3. Apply via skill-creator; update skills-registry.md; regenerate the wiki.
4. Record the evolution event in the Org journal (topic 04) as a one-line note in the triggering conversation's entry.

## Related skills

- [skill-creator](../skill-creator/SKILL.md) — applies the edits
- [skill-wiki-publisher](../skill-wiki-publisher/SKILL.md) — regenerates the site
- [skill-example-validator](../skill-example-validator/SKILL.md) — validates the examples created from conversations
- [task-coordination](../task-coordination/SKILL.md), [agent-dialogue-protocol](../agent-dialogue-protocol/SKILL.md), [master-ai-llm](../master-ai-llm/SKILL.md)

## Periodic platform review (quarterly)

Review the registry: deprecated candidates, merge candidates, missing capabilities inferred from recent journal entries and dialogue reports; produce a short platform health report (counts by status, evolution events of the quarter) and propose a batch of changes for user validation.
