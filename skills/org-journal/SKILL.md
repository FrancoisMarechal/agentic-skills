---
name: |
  org-journal
description: |
  Load when the user asks to record a conversation/chat into their Org reasoning journal (org/reasoning-v1.org in the workspace GitHub repo, local Mac copy ~/Desktop/org/reasoning-v1.org), classify it into AGIR topics, decide if it is pertinent, or update the journal with entries, notes or TODOs following the staged _conversation concept (curiosity, construction, maturation, validation, polishing, dissemination).
---

# org-journal

Updates the reasoning journal (Org file) from LLM conversations, following the `,
conversation` staged recording concept of the blog-publisher skill. The journal lives in the GitHub repo `FrancoisMarechal/workspace` at path `org/reasoning-v1.org` (use the GitHub connector to read it; the local Mac copy is `~/Desktop/org/reasoning-v1.org` (or the repo clone wherever the user keeps it)).

## When to load
The user asks to record, save, journal, classify a conversation, chat or session into the Org journal, or asks "does this conversation belong in my journal?".

## Process

1. **Read the journal first** (GitHub connector: `get_file_contents` on `org/reasoning-v1.org`). **Always derive the topic list from the journal file itself** (level-1 `* NN ...` headings) instead of relying on any list stored in this skill: the journal may have been restructured outside Vibe (e.g. via Emacs/gptel). The list below is only an illustrative snapshot, never authoritative; the journal file is the single source of truth for topic names, numbering and entry counts. NOTE: the connector truncates the file around ~71 KB (currently mid-topic 04); the truncated view is enough for the topic list and recent topics 01-04, but NEVER rewrite `org/reasoning-v1.org` through the connector: the truncated content would destroy the remaining topics. Use the pending-file procedure below instead.

2. **Decide jointly with the user:** at the end of a conversation (or when the user requests it), assess:
   - Is any part of this conversation durable (a reasoning pattern, a decision, a fact worth keeping, a task)?
   - Which topic does it belong to? Is it a new topic/subtopic?
   - Entry type: journal entry, technical note, TODO with schedule, or letter/report seed.
   - **Skill example check**: if this conversation used one or more skills and any of them performed particularly well, propose (in the same confirmation question) recording a conversation summary as a **skill example** in `skills/<skill-name>/examples/YYYY-MM-DD-<short-slug>.md` (`status: proposed`, format: Situation / Steps / Outcome / Why this is a good example), so the wiki can show validated real uses of the skill and humans can validate it. A well-executed conversation is the ultimate realization of an example; validation is handled by skill-example-validator, counting toward skill maturity via skill-evolution.
   **Ask the user one short confirmation question** proposing topic, subtopic, entry type and a one-line summary. Do not write anything the user did not confirm.

3. **Record levels, mirroring _conversation:** persist only the levels that actually occurred:
   - `curiosity`: the questions the user asked, hypotheses, dead ends.
   - `construction`: decisions, structure, methods chosen.
   - `maturation`: data, calculations, checks performed (with sources).
   - `validation`: criticisms raised and how they were resolved (mandatory before any entry becomes a report seed).
   - `polishing`/`dissemination`: only when the material is destined for a report or post.
   Keep entries compact: for each level 1-5 bullets max. The full conversation is NOT copied; only what is pertinent as a note.

4. **Record sources.** For every source referenced in the conversation and pertinent to the entry (web pages, papers, docs, linked files, connector results), record it in the entry so it survives the conversation:
   - Keep a `- sources:` bullet list at the end of the entry, one bullet per source: `- sources: [Short source name](URL) — one-line why pertinent`. Use plain text (title + publication/author) when no URL exists.
   - Only sources actually used or explicitly cited in the conversation; do not invent or pad with generic references.
   - Sync with the `maturation` level: any data, calculation or check must be traceable to one of the listed sources.

5. **Org format.** Append under the right topic heading, newest month heading (`** YYYY-MM`) on top. Entry format:
```
*** [YYYY-MM-DD] <short title> (<source>, N msg)
:PROPERTIES:
:ENTRY_TYPE: journal|technical|todo|report-seed
:LEVELS:    curiosity|construction|maturation|validation
:END:
- curiosity: ...
- construction: ...
- maturation: ... (traceable to the sources listed below)
- validation: ...
- sources: [Name](URL) — why pertinent
```
TODO entries carry `TODO` keyword and `SCHEDULED:`/`DEADLINE:` timestamps so they appear in the Org agenda.

