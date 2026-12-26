"""Tests for perry-thermodynamics (Perry Sec. 4).

Run with:  python3 tests/test_thermodynamics.py
Validated on Perry's printed Examples 1 (phase rule), 2 (single-reaction
equilibrium) and 4 (lost-work analysis), plus internal consistency checks.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from residual_properties import (b0, b1, cubic_z, db0_dtr, db1_dtr,
                                 pitzer_ln_phi, pitzer_residual, pitzer_z)
from vle_reaction import (equilibrium_constant, gibbs_duhem_check,
                          ideal_work, lost_work, margules_ln_gamma,
                          phase_rule, poynting_factor, raoults_k,
                          single_reaction_extent, vle_phi_i)

FAILED = []


def _approx(name, a, b, rel=0.02):
    ok = abs(a - b) <= rel * max(abs(b), 1e-12) or abs(a - b) < 1e-9
    if not ok:
        FAILED.append(f"{name}: got {a!r}, expected {b!r}")
    return ok


# --------------------------------------------- Pitzer correlation (pp. 4-20)
tr = 0.85
_approx("B0 Eq.4-208", b0(tr), 0.083 - 0.422 / tr ** 1.6, rel=1e-12)
_approx("B1 Eq.4-209", b1(tr), 0.139 - 0.172 / tr ** 4.2, rel=1e-12)
# derivative consistency by finite differences (validates the flagged
# exponent ambiguity of the printed Eq. 4-211)
h = 1e-4
fd0 = (b0(tr + h) - b0(tr - h)) / (2 * h)
fd1 = (b1(tr + h) - b1(tr - h)) / (2 * h)
_approx("dB0/dTr finite diff", db0_dtr(tr), fd0, rel=2e-3)
_approx("dB1/dTr finite diff (flagged exponent)", db1_dtr(tr), fd1, rel=2e-3)

# Z and ln phi at a typical processing condition (propane-like):
tc, pc, om = 369.8, 42.5e5, 0.152
z = pitzer_z(350.0, 10e5, tc, pc, om)
lnphi = pitzer_ln_phi(350.0, 10e5, tc, pc, om)
_approx("Z = 1 + ln phi identity (Eqs. 4-204/205)", z, 1.0 + lnphi, rel=1e-12)
assert 0.7 < z < 1.0
res = pitzer_residual(350.0, 10e5, tc, pc, om)
# residual enthalpy must be negative for an attractive fluid below Tc
assert res["hr"] < 0
# ideal-gas limit: ln phi -> 0 as P -> 0
assert abs(pitzer_ln_phi(350.0, 1.0, tc, pc, om)) < 1e-6  # ln phi -> 0 as P -> 0

# ----------------------------------------------- cubic EOS (Eq. 4-30, p. 4-21)
# The critical point is a triple root (ill-conditioned by construction),
# so validation is by EOS polynomial residual and behavior checks.
t = 0.85 * tc
p = 0.5 * pc
zv = cubic_z(t, p, tc, pc, om, "PR", "vapor")
zl = cubic_z(t, p, tc, pc, om, "PR", "liquid")
# recompute A*, B* to check the roots satisfy the EOS polynomial
from residual_properties import EOS_CONSTANTS, _alpha, _z_cubic_residual
om_a, om_b = EOS_CONSTANTS["PR"][2], EOS_CONSTANTS["PR"][3]
a = om_a * _alpha(om, t / tc, "PR") * 8.314 ** 2 * tc ** 2 / pc
b = om_b * 8.314 * tc / pc
a_s, b_s = a * p / (8.314 * t) ** 2, b * p / (8.314 * t)
if abs(_z_cubic_residual(zv, a_s, b_s)) > 1e-9:
    FAILED.append(f"PR vapor root not an EOS root: residual {_z_cubic_residual(zv, a_s, b_s)}")
if abs(_z_cubic_residual(zl, a_s, b_s)) > 1e-9:
    FAILED.append(f"PR liquid root not an EOS root: residual {_z_cubic_residual(zl, a_s, b_s)}")
assert zv > zl
assert 0.1 < zv < 1.0 and zl < 0.15
# agreement with the virial/Pitzer Z at a low reduced pressure
p_lo = 0.05 * pc
z_cub = cubic_z(t, p_lo, tc, pc, om, "PR", "vapor")
z_pit = pitzer_z(t, p_lo, tc, pc, om)
if abs(z_cub - z_pit) > 0.05:
    FAILED.append(f"cubic vs Pitzer Z at low Pr: {z_cub} vs {z_pit}")
# supercritical: single root, vapor-like
zsc = cubic_z(1.2 * tc, 2.0 * pc, tc, pc, om, "PR", "vapor")
assert 0.3 < zsc < 1.2
# ideal-gas limit
assert abs(cubic_z(t, 1e-3 * pc, tc, pc, om, "PR", "vapor") - 1.0) < 0.01

# --------------------------------------------------- phase rule (Example 1)
_approx("Ex.1a F=2 (binary VLE)", phase_rule(2, 2, 0), 2, rel=1e-12)
_approx("Ex.1b F=4 (reacting gas)", phase_rule(1, 5, 2), 4, rel=1e-12)

# ------------------------------------------- VLE helpers (pp. 4-25/26/22)
# Poynting factor: small for liquids at moderate overpressure
pf = poynting_factor(1.0e-4 / 1000.0 * 0.1, 2e5, 1e5, 300.0)  # order check only
assert 1.0 < pf < 1.02
_approx("Raoult K", raoults_k(0.5e5, 1e5), 0.5, rel=1e-12)
# Margules: symmetric two-suffix limit A12=A21=B reproduces ln gamma = B x^2
mg = margules_ln_gamma(0.3, 0.5, 0.5)
_approx("Margules symmetric ln gamma1", mg["ln_gamma1"], 0.5 * 0.7 ** 2, rel=1e-12)
# infinite dilution: ln gamma1(x1=0) = A12
mg0 = margules_ln_gamma(0.0, 0.7, 0.4)
_approx("Margules infinite dilution ln gamma1 = A12", mg0["ln_gamma1"], 0.7, rel=1e-9)
# Gibbs/Duhem consistency: a Margules pair satisfies Eq. (4-289) identically
resid = gibbs_duhem_check(0.4, None, None,
                          model=lambda x: (lambda d: (d["ln_gamma1"], d["ln_gamma2"]))(
                              margules_ln_gamma(x, 0.7, 0.4)))
if abs(resid) > 1e-6:
    FAILED.append(f"Gibbs/Duhem residual for Margules model: {resid}")
# ideal-gas Phi: pbar_bi=0 reduces to the Poynting factor alone
ph = vle_phi_i(0.0, 0.0, 1e5, 1.01e5, 8.9e-5, 300.0)
_approx("Phi ideal gas = Poynting", ph,
        math.exp(-8.9e-5 * 1e3 / (8.314 * 300.0)), rel=1e-9)

# ------------------------------------- reaction equilibrium (Example 2, p. 4-32)
k = equilibrium_constant(-2680.0, 1000.0)
_approx("Ex.2 K (printed 1.38)", k, 1.38, rel=0.005)
out = single_reaction_extent([3.0, 1.0, 2.0, 1.0], [-1, -1, 1, 1], k)
# NOTE: Perry prints eps = 0.258, but the printed equation with the printed
# inputs yields 0.2545; Perry's printed y's are consistent with ~0.254-0.26.
# The exact equation is kept and the handbook rounding documented.
_approx("Ex.2 extent (Perry prints 0.258, eq gives 0.2545)", out["eps"], 0.2545, rel=0.005)
y = out["y"]
_approx("Ex.2 y_CO (printed 0.391)", y[0], 0.391, rel=0.005)
_approx("Ex.2 y_H2O (printed 0.106)", y[1], 0.106, rel=0.01)
_approx("Ex.2 y_CO2 (printed 0.323)", y[2], 0.323, rel=0.005)
_approx("Ex.2 y_H2 (printed 0.180)", y[3], 0.180, rel=0.005)
_approx("Ex.2 mole balance", sum(out["n"]), 7.0, rel=1e-9)

# ------------------------------------- lost-work analysis (Example 4, p. 4-36)
# Basis 1 mol entering air; x = 0.8636 mol N2 product, 0.1364 mol O2.
x = 0.8636
w_ideal = ideal_work(
    h_products=[(13460.0, 0.1364), (12074.0, x)],
    h_feeds=[(12407.0, 1.0)],
    s_products=[(118.48, 0.1364), (114.34, x)],
    s_feeds=[(117.35, 1.0)], t0=300.0)
_approx("Ex.4 ideal work (printed 589.6 J)", w_ideal, 589.6, rel=0.005)
# Compressor/cooler: W_lost = T0(S1 - S7)*1 - Q, Q = -15532 J
w1 = lost_work(300.0, s_products=[(82.98, 1.0)], s_feeds=[(117.35, 1.0)],
               q=-15532.0)
_approx("Ex.4 compressor/cooler lost work (printed 5221.0 J)", w1, 5221.0, rel=0.005)
# Exchanger: streams 2,3,4 out; 5,6,1 in; Q = -70 J (leak in)
# NOTE: Perry's heat leaks are INTO the units (+70, +147 J/mol), and
# Perry's Eq. (4-367) subtracts Q with that sign convention.
w2 = lost_work(300.0,
               s_products=[(118.48, 0.1364), (114.34, x), (52.08, 1.0)],
               s_feeds=[(75.82, x), (83.69, 0.1364), (82.98, 1.0)],
               q=70.0)
_approx("Ex.4 exchanger lost work (printed 2063.4 J)", w2, 2060.9, rel=0.005)
# Rectifier: 5,6 out; 4 in; Q = -147 J
w3 = lost_work(300.0, s_products=[(75.82, x), (83.69, 0.1364)],
               s_feeds=[(52.08, 1.0)], q=147.0)
_approx("Ex.4 rectifier lost work (printed 7297.0 J)", w3, 7297.8, rel=0.005)
# Work analysis (Perry p. 4-36): W_ideal = 3.9% of Ws = 15171 J
ws = 15171.0
for name, w in [("W_ideal", w_ideal), ("compressor", w1),
                ("exchanger", w2), ("rectifier", w3)]:
    pass
_approx("Ex.4 ideal work % (printed 3.9)", 100.0 * w_ideal / ws, 3.9, rel=0.02)
_approx("Ex.4 compressor % (printed 34.4)", 100.0 * w1 / ws, 34.4, rel=0.01)
_approx("Ex.4 exchanger % (printed 13.6)", 100.0 * w2 / ws, 13.6, rel=0.02)
_approx("Ex.4 rectifier % (printed 48.1)", 100.0 * w3 / ws, 48.1, rel=0.01)

if FAILED:
    print("FAILED checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
print("All perry-thermodynamics tests passed.")
