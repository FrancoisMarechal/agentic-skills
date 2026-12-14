---
name: |
  technical-report-publisher
description: |
  Load when the user wants to create or update a technical report from journal/reasoning material (typically via org-quarto): Quarto document with structure executive summary, context and problem statement, method (code chunks from separate docstring-documented script files), results, references (BibTeX), appendix; rendered to PDF with Typst following the EPFL-styled conventions of the my-website PDF format.
---

# technical-report-publisher

Publishes technical reports as Quarto documents rendered to PDF via Typst. Usually invoked by the org-quarto skill with a content package from the Org reasoning journal, but can be loaded directly ("write the technical report on ...").

## Document conventions (following my-website PDF generation)

Format is Typst (not LaTeX). Mirror the site's PDF identity, translated to Typst:
- A4, 11pt body text, 1.5 line spacing, 1-inch (2.54 cm) margins;
- numbered sections, table of contents with depth 3, github-style syntax highlighting;
- Palatino-like serif body font (Typst: "New P C" or available Palatino), sans headings;
- EPFL accent reds: #ff0000 (epflred) and #c80000 (epfldarkred) for links/rules, applied sparingly (title rule, heading accents).
Author on every report: "Francois Marechal".

## Mandatory structure

A technical report contains, in this order:
1. **Executive summary** (one page max: purpose, method, key results, recommendation);
2. **Context and problem statement** (background, why the report exists, scope, data provenance);
3. **Method** (models, calculations, assumptions; code belongs here, see below);
4. **Results** (tables/figures with captions, interpretation, limitations);
5. **References** (BibTeX from the report's references.bib);
6. **Appendix** (extended derivations, extra tables, raw data descriptions).

## Method and code chunks

- Code presented in the Method section must live in **separate, documented files** (docstrings at top of file: purpose, inputs, outputs, usage), stored under the report folder at scripts/, referenced from chunks, never inlined as anonymous bulk code:
---
```{python}
#| file: scripts/compute_case.py
#| echo: true
#| output: false
```
---
- Chunk options show only what the reader needs: prefer ```{python}
#| file: scripts/...
#| echo: true
```
 for exposition plus a separate chunk with `#| eval: true, echo: false` for the run.
- Every generated number must be reproducible: scripts + data paths committed with the report.

## References
- references.bib in the report folder; entries must come from the journal content package or user-provided sources, never invented.
- Cite with [@key]; Quarto default CSL unless the user asks for a specific style.

## File placement and metadata

- Reports live in the user's workspace repo (same repo as org/reasoning-v1.org); default folder: reports/<YYYY-MM-DD>-<slug>/ containing index.qmd, references.bib, scripts/, figures/, data/ (paths relative). Confirm the folder with the user before creating; adapt if the user prefers another location.
- index.qmd frontmatter template (assets/report-template.qmd in this skill): title, subtitle (report type), author "Francois Marechal", date, abstract (executive summary summary), draft metadata (`status: draft`), keywords, and the format: typst block reproducing the conventions above.
- Status workflow: draft -> reviewed -> final; status lives in the frontmatter and changes only on the user's explicit instruction. Reports never leave the repo without an explicit "publish/share" instruction from the user.

## Process
1. Receive the content package (from org-quarto or the user): entry references, key points per level (curiosity/construction/maturation/validation), data, sources.
2. Create the folder from the template, fill Executive Summary + Context + Method skeleton from the package; leave clearly marked TODO placeholders only for results the user must supply.
3. Include the journal-derived material with provenance ("computed in [2026-10-07] session", scripts referenced).
4. Ask for missing pieces instead of inventing (data files, parameter values).
5. Render: `quarto render index.qmd` (Typst engine, produces PDF). Report the PDF path and any compile errors; iterate.
6. Validation level: before a report can go from draft to reviewed, run the virtual review checklist: reproducibility (re-run scripts), internal consistency (numbers match across sections), criticism resolution like blog-publisher 04-validation. Record the checks in the report folder's VALIDATION.md.
7. Report back: file paths, PDF path, open TODOs, and remind the user to commit/push.

## Rules
- Never publish externally; repo commits only on the user's explicit instruction.
- Never invent data, sources or numbers; every figure states its source script/data.
- One report per run; targeted edits on existing reports rather than regeneration.