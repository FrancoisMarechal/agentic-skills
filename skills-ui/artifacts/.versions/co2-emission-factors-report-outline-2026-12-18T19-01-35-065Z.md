# Technical Report Outline — Industrial CO2 Emission Factors
## State of the art of emissions per unit of product (qmd / Typst, EPFL style, author: Francois Marechal)

> Status: draft outline · Prepared via the co-2-emission-factors skill (topic 01 Energy & Climate Transition)
> Scope placeholder: sector, geography and reference years to be confirmed in Phase 1 before data collection.

---

## 1. Executive summary
- One-paragraph state of the art: typical emission-factor ranges per product (kg CO2e / t product), key drivers (energy mix, process route, feedstock).
- Recommended default factor per product category (quality grade A), with alternatives kept for sensitivity analysis.
- Main data gaps and quality-of-evidence caveats.
- Link to the structured dataset: OSMOSE ET-compatible JSON + references.bib in `data/`.

## 2. Context and problem statement
- Why emission factors matter for industrial decarbonisation (OSMOSE ET extended-variable `CO2`, scenario comparison, pinch/heat-integration prioritisation).
- Sector and system boundary: products, processes, geography.
- Functional unit hierarchy: product-level (kg CO2e/t product) vs. process-level (per GJ, MWh, t input, Nm3).
- Scope/gas coverage: Scope 1 (official factors) vs. cradle-to-gate (LCA) vs. cradle-to-grave; comparability rules.

just an additional text

## 3. Method
### 3.1 Data collection — two source families
- Official/administrative: IPCC guidelines, EU ETS benchmarks, EC (JRC, EEA), national inventories (ADEME Base Empreinte, UK DEFRA/BEIS, Swiss FOEN), IEA, EPA.
- LCA-based: peer-reviewed LCA studies, ecoinvent, industry associations (e.g. CSI/GNR cement, worldsteel), academic literature.
- Record per factor: value, unit, scope, methodology, publication year, reference year, geography, source link. Every entry traceable to a citable primary source — no invented values.

### 3.2 Validation and review
- Traceability check (citable primary source per factor).
- Comparability check (harmonise scopes before comparing; flag/convert non-comparable values).
- Cross-validation across independent sources; divergence > 30% triggers documented review.
- LCA screening: peer-reviewed, ISO 14040/44, representative technology/geography/year.

### 3.3 Quality rating (A/B/C)
- Source authority: Tier 1 official/institutional, Tier 2 peer-reviewed LCA, Tier 3 grey/industry.
- Representativeness: reference-year freshness, geographic and technological fit.
- Transparency: documented methodology, explicit scope.
- Output: one recommended default factor per product category + alternatives for sensitivity analysis.

### 3.4 Structuring — OSMOSE ET compatible (schema.json / variable.json)
1. Product and flow factors: CO2e intensity per product and per intermediary mass/energy flow.
2. Thermal interface layer: per unit/process, heating demands with temperature levels (min–max, e.g. 1450 °C kiln), cooling demands with temperature levels and cooling medium.
3. Cross-links: each thermal demand linked to upstream supply options and their emission factors (fuel combustion, heat-pump COP vs. temperature lift, electricity factor) → decarbonisation options evaluable per temperature level.
- Deliverables: JSON datasets + `references.bib` in the report's `data/` folder.

## 4. Results
- State of the art of emissions per unit of product: ranges per product category, key drivers, quality-graded table of factors (value, unit, scope, grade, source).
- Comparison official vs. LCA factors and reconciliation of divergences.
- Thermal interface table: heating/cooling demands with temperature levels per process.
- Data gaps and evidence quality assessment.

## 5. References
- BibTeX (`references.bib`) of all cited primary sources; no invented entries.

## 6. Appendix
- A. Full factor dataset (JSON export, OSMOSE ET extended-variable format).
- B. Quality-rating rubric detail (quality-rating.md).
- C. JSON schema (schema.json) for factors, thermal interfaces, cross-links.
- D. Divergence review log (>30% cross-source divergences).

---

### Next steps (per skill contract — Phase 1 scope confirmation required before data collection)
1. Confirm sector and boundary (products, processes, geography).
2. Confirm functional units and scope/gas coverage.
3. Confirm reference years and geography (EU, country-specific, global).
4. Then: Phase 2 data collection → Phase 3 validation → Phase 4 quality rating → Phase 5 JSON structuring → Phase 6 this report rendered via technical-report-publisher (draft → reviewed → final).
