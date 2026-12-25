# Worked example: pump duty and air compressor duty

**Date:** 2026-12-24
**Skill:** perry-fluid-transport
**Status:** expert-validated (reproduces `test_pump_power_si_and_us` and
`test_adiabatic_compression_units`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 10,
Eqs. (10-49), (10-53), (10-64a), (10-65a), (10-67), pp. 10-23, 10-37/10-39;
NPSH correction rules of Fig. 10-25 / Example 1, p. 10-23.

## Problem statement

Part 1 - Pump: transfer 100 m³/h of water against a total dynamic head of
50 m; motor sizing at 70% efficiency. Part 2 - Compressor: compress 1 kg/s
of air (k = 1.4, MW = 28.97) from 101.3 kPa, 300 K to 405 kPa; check the
adiabatic discharge temperature for intercooling.

## AGIR trace

### A - Analyse

Pump: water (ρ = 1000 kg/m³), H = 50 m column, Q = 100 m³/h; efficiency
assumed 0.70 (stated assumption; vendor data refine it). Compressor: air
at low pressure (ideal gas valid), pressure ratio 4, n ≈ k adiabatic
basis (Perry p. 10-37).

### G - Generate (`pumps.py`, `compression.py`)

- Pump power output, Eq. (10-49): kW = H Q ρ g/3.67×10⁶ → **13.4 kW**
- Brake power, Eq. (10-53) at η = 0.70: **19.1 kW** (motor ~ 22 kW frame)
- Air adiabatic head, Eq. (10-64a): **H_ad = 146.4 kJ/kg**
- Adiabatic power, Eq. (10-65a) at 1 kg/s: **146.4 kW**
- Adiabatic discharge temperature, Eq. (10-67):
  T₂ = 300 × 4^(0.2857) = **446 K** (+146 K)

### I - Interpret

- NPSH check remains the gating item for the pump: NPSH_A must be
  computed from the suction geometry (Eq. 10-54) and compared with the
  vendor NPSH_R before the selection is final (Perry p. 10-23). For
  hydrocarbon service the Fig. 10-25 correction with the one-half rule
  applies (Example 1: 16 ft cold water → 8 ft for propane at 55 °F).
- A 146 K temperature rise is at the edge of single-stage practice:
  consider two stages with intercooling; the per-stage head halves with
  interstage cooling (Perry pp. 10-37..10-39 adiabatic basis).
- Brake power carries the 1/η penalty; never quote output power as a
  motor size.

### R - Report

Pump: 13.4 kW hydraulic output, 19.1 kW brake, ~22 kW motor, NPSH to be
verified against vendor data. Compressor: 146 kJ/kg adiabatic head,
146 kW at 1 kg/s, T₂ = 446 K, two-stage intercooled design recommended.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import pumps, compression as c
kW = pumps.pump_power_kw(50.0, 100.0, 1000.0)          # 13.4
brake = pumps.brake_power(kW, 0.70)                    # 19.1
H_ad = c.adiabatic_head(300.0, 4.0, 1.4, 28.97)       # 146.4 kJ/kg
T2 = c.adiabatic_discharge_temperature(300.0, 4.0, 1.4)  # 446 K
```
