# Example 2026-12-26: Plate fuel element rating and double-pipe annulus sizing

Validated worked example with AGIR trace, following the template of the
perry-* skill collection. Source: Perry 7th ed., Sec. 5, Examples 1 and 2.

## ANALYSE
(a) A plate-type nuclear fuel element (U-Zr alloy, 3.2 mm thick, clad each
side with 0.6 mm zirconium) is cooled by water at 200 C with
h = 42600 J/(m2 s K); the fuel centerline must not exceed 570 C. What is
the maximum heat generation? (Perry Example 1, p. 5-10.)
(b) Water flows at 1.22 m/s in the annulus of a double-pipe heat
exchanger (D1 = 1 in, D2 = 2.5 in) at 15.6 C. Compare the j factors of
the two walls. (Perry Example 2, p. 5-17.)

## GENERATE
**(a) Fuel element (Example 1):** the closed form from Perry's three
boundary conditions,
q' = (t_max - t_coolant)/[(x1/k)(x2 - x1/2) + x1/h]
= 370/[(1.6e-3/21)(1.4e-3) + 1.6e-3/42600] = 2.565e9 J/(m3 s)
(Perry prints 2.53e9; about 1.4 percent below the exact value,
consistent with Perry's rounding). Cladding profile constants:
c1 = -q'x1/k = -1.95e5 K/m (the handbook prints the exponent 10^9; its
own arithmetic and c2 require 10^5 - documented), c2 = 724 C (printed).
The convective boundary closes to better than 1 percent.

**(b) Annulus (Example 2):** lambda_m = (r2^2 - r1^2)/(2 ln(r2/r1))
= 4.621e-4 m^2 (Perry's printed value; note lambda_m is the SQUARED
max-velocity position - the printed equation is garbled but the example
numbers fix the form). Re2 = 2(r2^2 - lambda_m)V/(r2 nu) = 3.73e4
(printed 3.74e4); Filonenko f2 = 0.0056 (printed 0.0055);
j_H2 = f2/2 = 0.0028 (printed 0.00275); Eq. (5-63):
f1 = 0.0075 (printed 0.00754), j_H1 = 0.0038 (printed 0.00377).
Inner-wall coefficient about 40 percent above the outer wall (printed).

## INTERPRET
(a) The fuel rating is set by the sum of a conduction term and a
convection term; the cladding contributes only 20 percent of the total
resistance here, so the coolant film dominates. (b) The annulus analysis
shows why the inner tube of a double-pipe exchanger transfers heat better
than the outer wall at the same mass velocity - a design lever the
equipment skills rely on.

## REPORT
Scripts: scripts/heat_transfer.py (plane_wall_generation_qmax,
annulus_lambda_m, annulus_reynolds, annulus_j_factors), validated in
tests/test_heat_mass_transfer.py together with the Table 5-1 natural
convection constants, the turbulent-transition correlation identities and
the Stefan/equimolar flux cross-checks of scripts/mass_transfer.py.
