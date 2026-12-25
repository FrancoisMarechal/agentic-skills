---
name: |
  perry-leaching
description: |
  Load when the user wants to design, rate or analyze a leaching or solid-liquid extraction process (countercurrent washing batteries, percolation or dispersed-solids extractors): underflow and overflow stream balances, constant-underflow ideal stage calculations, the modified McCabe-Thiele method, stage counts from Perry Eq. 18-42, solvent-to-underflow ratio effects, recovery of soluble material from solids, or when teaching or studying leaching, washing and lixiviation. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 18 leaching subsection with an AGIR workflow, tested Python modules with two independent cross-validated implementations, and a student question bank.
---

# Perry Leaching: solid-liquid extraction stage agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 18
(Leaching, ed. S. A. Miller), pp. 18-55 to 18-59**; every result cites
its Perry page. Scope: countercurrent leaching/washing stage
calculations with constant underflow retention and the practical
(unit-slope) equilibrium. Equipment selection (percolators, dispersed
solids, screw-conveyor, Bollman and Hildebrandt extractors, pp. 18-55
to 18-58), variable underflow and adsorption effects (practical tie
lines, p. 18-59) are explained and routed but not computed; flag them
if requested and solve only with explicit user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the ternary system (inert solids, solute,
   solvent), the feed solution content and composition, the solvent
   rate and purity, and the underflow retention (kg solution per kg
   inert - from experimental solution-retention data, never invented).
2. **Generate** - compute with `scripts/`: terminal stream balances,
   ideal-stage profiles and stage counts (`stages.py`).
3. **Interpret** - check the retention ratio vs overflow (E = O/a):
   more solvent or more stages lower the raffinate; the unit-slope
   equilibrium validity (no adsorption, sufficient contact time,
   Perry p. 18-55/18-59); and stage efficiency (Perry: adjustment by
   efficiency factors from small-scale tests, p. 18-55).
4. **Report** - structured answer with stage compositions, extract
   and raffinate compositions, recovery, Perry citations per number,
   and the first-stage caveat of Eq. (18-42) when the feed solids are
   not premixed to the underflow retention (p. 18-59).

## Function 1: Explain (theory)

Core content with Perry anchors:

- Definition, nomenclature (underflow/marc/pulp, overflow/extract/
  miscella), mechanism, p. 18-55.
- The practical equilibrium: overflow and underflow liquids of the same
  composition - a straight line of slope unity on a y-x diagram,
  p. 18-55.
- Methods of operation and equipment classes (percolation vs dispersed
  solids; Bollman, Hildebrandt, screw-conveyor, tray classifier),
  pp. 18-55..18-58.
- Process and operating conditions: solvent choice, temperature,
  terminal streams, cycle and contact method, p. 18-58.
- Composition diagrams: right-triangular and modified Ponchon-Savarit
  (Fig. 18-81), tie lines and practical tie lines, p. 18-59.
- Algebraic computation (march from a terminal stage) and the
  constant-underflow direct stage count, Eq. (18-42), with the
  first-stage caveat, p. 18-59.

## Function 2: Apply (problem solving)

- Terminal streams by overall balance (flows and total solute).
- Stage-by-stage profile (marching with the unit-slope equilibrium) for
  any number of ideal stages: extract and raffinate compositions,
  recovery.
- Stage count for a target raffinate purity (search over the marching
  model), cross-checked with Eq. (18-42) where valid.
- Effect of solvent rate and retention on the stage requirement.

## Function 3: Program (code and data)

Literate-programming Python module `scripts/stages.py`, docstrings
carrying the Perry page anchors. The leaching subsection has no fully
numerical worked example, so validation is by two independent
implementations cross-validated against each other (the Eq. (18-42)
log form vs the stage-by-stage recursion on the same duty), limit
checks (the a = O case: x_N = x_feed/(N+1)) and balance closure.

- `terminal_streams()` - overall balance (flows, total solute; the
  extract/raffinate split is the stage model's job, not the balance's).
- `stage_by_stage()` - the algebraic computation of p. 18-59 as a
  convergent underflow recursion.
- `stages_equation_18_42()` - the constant-underflow direct count
  (orientation of the printed slope term verified against the
  recursion; degenerate E = 1 case documented).
- `stages_for_raffinate()` - stage-count search for a target purity.

Known limitation: retention data, solubilities and stage efficiencies
are experimental inputs (Perry p. 18-55: small-scale tests are the
norm, and scaling may have to be empirical); never invented.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- Solute balance closes across the battery.
- Raffinate below the feed solute fraction; extract above the
  raffinate; more stages or solvent strictly improve recovery.
- Retention ratio stated with every stage count; E = 1 flagged as the
  degenerate case of the log-form equation.
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-liquid-extraction](../perry-liquid-extraction/SKILL.md) - liquid-liquid counterpart; same cascade mathematics
- [perry-gas-absorption](../perry-gas-absorption/SKILL.md) - countercurrent contacting analogies
- Future siblings: perry-thickeners-sedimentation (Sec. 18), perry-filtration (Sec. 18)
