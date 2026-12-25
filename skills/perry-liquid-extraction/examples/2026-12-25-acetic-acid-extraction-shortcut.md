# Worked example: acetic acid extraction shortcut (Kremser method)

**Date:** 2026-12-25
**Skill:** perry-liquid-extraction
**Status:** expert-validated (reproduces `test_example3_*`, all four steps)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 15, Examples 2
and 3, pp. 15-17/15-18.

## Problem statement (Perry Example 2/3)

A 100 kg/h feed of 20 wt% acetic acid in water is extracted
countercurrently with 200 kg/h recycle MIBK containing 0.1 wt% acetic
acid (Y_s basis: 0.2/199.8 = 0.001 kg/kg). The raffinate must reach
1 wt% acetic acid. How many theoretical stages are required, and what is
the extract composition?

## AGIR trace

### A - Analyse

Ternary system water-acetic acid-MIBK. Case A shortcut (immiscible
solvents, Perry p. 15-17). Bancroft conversion (Perry Example 3):
F' = 80 kg water/h, S' = 199.8 kg MIBK/h, X_f = 0.25, X_r = 0.0101
(0.01/0.99), Y_s = 0.001 kg/kg. Hand equilibrium (Table 15-3):
Y = 0.930 X^1.10 for 0.03 < X < 0.25; K' = 0.656 below X = 0.03.

### G - Generate (`equilibrium.py`, `stages.py`)

1. Extract from the overall balance, Eq. (15-13):
   **Y_e = 0.097 kg acetic acid/kg MIBK**
2. Hand inversion at the feed stage: X_1 = (0.097/0.930)^(1/1.10)
   = 0.128; slopes m_1 = 0.930 × 1.10 × 0.128^0.10 = **0.833**,
   m_r = K' = **0.656**
3. Geometric-mean slope (Treybal): m = √(0.833 × 0.656) = **0.739**;
   extraction factor, Eq. (15-16):
   **E = 0.739 × 199.8/80 = 1.85**
4. Kremser stage count, Eq. (15-14): **N = 4.3 theoretical stages**

### I - Interpret

- The shortcut (4.3 stages) agrees with the rigorous right-triangular
  construction of Perry Example 2 (4 stages plus a fraction) - the
  expected consistency between methods.
- Extract weight fraction: with the solubility datum at Y = 0.1039
  (0.063 kg water/kg MIBK in the extract layer), y_e = 0.097/(1 + 0.097
  + 0.063) = **8.4 wt% acetic acid**, matching Example 2's graphical
  reading.
- E = 1.85 is healthy but not luxurious; a 25% cut in solvent rate
  would take E toward 1.4 and inflate the stage count sharply
  (Perry p. 15-16 economics).

### R - Report

Countercurrent shortcut design: **4.3 theoretical stages, E = 1.85,
extract at 8.4 wt% acetic acid**, raffinate at 1 wt%. Equipment reality
check: a mixer-settler cascade (1-8 stages achievable) or a mechanically
agitated tower fits. Solvent recovery by distillation of the MIBK
extract remains the dominant operating cost (Perry p. 15-16).

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import equilibrium as eq, stages as st
Y_e = st.operating_line_Y_from_balance(80.0, 199.8, 0.25, 0.01, 0.001)
X_1 = eq.hand_X_from_Y(Y_e, 0.930, 1.10)
m = eq.geometric_mean_slope(eq.hand_slope(X_1, 0.930, 1.10), 0.656)
E = st.extraction_factor(m, 199.8, 80.0)
N = st.countercurrent_stages(0.25, 0.01, 0.001, m, E)
# Y_e = 0.097, X_1 = 0.128, m = 0.739, E = 1.85, N = 4.3
```
