---
name: |
  mail-inbox-processor
description: |
  Load when the user asks to "process the mail inbox" or to turn .eml files saved from Mail.app (by the mail-to-org AppleScript in ~/GitWorkspace/workspace/org/mail-inbox/) into Org journal TODO entries with permanent message links, or to review or classify captured emails in the org system.
---

# Mail inbox processor

Turns `.eml` files exported from Mail.app into Org journal TODO entries in the
reasoning-journal system, mirroring the `org-mailapp.el` capture format.

## Inputs

- Mail source: `~/GitWorkspace/workspace/org/mail-inbox/` (local Mac path:
  `/local-mount/Users/marech/GitWorkspace/workspace/org/mail-inbox/`), files
  `YYYY-MM-DD HHMM <subject>.eml` written by the `mail-to-org.applescript`
  Script-menu script. Full headers + plain-text body.
- Org format reference: `org-mailapp.el` in the org folder (capture template).

## Procedure

1. List `mail-inbox/` (skip `proceed-in-journal/`). For each `.eml`, parse the
   headers and extract: `Message-ID`, `From`, `To`, `Date`, `Subject`, and the
   body (everything after the blank line following the headers).
2. Show the user a compact list (sender, subject, date) and, per mail:
   - FIRST propose a direct treatment (answer the mail now, do the task now,
     reply draft, etc.). If the user accepts, handle the mail directly and
     record the outcome in the TODO entry (no pending task left).
   - If direct treatment is not possible or declined, propose a topic
     classification (1-14) and a TODO title per mail.
   Ask for confirmation; unknown correspondents or new subjects need the
   user's choice.
3. For each confirmed mail, write ONE pending file to
   `org/journal-pending/YYYY-MM-DD-mail-<short-slug>.org`:
   ```
   # TOPIC: NN
   # DATE: YYYY-MM

   *** TODO <actionable title> (mail, 0 msg)
   DEADLINE: <within max 4 days of the mail date, propose the actual date>
   :PROPERTIES:
   :ENTRY_TYPE: todo
   :MAIL_FROM: <From header>
   :MAIL_DATE: [YYYY-MM-DD Ddd]
   :END:
   [[message:<Message-ID>][<Subject>]]

   #+begin_quote
   <body, trimmed to what matters>
   #+end_quote
   ```
   Keep the TODO keyword (agenda visibility) and the exact `message:` link
   (Message-ID is the permanent key back to Mail.app). Always set a DEADLINE
   at most 4 days after the mail date (propose it with the title). Trim long
   bodies to the decision-relevant part; never invent content.
4. After the pending file is written, move the `.eml` to
   `mail-inbox/proceed-in-journal/` so it is not processed twice.
5. Integration into the main journal: when working in the Vibe desktop app
   (filesystem access to the user's Mac), do NOT just remind about the sync
   script; directly integrate the pending entries into
   `org/reasoning-v1.org` by running `~/bin/sync-workspace.sh journal`
   (replicate its merge logic with awk if the script cannot be executed),
   inserting each entry under its topic (level-1 `* NN ...`) and month
   (`** YYYY-MM`) heading, then remove the pending file. If permission to
   edit the main file is denied, fall back to leaving the pending files and
   reminding the user that `~/bin/sync-workspace.sh` (or the LaunchAgent)
   merges them automatically.

## Rules

- One mail = one TODO entry = one pending file.
- Propose direct treatment before creating a TODO; only deferred work becomes
  a TODO, always with a deadline of max 4 days.
- Never edit `reasoning-v1.org` directly; only pending files. Exception: the
  desktop integration step above, which performs the same merge the sync
  script would do.
- If a mail belongs to an existing journal entry or task, say so and offer to
  attach the link to it instead of creating a new entry.
- Attachments are not in the `.eml`; mention the original stays in Mail.app.
