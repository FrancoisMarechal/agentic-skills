# Example 2026-12-26: Fluidized-bed dryer seal leg and cyclone check

Validated worked example with AGIR trace, following the template of the
perry-* skill collection. Source: Perry 7th ed., Sec. 17.

## ANALYSE
A bubbling fluidized bed for a noncatalytic thermal treatment operates at
0.3 m/s superficial gas velocity. Design questions: (a) how deep must the
cyclone dip leg reach so the seal is guaranteed at startup, (b) is the bed
fluidized at the intended velocity, and (c) is the distributor pressure
drop adequate?

## GENERATE
Material: harmonic mean size 150 micrometers (surface-volume mean),
particle density 1500 kg/m3, air at ambient (rho = 1.2 kg/m3, mu = 1.8e-5 Pa.s).

**U_mf (Wen-Yu, Perry p. 17-4):**
Ar = (150e-6)^3 x 1.2 x (1500-1.2) x 9.80665 / (1.8e-5)^2 = 184
Re_mf = sqrt(1135.7 + 0.0408 x 184) - 33.7 = 0.11
U_mf = 0.11 x 1.8e-5 / (150e-6 x 1.2) = 0.011 m/s
Operating U = 0.3 m/s = 27 x U_mf, i.e. a bubbling/turbulent regime per
Perry Fig. 17-6 velocity bands (U < 20 x U_mf bubbling; 20-200 turbulent).
Cross-checked with the laminar asymptote U_mf ~ dp^2 (rho_p-rho_f) g/(1650 mu)
= 0.0111 m/s (0.9% agreement).

**Distributor (Perry p. 17-6):**
Hole velocity 30 m/s through a drilled plate with air: dP = u^2 rho / (0.64 x 2 g)
= 30^2 x 1.2 / (0.64 x 2 x 9.80665) = 86 Pa. This is far below the Perry
guideline of about half the bed weight (for a 2.4 m deep bed at 1100 kg/m3
fluidized density, half the bed weight is about 13 kPa): the orifices must
be throttled further. Hole velocity 30 m/s is below the 70 m/s attrition limit.

**Seal leg (Perry Example 1, pp. 17-12/13):** bed fluid density 1100 kg/m3,
cyclone-product fluid density 650 kg/m3, settled bed depth 1.8 m, fluidized
depth 2.4 m, cyclone dP 1.4 kPa, outlet deficit 0.7 kPa, leg bottom submerged
0.9 m:
P_total = 0.9 x 1100 x 9.81 / 1000 + 1.4 + 0.7 = 11.8 kPa (Perry printed: 11.8)
H = 11800 / (650 x 9.81) = 1.85 m (Perry printed: 1.9 m)
Pot elevation above distributor = H + 1.5 = 3.35 m (Perry printed: 3.4 m);
with the Perry allowance for upsets: 4.6 m.

## INTERPRET
The bed operates deep in the bubbling/turbulent band; entrainment will be
significant so the cyclones must sit above TDH (read from Perry Fig. 17-8,
chart not digitized in this skill). The distributor as first sized is
underdesigned by two orders of magnitude against Perry's half-bed-weight rule.
The seal-leg calculation reproduces Perry Example 1 within printing
round-off (< 3%); the module returns 11.8 kPa and 1.85 m against Perry's
11.8 kPa and 1.9 m.

## REPORT
Scripts: scripts/fluidization.py (umf_wen_yu, grid_pressure_drop, seal_leg_height),
validated in tests/test_gas_solid_ops.py (all checks pass, including the
Perry Example 1 anchors). Cyclone sizing itself (cut diameter, five-loss
pressure drop) is available in scripts/cyclones.py; the number of spirals
N_s and the grade-efficiency curve must be read from Perry Figs. 17-38/17-39.
