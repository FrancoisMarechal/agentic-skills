# Worked example: kerosene cooler sizing (Perry 8-step design procedure)

**Date:** 2026-12-24
**Skill:** perry-heat-exchangers
**Status:** expert-validated (reproduces `test_worked_example_kerosene_cooler`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 11, p. 11-4 (design steps), p. 11-25 (Table 11-3).

## Problem statement

Cool 1.5 kg/s of kerosene from 120 °C to 50 °C with cooling water rising from 25 °C to 45 °C. Size a preliminary 1-shell-pass, 2-tube-pass (1-2) shell-and-tube exchanger.

## AGIR trace

### A - Analyse (Perry steps 1-3)

- Duty from the hot stream: Q = 1.5 kg/s × 2.0 kJ/kg·K × 70 K = **210 kW**
- Water flow required by the energy balance: W = 210 / (4.18 × 20) = **2.51 kg/s** (≈ 9.0 m³/h)
- Type: 1-2 TEMA shell-and-tube (single-phase, both sides liquid).
- Typical U: Perry Table 11-3 p. 11-25, "Kerosene or gas oil / Water": 25-50 Btu/(h·ft²·°F) **including total dirt 0.005 (h·ft²·°F)/Btu** → 142-284 W/m²·K, fouling 8.8e-4 m²·K/W. Take the geometric mean U ≈ **225 W/m²·K**.

### G - Generate (steps 4-5, script `design.sizing_estimate`)

- Countercurrent terminal differences: Δt₁ = 120 − 45 = 75 K, Δt₂ = 50 − 25 = 25 K
- LMTD = (75 − 25)/ln(75/25) = **45.51 K** (Perry Eq. 11-5a, p. 11-4)
- 1-2 correction: R = 70/20 = 3.5, S = 20/95 = 0.211 → **F_T = 0.865** (analytical Bowman form of Perry Fig. 11-4a; ≥ 0.75 so the configuration is acceptable, p. 11-5)
- MTD = 0.865 × 45.51 = **39.37 K**
- Area: A = Q/(U·MTD) = 210000/(225 × 39.37) = **23.7 m²** (Perry Eq. 11-4)

### I - Interpret (Perry steps 6-7 considerations)

- F_T = 0.865 is acceptable (> 0.75) but below the recommended 0.8 margin of comfort: a two-shell-pass arrangement, or slightly larger water flow, would improve it.
- With 19 mm (3/4 in) tubes, 4.88 m long: N_t ≈ A/(π D_o L) = 23.7/(π×0.019×4.88) ≈ 81 tubes → Perry Eq. 11-74b (2 passes, triangular pitch) gives the bundle diameter; a 324 mm (12¾ in) shell class is the natural first candidate for the rating iteration (step 6).
- The dirt resistance is already inside the typical U; if an explicit fouling design is required, use the 0.005 (h·ft²·°F)/Btu = 8.8×10⁻⁴ m²·K/W in Eq. 11-2.

### R - Report

Preliminary design: **210 kW, 23.7 m², U = 225 W/m²·K, MTD = 39.4 K (F_T = 0.865), 1-2 TEMA exchanger**, roughly 80 × 19 mm tubes, 5 m long in a 324 mm shell. Next step is the full rating with `design.rate` (Delaware shell-side method) and pressure-drop checks before vendor specification.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import design
est = design.sizing_estimate(
    W_hot=1.5, cp_hot=2000.0, T_hot_in=120.0, T_hot_out=50.0,
    W_cold=210000/(4180*20), cp_cold=4180.0, T_cold_in=25.0, T_cold_out=45.0,
    U=225.0)
# Q=210 kW, LMTD=45.51 K, F_T=0.865, MTD=39.37 K, A=23.70 m2
```
