---
name: |
  pinchsmall-offer-writer
description: |
  Load when the user asks to write, draft or price a commercial offer for PinchSmall services (industrial decarbonisation, pinch analysis) - software usage, on-site training, project coaching, student project coaching, EPFL MAS diploma, report validation, or project realisation. Qualifies the need, collects project scale figures before quoting scale-dependent work, computes the offer from the official price list, and renders it as a PDF in the EPFL technical report style (Quarto/Typst) with PinchSmall branding.
---

# PinchSmall Offer Writer

Writes client-ready commercial offers for PinchSmall (process systems engineering, industrial decarbonisation). Leaf skill of the topic master `master-process-engineering` (journal topic 02).

## Workflow

1. **Qualify**: client organisation, sector, site, need (energy savings, heat integration, capability building, regulatory submission, diploma thesis), timeline, offer language (default: language of the request).
2. **Route** the need to one or several services of the portfolio (see `price-list.md`). Combine when relevant (training + coaching, MAS diploma + project realisation via the thesis).
3. **Collect scale figures when required**:
   - *Project realisation*: never quote without project numbers. Collect at least: number of hot/cold streams or process units, annual throughput, utility system (steam levels, refrigeration), data quality, site location, reporting deadline. Pricing is always case-by-case with internal validation; never a published tier or formula.
   - *Training*: participant count (tiers 9–15 / 15–24) and location (travel excluded, billed separately).
   - *MAS diploma*: intern hosted by the client, or by us (+12 months @2,500 CHF/month).
   - *Student project coaching*: intern employer (client, or us +6 months @2,500 CHF/month).
4. **Compute** strictly from `price-list.md`. No invented discounts; discounts are flagged for human approval. Software prices are always labelled *indicative, business model under validation*. Support beyond the coaching package: 200 CHF/h.
5. **Render the offer as a PDF** in the EPFL technical report style: delegate to the `technical-report-publisher` conventions (Quarto qmd rendered to PDF with Typst, my-website PDF format) with PinchSmall own branding. Offer structure:
   - Header: PinchSmall (PinchSmall own branding), date, client, validity 30 days
   - Context: one-paragraph restatement of the client need
   - Proposed service(s) and deliverables
   - Price table: line per item, quantity, unit price, total, in CHF, excl. VAT, followed by a VAT line at 8.1% (Swiss VAT) and the VAT-inclusive total
   - Conditions: payment 30 days net, travel exclusion, indicative status of software pricing, included/not included
   - Next steps and contact
6. **Deliver on three surfaces** (never send the offer to the client automatically):
   - **Workspace folder**: save the offer in the workspace GitHub repo under `offers/<YYYY-MM-DD>-<slug>/` (index.qmd, offer.pdf, references if any). Quarto must be run from this folder: `quarto render index.qmd` (Typst engine).
   - **Org journal entry**: record a short entry in topic 02 Process System Engineering under the current month (`journal entry`), and save the link to the offer document in the entry for easy access (`- link: [Offer ...](https://github.com/FrancoisMarechal/workspace/blob/main/offers/<slug>/index.qmd)`).
   - **Canvas**: propose the offer content as a `text/markdown` canvas for user edition; edits are merged back into the qmd and re-rendered.

## Hard rules

- Never quote *Project realisation* without the project numbers; pricing always case-by-case with internal validation.
- Never present software prices as final.
- EPFL certification only via the MAS diploma; report certification is "PinchEngineering Certified" only.
- Prices live only in `price-list.md`; update it there, never inline in offers beyond citing it.
