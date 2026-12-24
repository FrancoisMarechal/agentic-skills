---
name: |
  perry-gas-absorption
description: |
  Load when the user wants to design, rate or analyze a gas absorber or stripper (packed or plate tower): gas solubility and Henry's law, liquid-to-gas ratio and minimum solvent rate, number of transfer units (Colburn), packed height from HTU data, HETP, number of theoretical plates (Souders-Brown, Colburn, Edmister), VOC air stripping, absorber-stripper systems, or when teaching or studying gas absorption and gas-liquid system design. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 14 with an AGIR workflow, Python modules validated against Perry's worked examples, and a student question bank.
---

# Perry Gas Absorption: absorber and stripper design agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 14 (Gas
Absorption and Gas-Liquid System Design, ed. J. R. Fair)**; every result
cites its Perry equation and page. Scope: physical absorption and stripping
in packed and plate towers, dilute to moderately concentrated systems.
Absorption with chemical reaction (pp. 14-17 to 14-23), heat effects
(pp. 14-12 to 14-14), gas-liquid contacting hardware (packings, plates,
flooding, pp. 14-24 onward), dispersions and phase separation are future
sibling skills; flag them if requested and solve only with explicit user
agreement.

## Execution contract (AGIR)

1. **Analyse** - identify gas and liquid rates, compositions, temperature
   and pressure; the equilibrium data source (Henry's law, vapor pressure,
   or K values, Perry p. 14-5); recovery specification; equipment family
   (packed vs plate, Perry p. 14-6 selection criteria).
2. **Generate** - compute with `scripts/`: solubility (`henry.py`),
   L/G and solvent rate (p. 14-6 rules), transfer units or plates, packed
   height or tray count.
3. **Interpret** - check m G/L < 1 for absorption (or stripping factor
   S = mG/L ~ 1.4 rule, p. 14-6), L/G = 1.2-1.5 x minimum, design at
   60-80% of flooding, and the applicability of the dilute-solution
   equations (design diagram recommended, p. 14-8).
4. **Report** - structured answer with sizes (diameter from flooding,
   height from HTU or HETP), Perry citations per number, and the
   absorber-stripper system implications (solvent regeneration duty,
   p. 14-6).

## Function 1: Explain (theory)

Core content with Perry anchors:

- Henry's law Eqs. (14-1)/(14-2), validity and temperature
  extrapolation cautions, p. 14-5.
- Minimum solvent rate and L/G optimization (1.2-1.5 x minimum, or
  m G/L ~ 0.7), p. 14-6.
- Packed towers: rate expressions Eqs. (14-5) to (14-9), operating curve
  Eqs. (14-10) to (14-13), transfer units Eqs. (14-15) to (14-19),
  Wiegand approximation Eqs. (14-21)/(14-22), Colburn equation Eq. (14-23)
  and chart Fig. 14-5, stripping Eqs. (14-24) to (14-28), HETP Eqs.
  (14-29)/(14-30), pp. 14-8 to 14-10.
- Plate towers: Souders-Brown Eq. (14-31), Colburn Eq. (14-33), N_OG/N
  relation Eq. (14-34), Edmister effective factors Eqs. (14-36) to (14-38),
  stripping Eq. (14-39), pp. 14-11/14-12.

## Function 2: Apply (problem solving)

- Absorber sizing: solubility -> minimum L -> actual L (1.2-1.5x) ->
  N_OG (Colburn) -> height from H_OG (estimate via Eq. 14-19a and Sec. 5
  correlations, or pilot data).
- Stripper rating: N_OL from Eq. (14-28) or the Example 3 log-mean form;
  S = mG/L ~ 1.4 rule for physical desorption.
- Plate towers: theoretical plates from Eq. (14-33), convert to actual
  plates with tray efficiency (Perry p. 14-12).
- Concentrated gases: Edmister effective factors.

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring carrying
the Perry equation number and page. Tests validated against Perry's Example 1
(H2 solubility: x = 3.86e-6, 0.43 ppmw) and Example 3 (TCE air stripping:
N_OL = 3.75 -> 1.51 ppb).

- `henry.py` - Eqs. (14-1)/(14-2), ppm conversions, equilibrium slope
  m = H/P.
- `packed_tower.py` - operating line (14-13), absorption factor, Colburn
  N_OG (14-23), Wiegand form (14-22), stripping N_OL (14-28) and its
  Example-3 inversion, H_OG combination (14-19a), HETP (14-29).
- `plate_tower.py` - Souders-Brown (14-31)/(14-32), Colburn plates
  (14-33), N_OG/N (14-34), stripping (14-39), Edmister (14-36)-(14-38).

Known limitation: Henry coefficients and HTU/HETP data are inputs, not
bundled (Sec. 2/Sec. 5 of Perry and pilot data); ask the user or use
chemical-compound-properties; never fabricate them.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- m G/L < 1 for absorption, S = mG/L > 1 (target ~1.4) for stripping;
  reject infeasible specifications with the reason.
- L/G within 1.2-1.5 x the minimum (or justify).
- Dilute-solution equations only when the design diagram (Fig. 14-2
  style) supports them; otherwise recommend the rigorous route.
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [chemical-compound-properties](../chemical-compound-properties/SKILL.md) - Henry constants, solubilities at Analyse
- [perry-distillation](../perry-distillation/SKILL.md) - solvent regeneration by stripping/distillation; Kremser cross-reference
- Future siblings: perry-absorption-reaction (Sec. 14 chemical reaction subsection), perry-gas-liquid-contacting (Sec. 14 hardware subsections)