5. **Write the entry as a pending file, then import.** Never update `org/reasoning-v1.org` directly through the GitHub connector (the file is too large; the connector truncates it). Instead:

   a. Write ONE new file `org/journal-pending/YYYY-MM-DD-<short-slug>.org` in the workspace repo (GitHub connector: `create_or_update_file`, no SHA needed for a new file) with this exact structure: two metadata comment headers followed by the entry, with a trailing blank line:
   ```
   # TOPIC: NN Topic name
   # DATE: YYYY-MM

   *** [YYYY-MM-DD] <short title> (<source>, N msg)
   :PROPERTIES:
   ...
   ```
   The metadata headers are consumed by `~/bin/sync-workspace.sh` on the Mac; `TOPIC` is the two-digit topic number, `DATE` the month of the entry.

   b. **Desktop session (Mac files reachable):** run the import at the end of the procedure, right after creating the pending file: execute `~/bin/sync-workspace.sh` (pull + journal merge + push; `journal` alone also works if the pending file is already in the local clone `~/GitWorkspace/workspace`). It inserts the entry into `org/reasoning-v1.org` under topic NN / month YYYY-MM (creating the month heading after the topic drawer if missing), commits, updates the `~/Desktop/org/reasoning-v1.org` copy when it was in sync, and deletes the pending file. Verify the merge in the log `$REPO/.git/sync-workspace.log` or by reading the journal section, then report the final location to the user.

   c. **Non-desktop session (mobile, no Mac access):** do nothing else. The LaunchAgent `local.workspace.sync` runs `sync-workspace.sh` every 600 s on the Mac and imports the pending file automatically when the Mac is on. Tell the user the entry is queued in `org/journal-pending/` and will be merged into the journal at the next sync, or on request when they return to the desktop app.

TODO entries carry `TODO` keyword and `SCHEDULED:`/`DEADLINE:` timestamps so they appear in the Org agenda. The pending-file mechanism supports them unchanged.

## Handoff to Emacs/gptel (recommend when more efficient)

Some tasks run better in Emacs with gptel, where the LLM conversation lives inside the Org file as a first-class, versioned subtree. Recommend the handoff when the recorded conversation should be developed further inside the journal (multi-turn reasoning on one subject): the Emacs side keeps the exchange as a permanent, reproducible subtree, whereas recording it here only stores the summary.
Handoff criteria: the exchange should become a durable reasoning artifact (kept, grepped, reused in 3 years), or the user is already working in their Org buffers, or the task is offline editing/folding/agenda work.

When recommending it, give the user a single ready-to-run command that opens the journal at the exact subtree:

```sh
emacsclient -n --eval '(progn (find-file "~/Desktop/org/reasoning-v1.org") (goto-char (point-min)) (re-search-forward "PATTERN") (org-show-subtree) (org-reveal) (recenter))'
```

Rules for the command:
- Replace PATTERN with the exact subtree heading text (e.g. the full "*** [YYYY-MM-DD] Title..." line or the month/topic heading), escaped for elisp string and regexp.
- Requires Emacs server running ("(server-start)" or daemon); if the user has no server, give the fallback: open ~/.Desktop/org/reasoning-v1.org and search for the same PATTERN.
- Always state in one sentence why Emacs/gptel is better for this task before giving the command.

## Checklist items in TODO entries

When a recorded TODO entry contains Org checkboxes (`- [ ] ...`), or when the user asks to work on / review such a TODO, **propose to check them one by one**: for each unchecked item, present the item and suggest a draft answer (decision, text, value) based on the conversation and the entry's sources, then let the user confirm or correct it before marking `- [X]` and writing the answer back into the entry (e.g. as an indented sub-bullet under the checkbox). Only mark items the user explicitly confirms. Never bulk-check boxes without per-item validation.

## Rules
- The user decides what is pertinent: always confirm before writing.
- One conversation usually yields one entry, rarely more.
- Never invent levels that did not occur in the conversation.
- Always record pertinent sources actually referenced in the conversation; skip the sources bullet only when none were used.
- Report the final location (topic > month > entry title) after updating.