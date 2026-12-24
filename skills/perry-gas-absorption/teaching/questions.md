# Teaching question bank: gas absorption and stripping (Perry Sec. 14)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why is the minimum solvent rate determined at the *bottom* of an
absorber, and what assumption defines it?
*(Perry p. 14-5/14-6)* - At the bottom the gas is richest; the minimum
liquid is the rate that leaves the tower in equilibrium with the entering
gas (saturation at the rich end, "infinite height" condition).

**Q2.** Why does Perry recommend L/G = 1.2 to 1.5 times the minimum rather
than the minimum itself?
*(Perry p. 14-6)* - The minimum implies an infinitely tall tower (pinch at
the rich end); economics trade solvent circulation against tower height.
Too far below minimum wetting of packing also becomes a problem.

**Q3.** Why, in dilute physical absorption, does a high-solubility gas
(m small) need fewer transfer units than a low-solubility gas at the same
recovery?
*(Perry pp. 14-8/14-9)* - High solubility gives large y - y* driving forces
all along the tower; N_OG = integral of dy/(y - y*).

**Q4.** What is the physical difference between N_OG and N (theoretical
plates), and when is their ratio exactly ln(A)/(1 - 1/A)?
*(Perry Eq. 14-34, p. 14-11)* - Transfer units integrate a continuous
driving force; plates count discrete equilibrium contacts. The relation
holds for straight operating and equilibrium lines (dilute, isothermal).

**Q5.** In Example 3 (TCE stripping), why does the entire mass-transfer
resistance reside in the liquid phase?
*(Perry p. 14-10)* - TCE is sparingly soluble in water (H = 417 atm), so
the equilibrium back-pressure is tiny and the gas is essentially at
equilibrium at the interface: H_OL = H_L and N_OL = N_L.

## Applied numerical (G - Generate level)

**Q6.** Hydrogen at 26.7 kPa partial pressure over water at 20 C
(H = 6.92e6 kPa): compute the dissolved concentration in ppm by weight.
*(Perry Example 1: x = 3.86e-6 -> 0.43 ppmw.)*

**Q7.** A packed absorber must reduce solute from y1 = 0.05 to y2 = 0.005
with pure solvent, m = 20, and mG/L = 0.5. Compute N_OG and the height if
H_OG = 0.6 m.
*(Eq. 14-23: N_OG = 2 ln(0.5*10 + 0.5) = 2 ln 5.5 = 3.35; height = 2.0 m.)*

**Q8.** For the TCE stripper of Example 3 (38 ppmw in, 3 m of packing,
H_OL = 0.8 m), what is the outlet concentration?
*(N_OL = 3.75; solving (38 - c)/ln(38/c) = 3.75 gives ~1.5e-3 ppm =
1.5 ppb.)*

**Q9.** How many theoretical plates are needed in Example 4-style steam
stripping for 99% removal with a stripping factor S = 1.4?
*(Eq. 14-39 inverted: N = ln[(1 - 1/S)*1/0.01 + 1/S]/ln S; with S = 1.4,
N ~ 11-12 plates.)*

## Interpretation (I - Interpret level)

**Q10.** Your dilute-design absorber shows a pinch at the rich end on the
design diagram. What does that tell you, and what are your options?
*(Perry pp. 14-8/14-9)* - The operating line touches the equilibrium
curve: either L/G is too close to minimum (increase L), heat of absorption
bent the equilibrium curve (add cooling, intermediate heat exchange,
p. 14-6), or the specification is infeasible at these conditions
(change T or P).

## Common mistakes to diagnose

- Using Henry's H at the wrong temperature or extrapolating nonlinearly
  (Perry p. 14-5 warns strongly).
- Confusing the two Henry forms (per mole fraction vs per kmol/m3).
- Applying dilute Colburn equations to rich gases without checking the
  design diagram (Perry p. 14-9 advises the lean/rich section split).
- Forgetting that m may change with temperature through the tower when
  absorption heat is significant (p. 14-6, m1 and m2 checks).
