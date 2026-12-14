---
title: "Scaffolding a Boiler Sizing agent through the specification interview"
date: 2026-12-11
status: expert-validated
validated-by: Francois Marechal (2026-12-11)
source-conversation: ipeseai guidebook post creator (Example conversation 1, happy path)
---

# Scaffolding a Boiler Sizing agent through the specification interview

## Situation

An IPESE admin wants a new guidebook agent that recommends boiler type and capacity from a heat demand, querying a sizing model in the PinchTool database. This matches the skill's trigger: scaffolding a new agent in the ipeseai bot-studio guidebook by leading a specification conversation.

## Steps

1. Asked what the agent should do (size a new boiler from a heat demand), surfacing the five dimensions one at a time: audience (plant engineers wanting a sanity check), tools (the PinchTool sizing model), safeguards (never recommend a model not in the database; always show the source), tone (direct, they are busy).
2. Mirrored back each answer to confirm understanding before moving on; checked the agent database for a similar existing agent first.
3. Echoed a draft instruction with the six required headings: Role, Methodology (take demand in kW, query the sizing model, recommend the smallest listed boiler covering the demand), Scope (only database boilers, no cost/emissions analysis), Data inputs (heat demand in kW), Outputs (type, capacity in kW, source), Consistency checks (recommended capacity at least the demand; never name an unlisted model).
4. Asked "Shall I open the merge request?" and waited for explicit confirmation before creating anything.
5. Created the agent via the bot-studio (create_agent with the full draft in instruction_body) and relayed the merge request URL verbatim, reminding that an expert must review and merge before deployment.

## Outcome

A complete, expert-reviewable agent specification created in one conversation, with every technical specific kept verbatim (units, thresholds, database rule) and a single, non-duplicated agent in the registry (the collision protocol would have offered extend/specialise/new-name had "Boiler" already existed).

## Why this is a good example

It is the canonical happy path of the interview method: five dimensions surfaced naturally rather than as a checklist, no content invented, nothing created before explicit confirmation, and the instruction preserves the expert's exact numbers. A reader can reproduce the whole dialogue pattern for any new agent.
