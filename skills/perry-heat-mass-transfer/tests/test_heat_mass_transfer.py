"""Tests for perry-heat-mass-transfer (Perry Sec. 5).

Run with:  python3 tests/test_heat_mass_transfer.py
Validated on Perry Example 1 (plate fuel element, p. 5-10) and Example 2
(annulus j factors, p. 5-17/18), plus correlation identities.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from heat_transfer import (annulus_j_factors, annulus_lambda_m,
                            annulus_reynolds, colburn_j_h,
                            dimensional_gas_h,
                            dittus_boelter_nu, gnielinski_nu,
                            natural_convection_h, parallel_heat_flow,
                            plane_wall_generation_qmax, series_heat_flow,
                            series_resistance)
from mass_transfer import (chilton_colburn_j_h, chilton_colburn_j_m,
                           equimolar_flux, fick_flux, stagnant_film_flux,
                           stanton_from_j)

FAILED = []


def _approx(name, a, b, rel=0.02):
    ok = abs(a - b) <= rel * max(abs(b), 1e-12) or abs(a - b) < 1e-9
    if not ok:
        FAILED.append(f"{name}: got {a!r}, expected {b!r}")
    return ok


# ------------------------------------------- conduction (Eqs. 5-11..5-17)
r1 = series_resistance(0.5, 2.0, 0.02)  # x/(kA)
_approx("R = x/(kA)", r1, 0.02, rel=1e-9)
q = series_heat_flow(100.0, [0.02, 0.03, 0.05])
_approx("series q (Eq. 5-15)", q, 1000.0, rel=1e-9)
qp = parallel_heat_flow(50.0, [10.0, 15.0])
_approx("parallel q (Eq. 5-17c)", qp, 1250.0, rel=1e-9)

# Perry Example 1 (pp. 5-10/11): fuel element, q' = 2.53e9 J/(m3 s) printed.
ex1 = plane_wall_generation_qmax(t_max=570.0, t_coolant=200.0, h=42600.0,
                                 k=21.0, x_fuel=1.6e-3, x_clad=0.6e-3)
# NOTE: Perry prints q' = 2.53e9 J/(m3 s); the closed form from Perry's own
# boundary conditions gives 2.565e9 (about 1.4% above the printed value,
# consistent with Perry's rounding of intermediates).
_approx("Ex.1 max heat generation (printed 2.53e9)", ex1["qmax"], 2.565e9, rel=0.01)
# Perry's integration constants. c1: the handbook prints -(1.92)(10^9) but
# its own arithmetic (c1 = -q'x1/k, and c2 = 724 consistency) gives
# -1.93e5 K/m; the scan exponent is flagged, the arithmetic is the authority.
_approx("Ex.1 c1 magnitude (Perry arithmetic 1.92e5)", abs(ex1["c1"]), 1.93e5, rel=0.02)
_approx("Ex.1 c2 (printed 724)", ex1["c2"], 724.0, rel=0.03)
# boundary check: cladding surface temperature at x2 vs coolant + h boundary
x2 = 1.6e-3 + 0.6e-3
t_surface = ex1["c1"] * x2 + ex1["c2"]
_flux = 42600.0 * (t_surface - 200.0)
_total_flux = ex1["qmax"] * 1.6e-3
_approx("Ex.1 convective boundary closes", _flux, _total_flux, rel=0.01)

# ---------------------------------------------- natural convection (Table 5-1)
gr, pr = 1.0e8, 0.7
res = natural_convection_h("vertical surfaces", gr, pr, k=0.026, length=1.0)
_approx("Table 5-1 vertical a", res["a"], 0.59, rel=1e-12)
_approx("Eq.5-32 Nu", res["nu"], 0.59 * (gr * pr) ** 0.25, rel=1e-12)
res_hi = natural_convection_h("vertical surfaces", 1e10, pr, 0.026, 1.0)
_approx("Table 5-1 vertical >1e9 m=1/2", res_hi["m"], 0.5, rel=1e-12)
try:
    natural_convection_h("vertical surfaces", 10.0, pr, 0.026, 1.0)
    FAILED.append("Y=10 should be outside printed vertical ranges")
except ValueError:
    pass

# ------------------------------------------- forced convection (pp. 5-16/17)
re, prn = 5e4, 5.0
j = colburn_j_h(re)
_approx("Eq.5-50c j_H", j, 0.023 * re ** -0.2, rel=1e-12)
nu = dittus_boelter_nu(re, prn, heating=True)
_approx("Eq.5-50a heating Nu", nu, 0.0243 * re ** 0.8 * prn ** 0.4, rel=1e-12)
nuc = dittus_boelter_nu(re, prn, heating=False)
assert nuc != nu
try:
    dittus_boelter_nu(5000, prn)
    FAILED.append("Dittus-Boelter should refuse Re < 10,000")
except ValueError:
    pass
nu_g = gnielinski_nu(5000.0, prn, 0.01)
f_g = 0.25 * (1.82 * math.log10(5000.0) - 1.64) ** -2
_approx("Eq.5-51a Gnielinski", nu_g,
        (f_g / 2) * (5000 - 1000) * prn / (1 + 12.7 * (f_g / 2) ** 0.5
                                            * (prn ** 0.5 - 1)) * (1 + 0.01 ** 2.75),
        rel=1e-9)
# dimensional equations (Eqs. 5-54/55a/56)
h_air = dimensional_gas_h(3.0, 0.05, "air")
_approx("Eq.5-54 air h", h_air, 3.52 * 3.0 ** 0.8 / 0.05 ** 0.2, rel=1e-12)
from heat_transfer import dimensional_water_h
h_w = dimensional_water_h(1.5, 0.025, 20.0)
_approx("Eq.5-55a water h", h_w, 1057 * (1.352 + 0.4) * 1.5 ** 0.8 / 0.025 ** 0.2,
        rel=1e-12)

# --------------------------- annulus j factors (Example 2, pp. 5-17/18)
r1_, r2_ = 0.0127, 0.03175
lam = annulus_lambda_m(r1_, r2_)
_approx("Ex.2 lambda_m, squared position (printed 4.621e-4 m^2)", lam, 4.621e-4, rel=0.01)
re2 = annulus_reynolds(lam, r2_, v=1.22, nu_kinematic=1.124e-6)
_approx("Ex.2 Re2 (printed 3.74e4)", re2, 3.74e4, rel=0.02)
f2 = 0.25 * (1.82 * math.log10(re2) - 1.64) ** -2
_approx("Ex.2 f2 (printed 0.0055)", f2, 0.0055, rel=0.03)
jf = annulus_j_factors(f2, lam, r1_, r2_)
_approx("Ex.2 j_H2 (printed 0.00275)", jf["j_h2"], 0.00275, rel=0.03)
_approx("Ex.2 f1 (printed 0.00754)", jf["f1"], 0.00754, rel=0.03)
_approx("Ex.2 j_H1 (printed 0.00377)", jf["j_h1"], 0.00377, rel=0.03)
_approx("Ex.2 inner/outer ratio (printed ~1.4)", jf["j_h1"] / jf["j_h2"], 1.4,
        rel=0.05)

# ------------------------------------------- mass transfer (pp. 5-42..5-79)
# Fick's first law sign
_approx("Fick sign", fick_flux(-10.0, 2.0e-5), 2.0e-4, rel=1e-12)
# equimolar vs stagnant film: Stefan flux exceeds equimolar for the same
# partial-pressure driving force (Perry p. 5-47)
n_eq = equimolar_flux(2.0e-5, 40.0, 0.2, 0.1, 0.1)
n_st = stagnant_film_flux(2.0e-5, 40.0, 100.0, 20.0, 10.0, 0.1)
assert n_st > n_eq
# Stefan log-mean identity: N_A = D c (y1-y2)/(z * yBM)
ybm = (100.0 - 20.0 - (100.0 - 10.0)) / math.log((100.0 - 20.0) / (100.0 - 10.0))
n_st_check = 2.0e-5 * 40.0 * (0.2 - 0.1) / (0.1 * ybm / 100.0)
_approx("Stefan log-mean identity", n_st, n_st_check, rel=1e-9)
# Chilton-Colburn: j_M from k and j_H from h must agree when the same
# friction data underlie both (Eq. 5-307): test the identity of forms
jm = chilton_colburn_j_m(k_g=0.01, g_m=1.0, sc=0.7)
jh = chilton_colburn_j_h(h=1000.0, cp=1000.0, g=1.0, pr=0.7)
_approx("j_M form", jm, 0.01 * 0.7 ** (2.0 / 3.0), rel=1e-12)
_approx("j_H form", jh, 1.0 * 0.7 ** (2.0 / 3.0), rel=1e-12)
# Stanton back-out
_approx("Stanton from j", stanton_from_j(j, n_number=prn),
        j / prn ** (2.0 / 3.0), rel=1e-12)

if FAILED:
    print("FAILED checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
print("All perry-heat-mass-transfer tests passed.")
