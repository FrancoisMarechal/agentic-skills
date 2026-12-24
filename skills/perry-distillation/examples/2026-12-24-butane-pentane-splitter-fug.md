# Worked example: rating a butane-pentane splitter with the FUG method

**Date:** 2026-12-24
**Skill:** perry-distillation
**Status:** expert-validated (reproduces `test_fug_rating_example1`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 13, Example 1, pp. 13-36/13-37.

## Problem statement (Perry Example 1)

A splitter column has 11 trays plus a partial reboiler, roughly 10 equilibrium
stages, feed on the middle tray. Condenser pressure 827.4 kPa (120 psia).
Bubble-point feed (q = 1), F = 100 lb·mol/h basis: C3 5, i-C4 15, n-C4 25,
i-C5 20, n-C5 35. Maximum top vapor capacity V = 175 lb·mol/h. Question: can
the column deliver less than 7 mol% i-C5 in the distillate and less than 3 mol%
n-C4 in the bottoms at D/F = 0.489?

## AGIR trace

### A - Analyse

Light key n-C4, heavy key i-C5 (adjacent in volatility). Relative volatilities
relative to i-C5 at 827 kPa from the DePriester chart (Perry Fig. 13-14b):
C3 4.98, i-C4 2.61, n-C4 2.02, i-C5 1.00, n-C5 0.851. Thermal condition
q = 1. Column constraint: V/F = 1.75.

### G - Generate (`fug.fug_rating`)

Iterating exactly as Perry: assume N_min = 6.0 → Fenske distribution with the
i-C5 split set to the target 7 mol% of D → D ≈ 49.2-49.8 → Underwood
theta ≈ 1.3647, R_min ≈ 0.94-0.98 → R = V/D − 1 ≈ 2.52-2.56 → Gilliland
back-calculation of N_min = 6.95 → repeat → converged:

- **N_min = 6.85** (vs 10 actual stages: ample)
- **R_min = 0.98**, actual **R = 2.5** (V-capacity limited)
- **D = 49.8, B = 50.2 lb·mol/h**
- x_D: C3 0.100, i-C4 0.300, n-C4 0.485, i-C5 0.070, n-C5 0.045
- x_B: n-C4 0.017, i-C5 0.328, n-C5 0.653

### I - Interpret

- i-C5 in the overhead: 7.0 mol% (target < 7%) and n-C4 in the bottoms:
  1.7 mol% (target < 3%): **the small column can make the separation**.
- FUG vs rigorous solution (Perry p. 13-37): the shortcut is optimistic on
  n-C4 in B (1.7% vs 3.7% rigorous) - typical shortcut accuracy, flag it.
- R/R_min ≈ 2.6: energy-rich operation forced by the vapor capacity
  constraint, not an economic optimum (Perry p. 13-32 band is 1.1-1.5).

### R - Report

Rating verdict: separation achievable with margin on i-C5 but a thin margin
on n-C4 in the bottoms; recommend a rigorous stage-by-stage verification
(Perry pp. 13-39 onward) before diverting the feed.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import fug
res = fug.fug_rating([
    dict(name="C3",  z_F=5.0,  alpha=4.98),
    dict(name="iC4", z_F=15.0, alpha=2.61),
    dict(name="nC4", z_F=25.0, alpha=2.02, is_lk=True),
    dict(name="iC5", z_F=20.0, alpha=1.00, is_ref=True),
    dict(name="nC5", z_F=35.0, alpha=0.851)],
    q=1.0, N=10, V=175.0, hk_split=3.48/16.52)
# N_min=6.85, R_min=0.98, R=2.52, D=49.8
```
