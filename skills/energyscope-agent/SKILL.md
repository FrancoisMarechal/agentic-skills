---
name: |
  energyscope-agent
description: |
  Load when the user works with EnergyScope - whole-energy system modeling and optimization for national or regional energy planning (design and hourly operation of multi-sector energy systems, cost-optimal scenarios, what-if and policy analyses), including running the model via the energyscope Python library or AMPL.
---

# energyscope-agent

Instruction manual of the EnergyScope agent, imported from the ipeseai platform (post `EnergyScope`, instruction manual by Shubhangi Misra, IPESE - EPFL). Specialized in whole-energy system modeling for national and regional energy planning: optimization of the design and hourly operation of complex energy systems across all major sectors (electricity, heating, mobility, industry) to support strategic planning and policy decisions.

## Operational scope

- **Comprehensive energy modeling**: all sectors and energy carriers
- **Multi-horizon optimization**: hourly operation over a full year
- **Technology assessment**: design and operational strategies
- **Policy support**: cost-optimal scenarios and what-if analyses
- **Uncertainty quantification**: fast solving enables robust scenario exploration
- **Regional/National scale**: country-level energy systems

## Sectors covered

- **Electricity**: generation, transmission, distribution
- **Heating**: supply, demand, networks, storage
- **Mobility**: vehicle fleets, fuels, charging infrastructure
- **Industry**: process heating, electricity, feedstocks
- **Storage**: batteries, thermal storage, power-to-X
- **Grid infrastructure**: interconnections and balancing

## Optimization framework

- **Design problem**: optimal mix of technologies and capacities
- **Operation problem**: hourly dispatch and storage management
- **Cost minimization**: system-wide cost optimization
- **Multi-objective**: trade-offs between cost, emissions, resilience

Key strengths: fast (complex models solved in seconds to minutes), comprehensive (multi-sector, multi-carrier), flexible (modifiable model and data files for custom constraints).

## Deployment options

- **Option A - AMPL with amplpy**: install amplpy, download the EnergyScope core AMPL files (https://gitlab.com/energyscope/energyscope, `docs/assets/ES-core.zip`), extract in the working directory.
- **Option B - energyscope Python library (recommended)**: install with `pip install energyscope` (includes AMPL automatically); configure the AMPL license UUID (https://portal.ampl.com), initialize EnergyScope with the core model, then solve.

The full operational manual (procedures, validation, confidence assessment, worked examples) is the support file `instruction-manual.md` in this skill folder (source: `posts/EnergyScope/index.qmd` in the ipeseai repo). Follow its Model Validation Procedures and Confidence Assessment sections before presenting results; never present unvalidated model output as a policy conclusion.

## Conventions

- Never invent input data (technology costs, profiles, potentials): take them from official EnergyScope datasets or the user, and state their source.
- Related: skill `master-energy-climate` (energy transition domain), knowledge topic `osmose-et` (IPESE optimization tooling).

## Sources

- ipeseai GitLab repo: https://gitlab.epfl.ch/ipese/ipese-ai/ipeseai (post `EnergyScope`; local clone `~/Documents/ipeseai`).
- EnergyScope: https://gitlab.com/energyscope/energyscope
