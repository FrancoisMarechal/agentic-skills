---
name: |
  perry-drying
description: |
  Load when the user wants to compute moist-air properties (humidity, wet-bulb, adiabatic-saturation temperature, dew point, humid heat, enthalpy), design or rate a solids dryer (constant-rate and falling-rate periods, critical and equilibrium moisture contents, drying times for diffusion or capillary-controlled materials), size drying air flows and heat duties, or when teaching or studying psychrometry and solids drying. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 12 with an AGIR workflow, Python modules validated against Perry's worked examples, a digitized critical-moisture table, and a student question bank.
---

# Perry Drying: psychrometry and solids-drying agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 12
(Psychrometry, Evaporative Cooling, and Solids Drying, eds. C. G. Moyers
and G. W. Baldwin)**; every result cites its Perry equation and page.
Scope: moist-air psychrometry and the drying-kinetics fundamentals
(constant-rate and falling-rate periods). Evaporative cooling / cooling
towers (pp. 12-14 to 12-23), dryer equipment selection and sizing
(pp. 12-36 onward), and solvent-vapor systems (p. 12-29) are future
sibling skills; flag them if requested and solve only with explicit user
agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the gas state (dry-bulb, wet-bulb, humidity, or
   RH; two independent properties fix the state, p. 12-3), the solid
   (moisture contents on dry basis, critical moisture from data/
   `data/critical_moisture_contents.json`, equilibrium moisture), and the
   drying mode (cross or through circulation, direct or indirect).
2. **Generate** - compute the air state with `psychrometry.py`, then
   drying rates and times with `drying.py`.
3. **Interpret** - check that the wet-bulb temperature is below the
   dry-bulb, W_e < W < W_c ordering, constant-rate surface at t_w for
   purely convective heat (p. 12-32), and the classification of the
   material between diffusion (Eq. 12-34) and capillary (Eq. 12-36)
   behavior per Perry Table 12-6.
4. **Report** - structured answer with drying times per period, air flow
   and heat duty if requested, Perry citations per number, and
   recommendations (drying tests beat estimation, p. 12-33: critical
   moisture values are approximate and history-dependent).

## Function 1: Explain (theory)

Core content with Perry anchors:

- Terminology: absolute and percentage humidity, RH, dew point, humid
  heat, humid volume, p. 12-3.
- Wet-bulb equation Eq. (12-1b); adiabatic-saturation line Eq. (12-2);
  psychrometric ratio ~ 1 for air-water (t_w ~ t_as, p. 12-4);
  Chilton-Colburn analogy Eq. (12-3) and Bedingfield-Drew Eq. (12-4) for
  other systems; Examples 1-8 chart usage, pp. 12-4 to 12-13.
- Drying periods (Fig. 12-41): warm-up, constant rate (saturated surface
  at the wet-bulb temperature for convective drying), first and second
  falling-rate periods, pp. 12-31/12-32.
- Constant-rate rate equations Eqs. (12-25) to (12-27), p. 12-32.
- Falling rate: liquid diffusion Eqs. (12-30) to (12-34), capillary
  theory Eqs. (12-35)/(12-36), material classification Table 12-6,
  p. 12-33.
- Critical and equilibrium moisture contents, Table 12-7, p. 12-34.

## Function 2: Apply (problem solving)

- Moist-air state: any two of (t, t_w, H, RH, dew point) -> full state;
  heating, evaporative cooling and dehumidification paths per Perry
  Examples 3-5.
- Dryer sizing: constant-rate time to the critical moisture, then
  falling-rate time by diffusion or capillary equation; total time from
  `drying.total_drying_time`.
- Air duty: water removed -> air flow from Delta-H (psychrometric chart
  logic, Perry pp. 12-4 to 12-12).

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring carrying
the Perry equation number and page. Tests validated against Perry Example 1
(85/72 F: H = 0.0140, t_as = 72.1 F) and Example 2 (80/67 F: H = 0.011,
RH 51%, dew point 60.3 F).

- `psychrometry.py` - humidities (p. 12-3), wet-bulb Eq. (12-1b) with
  Bedingfield-Drew h/k' Eq. (12-4), adiabatic saturation Eq. (12-2), dew
  point, humid heat/volume, enthalpy. Water vapor pressure uses the
  Magnus/AL-B correlation, documented as a ~0.5% approximation of Perry
  Table 12-1 (Perry's chart data are not digitized).
- `drying.py` - constant-rate Eqs. (12-25)/(12-26), falling-rate
  diffusion Eq. (12-34) and capillary Eq. (12-36), total drying time.
- `data/critical_moisture_contents.json` - Perry Table 12-7 digitized
  (46 materials, dry-basis %, with thicknesses).

Data integrity rule: never invent critical or equilibrium moisture
contents; use the table, the user's data, or a recommendation to run
drying tests (p. 12-33).

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- t_w < t, and for air-water t_as ~ t_w (psychrometric ratio ~ 1).
- Moisture ordering W_e < W < W_c < W_1 with all on dry basis.
- Constant-rate period exists only if W_1 > W_c.
- Material classified per Table 12-6 before choosing Eq. (12-34) vs
  Eq. (12-36).
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-heat-exchangers](../perry-heat-exchangers/SKILL.md) - air heaters and heat duties
- [perry-gas-absorption](../perry-gas-absorption/SKILL.md) - gas-liquid mass transfer fundamentals
- Future siblings: perry-cooling-towers (Sec. 12 evaporative cooling), perry-dryer-selection (Sec. 12 equipment subsections)
