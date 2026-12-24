# Teaching question bank: psychrometry and solids drying (Perry Sec. 12)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why are the wet-bulb and adiabatic-saturation temperatures
essentially the same for the air-water system but different for most other
gas-vapor systems?
*(Perry pp. 12-3/12-4)* - Because the psychrometric ratio h/(k' c_s) is
experimentally ~ 1 for air-water, making Eqs. (12-1b) and (12-2) identical.
For other systems the ratio differs from 1 (Chilton-Colburn, Eq. 12-3), so
the evaporating-surface temperature is not constant and point-to-point
calculation is needed.

**Q2.** During the constant-rate period, what controls the drying rate and
why is it independent of the nature of the solid?
*(Perry p. 12-31/12-32)* - External heat/mass transfer to a fully wet
surface: the mechanism is evaporation from a water surface (Eq. 12-25),
independent of the solid as long as internal moisture movement keeps the
surface saturated.

**Q3.** What physically happens at the critical moisture content?
*(Perry pp. 12-31/12-33)* - Wet spots appear on the surface; internal
moisture movement can no longer keep the whole surface saturated. The
value depends on thickness, drying rate and history (Table 12-7 is
approximate).

**Q4.** Why does Perry give two different falling-rate equations, and how
do you choose between them?
*(Perry p. 12-33, Table 12-6)* - Eq. (12-34) assumes Fickian liquid
diffusion (single-phase solids: soap, gelatin, wood below fiber
saturation); Eq. (12-36) assumes capillary flow (granular beds: sand,
pigments, minerals). Choose from the material class and confirm with
drying tests.

**Q5.** In convective drying, why does the surface sit at the wet-bulb
temperature during the constant-rate period, and what changes if radiation
or conduction contributes?
*(Perry p. 12-32)* - Heat and mass transfer balance at a saturated
surface; with convection only, that balance pins the surface at t_w.
Adding radiation or hot-surface conduction raises the surface temperature
(between t_w and the boiling point) and increases the rate.

## Applied numerical (G - Generate level)

**Q6.** Dry-bulb 85 F, wet-bulb 72 F: compute the absolute humidity with
h/k' = 0.221.
*(Perry Example 1: H = 0.0140 lb/lb; t_as = 72.1 F, ~ t_w.)*

**Q7.** Air at 80 F dry-bulb, 67 F wet-bulb: find H, RH, dew point and
enthalpy, and compare with the psychrometric chart.
*(Perry Example 2: H ~ 0.011 lb/lb, RH ~ 51%, dew point 60.3 F, h ~ 31.5
Btu/lb.)*

**Q8.** A 5-cm bed of granular material (rho_s = 600 kg/m3, W_c = 0.15,
W_e = 0.02 dry basis) is dried at t = 140 F, t_w = 100 F with h = 30
W/m2-K. Estimate the constant-rate time from W_1 = 0.30.
*(theta_c = lambda rho d (W1-Wc)/(h dT) ~ 1.6e4 s ~ 4.5 h.)*

**Q9.** Continuing to W = 0.05 with D_t = 2e-9 m2/s (d = half thickness
2.5 cm): how long is the diffusion-controlled falling-rate period?
*(Eq. 12-34: theta_f = 4 d2/(D pi2) ln(0.13/0.03) ~ 1.9e5 s ~ 52 h; the falling-rate period dominates the schedule, as Perry notes, p. 12-33.)*

## Interpretation (I - Interpret level)

**Q10.** Your product must reach 3% moisture (dry basis) but the
equilibrium moisture content at the drying-air condition is 5%. What do
you tell the designer?
*(Perry p. 12-34/12-27)* - The target is unreachable at that air
condition: lower the air humidity (deeper dew point), raise its
temperature, or accept a higher final moisture. Equilibrium moisture, not
kinetics, sets the floor.

## Common mistakes to diagnose

- Using wet-bulb temperature for non-air-water systems where t_w != t_as
  (psychrometric ratio, Perry p. 12-4).
- Mixing wet and dry basis moisture contents.
- Applying the constant-rate equation when W_1 < W_c (all falling-rate).
- Reading critical moisture from Table 12-7 without accounting for the
  user's bed thickness and drying rate (Perry p. 12-34 warns the tabulated
  values shift).
