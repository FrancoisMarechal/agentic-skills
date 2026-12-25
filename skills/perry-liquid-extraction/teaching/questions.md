# Teaching question bank: liquid-liquid extraction (Perry Sec. 15)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why do liquid-liquid extraction calculations use Bancroft
(solute-free) coordinates instead of weight fractions?
*(Perry pp. 15-17/15-18)* - On a solute-free basis the carrier flows F'
and S' are constant through the extractor, so the operating line is
straight and Kremser-type equations apply - the same logic as constant
molar overflow in distillation.

**Q2.** What is the extraction factor, and what happens when it falls
below 1?
*(Perry Eq. 15-16, p. 15-18)* - E = m S'/F' is the ratio of the
equilibrium-line slope to the operating-line slope. E <= 1 means the
solvent ratio is below the minimum: the target raffinate is unreachable
at any number of stages (pinch at the solvent end).

**Q3.** Why is crosscurrent extraction excellent in the lab but
unattractive commercially?
*(Perry p. 15-16)* - Each stage uses fresh solvent: high solvent usage
and dilute combined extract. It is ideal for generating equilibrium
data and testing how low the raffinate can go.

**Q4.** Why does Perry recommend the geometric mean of the
equilibrium-line slopes when the Hand correlation is curved?
*(Perry p. 15-18, Treybal)* - A single Kremser equation assumes constant
m; the geometric mean of the feed-stage slope m_1 and raffinate-stage
slope m_r gives the best single representative slope over the range.

**Q5.** What solvent properties does Perry list as desirable, and which
one usually dominates the operating cost?
*(Perry pp. 15-9/15-16)* - High partition ratio and selectivity,
recoverability (easy separation from the solute), density difference,
interfacial tension, low toxicity - and recoverability usually dominates
because the solvent-recovery distillation column costs more to run than
the extractor itself (p. 15-16).

## Applied numerical (G - Generate level)

**Q6.** A feed of 100 kg/h with 20 wt% acetic acid in water extracts
with 200 kg/h MIBK to 1 wt% in the raffinate. Convert everything to
Bancroft coordinates.
*(Perry Example 3, p. 15-18: F' = 80, S' = 199.8, X_f = 0.25, X_r =
0.0101, Y_s = 0.001 kg/kg.)*

**Q7.** Compute the final extract composition on a solute-free basis.
*(Eq. 15-13: Y_e = (80 x 0.25 + 199.8 x 0.001 - 80 x 0.01)/199.8 =
0.097 kg acetic acid/kg MIBK.)*

**Q8.** With the Hand correlation Y = 0.930 X^1.10, find the stage-1
equilibrium raffinate and the two slopes.
*(X_1 = (0.097/0.930)^(1/1.10) = 0.128; m_1 = 0.930 x 1.10 x
0.128^0.10 = 0.833; m_r = K' = 0.656.)*

**Q9.** Compute the extraction factor and the number of theoretical
stages.
*(E = sqrt(0.833 x 0.656) x 199.8/80 = 1.85; Eq. 15-14: N = 4.3 stages -
consistent with the ~4+ of Perry's graphical Example 2.)*

## Interpretation (I - Interpret level)

**Q10.** Your shortcut gives 4.3 stages but the plant extractor achieves
at most 5 theoretical stages with poor turndown. What are the options?
*(Perry p. 15-16)* - Increase the solvent ratio (trades solvent-recovery
cost), choose a better solvent (higher K'), add extraction stages with
different equipment (packed or mechanically agitated towers reach more
stages), or relax the raffinate specification.

## Common mistakes to diagnose

- Mixing weight fractions with Bancroft ratios in the same balance.
- Applying the shortcut to partially miscible systems (cases B/C)
  without the pseudo-concentration corrections (Perry p. 15-18).
- Forgetting that the entering solvent Y_s shifts the Kremser driving
  force (Eqs. 15-14/15-17 use Y_s/m, not zero).
- Assuming K is constant when the Hand correlation is curved: use the
  geometric-mean slope.
