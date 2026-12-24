---
name: |
  perry-heat-exchangers
description: |
  Load when the user wants to size, rate, select or analyze a heat exchanger (shell-and-tube, double-pipe, 1-2 TEMA type), compute LMTD or F_T correction factors, overall heat-transfer coefficients with fouling, heat-transfer areas, shell-side (Delaware method) or tube-side film coefficients and pressure drops, or when teaching or studying heat-exchanger thermal design. Methods, data and formulas follow Perry's Chemical Engineers' Handbook Sec. 11 with an AGIR (Analyse-Generate-Interpret-Report) workflow, executable Python modules, digitized handbook tables, and a student question bank.
---

# Perry Heat Exchangers: thermal design agent

Leaf skill of the chemical-engineering collection. All theory, data and
formulas come from **Perry's Chemical Engineers' Handbook, Sec. 11
(Heat-Transfer Equipment)**; every result cites its Perry equation, table or
figure. Scope: single-phase liquid/liquid and gas/liquid shell-and-tube and
double-pipe exchangers. Condensers, reboilers, evaporators and air coolers are
covered by the same Perry section but are future leaf skills; flag them if
requested and solve only with explicit user agreement.

## Execution contract (AGIR)

Solve every problem in four phases, announcing the phase before executing it:

1. **Analyse** - extract process conditions (streams, flows, temperatures,
   pressures), physical properties at the right temperatures, the exchanger
   type and the unknowns. State Perry's assumptions explicitly when using an
   MTD method (p. 11-4, five assumptions).
2. **Generate** - select the method and compute with `scripts/` (see Program
   below). Prefer AGIR-consistent use: `mtd.py` then `overall_u.py` then
   `design.py`; rate with `design.rate`.
3. **Interpret** - check F_T >= 0.75 (p. 11-5), energy balance closure < 2%,
   plausibility of U against Table 11-3, pressure-drop headroom, and state
   the accuracy class (Perry p. 11-7: the shell-side method carries mean
   errors of order 15-50%).
4. **Report** - structured answer with numbers, units, the Perry citation per
   result, assumptions, and the recommended next design iteration (Perry
   steps 7-8, p. 11-4).

## Function 1: Explain (theory)

Explain the theory applied before or after calculating, at the depth the user
requests. Core content and its Perry anchors:

- Design equation A = Q/(U ΔT_m), Eq. (11-4), and the resistance-in-series
  overall coefficient, Eq. (11-2), p. 11-4.
- The 8-step design procedure, p. 11-4.
- LMTD for counter/cocurrent flow, Eqs. (11-5a,b); variable-U Colburn form
  Eq. (11-6); F_T correction for 1-2 and multi-shell arrangements, Figs.
  11-4a-j, rejection rule F_T < 0.75, p. 11-5.
- Shell-side Delaware method: geometry Eqs. (11-7)-(11-19), film coefficient
  Eqs. (11-20)-(11-22) with J_c, J_l, J_b, J_r from Figs. 11-9 to 11-14,
  pressure drop Eqs. (11-23)-(11-25), pp. 11-7 to 11-10, with its documented
  error band (Palen-Taborek, cited p. 11-7).
- Fouling: six mechanisms, control, transients, and the use of TEMA fouling
  resistances, pp. 11-23/11-24; alternative 25-30% excess surface for
  low-fouling constructions, p. 11-23.
- Typical U ranges: Table 11-3 p. 11-25 (digitized in `data/`).

## Function 2: Apply (problem solving)

Sizing mode (steps 1-4): duty, energy balance, LMTD, F_T, area from typical U.
Rating mode (steps 5-6): full geometry specification, shell-side h and ΔP,
tube-side h and ΔP, U, available area vs required. Always finish with the
step 7/8 iteration advice. Refuse results with F_T < 0.75 and say why.

## Function 3: Program (code and data)

Literate-programming Python modules in `scripts/` (SI units); every docstring
carries the formula, its Perry equation number and page, and the validity
range. Run tests with `python3 tests/test_perry_hx.py` (10 checks, including
the worked example).

- `mtd.py` - LMTD (11-5a,b), analytical F_T for 1-shell-pass (Fig. 11-4a).
- `overall_u.py` - Eq. (11-2), area (11-4), typical-U lookup in Table 11-3.
- `shell_geometry.py` - Delaware geometry (11-7)-(11-19), tube counts
  (11-74)/(11-75), Fig. 11-5 layouts in `data/tube_layouts.json`.
- `shell_side.py` - h_s (11-21)/(11-22) and ΔP_s (11-23)-(11-25). **Beta**:
  Perry's J/R correction-factor charts (Figs. 11-9 to 11-17) are not
  digitized; the module accepts user-read chart factors and otherwise uses
  documented conservative defaults, flagging `basis: default_factors`.
  Treat those results as +/-20-40% (Perry p. 11-7) and say so.
- `tube_side.py` - Dittus-Boelter / Sieder-Tate / laminar Graetz (Perry
  Sec. 5) and tube ΔP with return losses (Sec. 6).
- `design.py` - `sizing_estimate` (steps 1-4) and `rate` (steps 5-6).
- `data/typical_overall_U.json` - Table 11-3 digitized, SI-converted, with
  included dirt resistances.

Data integrity rule: never invent a U, fouling resistance or correlation
constant. If a value is not in `data/` or Perry, fetch it from the handbook
(ask the user to provide the page if needed) and add it to `data/` with its
citation before using it.

## Function 4: Teach (student questions)

When the user is a student or asks to be taught, run Socratic sessions from
`teaching/questions.md` (10 questions with expected answers and common
mistakes). Ask one question, wait for the student's commitment, then reveal
the answer and the Perry anchor. Close a session by asking the student to
redo one calculation by hand.

## Consistency checks (every answer)

- Energy balance closure < 2%.
- F_T >= 0.75 and LMTD terminal differences positive.
- U result within or near the Table 11-3 range for the fluid pair.
- Tube-side velocity in a sane band (water 0.9-1.0 m/s minimum to control
  particulate fouling, Perry p. 11-23).
- Every number carries its Perry citation.

## Related skills

- [master-process-engineering](../master-process-engineering/SKILL.md) - topic master routing to this skill
- [chemical-compound-properties](../chemical-compound-properties/SKILL.md) - physical properties needed at Analyse
- Future sibling skills: perry-distillation (Sec. 13), perry-gas-absorption (Sec. 14), perry-evaporators (Sec. 11 evaporator subsection), perry-air-cooled (Sec. 11 air-cooled subsection), perry-compact-hx (Sec. 11 compact subsection)
