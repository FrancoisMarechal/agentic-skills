---
name: |
  org-creativity
description: |
  Load when the user wants creative cross-topic reading of their Org reasoning journal (org/reasoning-v1.org in FrancoisMarechal/workspace, local Mac copy ~/Desktop/org/reasoning-v1.org): identify recurring reasoning patterns across topics (energy, process systems, publishing, AI, research...) and suggest applying proven patterns to new or stalled subjects. Also for periodic pattern reviews of the reasoning history.
---

# org-creativity

Systematically looks at the full history of the user's reasonings in the Org journal and identifies similar patterns of reasoning across topics, then suggests applying proven patterns to new or stalled topics.

## When to load
The user asks for creative connections, cross-topic insights, brainstorming from the journal, "what patterns do you see in my reasoning", or periodically (suggested cadence: weekly or when the user invokes a review).

## Process

1. **Harvest**: read the journal (GitHub: `FrancoisMarechal/workspace` path `org/reasoning-v1.org`, or local Mac copy `~/Desktop/org/reasoning-v1.org`; also the gptel/Org reasoning subjects the user shares). **Always derive the topic list from the journal file itself** (level-1 `* NN ...` headings), not from any list stored in this skill: the journal may have been restructured outside Vibe (e.g. via Emacs/gptel). Sample entries across all topics found in the file.

2. **Extract reasoning patterns**: for recurring reasoning shapes, name them explicitly, e.g.:
   - *threshold analysis*: identify the scaling threshold at which X becomes dominant (used on CO2 prices, PV panels, heat pumps);
   - *per-capita reduction*: convert any national quantity to per-citizen terms to judge personal stakes;
   - *scenario naming + recomputation*: name scenarios (IEA Base Case, SSP2), recompute derived numbers instead of trusting them;
   - *process-flow decomposition*: energy system -> unit operations -> streams -> pinch/utilities;
   - *tool-chain reasoning*: choose the tool (Org, Quarto, Typst, Julia) before the argument, then verify reproducibility by re-rendering.
   Record where each pattern was used (topic, date, entry title).

3. **Cross-pollinate**: for each active or stalled reasoning subject, ask: which pattern that succeeded elsewhere applies here? E.g. "the threshold analysis you applied to PV payback in 01 applies to the heat pump question in 02 and to battery sizing in 01".

4. **Suggest, do not act**: present 3-5 suggestions as a ranked list, each with (a) the pattern name, (b) where it was proven (with journal references), (c) the target topic/subject and expected gain, (d) the first concrete step. The user picks which to apply; applying them is a follow-up conversation, possibly recorded in the journal via the org-journal skill.

5. **Record what was accepted**: after the user selects suggestions, propose a journal entry under `11 Open Questions & Curiosity`, `12 CFC - Commission fédérale de la consommation`, or the target topic summarising the cross-pollination and the chosen next step.

## Handoff to Emacs/gptel (recommend when more efficient)

Some tasks run better in Emacs with gptel, where the LLM conversation lives inside the Org file as a first-class, versioned subtree. Recommend the handoff when the pattern-suggestion dialogue is about to become a multi-turn reasoning session on one subject: gptel keeps that development as a permanent subtree under the target topic, here only the suggestion list itself is preserved.
Handoff criteria: the exchange should become a durable reasoning artifact (kept, grepped, reused in 3 years), or the user is already working in their Org buffers, or the task is offline editing/folding/agenda work.

When recommending it, give the user a single ready-to-run command that opens the journal at the exact subtree:

```sh
emacsclient -n --eval '(progn (find-file "~/Desktop/org/reasoning-v1.org") (goto-char (point-min)) (re-search-forward "PATTERN") (org-show-subtree) (org-reveal) (recenter))'
```

Rules for the command:
- Replace PATTERN with the exact subtree heading text (e.g. the full "*** [YYYY-MM-DD] Title..." line or the month/topic heading), escaped for elisp string and regexp.
- Requires Emacs server running ("(server-start)" or daemon); if the user has no server, give the fallback: open ~/.Desktop/org/reasoning-v1.org and search for the same PATTERN.
- Always state in one sentence why Emacs/gptel is better for this task before giving the command.

## Rules
- Ground every claimed pattern in at least two concrete journal entries; cite topic and date.
- Never fabricate entries not present in the journal.
- Keep suggestions actionable: each maps to one first step, at most one sentence.
- Respect the AGIR pipeline: suggestions belong to the Analyse phase; executing them moves to Generate.