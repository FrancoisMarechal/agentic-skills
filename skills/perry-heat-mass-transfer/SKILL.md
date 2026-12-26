---
name: perry-heat-mass-transfer
description: GENERIC skill - heat and mass transfer fundamentals from Perry's Chemical Engineers' Handbook 7th ed. Section 5 - conduction (series/parallel resistances, plane wall with heat generation), natural convection (Nusselt equation with the Table 5-1 constants), forced convection (Colburn j factor, Dittus-Boelter, Gnielinski, dimensional air/water/organic equations, annulus j factors), Fick's first law with equimolar and stagnant-film (Stefan) fluxes, and the Reynolds and Chilton-Colburn analogies. Use for any film coefficient, conduction resistance, diffusional flux or j-factor calculation underlying heat exchangers, dryers, absorbers and reactors, with every equation cited to Perry (equation number and page).
---

# perry-heat-mass-transfer

Chemical engineering methods from **Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 5 "Heat and Mass Transfer" (J. G. Knudsen, H. C. Hottel, A. F. Sarofim, P. C. Wankat, K. S. Knaebel)**. This is a **generic** skill: the transport fundamentals that the unit-operation skills (heat exchangers, dryers, absorbers, membranes) rest on.

## Sources
- Perry Sec. 5, pp. 5-8 to 5-79; sub-references printed by Perry: Colburn, Trans. AIChE 29, 174 (1933); Chilton & Colburn, Ind. Eng. Chem. 26, 1183 (1934); Gnielinski (1976); Filonenko (1954); McAdams, Drew & Bays (1940).

## Functions (AGIR workflow)

### 1. Explain theory (ANALYSE)
The film concept and the arbitrary definition of h (Eqs. 5-24 to 5-31, pp. 5-12); the momentum-heat analogy and why the Colburn j factor has "greater utility than other expressions" (p. 5-13); the Nusselt equation for natural convection with Table 5-1; Fick's first law and the distinction between diffusivities (stagnant/creeping media) and empirical mass-transfer coefficients (flow along interfaces, p. 5-42); the Reynolds and Chilton-Colburn analogies and their validity limits (p. 5-79).

### 2. Apply problem-solving (GENERATE)
- `scripts/heat_transfer.py`: series/parallel conduction (Eqs. 5-11 to 5-17), the plate fuel element with heat generation (Example 1), natural convection via Table 5-1 (digitized), Colburn j (5-50c), Dittus-Boelter (5-50a/b), Gnielinski (5-51a/b), dimensional equations (5-54/55a/56), annulus max-velocity position and j factors (5-61/62/63, Example 2).
- `scripts/mass_transfer.py`: Fick's first law, equimolar and Stefan (stagnant-film) fluxes, Reynolds and Chilton-Colburn analogies (Eqs. 5-306 to 5-308).

### 3. Program literate code + data (INTERPRET)
Validated on Perry's printed Examples 1 (fuel element: q' = 2.53e9 J/(m3 s), c2 = 724 C reproduced; the printed c1 exponent 10^9 is inconsistent with Perry's own arithmetic, which gives 1.93e5 K/m - flagged) and 2 (annulus: lambda_m = 4.621e-4 m^2, Re2 = 3.74e4, f2 = 0.0055, j_H2 = 0.00275, f1 = 0.00754, j_H1 = 0.00377, inner wall about 40 percent higher - all reproduced). Correlation ranges are enforced (Dittus-Boelter refuses Re < 10,000, etc.).

### 4. Teach students (REPORT)
`teaching/questions.md`.

## Honesty rules
- Unsteady-state conduction charts (Figs. 5-2 to 5-5), the radiation section (Figs. and Examples 3-9), boiling/condensation charts and the packed-tower H correlations (Fig. 5-30) are NOT digitized; no numbers are invented for them.
- Physical properties are inputs; correlations state their printed validity ranges and raise errors outside them.
