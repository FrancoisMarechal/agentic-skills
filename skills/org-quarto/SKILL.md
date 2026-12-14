---
name: |
  org-quarto
description: |
  Load when the user wants to generate or update a Quarto document from Org reasoning journal items: a blog post (delegates to blog-publisher), a technical report (technical-report-publisher) or a scientific paper (scientific-paper-publisher). Identifies journal entries, checks AGIR/_conversation maturity, builds the content package, routes to the right publisher skill, and updates the journal references afterwards.
---

# org-quarto

Generates or updates Quarto documents (.qmd) from items in the Org reasoning journal, routing to the right publisher skill depending on the target document type.

## When to load
The user asks to turn journal entries, a topic, a reasoning subject or an AGIR REPORT-phase item into a document: a blog post, a technical report or a scientific paper ("promote/turn/generate a report from ...", "write the paper from my journal notes").

## Journal sources, in priority order
1. GitHub: repo "FrancoisMarechal/workspace", path "org/reasoning-v1.org" (github_app connector), branch "main".
2. Local Mac copy: "/Users/marech/Desktop/org/reasoning-v1.org" (fallback: the repo clone under ~/Documents/workspace/org/).

## Process

### Step 1: Identify source material
- Ask which topic/entries/subtree if not stated (or accept "the entries we just discussed").
- Read the journal, locate entries. Entries under AGIR REPORT phase, or with ENTRY_TYPE "report-seed", are natural candidates; entries from other phases may be proposed but say so.
- Summarize what the source contains before writing (curiosity level, construction decisions, maturation data/checks, validation state: what stages of _conversation actually exist for this material).

### Step 2: Choose the document type with the user
| Target | Skill to load and delegate to | Audience |
|---|---|---|
| Blog post | blog-publisher | General public (independent-et-neutre.ch, five languages) |
| Technical report | technical-report-publisher | Colleagues, engineers (technical documentation/letters) |
| Scientific paper | scientific-paper-publisher | Peers (journal-style article) |
Ask the user which audience/document type if not explicit (one short question, with the three options). If the target publisher skill is missing from the registry, say so and fall back to a plain Quarto document (draft: true, standard letter/report/paper skeleton) while flagging the missing skill.

### Step 3: Build the content package
Extract from the journal entries, do not invent:
- title (propose, confirm) and date;
- key points per level: curiosity (the questions), construction (decisions/structure), maturation (data, computations, figures, sources with provenance), validation (criticisms + resolutions);
- data sets and figures referenced, with their source journal entries (topic > month > entry);
- references/bibliography entries if cited in the entries.
Pass this package to the chosen publisher skill and let it own placement, templates, SEO/translation/validation: do not duplicate its rules here.

### Step 4: Update semantics (when the document already exists)
- Search the target location for an existing document (e.g. blog folder in the site repo, report file in the workspace repo) before creating.
- If it exists: propose targeted edits reflecting the new/changed journal material (new results, resolved criticism in the corresponding _conversation/validation level of the document), do not regenerate from scratch.
- If it does not exist: create as draft following the target skill's template and placement rules (draft: true, never published without explicit human instruction).

### Step 5: Close the loop back into the journal
After the document is created/updated, propose a journal update (org-journal conventions):
- add to the source entries a body bullet like "-> Report: <path of the produced document> (date)";
- or flip a topic subtree to the appropriate AGIR status if this report completes its REPORT phase.
Confirm with the user first; never write to the journal without confirmation.

## Rules
- Ground every claim in actual journal entries; no fabricated data, figures or sources.
- The validation level (peer-review equivalent) must exist before any document leaves draft status, mirroring blog-publisher rule: no unaddressed criticism.
- Never publish, deploy or push to production; drafts only, explicit human instruction required for anything public.
- One document per run; no bulk generation without explicit request.
- If the material is under-developed (only curiosity level), say so and propose continuing with gptel in Emacs at the right subtree (emacsclient handoff, see org-explorer conventions) rather than generating a thin document.