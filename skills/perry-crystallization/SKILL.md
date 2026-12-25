---
name: |
  perry-crystallization
description: |
  Load when the user wants to compute crystallization yields (cooling, evaporative cooling, hydrated or anhydrous salts, free-water method), or to analyze and design MSMPR crystallizers: population densities from screen analyses, growth and nucleation rates, dominant crystal size, magma consistency checks, cumulative weight distributions, coefficient of variation, or when teaching or studying crystallization from solution. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 18 crystallization subsection with an AGIR workflow, Python modules validated against Perry's worked Examples 1 and 3, and a student question bank.
---

# Perry Crystallization: yield and MSMPR kinetics agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 18
(Crystallization from Solution, ed. R. C. Bennett), pp. 18-35 to 18-44**;
every result cites its Perry equation and page. Scope: crystallization
yields (free-water method with hydrates) and MSMPR (mixed-suspension,
mixed-product-removal) population-balance kinetics from screen data.
Solubility diagrams, fractional crystallization, crystal habit and habit
modifiers (Table 18-4), fines-removal design and crystallizer equipment
(pp. 18-35..18-44) are explained and routed but not computed; flag them
if requested and solve only with explicit user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the solute (hydrate? molecular weights), feed
   composition and temperature, final temperature, solubility at the
   final temperature (from data such as Perry Fig. 18-56 - never
   invented), evaporation if any; for kinetics work, the screen analysis,
   slurry density, crystal density, shape factor and drawdown time.
2. **Generate** - compute with `scripts/`: yield by the free-water method
   (`crystal_yield.py`), population densities and MSMPR kinetics
   (`msmpr.py`).
3. **Interpret** - check the mass balance closure (Example 1), the
   straight-line quality of ln n vs L (Example 3: deviations indicate
   fines removal or non-MSMPR behavior, p. 18-43), the magma consistency
   M_T = 6 k_v rho n0 (G t)^4, and the coefficient of variation
   (~50% for MSMPR product, p. 18-39, Randolph and Larson).
4. **Report** - structured answer with yield, kinetics and size
   distribution, Perry citations per number, and equipment implications
   (fines removal for coarser product, p. 18-43).

## Function 1: Explain (theory)

Core content with Perry anchors:

- Solubility, phase diagrams and heat effects, pp. 18-35/18-36.
- Yield by the free-water method for hydrated salts, Example 1,
  p. 18-36; evaporative cooling yield, Example 2, p. 18-37.
- Crystal formation: nucleation and growth competition, p. 18-37;
  geometry of growth, habit and purity (occlusions, adhering mother
  liquor), p. 18-38.
- Coefficient of variation, Eq. (18-23), p. 18-38 (~50% for MSMPR).
- Population density from screen analyses and the exponential MSMPR
  distribution ln n = ln n0 - L/(G t), Example 3, pp. 18-43; nucleation
  rate B0 = G n0; dominant size L_D = 3.67 G t; magma consistency;
  cumulative distribution W_f; kinetic equations for industrial systems
  (Table 18-6), p. 18-44.
- Fines removal and product-size control, p. 18-43.

## Function 2: Apply (problem solving)

- Yield: cooling crystallization with hydrate conversion, optional
  evaporation term.
- Kinetics: convert a screen analysis to population densities, regress
  ln n vs L, recover G, n0, B0 and L_D, check M_T, and generate the
  cumulative weight distribution.
- Reverse: with G known, predict the product size distribution (W_f).

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring
carrying the Perry page anchor. Tests reproduce Perry's Examples 1 and 3
end to end (crystals ~2752 lb of MgSO4.7H2O; G = 0.0324 mm/h,
B0 = 12.65e6 no./(L h), L_D = 0.40 mm, M_T check 455 vs 450 g/L).

- `crystal_yield.py` - hydrate conversions, free-water yield with
  evaporation, Example 1 replica.
- `msmpr.py` - population density, least-squares ln n fit, G/n0/B0,
  dominant size, magma consistency, W_f distribution.

Known limitation: solubility data, densities and kinetic equations are
inputs from Perry tables (18-6 digitized values available on request),
literature or measurement; never invented.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- Mass balance closes (crystals + mother liquor + evaporation = feed).
- ln n decreasing with L; regression quality stated.
- M_T consistency within a few percent (Example 3: 455 vs 450).
- CV near 50% for MSMPR product; deviations flagged as fines removal.
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-evaporators](../perry-evaporators/SKILL.md) - evaporative crystallizers (vessel sizing on vapor release vs crystallization volume, p. 18-44)
- [perry-drying](../perry-drying/SKILL.md) - drying of crystal products; habit and caking
- Future siblings: perry-crystallizer-equipment (Sec. 18 equipment), perry-melt-crystallization (Sec. 22)
