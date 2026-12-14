---
title: "Guiding a first PinchSmall project (dairy factory energy integration)"
date: 2026-12-11
status: expert-validated
validated-by: Francois Marechal (2026-12-11)
source-conversation: ipeseai guidebook post PinchSmall (dairy-factory reference problem, Example B of the problem-definition knowledge base)
---

# Guiding a first PinchSmall project (dairy factory energy integration)

## Situation

A plant engineer with no pinch-analysis background wants to model a dairy factory in the PinchSmall web app: processes (pasteurization, evaporation, cheese making, wastewater treatment, biodigestion) plus candidate utilities (cooling tower, gas furnace, refrigerator, heat pump), and find the cost-optimal energy integration. This matches the skill's trigger: defining, running and interpreting an energy-integration optimization problem in PinchSmall.

## Steps

1. Scoped the problem first (Step 0): objective TotalCost, one cluster/one location, single period of 8760 h, one currency, interest rate 2 %.
2. Followed the Getting started tutorial one step at a time, reading each documentation page before guiding it, using exact button names ("+ Add model", "+ Add Stream", "+ Add External", "Run now").
3. Loaded the process ETs as Process units (multiplier fixed at 1) and the utilities as Utility units with sizing ranges (furnace and cooling tower 0 to 100, heat pump 0 to 10).
4. Entered the heat streams per unit (hot/cold, temperatures, duties, dTmin 5 °C for liquids), declared connectors, linked GLOBAL connectors to Resources/Products with matching names (MILK, ELECTRICITY, CHEESE, EnvCO2Em...).
5. Gave each utility equipment with CAPEX, lifetime, F_BM, capacity exponent; set prices (gas 0.04 EUR/kWh, electricity 0.12 EUR/kWh) and impact coefficients on the background connectors; emissions carry both a carbon price and impact factor 1.
6. Explained briefly what each value does in the model when the user hesitated (heat cascade, capacity multiplier, annuity), and labelled all illustrative values as such.
7. Run completed; results (KPIs, unit sizes, composite curves) read and compared against the user's expectations.

## Outcome

A complete, runnable dairy-factory model with consistent units and sign conventions, a completed optimization, and a user who understood each step. The skill's safeguards prevented the two classic errors: never inventing data (all values from the user or labelled illustrative) and never guessing GUI labels (always from the documentation).

## Why this is a good example

It shows the skill's core value in one readable pass: a non-specialist taken from a blank project to interpreted results, step by step, with exact button names and honest treatment of limitations. The dairy-factory data is a documented reference case, so a reader can reproduce the whole flow and check the numbers against the knowledge base's worked example.
