# Worked example: transient batch centrifugation of a CaCO₃ slurry

**Date:** 2026-12-26
**Skill:** perry-centrifuges
**Status:** expert-validated (reproduces `test_example_*`, all four checks)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 18, the worked
example and table, pp. 18-111/18-112.

## Problem statement (Perry's example)

A calcium carbonate-water slurry (φ_ss = 0.13, φ_max = 0.26,
ε_c = 0.52, V_gs = 1.31×10⁻⁶ m/s from 1-g hindered-settling data) is
centrifuged at G/g = 2667 in a bowl with r_L = 50.8 mm and
r_b = 101.6 mm. Track the sedimentation transient and find the
completion time.

## AGIR trace

### A - Analyse

Batch transient in a sedimenting centrifuge: three layers (clarified,
slurry, cake). The slurry layer dilutes with time (p. 18-111). All
inputs are Perry's example data (experimental in origin, never
invented).

### G - Generate (`centrifugation.py`)

Trajectory (using the φ_s values of Perry's table, whose
dilution-relation exponent is OCR-ambiguous; the interface and
completion equations are exact):

| t [s] | φ_s | r_s (Eq. 18-102) | r_c (Eq. 18-105) |
|---|---|---|---|
| 0 | 0.130 | 50.8 mm | 101.6 mm |
| 1 | 0.1196 | 52.9 mm | 100.3 mm |
| 5 | 0.0754 | 66.7 mm | 95.2 mm |
| 7.6 | 0.0416 | ~91 mm | ~91 mm |

Completion (Eqs. 18-106/18-107):
- φ_s* = 1/[1/0.52 + (0.1016/0.0508)²(1/0.13 − 1/0.52)] = **0.040**
- t* = ½·(0.1016/(2667 × 1.31×10⁻⁶))·ln(0.22/0.13) = **7.65 s**
  (Perry prints 7.6 s; interfaces meet at 91 mm)

Solids balance across the three layers (verified in the tests):
φ_ss(r_b² − r_L²) = φ_s(r_c² − r_s²) + ε_c(r_b² − r_c²), closing to
within 1% at every point of the table.

### I - Interpret

- Sedimentation completes in ~7.6 s at 2667g — the whole transient is
  fast because the interface velocity scales with G/g and the
  cylindrical settling area grows outward with radius.
- The dilution of the slurry layer is the counter-intuitive signature
  of centrifugal (vs gravitational) sedimentation (p. 18-111).
- Scale-up: G-seconds (G·t) is the invariant for spin-tube to machine
  comparison (Perry Fig. 18-141 usage, p. 18-111).

### R - Report

Batch rating: complete clarification in 7.65 s at G/g = 2667, cake at
ε_c = 0.52 reaching the slurry interface at r = 91 mm. All equations
cited to Perry Eqs. (18-102), (18-105)..(18-107), pp. 18-111/18-112.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import centrifugation as cf
phi_star = cf.completion_concentration(0.13, 0.52, 0.1016, 0.0508)  # 0.04
t_star = cf.completion_time(0.26, 0.13, phi_star, 0.1016, 2667.0, 1.31e-6)
r_meet = cf.slurry_liquid_interface(0.0508, 0.13, phi_star)  # 0.0916 m
```
