# Worked example: UF wall concentration and gel-limited flux

**Date:** 2026-12-25
**Skill:** perry-membranes
**Status:** expert-validated (reproduces `test_polarization_eq_22_91` and
`test_leveque_mass_transfer`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 22,
Eqs. (22-88), (22-91) and the UF operating-curve discussion, pp. 22-54.

## Problem statement

An ultrafiltration module processes a protein solution at
C_bulk = 25 g/L in 1-mm diameter laminar cross-flow channels at
V = 0.5 m/s, channel length 0.35 m, solute diffusivity
D = 3×10⁻¹¹ m²/s. The gel concentration of this product is about
250 g/L. Estimate the Leveque mass-transfer coefficient, the
gel-limited flux, and the polarization multiplier at that flux
(C_perm ≈ 0 for full retention).

## AGIR trace

### A - Analyse

UF in the pressure-independent regime: flux is mass-transfer limited
(Perry p. 22-54). Full retention (R = 1, C_perm = 0) lets the film model
be used in its simple form. D is a literature value for the protein
(stated assumption).

### G - Generate (`polarization.py`)

- Leveque k, Eq. (22-88): k = 1.62 (V D²/(l·d))^0.33
  = 1.62 × (0.5 × 9×10⁻²²/3.5×10⁻⁴)^0.33 ≈ **2.4×10⁻⁸ m/s**
- Gel-limited flux, inverted Eq. (22-91):
  J = k·ln(C_wall/C_bulk) = 2.4×10⁻⁸ × ln(250/25) ≈ **5.5×10⁻⁸ m/s
  ≈ 0.20 lmh ≈ 0.12 gfd**
- Polarization multiplier at the operating point: exp(J/k) =
  exp(ln 10) = **10** (C_wall = 10 × C_bulk = 250 g/L, self-consistent)

### I - Interpret

- The polarization multiplier of 10 confirms operation at the gel point:
  the wall sits at the gel concentration, and the flux cannot be raised
  by pressure (Perry's characteristic curve, Fig. 22-66).
- The absolute flux is low because protein diffusivities are tiny;
  Perry's counsel applies: interpolate the operating curve from plant
  data rather than trusting a-priori D values, and gain flux by raising
  cross-flow velocity (cube-root Leveque law: doubling V gains ~26%).
- At J/k ≈ 2.3 the characterization warning of p. 22-53 applies:
  measured rejections reflect the boundary layer as much as the membrane.

### R - Report

UF rating estimate: k ≈ 2.4×10⁻⁸ m/s (Leveque, laminar), gel-limited
flux ≈ 0.2 lmh at 25 g/L bulk, wall at the 250 g/L gel point. Improve by
channel geometry and cross-flow velocity, not pressure. All equations
cited to Perry Eqs. (22-88)/(22-91), p. 22-54.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import polarization as pol
k = pol.mass_transfer_coefficient_laminar(0.5, 3e-11, 0.35, 0.001)
J = pol.gel_limited_flux(C_wall=250.0, C_perm=0.0, C_bulk=25.0, k=k)
ratio = pol.polarization_ratio(J, k)   # ~10, wall at the gel point
```
