"""Tests for perry-gas-solid-ops (Perry Sec. 17).

Run with:  python3 tests/test_gas_solid_ops.py
No external test framework needed; plain assertions.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from fluidization import (G, archimedes, grid_pressure_drop,
                          harmonic_mean_size, richardson_zaki, seal_leg_height,
                          umf_wen_yu)
from cyclones import (cyclone_cut_diameter, cyclone_pressure_drop,
                      minimum_collected_diameter, settling_chamber_efficiency)

FAILED = []


def _approx(name, a, b, rel=0.02):
    ok = abs(a - b) <= rel * max(abs(b), 1e-12) or abs(a - b) < 1e-9
    if not ok:
        FAILED.append(f"{name}: got {a!r}, expected {b!r} (rel tol {rel})")
    return ok


# ---------------------------------------------------------------- fluidization

# Wen-Yu U_mf: validated on Perry's own statements about magnitude and by
# the small-Re (laminar) limit consistency. Perry gives no numeric example
# for U_mf; the correlation itself is printed on p. 17-4.
# Case: 150 micron FCC catalyst, rho_p = 1500 kg/m3, air at ambient.
dp = 150e-6
rhop, rhof, mu = 1500.0, 1.2, 1.8e-5
ar = archimedes(dp, rhop, rhof, mu)
umf = umf_wen_yu(dp, rhop, rhof, mu)
# laminar limit: Re_mf -> Ar/1650 for small Ar (Wen-Yu asymptote), so
# U_mf ~ dp^2 (rhop-rhof) g / (1650 mu)
umf_lam = dp ** 2 * (rhop - rhof) * G / (1650.0 * mu)
_approx("Ar magnitude (p.17-4)", ar, 183.7, rel=0.01)  # hand check
_approx("Umf plausible range 1-3 cm/s", umf, 0.0177, rel=0.5)
_approx("Umf vs laminar asymptote", umf / umf_lam, 1.0, rel=0.03)

# harmonic mean size (p. 17-2): two-size mixture check
dm = harmonic_mean_size([0.5, 0.5], [100.0, 50.0])
_approx("harmonic mean 50/50 of 100 and 50", dm, 1 / (0.5 / 100 + 0.5 / 50), rel=1e-9)

# Richardson-Zaki (p. 17-4): eps=1 returns U_t, monotone in eps
u = richardson_zaki(1.0, 4.6, 0.6)
_approx("R-Z eps=0.6", u, 1.0 * 0.6 ** 4.6, rel=1e-9)
assert richardson_zaki(1.0, 4.6, 1.0) == 1.0
assert richardson_zaki(1.0, 4.6, 0.9) > u

# Entrainment constant form (p. 17-6): K* prefactor exponential only
from fluidization import entrainment_rate_constant
k = entrainment_rate_constant(0.5, 2.0)
_approx("K* exponential 23.7 exp(-5.4*0.25)", k, 23.7 * math.exp(-1.35), rel=1e-9)

# Grid pressure drop (p. 17-6): u=30 m/s, air
dpg = grid_pressure_drop(30.0, 1.2)
_approx("grid dP", dpg, 30.0 ** 2 * 1.2 / (0.64 * 2 * G), rel=1e-9)

# Perry Example 1 "Length of Seal Leg", pp. 17-12/17-13: printed answers
# P_total = 11.8 kPa, H = 1.9 m, bottom at 3.4 m above distributor,
# recommended 4.6 m.
res = seal_leg_height(rho_bed=1100.0, rho_leg=650.0, submergence=0.9,
                      dp_cyclone=1.4e3, dp_outlet=0.7e3)
_approx("Perry Ex.1 total pressure (kPa)", res["p_total"] / 1000.0, 11.8, rel=0.02)
_approx("Perry Ex.1 dip-leg solids height (m)", res["height"], 1.9, rel=0.03)
# Perry: bottom of separator pot at least H + 1.5 m above the distributor
# (the leg bottom is 1.5 m above the constriction plate), printed 3.4 m.
_approx("Perry Ex.1 pot elevation (m)", res["height"] + 1.5, 3.4, rel=0.03)

# ------------------------------------------------------------------- cyclones

# Gravity settling chamber, Eq. 17-1 and 17-2 (pp. 17-26/27).
eta = settling_chamber_efficiency(ut=0.30, length=5.0, height=2.0, v_gas=1.5)
_approx("settling chamber eta (Eq.17-1)", eta, 0.30 * 5.0 / (2.0 * 1.5), rel=1e-9)
eta_q = settling_chamber_efficiency(ut=0.30, length=5.0, height=2.0,
                                    q=1.5 * 2.0 * 3.0, width=3.0)
_approx("settling chamber eta via q (Eq.17-1)", eta_q, eta, rel=1e-9)
assert settling_chamber_efficiency(1.0, 100.0, 1.0, v_gas=0.01) == 1.0  # capped

# Eq. 17-2: minimum collected diameter, air, big chamber
dmin = minimum_collected_diameter(mu=1.8e-5, q=1.0, width=2.0, length=8.0,
                                  rhop=2600.0, rhog=1.2)
d_stokes = (18 * 1.8e-5 * 1.0 / (G * 2.0 * 8.0 * (2600 - 1.2))) ** 0.5
_approx("D_p,min (Eq.17-2)", dmin, d_stokes, rel=1e-9)
# consistency: a particle of exactly dmin settles at ut giving eta=1
ut_dmin = dmin ** 2 * (rhop - 1.2) * G / (18e-5)
eta_dmin = settling_chamber_efficiency(ut_dmin, 8.0, 2.0, q=1.0, width=2.0)
_approx("eta=1 for D_p,min particle", eta_dmin, 1.0, rel=1e-6)

# Cyclone cut diameter, p. 17-28 (Zenz/PSRI). No printed numeric example;
# validated by dimensional consistency: D_ph scales as sqrt(mu) and 1/sqrt(v).
dph = cyclone_cut_diameter(mu=1.8e-5, bc=0.15, ns=5.0, vmax=15.0,
                           rhop=2600.0, rhog=1.2)
dph_2mu = cyclone_cut_diameter(2 * 1.8e-5, 0.15, 5.0, 15.0, 2600.0, 1.2)
dph_2v = cyclone_cut_diameter(1.8e-5, 0.15, 5.0, 30.0, 2600.0, 1.2)
_approx("D_ph scales as sqrt(mu)", dph_2mu / dph, math.sqrt(2.0), rel=1e-9)
_approx("D_ph scales as 1/sqrt(v)", dph_2v / dph, 1 / math.sqrt(2.0), rel=1e-9)
assert 5e-6 < dph < 20e-6  # plausible cut for these conditions

# Cyclone pressure drop, five-loss method (pp. 17-28/29). Validate the
# individually printed loss formulas on a small reference case.
rhog = 1.2
vm = 15.0
a_in, a_out = 0.09, 0.05
l = cyclone_pressure_drop(rhog=rhog, vm=vm, a_in=a_in, a_out=a_out,
                          f_friction=0.005, ds=0.4, ns=5.0,
                          loading=0.0, vm_vessel=0.0,
                          v_exit=vm * a_in / a_out, vc=3.0,
                          inside_vessel=False)
# loss 2 with zero loading = 0
_approx("loss2 zero loading", l["particle_acceleration"], 0.0, rel=1e-12)
# loss 4: rho v_c^2/2
_approx("loss4 flow reversal", l["flow_reversal"], 1.2 * 9.0 / 2.0, rel=1e-9)
# exit contraction printed formula
v_exit = vm * a_in / a_out
l["exit_contraction"]
approx_exit = 0.5 * rhog * (v_exit ** 2 - 3.0 ** 2 + 0.35 * v_exit ** 2)
_approx("loss5 exit contraction formula", l["exit_contraction"], approx_exit, rel=0.03)
# loading effect: loss 2 = L vm^2 for small particles (vp = gas velocity)
l2 = cyclone_pressure_drop(rhog, vm, a_in, a_out, 0.005, 0.4, 5.0,
                           loading=1.0, v_exit=v_exit, vc=3.0,
                           inside_vessel=False)
_approx("loss2 with loading", l2["particle_acceleration"], 1.0 * vm ** 2, rel=1e-9)
assert l2["total"] > l["total"]

# K table (Table 17-3, p. 17-28) interpolation
from cyclones import _k_factor
_approx("K(0)", _k_factor(0.0), 0.50, rel=1e-9)
_approx("K(0.1)", _k_factor(0.1), 0.47, rel=1e-9)
_approx("K(0.4)", _k_factor(0.4), 0.35, rel=1e-9)
_approx("K(0.05) interpolated", _k_factor(0.05), 0.485, rel=1e-9)

# ---------------------------------------------------------------------- report
if FAILED:
    print("FAILED checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
print("All perry-gas-solid-ops tests passed.")
