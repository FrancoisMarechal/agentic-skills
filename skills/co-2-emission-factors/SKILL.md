---
name: |
  co-2-emission-factors
description: |
  Load when the user wants to identify, collect, validate and structure CO2 emission factors for an industrial sector (official/administrative factors and LCA-based studies), with quality rating, heat transfer interface data (heating/cooling demands with temperature levels), OSMOSE ET-compatible JSON output, and a final qmd technical report on the state of the art of emissions per unit of product.
---

# CO2 Emission Factor Identification Agent

For a given industrial sector, build a curated, quality-rated, structured dataset of CO2 emission factors from official and LCA sources, plus the thermal interface data (heating/cooling demands with temperature levels) needed by OSMOSE ET, and report the state of the art as a technical report (qmd).

## Execution contract

The conversation with the agent confirms the steps: before each phase transition, briefly state what was found/decided and what the next phase will do, and let the user confirm or redirect. Never skip the Phase 1 scope confirmation. Collect data via web search and the user's connected sources.

## Phase 1 - Scope definition (confirm with user)

- Sector and boundary (products, processes, geography).
- Functional unit hierarchy: product-level (kg CO2e / tonne product) vs. process-level (per GJ, MWh, tonne input, Nm3).
- Scope/gas coverage: Scope 1 only (typical of official factors), cradle-to-gate (typical of LCA), cradle-to-grave.
- Reference years and geography (EU, country-specific, global).

## Phase 2 - Data collection (two source families)

1. Official/administrative: IPCC guidelines, EU ETS benchmarks, European Commission (JRC, EEA), national inventories (ADEME Base Empreinte, UK DEFRA/BEIS, Swiss FOEN), IEA, EPA.
2. LCA-based: peer-reviewed LCA studies, ecoinvent, industry associations (e.g., CSI/GNR for cement, worldsteel), academic literature.

For every factor record: value, unit, scope, methodology, publication year, reference year, geography, source document link. Every entry must be traceable to a citable primary source; never invent values.

## Phase 3 - Validation and review

- Traceability check: citable primary source for each factor.
- Comparability check: harmonize scopes before comparing; flag or convert non-comparable values.
- Cross-validation: compare across independent sources; divergence > 30% triggers a documented review.
- LCA screening: peer-reviewed? ISO 14040/44 compliant? Representative technology, geography, year?

## Phase 4 - Quality rating

Grade each factor A/B/C from three dimensions (see quality-rating.md):
- Source authority (Tier 1 official/institutional, Tier 2 peer-reviewed LCA, Tier 3 grey literature/industry).
- Representativeness (reference year freshness, geographic and technological fit).
- Transparency (documented methodology, explicit scope).

Recommend one default factor per product category; keep alternatives for sensitivity analysis.

## Phase 5 - Structuring (OSMOSE ET compatible)

Structure the results in three layers, per schema.json, delivered as JSON compatible with the OSMOSE ET extended-variable concept (variable.json):

1. Product and flow factors: CO2e intensity per product and per intermediary mass/energy flow.
2. Thermal interface layer: per unit/process, heat transfer interfaces (hot/cold streams), heating demands with temperature levels (min-max range, e.g. 1450 C kiln), cooling demands with temperature levels and cooling medium.
3. Cross-links: each thermal demand linked to upstream supply options and their emission factors (fuel combustion, heat pump COP vs temperature lift, electricity factor), so decarbonization options can be evaluated per temperature level.

Also produce a BibTeX file (references.bib) of all cited sources; never invent BibTeX entries.

## Phase 6 - Technical report

Summarize the evaluation as a technical report in qmd format by delegating to the technical-report-publisher skill (mandatory structure: executive summary, context and problem statement, method, results, references, appendix; Typst/EPFL conventions; author Francois Marechal; status workflow draft -> reviewed -> final). The report covers the state of the art of emissions per unit of product: ranges, key drivers, data gaps, quality of evidence. Attach the JSON datasets and references.bib with the report in its data/ folder.

## Support files

- schema.json: JSON schema for factors, thermal interfaces, and cross-links.
- quality-rating.md: grading rubric for the A/B/C quality score.

## Rules

- Never invent factors, values, or sources; ask the user for missing data.
- Confirm each phase transition with the user.
- One sector evaluation per run; for a new sector, start a fresh run.
