---
name: |
  perry-membranes
description: |
  Load when the user wants to design, rate or analyze membrane separations: reverse osmosis, nanofiltration, ultrafiltration, microfiltration, gas separation membranes; solution-diffusion flux and permeance, separation factor, rejection and retention, flux unit conversions (gfd, lmh, um/s), concentration polarization and wall concentrations, Leveque mass-transfer coefficients, gel-limited flux, osmotic pressure, or when teaching or studying membrane separation processes. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 22 membrane subsection with an AGIR workflow, tested Python modules, and a student question bank.
---

# Perry Membranes: transport and polarization agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 22
(Membrane Separation Processes, ed. W. Eykamp), pp. 22-37 to 22-60**;
every result cites its Perry equation and page. Scope: transport
fundamentals (solution-diffusion, rejection, separation factor),
concentration polarization and gel-limited flux, osmotic pressure for
RO/NF. Electrodialysis, pervaporation, gas-separation process design,
module selection, fouling management and economics (pp. 22-42..22-48,
22-61 onward) are explained and routed but not computed; flag them if
requested and solve only with explicit user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the membrane operation (RO/NF/UF/MF/gas),
   the membrane performance data (permeance, MWCO, rejection - from
   vendor data or measurement, never invented), feed composition,
   osmotic pressure when relevant, and the operating mode (cross flow).
2. **Generate** - compute with `scripts/`: flux and rejection
   (`transport.py`), polarization, mass transfer and gel flux
   (`polarization.py`).
3. **Interpret** - check the polarization ratio J/k (Perry p. 22-53:
   keep near 1 for characterization), the pressure-independent UF
   regime (flux governed by Eq. 22-86/22-89, not pressure), osmotic
   pressure vs applied pressure for RO (Perry p. 22-50 anchor: 0.5 N
   in -> Pi ~ 2.5 MPa; ~5 MPa at 50% conversion), and fouling/time
   dependence (p. 22-40).
4. **Report** - structured answer with fluxes, rejections, wall
   concentrations and margins, Perry citations per number, and the
   operating-curve position (pressure-limited vs mass-transfer-
   limited).

## Function 1: Explain (theory)

Core content with Perry anchors:

- Background, transport mechanisms (Fig. 22-48: viscous, Knudsen,
  ultramicroporous, solution-diffusion), pp. 22-37 to 22-39.
- Solution-diffusion Eq. (22-62), permeability P = S D_bar, thin-skin
  rationale, p. 22-39.
- Separation factor Eq. (22-63), rejection Eq. (22-64) with the
  bulk-feed convention, pp. 22-39.
- Flux unit conversions, Table 22-15, p. 22-39.
- Fouling vs compaction, p. 22-40; membrane and module types,
  pp. 22-40..22-42.
- RO/NF: osmotic pressure design rule and polarization caution,
  p. 22-50.
- UF: operating curve, film model derivation and Eq. (22-91),
  turbulent flux Eq. (22-86), laminar Leveque Eqs. (22-87)..(22-89),
  p. 22-54.

## Function 2: Apply (problem solving)

- Convert vendor flux data between gfd, lmh and um/s (Table 22-15).
- Compute solution-diffusion flux from permeance and partial pressures
  (gas membranes) or check rejection/separation-factor consistency.
- Polarization: wall concentration at a given J/k; the inverse,
  gel-limited flux at a known wall/gel concentration with a Leveque k
  for the channel geometry.
- RO/NF: osmotic pressure by van't Hoff with the Perry 0.5-N anchor
  check, net driving pressure margin.

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring
carrying the Perry equation number and page. The membrane subsection
has no numerical worked example; validation is by exact table factors
(Table 22-15), limit checks (J/k -> 0 and the e-fold at J/k = 1),
Leveque scaling laws and Perry's stated osmotic anchor (0.5 N ->
2.5 MPa, reproduced by van't Hoff within 2%).

- `transport.py` - Eq. (22-62), permeability/permeance, Eq. (22-63),
  Eq. (22-64), Table 22-15 conversions.
- `polarization.py` - Eq. (22-91) and its inversion, J/k ratio,
  van't Hoff osmotic pressure, Leveque k (Eq. 22-88), gel flux.

Known limitation: membrane permeances, rejections and MWCO are vendor/
measured data; never invented. Diffusivities and viscosities for
a-priori k are usually unknown (Perry p. 22-54: interpolate from
operating curves instead).

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- Rejection in [0, 1); separation factor > 1 by convention.
- J/k stated with the polarization result; characterization needs J/k
  near 1 (Perry p. 22-53).
- RO net pressure exceeds the concentrate osmotic pressure with margin.
- Every number carries its Perry citation; fouling/time dependence
  flagged when projecting output.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-gas-absorption](../perry-gas-absorption/SKILL.md) - alternative separation routes
- [perry-liquid-extraction](../perry-liquid-extraction/SKILL.md) - liquid separations comparison
- Future siblings: perry-electrodialysis, perry-gas-membranes, perry-pervaporation (Sec. 22 subsections)
