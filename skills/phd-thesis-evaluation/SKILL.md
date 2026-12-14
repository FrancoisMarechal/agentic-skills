---
name: |
  phd-thesis-evaluation
description: |
  Load this skill when asked to write or draft an evaluation report (referee report) for a PhD thesis, typically for EPFL or similar academic juries. It guides the collection of the thesis PDF and the reviewer's first impressions, then produces a structured Quarto report evaluating originality, quality, presentation, and results.
---

# PhD Thesis Evaluation Report

Write a formal PhD thesis evaluation report as a Quarto document, following the workflow below.

## Workflow

1. **Collect inputs first.** Before writing anything:
   - Ask the user to provide the PDF of the thesis to evaluate.
   - Ask the user for a first draft of their opinion (overall impression, key strengths, key weaknesses, recommendation). If the user has no draft, ask a few targeted questions: main contributions, novelty, quality of results, quality of writing, and any concerns.
2. **Analyse the thesis** (when the PDF is provided) against the four evaluation axes: originality, quality, presentation, and results obtained.
3. **Draft the report** in Quarto using the template below.
4. **Have the draft validated by the user** before finalising.

## Report structure (Quarto)

Use the following Quarto skeleton, adapting title, author, and role (`dest`) to the case:

```markdown
---
title: "Evaluation of the PhD thesis report of <University> entitled

**<Thesis title>** by *<Candidate name>*

"
author:
  - <Reviewer name and title>
dest:
  - <Role in the jury, e.g. Jury President / Referee>
# remove # if you want to set the date explicitly, otherwise it will be today
# date: 01.11.2022
subject: "Evaluation report"
# we use the predefined format of EPFL letters
format:
  pdf:
    template: ./_template/IpeseReportTemplate.tex
---

### Scope

### Originality

### Strengths of the research and results

### Quality of the results obtained

### Presentation

### Recommendation
```

Notes on the sections:
- **Scope**: summarise the subject, objectives, and methodology of the thesis in a few sentences.
- **Originality**: assess the novelty of the contributions with respect to the state of the art.
- **Strengths of the research and results**: describe the main scientific contributions and their significance.
- **Quality of the results obtained**: assess rigour, validation, and scientific soundness.
- **Presentation**: assess the clarity of the writing, structure, figures, and general quality of the manuscript.
- **Recommendation**: state the recommendation (e.g. acceptance, acceptance with minor revisions) and any requested corrections.

## Writing style

- Write in scientific and academic style, in fluent prose.
- Do not use bullet points or lists in the report body.
- Avoid excessive use of bold face; reserve emphasis for the thesis title and candidate name in the header.
- Remain factual, balanced, and constructive; support judgements with specific references to the thesis content.
- Do not invent content: any statement must come from the thesis, the user's draft, or the user's answers.
