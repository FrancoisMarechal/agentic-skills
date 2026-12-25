# Worked example: reactor selection for a first-order duty

**Date:** 2026-12-24
**Skill:** perry-reactors
**Status:** expert-validated (reproduces `test_cstr_cascade_roundtrip_first_order`
and the Perry Example 9 table)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 7, Example 9
and Eqs. (7-78), (7-81), pp. 7-17/7-19.

## Problem statement

A liquid-phase first-order reaction (k = 0.2 s⁻¹, constant density) must
reduce the reactant from C0 = 2.0 to 0.2 kmol/m³ (90% conversion) at
2 m³/h of feed. Compare the required volumes of: (a) one CSTR, (b) five
identical CSTR stages, (c) a PFR.

## AGIR trace

### A - Analyse

First-order, isothermal, liquid phase (constant density valid, Perry
p. 7-17). Kinetics given (never invented). C0/C = 10.

### G - Generate (`ideal_reactors.py`)

- Batch/PFR time: t = ln(10)/0.2 = **11.5 s**
- Single CSTR space time, Eq. (7-78): t = (2 − 0.2)/(0.2 × 0.2) = **45 s**
- Five stages, Eq. (7-81) inverted: t_total = 5[(10)^(1/5) − 1]/0.2
  = **14.6 s**
- Volume check with V' = 2/3600 m³/s: PFR 6.4×10⁻³ m³, one CSTR
  25×10⁻³ m³, five stages 8.1×10⁻³ m³

### I - Interpret

- Volume ratios match Perry's Example 9 table exactly: one CSTR / PFR =
  3.91; five stages / PFR = 1.27.
- The five-stage battery saves 68% of the single-tank volume; the PFR
  is the floor. Perry's economic band (3-6 stages) applies: five stages
  is inside it, and a single-shell compartmented design would make more
  stages affordable (p. 7-17).
- Two-stage optimum for the same duty: C1 = sqrt(2 × 0.2) = 0.632,
  equal stage times (p. 7-19).

### R - Report

Recommendation: PFR (6.4 L) if the kinetics permit tubular operation;
otherwise a 5-stage CSTR battery (8.1 L), with the single-tank option
(25 L) rejected. All numbers cited to Perry Eqs. (7-78), (7-81) and
Example 9, pp. 7-17/7-19.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import ideal_reactors as ir
t_pfr = ir.pfr_space_time_first_order(0.2, 2.0, 0.2)          # 11.5 s
t_one = ir.cstr_space_time(0.2, 2.0, 0.2, n=1.0)              # 45 s
t_five = ir.cstr_cascade_space_time_first_order(0.2, 2.0, 0.2, 5)  # 14.6 s
```
