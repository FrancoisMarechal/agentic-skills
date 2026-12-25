---
name: |
  perry-reactors
description: |
  Load when the user wants to design, size, compare or analyze ideal chemical reactors: batch, semibatch, single and multi-stage CSTRs in series, and plug-flow (tubular) reactors; reaction-rate equations, Arrhenius/Perry temperature dependence, power-law kinetics, batch times, space times and volumes, reactor selection and volume comparisons, consecutive reactions and intermediate maxima in PFRs, or when teaching or studying chemical reaction engineering. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 7 with an AGIR workflow, Python modules validated against Perry's worked examples, and a student question bank.
---

# Perry Reactors: ideal reactor design agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 7
(Reaction Kinetics, ed. S. M. Walas)**, ideal-reactor subsection,
pp. 7-15 to 7-25; every result cites its Perry equation, table or page.
Scope: homogeneous ideal reactors (batch, CSTR batteries, PFR) with
power-law kinetics and consecutive first-order systems. Nonideal
behavior (RTD, segregation, dispersion), heat effects, heterogeneous and
catalytic reactors, and large-scale operations (pp. 7-21 to 7-27, and
Perry Sec. 23) are future sibling skills; flag them if requested and
solve only with explicit user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the reaction system and kinetics (order n,
   rate constant k and its temperature dependence: never invent them;
   they come from the user, the literature or lab data), the phase and
   density assumption (constant density for the concentration-based
   forms, Perry p. 7-17), the target conversion, and the reactor family.
2. **Generate** - compute with `scripts/`: rate constants (`rate.py`),
   batch times, CSTR space times and cascades, PFR space times
   (`ideal_reactors.py`).
3. **Interpret** - compare reactor types (Perry Example 9's volume
   ratios; the PFR is the n->inf limit of a CSTR battery), check the
   economic stage count (Perry p. 7-17: 3 to 6 stages), selectivity
   consequences for consecutive reactions (intermediate maximum), and
   state the validity (ideal mixing / plug flow assumed).
4. **Report** - structured answer with times, volumes, concentrations,
   Perry citations per number, and the recommended configuration.

## Function 1: Explain (theory)

Core content with Perry anchors:

- Reactor classification by concentration distribution (batch, CSTR,
  PFR; Fig. 7-3), pp. 7-15/7-16.
- Material and energy balances, conservation law, p. 7-15 and Tables
  7-5 (batch), 7-6 (CSTR), 7-7 (PFR), pp. 7-17 to 7-20.
- CSTR steady state: Eq. (7-74) balance, Eq. (7-75) residence time,
  Eq. (7-76) rate-from-measurements (kinetics from CSTR data without
  integration), Eq. (7-78) power-law balance, Eqs. (7-79) to (7-81)
  cascades, p. 7-17.
- Example 9 (batch/CSTR volume ratio) with the comparison table and the
  3-to-6-stage economics, pp. 7-17/7-19.
- Two-stage optimum: C1 = sqrt(C0 C2), p. 7-19.
- PFR: Table 7-7 differential balances; Eq. (7-83) consecutive
  A -> B -> C and the PFR as the cascade limit, p. 7-17.
- Optimum temperature program for reversible reactions, Eq. (7-72),
  p. 7-17 (flagged for the future heat-effects sibling).

## Function 2: Apply (problem solving)

- Batch: time to a target concentration (first/second order closed
  forms, numeric for any order).
- CSTR: single tank space time, n identical stages (Eq. 7-81 both
  directions), two-stage optimum, volume comparisons vs batch/PFR.
- PFR: space time (equal to batch time at constant density),
  consecutive-reaction concentration profiles and the intermediate
  maximum for selectivity decisions.

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring
carrying the Perry equation number and page. Tests validated against
Perry's Example 9 table (noting one handbook typo entry), the cascade
limit to PFR, and closed-form/numeric cross-checks.

- `rate.py` - k = exp(a' - b'/T) (Perry Tables 7-5/7-6/7-7 form),
  Arrhenius conversion, power-law rates, conversion relations.
- `ideal_reactors.py` - batch times (closed forms + numeric), CSTR
  space time (7-78), cascades (7-81), Example 9 ratio, two-stage
  optimum, PFR space times, consecutive A->B->C (7-83) with the
  intermediate maximum.

Known limitation: kinetics (k, order, activation energy) are inputs
from data or literature, never invented; ask the user when missing.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- Concentration ordering C_A0 >= C_A >= 0; conversions in [0, 1).
- CSTR volume >= PFR volume at the same duty (checked, not assumed).
- Cascade performance bracketed between single-tank and PFR limits.
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [chemical-compound-properties](../chemical-compound-properties/SKILL.md) - physical properties for reactor energy balances
- [perry-heat-exchangers](../perry-heat-exchangers/SKILL.md) - reactor thermal management duties
- Future siblings: perry-reactor-thermal (Sec. 7 heat effects), perry-nonideal-reactors (Sec. 7 RTD/dispersion + Sec. 23), perry-biochemical-reactors (Sec. 23)
