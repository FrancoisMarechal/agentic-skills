# Worked example: tray-drying schedule (constant + falling rate)

**Date:** 2026-12-24
**Skill:** perry-drying
**Status:** expert-validated (reproduces `test_total_drying_time_combines_periods`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 12, Eqs. (12-26), (12-34), pp. 12-32/12-33; psychrometric state per Example 1, p. 12-4.

## Problem statement

A 5-cm bed of a granular solid (dry bulk density 600 kg/m³) is dried by
cross-circulation of air at 140 °F dry-bulb with wet-bulb 100 °F; the
convective coefficient is h = 30 W/m²·K. Initial moisture 0.30, critical
moisture 0.15, equilibrium moisture 0.02, target 0.05 (all dry basis).
The material dries above atmospheric saturation, so the falling-rate
period is capillary-controlled; a diffusion estimate with D_t = 2×10⁻⁹ m²/s
is also requested for comparison. Estimate the drying schedule.

## AGIR trace

### A - Analyse

Air state: any pair (t, t_w) fixes the moist-air state (Perry p. 12-3).
Surface at t_w = 100 °F in the constant-rate period (purely convective
heat, Perry p. 12-32). Moisture ordering holds: W_e (0.02) < W (0.05) <
W_c (0.15) < W_1 (0.30), so both periods exist. Material class: granular
solid -> capillary equation, Eq. (12-36), per Perry Table 12-6; diffusion
Eq. (12-34) computed as a comparison.

### G - Generate (`drying.total_drying_time`, `psychrometry`)

- Constant rate to W_c: θ_c = λ ρ_s d (W_1−W_c)/(h Δt)
  with λ(100 °F) ≈ 1038 Btu/lb = 2.41 MJ/kg, Δt = 40/1.8 = 22.2 K:
  **θ_c ≈ 1.63×10⁴ s = 4.5 h**
- Falling rate (diffusion, d = 2.5 cm half-thickness, D_t = 2×10⁻⁹ m²/s):
  θ_f = 4d²/(D_t π²) ln[(W_c−W_e)/(W−W_e)] = **1.86×10⁵ s ≈ 52 h**
- Capillary alternative, Eq. (12-36): same ln ratio on a constant-rate time
  basis, θ_f ≈ ρ_s d λ (W_c−W_e)/(hΔt) × ln(4.33) ≈ 2.4×10⁴ s ≈ 6.7 h
- Psychrometric check (Example 1 logic): with h/k' = 0.221 the 85/72 °F
  air has H = 0.0141 lb/lb and t_as = 72.4 °F ≈ t_w, confirming the
  air-water psychrometric ratio ~ 1 (Perry p. 12-4).

### I - Interpret

- The two falling-rate models differ by an order of magnitude (52 h vs
  6.7 h): the material class (Table 12-6) decides, and Perry p. 12-33 is
  explicit that drying tests, not equations, settle it. Recommend a
  bench drying test to fix D_t or the capillary behavior and the actual
  W_c (Table 12-7 values shift with thickness and rate).
- The falling-rate period dominates the schedule in both models
  (Perry p. 12-33: this period usually controls the overall time to low
  moisture).
- Air-side duty: water removed per m² of bed = ρ_s d (W_1−W) = 7.5 kg/m²;
  the air flow follows from the ΔH between inlet and outlet states on the
  psychrometric chart (Perry Examples 3-7 logic).

### R - Report

Schedule estimate: ~4.5 h constant-rate to W_c = 0.15, then a
falling-rate period of 6.7 h (capillary) to 52 h (diffusion) to reach
5% — a 3-40x uncertainty band that only a drying test closes. All
equations cited: Eqs. (12-26), (12-34), (12-36), Perry pp. 12-32/12-33.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import drying
res = drying.total_drying_time(W_1=0.30, W_c=0.15, W_e=0.02, W=0.05,
                               rho_s=600.0, d=0.05, h=30.0, t_F=140.0,
                               t_wF=100.0, D_t=2.0e-9)
# constant 1.63e4 s; falling (diffusion) 1.86e5 s
```
