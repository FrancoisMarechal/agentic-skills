# Teaching question bank: distillation stage calculations (Perry Sec. 13)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** What exactly does the equilibrium-stage concept assume, and why is a
real tray never an equilibrium stage?
*(Perry p. 13-4)* - Perfect vapor-liquid contact and separation, leaving in
equilibrium. Real trays have limited contact time, mixing and entrainment;
the deviation is the (Murphree) stage efficiency (p. 13-34).

**Q2.** Why does a column need *infinite* stages at minimum reflux, and
infinite reflux at minimum stages?
*(Perry p. 13-32)* - At R_min the operating lines touch the equilibrium
curve (pinch): the driving force vanishes at the pinch so the staircase never
passes it. At total reflux there are no products, only the separation
driving force, so the fewest stages suffice (Fenske).

**Q3.** What is the physical meaning of the Underwood theta, and why must it
lie between the relative volatilities of the two keys?
*(Perry pp. 13-35/13-36)* - theta is the common root matching the zones of
constant composition in the two column sections at minimum reflux; it must
separate the keys because each section's equation must bracket the key pair
for the pinch to sit between them.

**Q4.** Why does the FUG method assume constant molar overflow, and when
does this assumption break down?
*(Perry p. 13-36)* - Underwood's derivation requires equal latent rates in
each section. It breaks down with large heat of mixing, wide-boiling feeds
or large sensible-heat effects; R_min can be considerably under-predicted.

**Q5.** Why is the q-line for a saturated-liquid feed vertical and for a
saturated-vapor feed horizontal?
*(Perry p. 13-28)* - q is the fraction of feed appearing as liquid below the
feed stage; for q = 1 all feed joins the liquid, so x is fixed at z_F;
for q = 0 all feed joins the vapor, so y is fixed at z_F.

## Applied numerical (G - Generate level)

**Q6.** A binary (alpha = 2.5) must go from z_F = 0.5 to x_D = 0.95 and
x_B = 0.05. Compute the minimum stages at total reflux.
*(Fenske binary: N_m = ln(19 × 19)/ln 2.5 = 6.9 stages.)*

**Q7.** For the same column, compute the minimum reflux for a bubble-point
feed.
*(Pinch at (0.5, y_eq = 0.714): R_m = (0.95 − 0.714)/(0.714 − 0.5) ≈ 1.10.)*

**Q8.** Using the Kremser method, how many equilibrium stages are needed to
absorb 90% of a component with absorption factor A = 2?
*(Phi_A = 0.1 → solve (2−1)/(2^(N+1)−1) = 0.1 → N ≈ 2.8, so 3 stages.)*

**Q9.** In Perry's Example 1 splitter, why does the method iterate on N_min,
and what closes the iteration?
*(Perry pp. 13-36/13-37)* - N_min assumed for the Fenske distribution feeds
Underwood's R_min and the actual R from the vapor-capacity constraint;
Gilliland back-calculates a corrected N_min from the known stage count N;
iterate until the corrected N_min matches the assumed one (6.0 → 6.95 →
6.85 ≈ 7.0).

## Interpretation (I - Interpret level)

**Q10.** Your FUG design gives R/R_min = 5. What does that tell you about
the column, and what would you recommend?
*(Perry p. 13-32: optimum R is typically near 1.1-1.5 R_min; R = 5 R_min
means too many stages traded for energy; reduce R and accept more stages,
or re-examine the separation specifications.)*

## Common mistakes to diagnose

- Using x_D values at total reflux in Underwood's equation without noting
  the inconsistency (Perry p. 13-37 accepts it for speed but flags it).
- theta solved to fewer than four decimals (Perry p. 13-36: numerical
  difficulty because alpha − theta is small).
- Confusing equilibrium stages with actual trays (apply efficiency,
  p. 13-34).
- Applying the FUG method to strongly nonideal or azeotropic systems
  (perry-enhanced-distillation territory, Perry p. 13-54 onward).
