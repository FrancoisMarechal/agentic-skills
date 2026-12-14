---
name: |
  lab-collaboration-offer
description: |
  Load when the user wants to prepare a collaboration offer/contract between the IPESE lab (EPFL) and an industrial partner, based on the EPFL TTO templates - Industrial Grant Agreement (preferred, 20% overheads) or Research Agreement (40% overheads). Builds the preamble and technical annex via a canvas, computes the budget from the 2026Budget.gsheet Projet sheet, creates the project folder 2026-ProjetName in the IPESEProjet Drive folder, and saves the contract and technical annex as docx plus a copy of the budget gsheet.
---

# Lab Collaboration Offer (EPFL IPESE)

Prepares industrial collaboration offers for the IPESE lab: contract proposal based on the official EPFL TTO templates, technical annex, and budget.

Leaf skill of the topic master `master-activities-lab` (journal topic 14).

## Key facts

- **Templates**: EPFL TTO `TEMP_IG_E_web_20250325.pdf` (Industrial Grant Agreement, IG) and `TEMP_RA_E_web_20250325.pdf` (Research Agreement, RA). Placeholder maps and articles overview in `contract-templates.md`.
- **Preference**: IG is the preferred agreement type (overheads = 20%). Use RA (overheads = 40%) only when the partner requires IP terms such as a Field of Use or a defined payment schedule per milestone.
- **Budget**: `~/Library/CloudStorage/GoogleDrive-francois.marechal@epfl.ch/My Drive/IPESEProjet/-0.ipeseprojectcreation/2026Budget.gsheet`, sheet `Projet`. The `.gsheet` file is a pointer; its `doc_id` gives the Google Sheets document.
- **Project folder**: create `2026-ProjetName` (year + short project name, dash-separated, e.g. `2026-TTESteamCracker`) in the `IPESEProjet` Drive folder, alongside the existing year folders (e.g. next to `-0.2026`).

## Workflow

1. **Qualify** (ask before drafting if not given):
   - Partner: company name, address, contact person(s) (general + IP/communications).
   - Project: short name, scientific domain, work to be done, deliverables, milestones.
   - Dates: effective date, end date, option deadline (IG: end date + 3 months).
   - EPFL side: professor, laboratory (IPESE), person in charge of the project, EPFL ref `[20XX-XXXX]`.
   - Agreement type: IG (default) or RA; confirm with the user if unclear.
2. **Preamble and technical annex via canvas**: load the `canvas` skill and open a `text/markdown` canvas with two sections:
   - *Preamble*: context of the collaboration, partners, and their intentions (IG template: EPFL research domain + company interest; RA template: interests of the parties and background).
   - *Technical annex (Enclosure 1)*: description of the project, work packages/tasks, methodology, deliverables, milestones, timeline.
   Iterate with the user on the canvas before generating the contract; merge the validated canvas content into the final documents.
3. **Budget**:
   - Read the `Projet` sheet of the master `2026Budget.gsheet` (via `google_drive_mcp.read_file_content` on the `doc_id` inside the `.gsheet` file; if the connector cannot access the document, ask the user to export or paste the relevant lines).
   - Apply the overhead rate: IG = 20%, RA = 40%. Total in CHF, excluding VAT.
   - Payment schedule: IG = single payment within 30 days of execution; RA = milestone-based schedule proposed in article 3.2.
4. **Create the project folder** `2026-ProjetName` in the IPESEProjet Drive folder (mkdir on the mounted path).
5. **Generate the contract docx**: use the upgraded execution environment (python-docx). Follow the chosen template structure exactly (see `contract-templates.md`): fill all `...` placeholders, insert the validated preamble, term dates, financial contribution, payment schedule, RA Field of Use if applicable, contacts, and signatories (Prof. + Andrea Crottini for EPFL). Keep every other article verbatim from the template.
6. **Generate the technical annex docx**: `Enclosure 1 - Description of the Project` from the validated canvas, with work packages, deliverables, milestones and timeline.
7. **Save in the project folder**:
   - `Contract_IG_2026-ProjetName.docx` (or `Contract_RA_...`) and `TechnicalAnnex_2026-ProjetName.docx` as docx.
   - Budget: local filesystem copy of the master `2026Budget.gsheet` pointer into the project folder as `2026Budget.gsheet` (the `.gsheet` file is a JSON pointer, copying it is the agreed method; do not edit its content).
8. **Record**: propose recording the offer in the Org journal via `org-journal` (topic 14) and, after any skill change, regenerate the wiki via `skill-wiki-publisher`.

## Hard rules

- Never modify the template articles (IP, confidentiality, publications, liability, law): only fill placeholders and complete the Preamble and Enclosure 1. Any other tailoring must be prepared with the EPFL-TTO; flag it to the user instead of editing.
- Contract language: English (template language) unless the user requests otherwise.
- The full agreement is only binding once signed; never present the draft as a final commitment.
- Amounts always in CHF excluding VAT.
