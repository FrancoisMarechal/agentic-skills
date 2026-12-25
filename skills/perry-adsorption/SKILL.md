---
name: |
  perry-adsorption
description: |
  Load when the user wants to characterize or apply adsorption equilibria or design fixed-bed adsorbers or ion exchangers: Langmuir, Freundlich, Toth, Sips and BET isotherms, Polanyi potential theory and Dubinin-Radushkevich/Astakhov pore-filling correlations, partition ratio and stoichiometric breakthrough capacity, linear driving force rate coefficients, bed transfer units and breakthrough sharpness, adsorbent selection, or when teaching or studying adsorption and ion exchange. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 16 with an AGIR workflow, tested Python modules, and a student question bank.
---

# Perry Adsorption: equilibrium and fixed-bed design agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 16
(Adsorption and Ion Exchange, eds. M. D. LeVan and G. Carta)**; every
result cites its Perry equation and page. Scope: single-component
sorption equilibrium (flat-surface and pore-filling isotherms) and
fixed-bed capacity/kinetics scale analysis. Ion exchange equilibria,
multicomponent theories (IAS, spreading pressure), batch adsorption,
cycles and equipment (pp. 16-14 to 16-16, 16-24 onward) are future
sibling skills; flag them if requested and solve only with explicit
user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the adsorbate-adsorbent pair, the equilibrium
   data source (measured isotherm, handbook table, Polanyi correlation),
   the phase (gas: partial pressure; liquid: concentration), and the
   fixed-bed basis (rho_b, n*, c*, u, L, porosities). Isotherm
   parameters are data, never invented.
2. **Generate** - compute with `scripts/`: loadings (`isotherms.py`),
   capacity and time scales (`fixed_bed.py`).
3. **Interpret** - check the Henry-law consistency of the chosen
   isotherm (Perry p. 16-13: thermodynamics requires the linear limit;
   Freundlich lacks it), the partition ratio magnitude, the bed
   transfer-unit number (front sharpness), and honor Perry's practical
   warnings (p. 16-7: MTZ lengths cannot be transferred between
   systems; aging and fouling cut capacity; scale-up needs judgment).
4. **Report** - structured answer with loadings, capacities, breakthrough
   time scales, Perry citations per number, and the recommendation to
   verify with column data or pilot tests.

## Function 1: Explain (theory)

Core content with Perry anchors:

- Isotherm classification by shape and categorization, pp. 16-11/16-12.
- Flat-surface isotherms, pp. 16-12/16-13: Langmuir Eq. (16-13), BET
  Eq. (16-14), Freundlich Eq. (16-15), Toth Eq. (16-16), Radke-Prausnitz
  Eq. (16-17), Sips/LRC Eq. (16-18), UNILAN Eq. (16-19), with the
  Henry-law limit requirement.
- Pore filling, p. 16-13: Polanyi potential Eq. (16-21), DR Eq. (16-22),
  DA Eq. (16-23), characteristic curves and scaling factors.
- Fixed-bed dimensionless analysis, p. 16-30: throughput parameter
  (empty bed volumes), partition ratio Lambda Eq. (16-125), stoichiometric
  capacity = Lambda + eps_b bed volumes.
- LDF approximation, p. 16-22 (Glueckauf), combined intraparticle
  resistances Eq. (16-84), axial dispersion correlations Table 16-10.
- Practical aspects, p. 16-7: aging, dispersion, humidity, safety,
  MTZ transferability.

## Function 2: Apply (problem solving)

- Fit-free evaluation: loading at a given concentration/partial pressure
  with any supported isotherm (user supplies parameters from data).
- Fixed-bed capacity: partition ratio, stoichiometric bed volumes and
  breakthrough time; LDF rate coefficient from diffusivities; bed
  transfer units for front sharpness.
- Polanyi-based estimation of temperature shifts of an isotherm
  (characteristic-curve logic, p. 16-13).

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring
carrying the Perry equation number and page. Perry Sec. 16 has no fully
numerical worked example for these equations, so validation is by
limit/consistency checks anchored on the handbook's own statements
(Henry limit, Toth -> Langmuir for m = 1, DA -> DR, stoichiometric
capacity, additive LDF resistances).

- `isotherms.py` - Langmuir, BET, Freundlich, Toth, Sips/LRC, Polanyi
  potential, DR and DA, with Henry-limit reporting.
- `fixed_bed.py` - partition ratio (16-125), stoichiometric bed volumes
  and breakthrough time, LDF coefficient (16-84 form) with combined
  solid/pore resistances, bed transfer units.

Known limitation: isotherm parameters, diffusivities and capacity data
are inputs from measurements, Perry tables or literature; never invented.
The psi correction factors of Perry Table 16-12 default to 1 (flagged).

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- Isotherm respects the Henry-law limit (flag Freundlich when used).
- Lambda > 0, eps_b in (0, 0.6); stoichiometric capacity = Lambda + eps_b
  bed volumes.
- LDF coefficient positive and mechanisms additive.
- Every number carries its Perry citation; recommend pilot data over
  transferred MTZ experience (p. 16-7).

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-gas-absorption](../perry-gas-absorption/SKILL.md) - absorptive separations with solvents vs adsorptive ones
- [perry-drying](../perry-drying/SKILL.md) - humidity of entering streams impacts adsorption (Perry p. 16-7)
- Future siblings: perry-ion-exchange (Sec. 16 ion exchange subsections), perry-adsorption-cycles (Sec. 16 cycles and equipment)
