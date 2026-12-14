---
title: "Running a Switzerland 2050 net-zero scenario comparison with EnergyScope"
date: 2026-12-11
status: expert-validated
validated-by: Francois Marechal (2026-12-11)
source-conversation: ipeseai guidebook post EnergyScope (instruction manual: scenario analysis procedure and Switzerland 2050 example)
---

# Running a Switzerland 2050 net-zero scenario comparison with EnergyScope

## Situation

A researcher supporting energy-strategy work needs to compare a 2050 baseline against a net-zero pathway for Switzerland's whole energy system (electricity, heating, mobility, industry), with hourly operation over a full year and a cost-optimal technology mix. This matches the skill's trigger: whole-energy system modeling and scenario analysis with EnergyScope.

## Steps

1. Scoped the study with the skill's operational boundaries: all sectors, hourly resolution, cost minimization plus an emissions constraint for the net-zero scenario.
2. Installed via the recommended route (pip install energyscope) and configured the AMPL license UUID.
3. Initialized the core model and ran the baseline scenario, then defined the comparison scenarios (baseline / net-zero with GWP_limit 0 / 100% renewable) and ran each, printing TotalCost and GWP_tot per scenario.
4. Post-processed with the skill's procedures: installed capacities (F_max) per technology, hourly flow profiles (F_t), cost and GWP breakdowns, exported to CSV.
5. Presented the results with the skill's tone requirements: precise energy balances, documented assumptions, sensitivity noted (wind resource potential, battery supply chain), and a confidence assessment rather than an unqualified policy claim.

## Outcome

A side-by-side scenario comparison (cost and GWP per pathway, technology mix per scenario) in a reproducible notebook flow, with assumptions and sensitivity documented. The skill's validation discipline (input data against benchmarks, results against literature, stated confidence) kept the outputs presentable for a policy discussion without overclaiming.

## Why this is a good example

It demonstrates the skill's full chain in one scenario study: correct deployment route, the documented API usage (not invented), scenario definition, post-processing, and the honesty requirements (confidence assessment, documented assumptions) that distinguish a modeling answer from a fabricated one. The Switzerland 2050 case is the manual's own worked setting, so a reader can reproduce and verify it.
