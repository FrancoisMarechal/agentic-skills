---
name: |
  perry-centrifuges
description: |
  Load when the user wants to design, rate or analyze centrifugal separation: G-levels from bowl speed and diameter, Stokes settling velocity in centrifugal fields, Ekman layers and viscosity effects, cake yield stress from spin-tube rod tests, transient batch centrifugation theory (slurry and cake interface trajectories, completion time of sedimentation), sedimenting versus filtering centrifuges, machine selection by G-level and duty, or when teaching or studying centrifugation. Methods and equations follow Perry's Chemical Engineers' Handbook Sec. 18 centrifuge subsection with an AGIR workflow, Python modules validated on Perry's worked example, and a student question bank.
---

# Perry Centrifuges: G-level and transient sedimentation agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 18
(Centrifuges, ed. W. Leung), pp. 18-106 to 18-112**; every result
cites its Perry equation and page. Scope: acceleration and G-levels,
Stokes settling in centrifugal fields, Ekman/Coriolis effects, the
transient batch-sedimentation theory with its interface equations, and
spin-tube cake testing. The sigma concept for continuous sedimenting
centrifuges, disk/decanter/screenbowl machine design, critical speeds
and filtering-centrifuge cycles are explained and routed but not
computed; flag them if requested and solve only with explicit user
agreement.

## Execution contract (AGIR)

1. **Analyse** - identify the machine class (sedimenting vs filtering;
   G-level band: 100g baskets, 10,000g decanters, 15,000g disks,
   p. 18-107), the slurry (densities, viscosity, particle size, solids
   concentrations phi_ss and cake eps_c), and the test data (V_gs from
   1-g hindered settling - experimental, never invented).
2. **Generate** - compute with `scripts/centrifugation.py`: G-levels,
   settling velocities, interface trajectories, completion time.
3. **Interpret** - settling velocity sensitivities (Perry p. 18-110:
   speed and particle size dominate, both squared; radius helps
   linearly; flocculation builds particle size when d is too small),
   stress limits of the rotor (p. 18-108..18-110), and whether the
   batch transient fits the cycle time.
4. **Report** - structured answer with G-levels, velocities, interface
   positions at time points, the completion time, Perry citations per
   number.

## Function 1: Explain (theory)

Core content with Perry anchors:

- Centripetal/centrifugal acceleration and solid-body rotation,
  p. 18-106; G-level Eqs. (18-78)/(18-79) and machine ranges, p. 18-107.
- Coriolis acceleration, Eq. (18-80), and the Ekman layer,
  Eq. (18-81), with the Ekman and Rossby numbers, Eqs. (18-82)/(18-83),
  p. 18-107.
- Sedimenting vs filtering centrifuges and performance criteria,
  p. 18-107.
- Stress in the rotor, critical speeds, p. 18-108..18-110.
- Stokes velocity in a centrifugal field, Eq. (18-100), and the five
  sensitivity levers, p. 18-110.
- Spin-tube and imperforate-bowl laboratory tests; cake yield stress
  from rod penetration, Eq. (18-101), pp. 18-110/18-111.
- Transient centrifugation theory: three layers, the interface
  equations (18-102)/(18-105), the slurry dilution relation
  (18-103)/(18-104), completion conditions Eqs. (18-106)/(18-107),
  and the worked calcium carbonate example with its table, pp.
  18-111/18-112.

## Function 2: Apply (problem solving)

- G-level from rpm and bowl diameter (both equation forms).
- Stokes settling velocity at a radius; sensitivity studies.
- Batch transient: interface positions from the concentration
  trajectory, completion concentration and time (validated on
  Perry's example: phi_s* = 0.04, t* = 7.65 s, interfaces meeting at
  91 mm).
- Cake yield stress from spin-tube rod tests.

## Function 3: Program (code and data)

Literate-programming Python module `scripts/centrifugation.py` with
Perry equation anchors. Tests reproduce Perry's own anchors and worked
example: the Ekman layer for water at 3000 rpm (0.056 mm vs printed
0.05), the G-level machine bands, and the full calcium carbonate
transient (all four printed table rows of interface radii, the
three-layer solids balance closing to 1%, completion at t* = 7.65 s
vs printed 7.6 s). One OCR ambiguity is documented: the exponent of
the slurry-dilution relation (18-103) as printed is unreadable, so the
trajectory phi_s(t) is taken from the flux model data (V_gs) or the
user's measured points, while the interface and completion equations
are exact and validated.

Known limitation: V_gs (the 1-g hindered-settling flux rate), densities
and concentrations are experimental inputs; never invented.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md`. One question at a time; reveal the answer and Perry
anchor only after the student commits.

## Consistency checks (every answer)

- G/g stated for every velocity; radii within the bowl.
- phi_s <= phi_ss during the transient (the slurry layer dilutes);
  interfaces ordered r_L < r_s < r_c < r_b.
- Solids balance across the three layers closes (as in Perry's example).
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [perry-sedimentation](../perry-sedimentation/SKILL.md) - 1-g counterpart; thickener sizing
- [perry-filtration](../perry-filtration/SKILL.md) - filtering centrifuges share the cake-filtration basis
- [perry-agitation](../perry-agitation/SKILL.md) - upstream flocculation and resuspension
