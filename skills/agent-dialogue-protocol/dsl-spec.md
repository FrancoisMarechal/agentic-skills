# Dialogue DSL - normative specification (v1)

## 1. Dialogue spec schema

```yaml
dialogue: <kebab-case-slug>
goal: <one sentence, immutable during the dialogue>
roles:
  - <skill-name>: analyst | critic | synthesiser | guardian
protocol: round-robin | moderator-driven | debate
turns_max: <positive int, mandatory>
termination: consensus | budget | user-halt
output:
  stream: message-log.jsonl
  synthesis: qmd | json | org-entry
```

Rules:
- `roles` must contain at most one `guardian` and one `synthesiser`.
- Role skills must exist in the skills registry; missing skills trigger the skill-evolution loop instead of an ad-hoc persona.
- `goal` may only be changed by declaring a new dialogue (new slug), never in place.

## 2. Message format

```json
{
  "dialogue": "slug",
  "from": "skill-name",
  "to": "skill-name | moderator | user | all",
  "turn": <int>,
  "type": "argument | question | objection | data | synthesis | decision | request-validation",
  "payload": "<text or structured object>",
  "confidence": "high | medium | low",
  "refs": ["<source or artifact identifier>"]
}
```

- `refs` mandatory for `data` and `objection` messages (traceability).
- `confidence: low` on a `data` message forces a validation pass by the guardian.

## 3. Perimeter growth rule (for dialogues building a shared state)

The work perimeter extends ONLY by declared dependency: an agent may add a new work item solely when it is a declared dependency of an existing item, stated as a `data` message with `refs`. Free initiative growth is rejected by the guardian.

## 4. Error and drift controls

- Any agent may emit `objection` against a `data` message; the item is quarantined until resolved.
- Every 3 turns the moderator restates `goal` in one sentence; divergence beyond it is cut.
- The guardian validates every write to the shared state against the declared schema before integration.

## 5. Interaction checkpoints with the user

1. Pre-run: approve goal, roles, budget.
2. Mid-run: only for unresolved `question` messages or checkpoint validation of low-confidence data.
3. Post-run: validate the synthesis before any AGIR promotion (org-journal recording or org-quarto publishing).
