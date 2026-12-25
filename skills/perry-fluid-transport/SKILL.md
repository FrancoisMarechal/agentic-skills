---
name: |
  perry-fluid-transport
description: |
  Load when the user wants to specify, size or check a pump or compressor: total dynamic head, suction and discharge heads, pump power and efficiency, available NPSH and cavitation checking, NPSH corrections for hydrocarbons and hot water, centrifugal pump selection logic, or adiabatic/polytropic gas compression (head, power, discharge temperature). Also for teaching or studying the pumping of liquids and gases. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 10 with an AGIR workflow, Python modules validated against Perry's worked example, and a student question bank.
---

# Perry Fluid Transport: pump and compressor specification agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 10
(Transport and Storage of Fluids, ed. M. P. Boyce)**; every result cites
its Perry equation and page. Scope: pump performance terminology and
calculations (heads, power, efficiency, NPSH, cavitation) and the theory
of gas compression (polytropic/adiabatic head, power, discharge
temperature). Flow measurement (head meters, orifice/venturi, pp. 10-11
to 10-20), pipe-line hydraulics, ejectors, seals and the piping codes are
future sibling skills; pipe friction itself is in Perry Sec. 6; flag
those if requested and solve only with explicit user agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the liquid (density, vapor pressure, viscosity,
   solids), the capacity, the static heads, the friction heads (from
   Sec. 6 pipe calculations), and the vapor-pressure conditions at
   temperature. For gases: inlet T, p, molecular weight, k, pressure
   ratio.
2. **Generate** - compute with `scripts/`: total dynamic head, power,
   efficiency, NPSH_A, and NPSH corrections; or adiabatic compression
   head, power and discharge temperature.
3. **Interpret** - check NPSH_A >= NPSH_R (Perry p. 10-23: cavitation
   causes metal removal, vibration, loss of efficiency), the pump
   operating range (capacity vs head, Fig. 10-26), and for compressors
   the polytropic vs adiabatic basis (Perry p. 10-37: most machines
   approach the adiabatic path).
4. **Report** - structured answer with heads, powers, efficiencies and
   NPSH margins, Perry citations per number, and selection advice
   (pump type range of operation, materials, Perry p. 10-23/10-24).

## Function 1: Explain (theory)

Core content with Perry anchors:

- Head terminology and gauge corrections, Eqs. (10-41) to (10-44),
  p. 10-22; velocity relation Q = A v, Eq. (10-45).
- Pump power output Eqs. (10-49) to (10-52) and efficiency Eq. (10-53),
  p. 10-23.
- Cavitation and NPSH: (NPSH)_A from Eq. (10-54) (design) or Eq. (10-55)
  (existing installation), p. 10-23; hydrocarbon/hot-water corrections
  with the one-half rule of the Hydraulic Institute chart (Fig. 10-25),
  Perry Example 1 (propane at 55 F, 16 ft -> 8 ft), p. 10-23.
- Pump selection: range of operation, materials, solids, pp. 10-23/10-24;
  pump-problem diagnostics table (Table 10-11, p. 10-38) for
  troubleshooting.
- Compression theory: polytropic p V^n, Eqs. (10-59)/(10-60); perfect-gas
  relations Eqs. (10-61) to (10-63); adiabatic head Eq. (10-64a); power
  Eqs. (10-65a)/(10-66a); discharge temperature Eq. (10-67),
  pp. 10-37 to 10-39.

## Function 2: Apply (problem solving)

- Pump duty: static + friction heads -> total dynamic head -> power
  output -> brake power with an assumed efficiency (state it as an
  assumption); NPSH_A from the suction geometry and comparison with the
  vendor NPSH_R.
- Hydrocarbon/hot-water NPSH correction per the Fig. 10-25 rules when the
  chart reduction is known (user or vendor data).
- Compressor duty: adiabatic head and power from T1, p1, p2, k, MW; or
  power directly from inlet volume flow; discharge temperature for
  intercooling decisions.

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/`, each docstring carrying
the Perry equation number and page. Tests validated against Perry Example
1 (propane NPSH correction) and units checks of all power/head equations.

- `pumps.py` - heads Eqs. (10-41) to (10-44), velocity (10-45), power
  (10-49)/(10-51), efficiency (10-53), NPSH (10-54) with cavitation
  guard, hydrocarbon correction rules (Fig. 10-25, Example 1).
- `compression.py` - gas constant, adiabatic head (10-64a), power
  (10-65a)/(10-66a), discharge temperature (10-67), polytropic exponent
  recovery from measured T2.

Known limitation: pump curves and the Fig. 10-25 NPSH-reduction chart are
vendor/HI data, not digitized: ask the user or the vendor; never invent
NPSH_R or chart reductions.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- NPSH_A > 0 (else cavitation is certain) and NPSH_A >= NPSH_R with the
  margin stated.
- Total dynamic head positive; power output < brake power (efficiency in
  (0, 1]).
- k > 1 and pressure ratio > 1 for compression; discharge temperature
  physically consistent with Eq. (10-67).
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-heat-exchangers](../perry-heat-exchangers/SKILL.md) - pump/compressor duties in heat-exchanger circuits
- Future siblings: perry-flow-measurement (Sec. 10 meters), perry-ejectors-vacuum (Sec. 10 ejector subsection), perry-piping-systems (Sec. 10 piping subsections)
