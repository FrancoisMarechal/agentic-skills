# Worked example: air stripping of TCE from wastewater (packed stripper)

**Date:** 2026-12-24
**Skill:** perry-gas-absorption
**Status:** expert-validated (reproduces `test_example3_tce_stripping`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 14, Example 3, p. 14-10.

## Problem statement (Perry Example 3)

A 0.45-m diameter packed column strips trichloroethylene (TCE) from
wastewater with atmospheric air: 2.5-cm polypropylene Pall rings, 3.0 m
packed height, inlet water 38 ppmw TCE, molar water/air ratio 23.7, 20 °C,
atmospheric pressure. What outlet concentration is expected?

## AGIR trace

### A - Analyse

Henry coefficient for TCE in water at 20 °C: H = 417 atm, so m = 417 at
atmospheric pressure; solubility ~2390 ppm (very dilute). Because of the
low solubility, all resistance is in the liquid phase (Perry p. 14-10):
H_OL = H_L = 0.8 m (Dvorack et al. pilot data). L/(mG) = 23.7/417 = 0.057,
stripping factor S = mG/L = 17.6 ≫ 1: comfortable stripping regime.

### G - Generate (`packed_tower.example3_tce_stripping`)

- N_OL = h_T / H_OL = 3.0/0.8 = **3.75 transfer units**
- Dilute log-mean relation (zero-gas baseline, straight lines):
  N_OL = (38 − c_out)/ln(38/c_out) → solve → **c_out ≈ 1.5 × 10⁻³ ppmw**
- Expected stripped water quality: **≈ 1.5 ppb TCE**

### I - Interpret

- S = 17.6 far above the 1.4 rule of thumb (Perry p. 14-6): the design is
  gas-transfer limited only by the liquid film, and recovery is set purely
  by N_OL (packing height), not by solvent/stripping-gas economics.
- Result reproduced within 10% of Perry's printed 1.51 ppb.
- Water/air ratio 23.7 means a very large air flow relative to the
  minimum; the constraint is the 3.0 m of installed packing.

### R - Report

Rating verdict: the 3-m Pall-ring stripper reduces TCE from 38 ppmw to
about 1.5 ppb (> 99.99% removal), matching Perry's published calculation;
verify against plant data since H_OL is pilot-scale specific.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import packed_tower as pt
res = pt.example3_tce_stripping()
# N_OL = 3.75, outlet ~1.5 ppb
```
