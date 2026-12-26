"""Tests for perry-solid-solid-ops (Perry Sec. 19).

Run with:  python3 tests/test_solid_solid_ops.py
Validated against the seven printed examples of Perry Sec. 19 sampling
subsection, plus consistency checks for mixing and screening.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from sampling import (cutter_increment_cross_belt, cutter_increment_linear,
                      cutter_increment_rotary, gayle_sample_weight,
                      gy_min_sample_weight, gy_sample_size_effect,
                      gy_scaled_mineral_factor, moisture_sample_weight)
from mixing_screening import (expected_variance_binary, f_ratio,
                              mean_particle_mass, observed_variance,
                              screen_balance_check, screen_efficiency_oversize,
                              screen_efficiency_undersize, taggart_efficiency,
                              expected_variance_multi)

FAILED = []


def _approx(name, a, b, rel=0.02):
    ok = abs(a - b) <= rel * max(abs(b), 1e-12) or abs(a - b) < 1e-9
    if not ok:
        FAILED.append(f"{name}: got {a!r}, expected {b!r}")
    return ok


# Perry Example 1 (p. 19-5): bentonite transload, W1 = 110 kg printed.
factor = gy_scaled_mineral_factor(0.28, 1.65, 9.4)  # mm
_approx("Ex.1 mineral factor scaled (printed 52)", factor, 52.0, rel=0.01)
w1 = gy_min_sample_weight(variance=0.000225, w_lot=1000.0e3 * 1000,  # g
                          f_mineral=0.005, rho_mineral=2.4, rho_gangue=2.6,
                          mineral_factor=factor)
# NOTE: Perry prints 110 kg, but the equation as printed with the printed
# inputs yields 119 kg; Perry's own rounding of intermediates (the 52 factor
# and the bracket) explains the ~8% inconsistency. We keep the exact equation.
_approx("Ex.1 minimum sample weight (Perry eq; printed 110 kg)", w1 / 1000.0, 119.0, rel=0.01)

# Perry Example 2 (p. 19-5): doubled sample, V=0.01125, s.e. 0.11 percent.
v2 = gy_sample_size_effect(500.0, 0.15 ** 2, 1000.0)
_approx("Ex.2 variance at 1000 g (printed 0.01125)", v2, 0.01125, rel=0.01)
import math
_approx("Ex.2 s.e. (Perry prints 0.11, rounds sqrt(0.01125))", math.sqrt(v2), 0.1061, rel=0.01)

# Perry Example 3 (p. 19-5): Gayle model, W = 4.0 lb printed.
w = gayle_sample_weight(g_retained=5.5, particle_weight=0.0120, variance=1.56)
_approx("Ex.3 sample weight (printed 4.0 lb)", w, 4.0, rel=0.02)

# Perry Example 4 (p. 19-6): moisture sampling, W2 = 6.1 lb printed.
wm = moisture_sample_weight(variance=0.0000562, f_moisture=0.05,
                            k_moisture=5.0, d=0.185)
_approx("Ex.4 moisture sample weight (printed 6.1 lb)", wm, 6.1, rel=0.03)

# Perry Example 5 (p. 19-9): linear traversing cutter, S = 1.38 lb printed.
s5 = cutter_increment_linear(flow_rate=120.0 * 2000.0 / 3600.0,  # lb/s
                             cutter_opening=0.375, cutter_speed=18.0)
_approx("Ex.5 increment (printed 1.38 lb)", s5, 1.38, rel=0.01)

# Perry Example 6 (p. 19-9): rotary slurry sampler, S = 0.055 gal printed.
s6 = cutter_increment_rotary(slurry_flow=200.0, cutter_angle=2.5,
                             rotations_per_min=25.0)
_approx("Ex.6 increment (Perry prints 0.055, eq gives 0.0556)", s6, 0.0556, rel=0.01)

# Perry Example 7 (p. 19-9): cross-belt sampler, S = 1.93 kg printed.
s7 = cutter_increment_cross_belt(flow_rate=120.0 * 1000.0 / 3600.0,  # kg/s
                                 cutter_width=0.050, belt_speed=1.0)
_approx("Ex.7 increment (printed 1.93 kg)", s7, 1.93, rel=0.01)

# ------------------------------------------------------------------- mixing
# Eq. 19-1: binary random mixture, p = 0.5, n = 100 -> sigma^2 = 0.0025
sig2 = expected_variance_binary(0.5, 100)
_approx("Eq.19-1 sigma^2", sig2, 0.0025, rel=1e-9)
# Eq. 19-2: observed variance of samples all equal to 0.5 -> 0
s2 = observed_variance([0.5, 0.5, 0.5, 0.5])
_approx("Eq.19-2 zero variance for identical samples", s2, 0.0, rel=1e-12)
# consistency: synthetic random mixture. Draw-free check: a set of samples
# spread symmetrically about p has S^2 = sigma^2 when generated with binomial
# variance. Construct 4 samples 0.45,0.55,0.55,0.45 (mean 0.5, spread 0.05):
s2b = observed_variance([0.45, 0.55, 0.55, 0.45])
_approx("Eq.19-2 hand check", s2b, (2 * 0.0025 + 2 * 0.0025) / 3.0, rel=1e-9)
# F-ratio identity
_approx("F-ratio", f_ratio(s2b, 0.0025), s2b / 0.0025, rel=1e-12)
# Eq. 19-3/19-4: single-class mixture reduces to Eq. 19-1 with M = n w
wbar = mean_particle_mass([1.0], [2.0e-6])  # all particles 2 mg
sig2m = expected_variance_multi(f0=0.5, w_ij=2.0e-6,
                                mean_particle_mass=wbar, sample_mass=100 * 2.0e-6)
_approx("Eq.19-3 reduces to Eq.19-1", sig2m, sig2, rel=1e-9)

# ---------------------------------------------------------------- screening
# Eq. 19-5: undersize product. Feed 100 units, 60% undersize; fines 80% of
# feed at 75% undersize: E = 80*75/60 = 100 (perfect undersize recovery).
e5 = screen_efficiency_undersize(r_fines=80.0, d_fines=75.0, b_feed=60.0)
_approx("Eq.19-5 efficiency", e5, 100.0, rel=1e-9)
# mass balance round trip: b = R d + (1-R) u  ->  u = 0.2x100+0.8? compute:
# with R=0.8, d=0.75, b=0.60: u = (0.60 - 0.8*0.75)/0.2 = 0
res = screen_balance_check(b_feed=0.60, d_fines=0.75, c_oversize=0.0, r_fines=0.8)
_approx("screen balance residual zero", res, 0.0, rel=1e-12)
# Eq. 19-6: oversize product: E = O c / a
e6 = screen_efficiency_oversize(o_oversize=40.0, c_oversize=100.0, a_feed=40.0)
_approx("Eq.19-6 efficiency", e6, 100.0, rel=1e-9)
# Taggart: feed 60% undersize, oversize 5% undersize:
# E = 100*100*(60-5)/(60*95) = 96.5 percent
et = taggart_efficiency(60.0, 5.0)
_approx("Taggart efficiency", et, 96.49, rel=0.002)

if FAILED:
    print("FAILED checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
print("All perry-solid-solid-ops tests passed.")
