---
name: |
  perry-evaporators
description: |
  Load when the user wants to design, rate or analyze an evaporator system: single-effect heat requirements and steam economy, multiple-effect forward-feed calculations, effect count economics, boiling-point-rise handling, flash evaporators, thermocompression, barometric condenser water requirements, or when teaching or studying evaporation and concentration of solutions. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 11 evaporator subsection with an AGIR workflow, tested Python modules including a forward-feed multi-effect solver, and a student question bank.
---

# Perry Evaporators: concentration duty agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 11
(Evaporators subsection, ed. F. C. Standiford), pp. 11-107 to 11-118**;
every result cites its Perry equation and page. Scope: single-effect and
multiple-effect evaporator calculations, flash evaporators and
direct-contact condensers. Evaporator types and mechanical selection
(pp. 11-108 to 11-113), thermocompression detail, salt removal and vent
systems are explained but not computed; flag them if requested and solve
only with explicit user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify feed (flow, solids fraction, temperature,
   cp, boiling-point rise), product concentration, heating steam
   pressure/temperature, last-effect vacuum, and effect count candidates.
   Heat-transfer coefficients come from experience or vendor data for the
   chosen evaporator type; never invent them silently.
2. **Generate** - compute with `scripts/`: single-effect duty and economy
   (`single_effect.py`), multi-effect profiles and economy
   (`multiple_effect.py`), flash economics (Eq. 11-124), condenser water
   (Eq. 11-126).
3. **Interpret** - check the economy against the effect count
   (economy < N always), the available temperature difference after
   boiling-point rises, the equal-area distribution, and Perry's economic
   guidance (about seven effects at large scale, fewer for expensive
   materials/forced circulation; optimum count rises with steam cost and
   plant size, p. 11-116).
4. **Report** - structured answer with duties, areas, steam rates,
   economies and temperature profiles, Perry citations per number, and
   the effect-count recommendation.

## Function 1: Explain (theory)

Core content with Perry anchors:

- Primary design problems: heat transfer (the dominant cost), vapor-liquid
  separation, steam economy, p. 11-107.
- Evaporator performance: steam economy (kg solvent/kg steam); heat
  duties split into feed preheating, separation energy, vaporization,
  p. 11-107/11-115; latent heat taken at the vapor-head pressure as a
  partial heat-of-solution compensation, p. 11-115.
- Evaporator types and selection problems (crystallization, salting,
  scaling, product quality, foaming), pp. 11-107/11-108.
- Multiple-effect principle and arrangements, p. 11-113; the six-step
  calculation procedure, p. 11-116; optimization variables and the
  seven-effect economic rule, p. 11-116.
- Flash evaporators: economy Eq. (11-124) and mean effective
  temperature difference Eq. (11-125), pp. 11-115/11-116.
- Condensers: barometric condenser water ratio Eq. (11-126), venting of
  noncondensables, pp. 11-117.

## Function 2: Apply (problem solving)

- Single effect: evaporation from the concentration spec, duty, steam
  rate, area, economy.
- Multiple effect (forward feed): full profile - vapor and liquor flows,
  concentrations, temperatures, duties and areas per effect - with the
  steam rate iterated to meet the product spec (Perry steps 1-4).
- Flash evaporator: economy and mean temperature difference.
- Condenser: cooling-water ratio from enthalpies.

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring
carrying the Perry equation number and page. The evaporator subsection
states its equations without a fully numerical worked example, so
validation is by hand-reproduced balances, steam-table anchors and
handbook-stated plausibility bands (economy < N, single-effect economy
near unity for a boiling-temperature feed, BPE costs area).

- `single_effect.py` - solids balance, heat requirement, steam rate,
  economy, area; water latent heat by a flagged ~1% steam-table fit
  (2.501e6 - 2370 T J/kg, 0-200 C; use tables outside).
- `multiple_effect.py` - forward-feed N-effect solver (Perry steps 1-4
  with steam-rate iteration), flash Eqs. (11-124)/(11-125), condenser
  Eq. (11-126).

Known limitation: effect heat-transfer coefficients and BPEs are
inputs from experience/vendor data (Perry Figs. 11-116/11-123 give
ranges not digitized); state them as assumptions.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- Economy < number of effects; single-effect economy < 1 for subcooled
  feed.
- Available Delta T = T_steam - T_last_vapor - Sum(BPE) > 0.
- Equal-area temperature drops inversely proportional to the effect U.
- Every number carries its Perry citation; latent heats from the
  approximation flagged (steam tables preferred).

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-heat-exchangers](../perry-heat-exchangers/SKILL.md) - evaporator heating surfaces and condenser duties
- [perry-drying](../perry-drying/SKILL.md) - downstream solids drying of concentrated products
- Future siblings: perry-crystallization (Sec. 22 crystallization subsections), perry-evaporator-equipment (Sec. 11 type selection)
