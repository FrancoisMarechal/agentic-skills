---
name: |
  skill-example-validator
description: |
  Leaf skill of topic 04 AI & LLM - load when a skill example (in skills/<name>/examples/) has been created and needs validation, when the user asks to review or validate examples, or before skill-wiki-publisher counts an example as demonstrated capability. Validates examples against trigger realism, reproducibility and outcome quality, and promotes them from proposed to expert-validated.
---

# skill-example-validator

The validation gate of the skill examples system. Examples increase the efficiency and human readability of skills ([skill-wiki-publisher](../skill-wiki-publisher/SKILL.md) shows them on each wiki page), but only validated examples count. This skill is the guardian of that quality: the skill organizer (the assistant, via skill-evolution) creates examples from real conversations; a human expert validates them; this skill structures and records the validation.

## What makes an example valid

An example file in `skills/<name>/examples/YYYY-MM-DD-<short-slug>.md` passes validation when it satisfies ALL of:

1. **Trigger realism**: the Situation section describes a request that matches the skill's activation trigger; a reader can see *why this skill was the right one*.
2. **Faithfulness**: the Steps reflect what actually happened in the source conversation (no invented actions, no failures hidden); the `source-conversation` frontmatter points to the real conversation (journal entry or blog post reference).
3. **Reproducibility**: a competent reader could re-run the skill on the same Situation and expect the same kind of Outcome; inputs and key decisions are stated.
4. **Outcome quality**: the Outcome is a genuinely good result of the skill, demonstrating the skill's value (efficiency gain, quality, correct routing), not a marginal or failed run.
5. **Readability**: the Why-this-is-a-good-example section is written for a human who does not know the skill internals; plain language, no jargon.
6. **Format**: the shared example format is respected (frontmatter: title, date, status, validated-by, source-conversation; sections: Situation, Steps, Outcome, Why this is a good example).

## Procedure

1. Read the example file and the skill's SKILL.md.
2. Check each validation criterion above; produce a short validation report (criterion -> pass/fail + one-line reason).
3. If all pass and the user (as domain expert) confirms: set `status: expert-validated`, fill `validated-by` with the expert's name and date. If a criterion fails: keep `status: proposed`, write the required fix as a `## Validation notes` section in the example file, and propose the fix to the assistant.
4. Record the validation event: one line in the skill's registry entry comment and, when the conversation warrants it, a journal note via [org-journal](../org-journal/SKILL.md) (topic 04).
5. Trigger [skill-wiki-publisher](../skill-wiki-publisher/SKILL.md) regeneration so the wiki shows the new validation status.

## Validation ethics

- The expert validates content correctness and domain realism; this skill validates structure and traceability. Both are required for `expert-validated`.
- Never mark an example validated without an explicit expert confirmation in the conversation.
- A `proposed` example is visible on the wiki but marked unvalidated; it must not be cited as proof of a skill's capability.

## Related skills

- [skill-evolution](../skill-evolution/SKILL.md) — creates examples from conversations, counts validated examples in maturity
- [skill-wiki-publisher](../skill-wiki-publisher/SKILL.md) — displays examples with their status on each skill page
- [org-journal](../org-journal/SKILL.md) — source-conversation traceability
- [skill-creator](../skill-creator/SKILL.md) — example files live under the skill folder
