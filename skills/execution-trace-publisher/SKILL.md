---
name: |
  execution-trace-publisher
description: |
  Leaf skill of topic 04 AI & LLM (skills management perimeter) - load when skills have been applied to generate an answer or deliverable and the associated chat needs its execution-trace mini-website, i.e. a compact wiki-like summary of the actions performed by the skills, the data transferred, the links between skills and the reasoning used, to be cited by reporting tools as supplementary information alongside the data references.
---

# execution-trace-publisher

Builds, for a conversation that applied skills to produce an answer or deliverable, a mini-website summarizing the execution: what each skill did, what data was exchanged, how the skills were linked, and what reasoning produced the result. Reporting tools (technical-report-publisher and the org-quarto chain) cite this mini-website as supplementary information, so a report carries not only its list of data references but also a human-readable summary of the reasoning that generated it.

## When to build a trace

- At the end of a substantive conversation in which at least two skills were applied, or one skill produced a deliverable (report, offer, evaluation, dataset).
- Proposed proactively at conversation closing, together with the usual org-journal recording proposal; built only after user confirmation.
- Always built for a conversation that becomes a validated skill example (the trace is the example's machine-checkable companion).

## Trace content (human-readable, compact)

One Quarto mini-website per conversation, in English, built from the conversation itself (not from the skill files):

1. **Header**: conversation date, main user request (one line), deliverable(s) produced and their location/link.
2. **Skills involved**: a card per skill: which skill, when it activated, what it did (1-3 lines), and its wiki link.
3. **Action sequence**: a short numbered timeline of the actions performed, each line: skill -> action -> artifact or decision produced. A mermaid graph of the skill interactions (trigger, call, handoff).
4. **Data exchange**: what data was read, from where (files, connectors, journal, uploads), what data was produced and where it went, each with its role; formats and handoffs stated in plain language. This section is the trace's link with the report's reference list: each data source cited in the report must appear here.
5. **Reasoning summary**: the main steps of the reasoning that generated the answer, as compact prose: the question, the key decisions and why, the alternatives rejected, the conclusion. Written for a reader of the report who wants to know how the result was obtained, not a transcript of the chat.
6. **Links**: links to the skills' wiki pages, to the journal entry of the conversation (if recorded), to the deliverable, and to related traces.

## Format and storage

- Quarto website (single page or few pages), rendered from one qmd per conversation.
- Location: `skills-wiki/traces/YYYY-MM-DD-<short-slug>/` (index.qmd + _quarto.yml of the site), slug consistent with the skill example naming; the site deploys with the skills wiki Pages workflow when the trace is confirmed.
- Compact: the whole trace must be readable in a few minutes; prefer tables and one-line entries over paragraphs; never paste raw chat logs.
- Only durable, shareable content: no personal data, no credentials, no private-journal verbatim; private perimeter content stays out (visibility levels of the platform apply).

## Use by reporting tools

- technical-report-publisher (and any org-quarto publisher) adds a "Reasoning and provenance" reference to the trace mini-website next to the bibliography: the report's data references are complemented by the trace's reasoning summary.
- The trace cites its own data sources in a small bib file, so the report bibliography can include them mechanically.

## Regeneration and lifecycle rules

- Never edit a published trace by hand: it is a record of one execution. Corrections go in an appended dated note.
- If the conversation is later recorded as a skill example (skill-evolution), link the example and the trace to each other.
- Registry and wiki: the skill page on the skills wiki documents this skill; traces are listed in a Traces section of the wiki homepage.

## Related skills

- [skill-wiki-publisher](../skill-wiki-publisher/SKILL.md) — hosts and deploys the trace mini-websites next to the skills wiki
- [technical-report-publisher](../technical-report-publisher/SKILL.md) — cites the trace as supplementary information of reports
- [org-journal](../org-journal/SKILL.md) — records the conversation the trace summarizes
- [skill-evolution](../skill-evolution/SKILL.md) — links validated examples to their traces
- [master-ai-llm](../master-ai-llm/SKILL.md) — topic master, skills management perimeter
- [personal-assistant](../personal-assistant/SKILL.md) — triggers the trace proposal at conversation closing
