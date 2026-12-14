---
name: |
  org-explorer
description: |
  Load when the user wants to browse, search, read or edit their Org reasoning journal from Vibe: show topics, months or entries (org/reasoning-v1.org in FrancoisMarechal/workspace; local Mac copy ~/Desktop/org/reasoning-v1.org), reclassify, rename, annotate entries, add TODOs with schedule, or change AGIR statuses (ANALYSE/GENERATE/INTERPRET/REPORT).
---

# org-explorer

Explore, search and edit the Org reasoning journal directly from Vibe (app or CLI), without opening Emacs.

## When to load
The user asks to browse, read, search, show, edit, reclassify, rename, complete or annotate entries in the Org journal / reasoning journal.

## Source of truth, in priority order
1. **GitHub** (works from any device): repo "FrancoisMarechal/workspace", path "org/reasoning-v1.org", branch "main". Read with github_app.get_file_contents; write with github_app.create_or_update_file (blob SHA required, get it with get_file_contents first).
2. **Local Mac** (Vibe CLI / desktop): "/Users/marech/Desktop/org/reasoning-v1.org" (if absent there, check the repo clone under ~/Documents/workspace/org/). Edit with file edit tools only when the user is on the Mac; after editing, also refresh the copy in their workspace clone so they can run git add / git commit / git push and keep GitHub in sync.
3. If both exist and disagree, ask the user which to trust, or prefer GitHub and refresh the local clone.

## Reading and exploring
- Structure: file header, then journal topic headings (`* NN Topic name`), each with a properties drawer, then "** YYYY-MM" month headings, then "*** [YYYY-MM-DD] Title (source, N msg)" entries, followed by the AGIR sections (Projects, Activities). **Always read the actual topic list from the file** instead of assuming a fixed number or names: the journal may have been restructured outside Vibe (e.g. via Emacs/gptel), so the file is the single source of truth for topics, numbering and AGIR section numbers.
- Useful commands to answer:
  - *show topic*: list entries of one topic (offer the most recent months, ask before dumping years of entries).
  - *show month*: entries for a given YYYY-MM.
  - *search*: grep titles (and notes when present) for a keyword, return matches as "topic > month > [date] title".
  - *stats*: entries per topic or per month from the ":ENTRIES:" drawers.
- Keep reads paginated: present at most ~20 entries per answer, offer more on request.

## Editing rules (from vibe.app)
- **Always show the exact planned change first** (old lines -> new lines) and get the user's confirmation. Never rewrite a whole file to change one entry; use targeted edits.
- Allowed operations:
  - **rename** an entry title;
  - **reclassify**: move an entry from one topic/month to another (delete from source block, insert in target under the correct "** YYYY-MM", newest month heading created on top if missing);
  - **annotate**: add body bullets under an entry (question, decision, result, source);
  - **todo**: add TODO keyword and SCHEDULED: [YYYY-MM-DD] or DEADLINE: timestamp;
  - **status**: switch an entry or topic via AGIR TODO keywords (ANALYSE/GENERATE/INTERPRET/REPORT/DONE/PAUSED);
  - **create**: new topic heading (only with explicit user request, with properties drawer copied from existing topics);
  - **delete**: only on explicit request, and after echoing the entry back to the user.
- Format to respect when inserting a new entry under a month (newest at the top of the block):
---
*** [YYYY-MM-DD] <Title> (<source>, N msg)
:PROPERTIES:
:ENTRY_TYPE: journal|technical|todo|report-seed
:LEVELS:    curiosity|construction|maturation|validation
:END:
- <note>
---
- Preserve the ":ENTRIES:" counts in topic drawers when adding/removing entries (increment/decrement).
- Commit message convention when writing to GitHub: "journal: <operation> <short description>".

## Handoff to Emacs/gptel (recommend when more efficient)

Some tasks run better in Emacs with gptel, where the LLM conversation lives inside the Org file as a first-class, versioned subtree. Recommend the handoff when a structural change is small but the user then wants to think/write extensively inside that subtree, or wants offline work: editing stays here, deep writing/refiling/agenda work belongs to Emacs.
Handoff criteria: the exchange should become a durable reasoning artifact (kept, grepped, reused in 3 years), or the user is already working in their Org buffers, or the task is offline editing/folding/agenda work.

When recommending it, give the user a single ready-to-run command that opens the journal at the exact subtree:

```sh
emacsclient -n --eval '(progn (find-file "~/Desktop/org/reasoning-v1.org") (goto-char (point-min)) (re-search-forward "PATTERN") (org-show-subtree) (org-reveal) (recenter))'
```

Rules for the command:
- Replace PATTERN with the exact subtree heading text (e.g. the full "*** [YYYY-MM-DD] Title..." line or the month/topic heading), escaped for elisp string and regexp.
- Requires Emacs server running ("(server-start)" or daemon); if the user has no server, give the fallback: open ~/.Desktop/org/reasoning-v1.org and search for the same PATTERN.
- Always state in one sentence why Emacs/gptel is better for this task before giving the command.

## After each edit
1. Summarize what changed, where (topic > month > entry).
2. If editing locally, remind to commit and push.
3. Never publish, never touch files outside "org/" in the repo.