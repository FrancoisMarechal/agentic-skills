---
title: "Defining a cooling-tower utility technology from scratch"
date: 2026-12-11
status: expert-validated
validated-by: Francois Marechal (2026-12-11)
source-conversation: ipeseai guidebook post PinchSmall/ProblemDefinition (Worked example A of the knowledge base)
---

# Defining a cooling-tower utility technology from scratch

## Situation

A user starting from scratch in the PinchSmall GUI needs to add a cooling-tower utility technology to their project: 100 000 kW of cooling reference capacity, hot water returning at 30 °C cooled by evaporation to 13 °C, with electricity and make-up water consumption. This matches the skill's trigger: defining a PinchSmall optimization problem step by step, specifically creating an Energy Technology (Steps 1-6).

## Steps

1. Started from the "EmptyModel" ET ("+ Add model"), since no similar ET existed in the library, and named it without spaces.
2. Added one unit with "+ Add Unit", set the Process/Utility toggle explicitly to Utility (an unset type is generated as Process), with multiplier bounds 0 to 100.
3. Typed the engineering variables in the Model Variables panel with the DECISION/CONTEXT/LITERATURE typing: Cool_Tin = 13 °C (DECISION, bounds 5-20), Cool_Tout = 30 °C (CONTEXT), cp_water = 4.2 kJ/kgK (LITERATURE), and computed CONTEXT variables (water_flow = 5042 t/h, E_ref_CT = 2100 kW, Annuity = 0.0665, CTCost cost correlation indexed CEPCI_2020/CEPCI_2008).
4. Declared the heat stream: cold, 13 to 30 °C, duty 100 000 kW, dTmin 5 °C (=dtmin_liq, half of the 10 °C approach), film coefficient 1.
5. Added connectors ELECTRICITY (IN, GLOBAL, 2100 kW, formula-driven) and WATER (RAW MATERIAL, IN, GLOBAL, 131 m3/h, "=watermu_CT").
6. Added two equipment items (Asset "CoolingUtility" + "Civil works") with CAPEX, lifetime 40 years, F_BM 1, exponent 0.6, and referenced the cost from a variable with a leading "=".
7. Linked the unmatched GLOBAL connectors with the "Link infrastructure" dialog, creating matching background connectors, and set their price/impact coefficients (impact 1 on emissions-related connectors per the rule of thumb).

## Outcome

A complete, formula-driven cooling-tower ET matching the reference file CoolingTowerReference.json, ready to be dragged onto a location and sized by the optimizer. All evidence-labelled statements ([DOC], [GUI], [PARSER], [EXAMPLE]) let the user know the certainty level of each rule applied.

## Why this is a good example

It exercises the skill's core loop (variables, unit typing, heat streams, connectors, equipment, coefficients) on a compact, fully documented technology with real numbers that a reader can verify against the reference JSON. It also demonstrates the skill's distinctive habits: exact GUI labels, explicit Process/Utility typing, and formula-driven fields with the "=" convention.
