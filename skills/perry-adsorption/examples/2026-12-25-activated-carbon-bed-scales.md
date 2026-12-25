# Worked example: fixed-bed adsorber capacity and sharpness scales

**Date:** 2026-12-25
**Skill:** perry-adsorption
**Status:** expert-validated (reproduces `test_partition_ratio_and_stoichiometric_time`
and `test_bed_transfer_units`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 16, Eq. (16-125)
and the stoichiometric-capacity discussion p. 16-30; LDF Eq. (16-84), p. 16-22.

## Problem statement

A 1-m bed of activated carbon (ρ_b = 500 kg/m³, ε_b = 0.4) treats an air
stream with 0.01 kg/m³ of an organic vapor at u = 0.2 m/s superficial
velocity. The equilibrium loading at the feed concentration is
n* = 0.20 kg/kg (from the measured isotherm). Solid diffusivity is
2×10⁻¹² m²/s in 1-mm radius particles. Estimate the stoichiometric
breakthrough time and the sharpness of the front.

## AGIR trace

### A - Analyse

Equilibrium loading from measured data (never invented). Trace-level
solute, isothermal trace analysis applies (Perry p. 16-30, Eq. 16-124
regime). LDF with solid diffusion controlling (Eq. 16-84 with only the
D_s term; ψ_s = 1 default, flagged).

### G - Generate (`fixed_bed.py`)

- Partition ratio, Eq. (16-125): Λ = ρ_b n*/c* = 500 × 0.20/0.01 =
  **10,000**
- Stoichiometric capacity: Λ + ε_b = **10,000.4 empty bed volumes**
  (Perry p. 16-30)
- Breakthrough time: t_st = 10,000.4 × 1.0/0.2 = **5.0×10⁴ s ≈ 13.9 h**
- LDF coefficient, Eq. (16-84) solid term: k_a = 15 × 2×10⁻¹²/10⁻⁶ =
  **3×10⁻² 1/s**
- Bed transfer units: NT = k_a Λ L/u = 3×10⁻² × 10⁴ × 1/0.2 =
  **NT = 1500**

### I - Interpret

- Λ = 10,000: the fluid hold-up term is entirely negligible and the
  front is strongly sharpened; the constant-pattern regime of Perry's
  fixed-bed transition analysis applies (p. 16-30).
- NT = 1500 ≫ 1: a very sharp front - the bed saturates nearly
  stoichiometrically, and the cycle is set by t_st to within a small
  margin.
- Perry's practical warnings (p. 16-7) still govern: entering-stream
  humidity, aging (capacity loss per year of cyclic service), and the
  non-transferability of MTZ lengths. The design margin should come
  from aging allowance and a verified pilot breakthrough curve, not from
  a sharper model.

### R - Report

Scale verdict: 1-m bed, t_st ≈ 13.9 h to stoichiometric saturation,
sharp front (NT = 1500). Cycle design with an aging margin; verify with
a column test before commitment. All equations cited to Perry Eqs.
(16-125), (16-84), pp. 16-22/16-30.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import fixed_bed as fb
Lam = fb.partition_ratio(500.0, 0.20, 0.01)             # 10,000
t_st = fb.stoichiometric_time(1.0, 0.2, Lam, 0.4)       # 50,000 s
k_a = fb.ldf_rate_coefficient(1.0e-3, D_s=2.0e-12)       # 3e-2 1/s
NT = fb.bed_transfer_units(1.0, 0.2, k_a, Lam)          # 1500
```
