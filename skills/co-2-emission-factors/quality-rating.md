# Quality rating rubric for CO2 emission factors

Each factor (and thermal interface entry) receives dimensions scores and an overall grade A/B/C, stored in the `quality_score` field of the JSON output.

## Dimension 1: Source authority (determines the Tier)

- Tier 1: official/administrative (IPCC, EU ETS benchmarks, JRC, EEA, ADEME, DEFRA, FOEN, IEA, EPA), or curated databases derived from them (ecoinvent for well-documented flows).
- Tier 2: peer-reviewed LCA studies (ISO 14040/44 compliant), industry association datasets with published methodology (e.g. GNR, worldsteel).
- Tier 3: grey literature, conference papers, single company data, non-reviewed reports.

## Dimension 2: Representativeness

- Reference year within ~5 years of the target year: good; 5-10 years: fair; older: poor.
- Geographic fit (country/EU matches scope): good; proxy from another region: fair/poor.
- Technology fit (same process route): good; mixed or outdated routes: fair/poor.

## Dimension 3: Transparency

- Methodology documented, scope and gas coverage explicit, uncertainty stated: good; partial: fair; none: poor.

## Overall grade

- A: Tier 1-2 source, good on representativeness and transparency. Recommended default.
- B: Minor weaknesses in one dimension (e.g. older reference year, slight geographic proxy). Usable, with caveat noted.
- C: Significant weaknesses (Tier 3 source, outdated or opaque). Sensitivity analysis only.

Divergence rule: when independent sources differ by more than 30% for the same product, scope and geography, document the review and keep both values with their grades rather than averaging silently.
