---
name: |
  perry-liquid-extraction
description: |
  Load when the user wants to design, rate or analyze a liquid-liquid extraction process: distribution coefficients and partition ratios, Bancroft coordinates, Hand equilibrium correlations, single-stage, crosscurrent and countercurrent theoretical-stage calculations, Kremser shortcut equations, extraction factor, solvent-to-feed ratio and minimum solvent, or when teaching or studying liquid-liquid extraction. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 15 with an AGIR workflow, Python modules validated against Perry's worked examples, and a student question bank.
---

# Perry Liquid Extraction: stage calculation agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 15
(Liquid-Liquid Extraction Operations and Equipment, eds. L. A. Robbins
and R. W. Cusack)**; every result cites its Perry equation and page.
Scope: thermodynamic basis of LLE and stage calculations (single stage,
crosscurrent, countercurrent Kremser shortcut). The right-triangular
graphical method (Ponchon-Savarit type), fractionation stages,
mass-transfer-unit calculations, and extractor equipment (mixer-settlers,
packed and mechanically agitated towers, centrifugal extractors) are
future sibling skills; flag them if requested and solve only with
explicit user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the ternary system, equilibrium data source
   (tie lines, distribution coefficients, Hand correlation), solvent and
   feed rates on a solute-free basis (Bancroft coordinates), the target
   raffinate purity, and the solvent case (A immiscible, B/C partially
   miscible, Perry p. 15-17).
2. **Generate** - compute with `scripts/`: distribution ratios
   (`equilibrium.py`), stage counts and compositions (`stages.py`).
3. **Interpret** - check the extraction factor E > 1 (else the
   specification is infeasible at that solvent ratio), the economic
   solvent-to-feed compromise (Perry p. 15-16: solvent recovery cost
   usually dominates), stage count within equipment reality (1 to 8
   theoretical stages for common extractors, up to 10-12, p. 15-16),
   and the geometric-mean slope for curved equilibrium lines (p. 15-18).
4. **Report** - structured answer with stage counts, solvent rates,
   raffinate and extract compositions, Perry citations per number, and
   the solvent-recovery implication.

## Function 1: Explain (theory)

Core content with Perry anchors:

- Definitions: extract, raffinate, theoretical stage, p. 15-5.
- Phase equilibria: distribution coefficients K = y/x and K' = Y/X
  (Bancroft coordinates), Eqs. (15-2)/(15-3), p. 15-6; ternary diagrams
  and tie lines, pp. 15-6 to 15-9; Hand-type log-log correlations
  (Fig. 15-9, Table 15-3), p. 15-9.
- Solvent selection properties: selectivity, recoverability, density,
  interfacial tension, toxicity (pp. 15-9/15-16).
- Single stage, Eq. (15-8), p. 15-16; crosscurrent stages, Eq. (15-9),
  p. 15-16 (and why crosscurrent is uneconomic at scale).
- Countercurrent: operating lines Eqs. (15-11) to (15-13), Kremser
  equations Eqs. (15-14)/(15-15), extraction factor Eq. (15-16),
  raffinate equations Eqs. (15-17)/(15-18), geometric-mean slope,
  pp. 15-17/15-18; the right-triangular method and Example 2
  (4+ stages, acetic acid water/MIBK), p. 15-17.

## Function 2: Apply (problem solving)

- Convert to Bancroft coordinates (solute-free basis) and compute the
  extract composition from the overall balance, Eq. (15-13).
- Stage count: Kremser Eq. (15-14) with the extraction factor; raffinate
  from a known stage count, Eq. (15-17).
- Crosscurrent feasibility checks for lab-scale washing, Eq. (15-9).
- Mix point for the right-triangular method, Eq. (15-10).

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring
carrying the Perry equation number and page. Tests reproduce Perry's
Example 3 chain end to end: Bancroft conversion -> Y_e = 0.097 ->
Hand inversion X_1 = 0.128 -> m_1 = 0.833 -> geometric mean 0.739 ->
E = 1.85 -> N = 4.3 stages (pp. 15-17/15-18).

- `equilibrium.py` - K and K' ratios, Bancroft conversions, Hand
  correlation and its inversion, equilibrium-line slope, geometric mean.
- `stages.py` - mix point (15-10), single-stage K (15-8), crosscurrent
  (15-9), operating line (15-13), extraction factor (15-16), Kremser
  stage count (15-14)/(15-15), raffinate from stages (15-17)/(15-18),
  with infeasibility guards.

Known limitation: equilibrium data (tie lines, distribution ratios, Hand
coefficients) are inputs from Perry Sec. 15 tables, literature or lab
data; never invented. Ask the user when missing.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- Bancroft coordinates on solute-free basis throughout.
- E > 1 for a feasible countercurrent specification; guard violations.
- Stage count within the 1-8 (up to 12) equipment reality band.
- Extract composition from the overall balance, cross-checked.
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-distillation](../perry-distillation/SKILL.md) - solvent recovery by distillation; Kremser cross-reference
- [perry-gas-absorption](../perry-gas-absorption/SKILL.md) - parallel countercurrent-contact mathematics
- Future siblings: perry-extraction-equipment (Sec. 15 equipment subsections), perry-lle-diagrams (right-triangular method)
