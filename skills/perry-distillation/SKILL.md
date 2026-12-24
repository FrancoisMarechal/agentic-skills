---
name: |
  perry-distillation
description: |
  Load when the user wants to design, rate or analyze a distillation column (binary or multicomponent): minimum stages and minimum reflux (Fenske, Underwood, Gilliland FUG shortcut), McCabe-Thiele binary stage construction, q-line and feed condition, Kremser group method for absorbers and strippers, product distributions at total reflux, or when teaching or studying distillation-stage calculations. Methods, equations and data follow Perry's Chemical Engineers' Handbook Sec. 13 with an AGIR workflow, executable Python modules validated against Perry's own worked examples, and a student question bank.
---

# Perry Distillation: stage calculation agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 13
(Distillation, ed. J. D. Seader)**; every result cites its Perry equation,
table or page. Scope: equilibrium-stage calculations for continuous
distillation (FUG shortcut, McCabe-Thiele binary) and simple
absorption/stripping cascades (Kremser). Rigorous methods (Thiele-Geddes,
BP/SR/SC, inside-out, rate-based), enhanced distillation (azeotropic,
extractive, residue curve maps) and batch distillation are covered by the
same Perry section but are future sibling skills; flag them if requested
and solve only with explicit user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the separation: binary or multicomponent, feed
   composition and thermal condition (q), key components (LK/HK), product
   specifications, pressure. Relative volatilities or K-values must come from
   data or the user (DePriester charts, Perry Figs. 13-6 to 13-14b); never
   invent them.
2. **Generate** - select the method and compute with `scripts/`: FUG for
   multicomponent design/rating, McCabe-Thiele numerically for binaries,
   Kremser for absorber/stripper estimates.
3. **Interpret** - check plausibility: N between N_min and a large multiple,
   R/R_min in the economic 1.1-1.5 region (Perry p. 13-32), distribution
   closes on the mass balance, FUG validity (nearly ideal mixtures, Perry
   p. 13-36: Underwood assumes constant molar overflow and may under-predict
   R_min).
4. **Report** - structured answer with stage counts (equilibrium vs actual
   via efficiency, Perry p. 13-34/13-52), Perry citations per number, and
   recommended next step (rigorous simulation, tray sizing via
   perry-heat-exchangers condenser/reboiler duties).

## Function 1: Explain (theory)

Core content with Perry anchors:

- Equilibrium-stage concept and complex columns, pp. 13-4/13-5.
- K-values and relative volatility: graphical and analytical correlations,
  pp. 13-10 to 13-21.
- Binary McCabe-Thiele: operating lines p. 13-27, q-line p. 13-28, stage
  construction pp. 13-29 to 13-32, minimum stages and minimum reflux p.
  13-32, optimum reflux p. 13-32, stage efficiency p. 13-34.
- FUG shortcut: Fenske Eqs. (13-31)/(13-32) p. 13-35, effective alpha Eqs.
  (13-35)/(13-36), Underwood Eqs. (13-37)/(13-38) pp. 13-35/13-36, Gilliland
  correlation and the Molokanov fit Eq. (13-30) p. 13-35, the complete
  worked Example 1 pp. 13-36/13-37.
- Kremser group method Eqs. (13-39) to (13-43) pp. 13-37/13-38.

## Function 2: Apply (problem solving)

- Design: key splits -> N_min (Fenske) -> R_min (Underwood) -> N at chosen R
  or R at chosen N (Gilliland), with the Fenske distribution of all
  components (Perry's 0.4N-0.6N rule for sizing estimates, p. 13-35).
- Rating: given N, V constraint and key split, iterate to self-consistency
  exactly as Perry Example 1 (`fug.fug_rating`).
- Binary columns: `mccabe_thiele.count_stages`, `min_reflux_binary`,
  `min_stages_binary`.
- Absorbers/strippers: `kremser.stage_out`, `stages_for_recovery`.

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring carrying
formula, Perry equation number, page and validity range. Tests validated
against Perry's Example 1 numbers (theta = 1.3647, R_m = 0.9426, N_m
iteration 6.0 -> 6.95 -> 6.85, D = 49.8) and Kremser units checks.

- `fenske.py` - Eqs. (13-31) to (13-36): N_min, distribution, effective alpha.
- `underwood.py` - Eqs. (13-37)/(13-38): theta by bisection (four-decimal
  precision per Perry p. 13-36), R_min; accepts any molar basis (normalized).
- `gilliland.py` - Eq. (13-30) (Molokanov fit of Fig. 13-41), both directions.
- `fug.py` - design and rating drivers following Perry Example 1's iteration.
- `mccabe_thiele.py` - numerical staircase for binaries (any y-x curve),
  q-line, min stages/reflux.
- `kremser.py` - Eqs. (13-39) to (13-43).

Known limitation: K-values/relative volatilities are inputs, not bundled
data (DePriester nomographs are figures). Ask the user or use
chemical-compound-properties; never fabricate them.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- Component mass balance closes (sum x_D = sum x_B = 1).
- N > N_min, R > R_min, and the Gilliland N is finite.
- R/R_m within or justified against the 1.1-1.5 economic band (p. 13-32).
- Distribution sensible: components lighter than the LK nearly all in D,
  heavier than the HK nearly all in B (else flag distributed non-keys,
  Henley & Seader cases, p. 13-36).
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [chemical-compound-properties](../chemical-compound-properties/SKILL.md) - K-values, relative volatilities, VLE data at Analyse
- [perry-heat-exchangers](../perry-heat-exchangers/SKILL.md) - condenser/reboiler duties and column heat balance
- Future siblings: perry-gas-absorption (Sec. 14, Kremser extension), perry-enhanced-distillation (Sec. 13 enhanced subsections)
