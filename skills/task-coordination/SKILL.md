---
name: |
  task-coordination
description: |
  Load when several agents/skills must organise a joint task around a shared work state (database, document, report), when the work perimeter must grow from a base problem, or when coordination, validation and reporting of a multi-skill task is needed.
---

# task-coordination

The orchestration standard for joint tasks across skills. Uses the [agent-dialogue-protocol](../agent-dialogue-protocol/SKILL.md) DSL for communication.

## Roles

- **Orchestrator** (topic master or personal-assistant): decomposes the base problem, assigns work items to role skills, tracks progress, enforces budgets.
- **Producer** (role skills): performs work items, writes to the shared state via the message contract.
- **Guardian**: the only role allowed to integrate writes into the shared state; validates every item against its declared schema and checks refs/traceability.
- **User**: validates checkpoints and final outputs (see the DSL interaction checkpoints).

## Shared work state

- The shared state (database, JSON store, document) is the primary memory; agent-to-agent messages are coordination only.
- Every write item carries: producer, schema, status (proposed | validated | quarantined | rejected), refs.
- Schemas follow the OSMOSE ET convention (structured JSON, explicit units), never free-form writes.

## Perimeter growth

Start from the base problem as the single work item. Each cycle: (1) producers work current items, (2) they declare dependencies not yet covered, (3) the guardian accepts only declared dependencies as new items, (4) the orchestrator re-anchors on the base problem. The perimeter grows as a spiral of declared dependencies, never by free initiative. Stop when no uncovered dependency remains in the current perimeter or the turn budget is hit.

## Joint task lifecycle

1. **Declare** the task (dialogue DSL spec: goal, roles, budget) and get user checkpoint 1.
2. **Execute** in cycles, with the guardian validating each write (checkpoint 2 only for unresolved questions or low-confidence data).
3. **Report**: the synthesiser produces the report; quality control below; user validates (checkpoint 3).

## Validation, reporting and quality control

- **Validation**: schema conformity (guardian), traceability (every data item has refs), redundancy on critical points (two independent producers, results compared; disagreement is recorded, not averaged).
- **Reporting**: final synthesis maps to an AGIR stage; record in the Org journal via org-journal; publishable material routes to org-quarto.
- **Quality control**: the report must state what was validated, what is quarantined, what was rejected and why. Error propagation is contained by quarantine; objective drift is contained by the per-cycle re-anchoring. A joint task without a rejection/quarantine section is incomplete.

## Error and drift safeguards

- A quarantined item never blocks the task; it is listed in the report as an open point.
- Any producer may raise an objection against an item; only the guardian resolves it (accept, quarantine, reject).
- If the orchestrator detects drift (work items no longer traceable to the base problem), it cuts them and records the cut in the report.
