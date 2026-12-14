---
name: |
  master-energy-climate
description: |
  Topic master skill for the Org journal topic 01 Energy & Climate Transition - load when the user works on energy transition, industrial decarbonisation, CO2 emissions, heating/cooling demands, energy technologies (ET) or local energy communities. Shareable master defining the domain language of the subject, coordinating its leaf skills (co-2-emission-factors) and anchoring the energy projects.
---

# Topic Master: Energy & Climate Transition (journal topic 01)

Tier 2 of the skill platform, shared with colleagues (workspace skill). It carries the domain language of the subject, coordinates the leaf skills and anchors the energy projects of the portfolio.

## Domain language of the subject

- **ET (energy technology)**: a technology element of an industrial/energy system, unit of the OSMOSE ET platform representation.
- **Extended variables**: the OSMOSE ET additional output variables (CAPEX, OPEX, CO2, water...) used for technology comparison.
- **Decarbonisation options**: generated from a system model combining ETs; heat integration (pinch, cascade) ranks the priorities.
- **Heat demand interface** (heating/cooling with temperature levels): the key exchange between process engineering and energy analysis of a site.
- **Emission factor**: kg CO2eq per unit of product/service; quality-rated, sourced from official/administrative and LCA sources.
- **Journal**: topic `01 Energy & Climate Transition` is the reasoning anchor; energy projects (local energy cooperative P5, REO, EnergyScope) live in topic 13 but are routed here for domain work.

## Typical requests and routing

| Request | Leaf skill / anchor |
|---|---|
| Collect and structure CO2 emission factors for a sector | co-2-emission-factors |
| Technology/product bibliography and flux states of an ET | update-in-my-field-of-research (topic 05 leaf, invoked here) |
| Local energy community statutes, financing, feasibility | journal project P5; technical-report-publisher via org-quarto for reports |
| Teaching examples (process & energy systems engineering) | domain reasoning recorded in the journal, topic 01 |

## Related skills

- [personal-assistant](../personal-assistant/SKILL.md) — tier 1 router and meta-evolution
- [co-2-emission-factors](../co-2-emission-factors/SKILL.md)
- [update-in-my-field-of-research](../update-in-my-field-of-research/SKILL.md)
- [org-quarto](../org-quarto/SKILL.md)
- [master-process-engineering](../master-process-engineering/SKILL.md) — neighbour subject (system representation)
