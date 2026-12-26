"""Tests for the PC-SAFT machinery, the CoolProp adapter and the
compound-property routing of perry-thermodynamics.

Run with:  python3 tests/test_pcsaft_coolprop.py

Honesty design: the PC-SAFT hard-chain machinery is validated offline
against exact anchors (Carnahan-Starling pure-component limit) and
internal identities (Z from the Helmholtz energy; fugacity coefficients
from partial molar residuals). The dispersion coefficients of Gross &
Sadowski are NOT shipped unverified: machinery tests use clearly-labeled
dummy coefficients (non-physical, for machinery only). CoolProp tests
run only when CoolProp is installed and otherwise skip with a message.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import pcsaft
import coolprop_bridge
import property_routing

FAILED = []
SKIPPED = []


def _approx(name, a, b, rel=0.01):
    ok = abs(a - b) <= rel * max(abs(b), 1e-12) or abs(a - b) < 1e-9
    if not ok:
        FAILED.append(f"{name}: got {a!r}, expected {b!r}")
    return ok


# DUMMY dispersion coefficients (MACHINERY TESTS ONLY - non-physical).
# Real calculations must pass the published Gross & Sadowski (2001)
# coefficient matrices (see pcsaft.a_disp docstring).
DUMMY_COEFFS = {"C": [[0.01, -0.02], [0.005, -0.01]],
                "B": [[0.02, -0.03], [0.001, -0.005]]}
ZERO_COEFFS = {"C": [[0.0]], "B": [[0.0]]}  # disables dispersion

# ---------------------------------------- BMCSL hard-sphere machinery
# pure hard spheres (m=1): a_hs must equal the Carnahan-Starling
# Helmholtz energy exactly, and Z the CS compressibility factor.
# NOTE: PC-SAFT d(T) = sigma(1 - 0.12 exp(-3 eps/kT)) tends to 0.88*sigma
# as eps/T -> 0, so to place the hard spheres exactly at d = 1 the test
# sets sigma = 1/0.88 (machinery geometry, not a physical fluid).
eta = 0.3
rho_hs = 6.0 * eta / math.pi / 1.0 ** 3  # with d=1: zeta3 = eta
x = [1.0]
params = [(1.0, 1.0 / 0.88, 1.0e-30)]  # m=1, d(T->inf) = 1.0
t_big = 1.0e30
a_res_val = pcsaft.a_res(rho_hs, t_big, x, params, ZERO_COEFFS)
cs_a = (4.0 * eta - 3.0 * eta ** 2) / (1.0 - eta) ** 2
_approx("pure hard spheres: a == Carnahan-Starling", a_res_val, cs_a, rel=1e-4)

z_val = pcsaft.z_factor(rho_hs, t_big, x, params, ZERO_COEFFS)
cs_z = (1.0 + eta + eta ** 2 - eta ** 3) / (1.0 - eta) ** 3
_approx("pure hard spheres: Z == Carnahan-Starling Z", z_val, cs_z, rel=1e-4)

# g_ij at contact, pure hard spheres: g = (1 - eta/2)/(1 - eta)^3 (exact BMCSL)
d = [pcsaft.segment_diameter(1.0 / 0.88, 1.0e-30, t_big)]
zeta = pcsaft.packing_fractions(rho_hs, x, [1.0], d)
g = pcsaft.contact_value(d[0], d[0], zeta)
g_exact = (1.0 - eta / 2.0) / (1.0 - eta) ** 3
_approx("g_ii pure: BMCSL contact value", g, g_exact, rel=1e-4)

# hard-chain limit: a_hc for m segments reduces to m*a_hs - (m-1)ln g
m_chain = 4.0
params_chain = [(m_chain, 1.0 / 0.88, 1.0e-30)]
a_chain = pcsaft.a_res(rho_hs / m_chain, t_big, x, params_chain, ZERO_COEFFS)  # keep zeta3 = eta
a_hs_one = cs_a
g_ln = math.log(g_exact)
_expected = m_chain * a_hs_one - (m_chain - 1.0) * g_ln
_approx("hard-chain term decomposition", a_chain, _expected, rel=1e-4)

# ---------------------------------------- machinery with dummy dispersion
# binary mixture, dummy coefficients: internal identities must hold
x2 = [0.7, 0.3]
params2 = [(1.6, 3.7e-10, 150.0), (2.0, 3.5e-10, 200.0)]
t2, rho2 = 300.0, 15000.0 / 1e24 * 1e30  # keep density in 1/m3 below
# use a modest molecular density (1/m3):
rho2 = 2.5e27  # ~ 4 mol/L scale
kij = [[0.0, 0.01], [0.01, 0.0]]
a2 = pcsaft.a_res(rho2, t2, x2, params2, DUMMY_COEFFS, kij)
z2 = pcsaft.z_factor(rho2, t2, x2, params2, DUMMY_COEFFS, kij)
lnphi = pcsaft.ln_phi(rho2, t2, x2, params2, DUMMY_COEFFS, kij)
# identity: sum x_i ln phi_i = a_res + Z - 1 - ln Z (Gibbs relation)
lhs = sum(xi * lp for xi, lp in zip(x2, lnphi))
rhs = a2 + z2 - 1.0 - math.log(z2)
_approx("fugacity Gibbs identity (dummy dispersion)", lhs, rhs, rel=2e-3)
# ideal-gas limit: rho -> 0 gives Z -> 1 and ln phi -> 0
z_low = pcsaft.z_factor(rho2 * 1e-6, t2, x2, params2, DUMMY_COEFFS, kij)
lp_low = pcsaft.ln_phi(rho2 * 1e-6, t2, x2, params2, DUMMY_COEFFS, kij)
if abs(z_low - 1.0) > 1e-3:
    FAILED.append(f"ideal-gas Z limit: {z_low}")
if max(abs(lp) for lp in lp_low) > 1e-3:
    FAILED.append(f"ideal-gas ln phi limit: {lp_low}")
# dispersion OFF vs ON: a_res differs (the term actually contributes)
a_off = pcsaft.a_res(rho2, t2, x2, params2, ZERO_COEFFS, kij)
if not (a2 < a_off):
    FAILED.append("dispersion (attractive) must lower a_res")
# refusal without coefficients
try:
    pcsaft.a_res(rho2, t2, x2, params2, None, kij)
    FAILED.append("a_res without dispersion coefficients should refuse")
except ValueError:
    pass
# mixing rules
_approx("sigma_ij Lorentz", pcsaft.mixing_sigma(3.0e-10, 4.0e-10), 3.5e-10,
        rel=1e-12)
_approx("epsilon_ij Berthelot + kij",
        pcsaft.mixing_epsilon(150.0, 200.0, 0.1), math.sqrt(30000.0) * 0.9,
        rel=1e-12)
# segment diameter: temperature dependence per G&S
d_seg = pcsaft.segment_diameter(3.7e-10, 150.0, 300.0)
_approx("d(T) form", d_seg, 3.7e-10 * (1.0 - 0.12 * math.exp(-1.5)), rel=1e-12)

# ---------------------------------------- CoolProp adapter
if coolprop_bridge.available():
    import CoolProp.CoolProp as CP
    # pure methane state: cross-check against Perry-route Pitzer Z
    tc, pc, om = 190.564, 45.99e5, 0.011
    res = coolprop_bridge.pure_props("Methane", 200.0, 10e5,
                                     outputs=("Z", "Dmass"))
    z_cp = res["Z"]
    from residual_properties import pitzer_z
    z_pit = pitzer_z(200.0, 10e5, tc, pc, om)
    # Pitzer is a low-pressure correlation: allow a few percent
    if abs(z_cp - z_pit) > 0.03:
        FAILED.append(f"CoolProp vs Pitzer Z for methane: {z_cp} vs {z_pit}")
    # mixture and PC-SAFT cross-validation
    xv = coolprop_bridge.cross_validate(["Methane", "Ethane"],
                                        [0.5, 0.5], 250.0, 20e5)
    if xv["pcsaft_z"] is not None and xv["rel_diff"] > 0.05:
        FAILED.append(f"HEOS vs PC-SAFT Z disagree strongly: {xv}")
else:
    SKIPPED.append("CoolProp not installed: adapter tests skipped "
                   "(install with: pip install coolprop)")
# adapter refusal message
if not coolprop_bridge.available():
    try:
        coolprop_bridge.pure_props("Methane", 200.0, 10e5)
        FAILED.append("pure_props should raise when CoolProp is missing")
    except coolprop_bridge.CoolPropUnavailable:
        pass

# ---------------------------------------- property routing
r = property_routing.route("water-properties", context="drying")
if r["skill"] != "perry-physical-data":
    FAILED.append(f"water-properties should route to perry-physical-data: {r}")
r = property_routing.route("pcsaft-parameters", compound="ethanol")
if r["skill"] != "chemical-compound-properties":
    FAILED.append(f"pcsaft-parameters should route to "
                  f"chemical-compound-properties: {r}")
r = property_routing.route("kij-parameter")
if "assumption" not in r["note"]:
    FAILED.append("k_ij = 0 must be flagged as an assumption")
e = property_routing.engine_choice("complex-mixture")
if e["engine"] != "coolprop-pcsaft":
    FAILED.append(f"complex mixtures should use PC-SAFT: {e}")
e = property_routing.engine_choice("teaching")
if e["engine"] != "perry-equations":
    FAILED.append(f"teaching should stay on Perry equations: {e}")
try:
    property_routing.route("nonexistent-property")
    FAILED.append("unknown property should raise")
except ValueError:
    pass
try:
    property_routing.engine_choice("nonexistent-kind")
    FAILED.append("unknown engine kind should raise")
except ValueError:
    pass

if FAILED:
    print("FAILED checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
for s in SKIPPED:
    print("SKIPPED:", s)
print("All perry-thermodynamics extension tests passed "
      "(PC-SAFT machinery validated; CoolProp adapter "
      f"{'exercised' if coolprop_bridge.available() else 'skipped (not installed)'}).")
