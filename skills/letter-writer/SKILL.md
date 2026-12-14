---
name: |
  letter-writer
description: |
  Load when the user wants to draft or write a letter via Quarto/Typst for lab management or professional correspondence: support, recommendation, administrative, invitation or committee letters, EPFL corporate letterhead (IPESE), in the recipient's language. Produces the qmd + PDF; never sends.
---

# letter-writer

Writes letters as Quarto documents rendered to PDF via the EPFL/IPESE corporate Typst template, for lab management and professional correspondence.

## When to load
The user asks to draft or write a letter (support letter, recommendation, administrative, invitation, committee correspondence): "write a letter to ...", "draft the recommendation letter for ...". Linked activity: journal section 13 Activities > A1 Lab management.

## Letter types
1. **Support letter**: endorsement of a person/project (qualifications, contributions, support statement);
2. **Recommendation letter**: for positions, awards, grants (achievements, capabilities, closing recommendation);
3. **Administrative letter**: decisions, information, requests (facts, dates, references, expected action);
4. **Invitation letter**: talks, visits, events (context, date/place, logistics);
5. **Committee correspondence**: memos and official notes (position, reasoning, recommendation).

## Template (authoritative)
- Typst port of the user's LaTeX letter: `~/MyTemplates/Letter/IpeseEPFLletterTemplate.typ` (canonical location), also shipped as skill asset `templates/IpeseEPFLletterTemplate.typ`.
- Example document: `~/MyTemplates/Letter/template-typst.qmd` (also shipped as `templates/template-typst.qmd`).
- Logos `EPFLlogo50.pdf` / `EPFLcorp50.pdf` stay in `~/MyTemplates/Letter/`; the template finds them via the qmd variable `epfl-letter-dir` (default `/Users/marech/MyTemplates/Letter/`).
- Layout (converted from `EPFLletter50.sty`, corporate mode, narrow margins): A4; Helvetica-class sans; header with EPFL logo + "EPFL Valais Wallis / Industrial Process and Energy Systems Engineering"; red square + EPFL corp logo + sender block footer; right-hand 68 mm recipient window block; date line "Sion, <date>"; subject "Conc. : ..."; opening/closing formulas; signature "Prof. François Marechal".
- qmd YAML variables: `address` (list of lines), `date` (defaults to today), `subject`, `opening`, `closing`, `signature`, `lang`, `epfl-letter-dir`.
- A Markdown reference copy of both template files is in `templates/IpeseEPFLletterTemplate.md` (the local skill folder only accepts text formats).

## Conventions
- Language: the recipient's language (fr/de/en/it); ask when unclear. Formal register; Swiss letter conventions for French/German (date format, formal salutations/closings, "Conc. :" subject line).
- Length: typically one page; never more than two.

## Process
1. Ask for (or take from the journal entry/conversation): recipient, purpose, key facts (dates, achievements, positions), tone, and any deadline.
2. Draft the letter as index.qmd in the workspace repo (suggest letters/YYYY-MM-DD-<recipient-slug>/; confirm folder), using `format: typst: template: /Users/marech/MyTemplates/Letter/IpeseEPFLletterTemplate.typ`. Fill the body; list clearly what is missing rather than inventing facts (names, dates, achievements).
3. Render: quarto render index.qmd (Typst engine) -> PDF; report path and compile status. If Typst is unavailable, fall back to the original LaTeX template (~/MyTemplates/Letter/IpeseEPFLLetterTemplate.tex, pdf engine), which uses the same YAML variables.
4. Present the full letter text to the user for review; iterate on feedback; never send anything (no email dispatch), the user sends.
5. After the letter is accepted, propose a journal back-reference bullet on the relevant activity entry ("-> Letter: <path>, date") with TODO for the send/follow-up when the user wants it tracked.

## Rules
- Never invent biographical facts, dates, achievements or affiliations; ask.
- No sending of letters (no email/postal dispatch); produce the PDF only.
- Respect confidentiality: support/recommendation letters are drafted fresh each time, never reuse a previous letter verbatim for another recipient without the user's explicit instruction.
- One letter per run.
- The Typst template has not yet been render-tested (no Typst in the sandbox or the Mac shell as of 2026-11-24): the first `quarto render` is the validation step; fix any Typst syntax issues on that first render and sync the corrected template back to ~/MyTemplates/Letter/ and this skill.
