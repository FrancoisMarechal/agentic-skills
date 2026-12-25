# Worked example: MSMPR kinetics of a urea crystallizer

**Date:** 2026-12-25
**Skill:** perry-crystallization
**Status:** expert-validated (reproduces `test_example3_*`, all five checks)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 18, Example 3,
pp. 18-43 (data of Bennett and Van Buren, Chem. Eng. Prog. Symp. Ser. 65(95),
44 (1969)).

## Problem statement (Perry Example 3)

A urea crystallizer operates as an MSMPR with slurry density 450 g/L,
crystal density 1.335 g/cm³, drawdown time 3.38 h and shape factor
k_v = 1. The product screen analysis runs from 14 mesh to below 100
mesh (7.4-4.4% per increment). Determine the population density
function, growth rate, nucleation rate, dominant size and check the
magma consistency.

## AGIR trace

### A - Analyse

Screen analysis given; sizes converted to mm (14 mesh = 1.168 mm,
20 mesh = 0.833 mm; increments spanned by ΔL). MSMPR assumed (perfectly
mixed, steady state) so ln n vs L must be straight (p. 18-43).

### G - Generate (`msmpr.py`)

- Population densities: n = M_T·w_i/(k_v ρ_c L̄³ ΔL) per increment,
  e.g. at the top increment (4.4%, L̄ = 1.00 mm, ΔL = 0.335 mm):
  n = 44,300 no./(L·mm), ln n = 10.70 (Perry: 10.698)
- Least-squares regression of ln n vs L over the six increments:
  **slope = −9.1, intercept ln n⁰ = 19.8**
- Growth rate: G = 1/(slope × t) = **0.0324 mm/h**
- Nucleation rate: B₀ = G n⁰ = **≈ 12.6 × 10⁶ no./(L·h)**
- Dominant size: L_D = 3.67 G t = **0.40 mm**
- Magma consistency: M_T = 6 k_v ρ_c n⁰ (G t)⁴ = **≈ 455 g/L** vs
  measured 450 g/L (1% closure)
- Cumulative distribution check at the 20-mesh size: x = 0.833/0.1095 =
  7.70 → W_f = **0.944** (Perry: 0.944, measured retention 4.4-5.6%)

### I - Interpret

- The ln n line is straight within regression quality; the measured
  CV (47.5%) sits slightly below the theoretical 50% of the MSMPR
  distribution (Perry's own note on the deviation, p. 18-43).
- Nucleation decreases with growth rate in this machine - mechanical
  stimulus/Bujacian behavior, per Perry's discussion.
- Product at L_D = 0.40 mm is fine for many commercial uses; Perry's
  fines-removal modification (p. 18-43) is the standard route to coarser
  product.

### R - Report

MSMPR rating: G = 0.0324 mm/h, B₀ ≈ 12.6×10⁶ no./(L·h), L_D = 0.40 mm,
consistent magma (455 vs 450 g/L). To coarsen the product, add a
fines-removal baffle and re-evaluate the effective n⁰ from the product
line intercept.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import msmpr
sizes = [0.178, 0.251, 0.356, 0.503, 0.711, 1.000]
ln_n = [18.099, 17.452, 16.778, 15.131, 13.224, 10.698]
fit = msmpr.fit_growth_rate(sizes, ln_n, 3.38)
# G = 0.0324 mm/h, B0 = 12.6e6, L_D = 0.40 mm
```
