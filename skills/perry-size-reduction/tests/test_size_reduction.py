"""Tests for perry-size-reduction (Perry Sec. 20).

Run with:  python3 tests/test_size_reduction.py
Validated against Perry Table 20-1 (p. 20-5) distribution data, the Bond
equation and Table 20-4 work indices, and by cross-validation of the two
independent solutions of the batch grinding equation.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from distributions import (fit_gates_gaudin_schuhmann, fit_rosin_rammler,
                           gaudin_meloy_undersize, gates_gaudin_schuhmann,
                           log_normal_undersize, rosin_rammler_undersize)
from energy import (bond_corrections, bond_energy, kick_energy,
                    lookup_work_index, walker_general,
                    work_index_from_crushing_resistance, WORK_INDEX_TABLE)
from mill_simulation import (batch_grind_euler, classify_selectivity,
                              reid_solution, recycle_ratio)

FAILED = []


def _approx(name, a, b, rel=0.02):
    ok = abs(a - b) <= rel * max(abs(b), 1e-12) or abs(a - b) < 1e-9
    if not ok:
        FAILED.append(f"{name}: got {a!r}, expected {b!r}")
    return ok


# ------------------------------------------- distributions (Eqs. 20-1..20-4)
# exact model identities
_approx("Eq.20-1 erf at median", log_normal_undersize(10.0, 10.0, 0.5), 0.0, rel=1e-9)
_approx("Eq.20-3 RR at X'", rosin_rammler_undersize(10.0, 10.0, 1.2),
        1 - math.exp(-1.0), rel=1e-12)
_approx("Eq.20-2 GGS at k", gates_gaudin_schuhmann(10.0, 10.0, 0.8), 1.0, rel=1e-12)
_approx("Eq.20-4 Gaudin-Meloy at X'", gaudin_meloy_undersize(10.0, 10.0, 2.0), 1.0, rel=1e-9)

# Perry Table 20-1 (p. 20-5): cumulative quartz powder pipet data (percent
# undersize). Fit Rosin-Rammler and check the round trip reproduces the
# printed cumulative curve within a few points.
sizes = [12.5, 17.5, 22.5, 27.5, 32.5, 37.5, 42.5, 47.5, 52.5, 57.5]
undersize = [0.0506, 0.1944, 0.3993, 0.5968, 0.7491, 0.8518, 0.9155,
             0.9528, 0.9741, 0.9859]
fit = fit_rosin_rammler(sizes, undersize)
resid = max(abs(rosin_rammler_undersize(s, fit["x_prime"], fit["n"]) - y)
            for s, y in zip(sizes, undersize))
if resid > 0.10:  # Table 20-1 quartz is not exactly RR-distributed;
    # Perry itself warns the double-log fit flatters the fit (p. 20-5)
    FAILED.append(f"RR fit round trip on Table 20-1: max residual {resid}")
if not (1.0 < fit["n"] < 6.0 and 25.0 < fit["x_prime"] < 40.0):
    FAILED.append(f"RR fit parameters implausible: {fit}")

# GGS fit on the same data (lower part of the curve, GGS range)
ggs = fit_gates_gaudin_schuhmann(sizes[:4], undersize[:4])  # lower tail
resid_ggs = max(abs(gates_gaudin_schuhmann(s, ggs["k"], ggs["m"]) - y)
                for s, y in zip(sizes[:4], undersize[:4]))  # GGS is a lower-tail power law
if resid_ggs > 0.10:  # lower-tail power-law fit quality
    FAILED.append(f"GGS fit round trip: max residual {resid_ggs}")

# --------------------------------------------------- energy laws (20-10..14)
# Bond, Eq. (20-13), p. 20-13: limestone (Table 20-4: Ei = 11.61) from
# 1 cm (10000 um) to 80% passing 100 um:
e = bond_energy(10000.0, 100.0, 11.61)
# NOTE: the 7th-ed. scan prints an ambiguous "100 Ei" constant; the standard
# Bond factor is 10 (see energy.py docstring). Energies below are with 10.
_approx("Bond energy limestone", e, 10 * 11.61 * (1 / 10.0 - 1 / 100.0), rel=1e-12)
# sanity: roughly 10-15 kWh/ton for this duty (standard Bond factor)
assert 10.0 < e < 15.0
# consistency: walker_general with n=1.5 and C = 50 Ei equals Bond
e_w = walker_general(10000.0, 100.0, 5 * 11.61, 1.5)
_approx("Walker n=1.5 == Bond", e_w, e, rel=1e-9)
# Kick is log in reduction ratio: doubling the ratio doubles nothing else
k1 = kick_energy(10.0, 1.0, 1.0)
k2 = kick_energy(100.0, 10.0, 1.0)
_approx("Kick depends only on ratio", k1, k2, rel=1e-12)

# Perry correction factors (p. 20-13)
ei = bond_corrections(10.0, dry_grinding=True, open_circuit=True,
                      x_product_um=None)
_approx("dry x open circuit factor 1.34^2", ei, 10.0 * 1.34 * 1.34, rel=1e-12)
ei_fine = bond_corrections(10.0, dry_grinding=False, open_circuit=False,
                           x_product_um=45.0)
_approx("fine product factor at 45 um", ei_fine,
        10.0 * (10.3 + 45.0) / (1.145 * 45.0), rel=1e-12)

# Eq. (20-14): crusher work index
_approx("Eq.20-4 crusher Ei", work_index_from_crushing_resistance(10.0, 3.0),
        2.59 * 10.0 / 3.0, rel=1e-12)

# Table 20-4 spot checks (printed values)
_approx("Table 20-4 coal", lookup_work_index("coal"), 11.37, rel=1e-9)
_approx("Table 20-4 glass", lookup_work_index("glass"), 3.08, rel=1e-9)
_approx("Table 20-4 quartz", lookup_work_index("quartz"), 12.77, rel=1e-9)
try:
    lookup_work_index("unobtainium")
    FAILED.append("lookup of unknown material should raise KeyError")
except KeyError:
    pass

# ------------------------------------------- mill simulation (20-19..20-29)
# classifier selectivity shape (Eq. 20-19): Cs=a below X0, rising to ~1
_approx("Cs at X<=X0 equals a", classify_selectivity(5.0, 10.0, 0.2, 1.5), 0.2, rel=1e-12)
cs_hi = classify_selectivity(100.0, 10.0, 0.2, 1.5)
assert cs_hi > 0.9
# monotone in X above X0
assert (classify_selectivity(12.0, 10.0, 0.2, 1.5)
        < classify_selectivity(20.0, 10.0, 0.2, 1.5))

# recycle ratio (Eq. 20-20) must be constant across sizes for consistent data
r1 = recycle_ratio(0.60, 0.50, 0.90)
r2 = recycle_ratio(0.30, 0.10, 0.90)
_approx("Eq.20-20 recycle constancy", r1, r2, rel=1e-12)
assert 0 < r1 < 1

# batch grinding: cross-validate Euler/matrix vs Reid on a 3-class system
n = 3
w0 = [0.6, 0.3, 0.1]
s_rates = [0.5, 0.3, 0.2]  # 1/time
# normalized breakage: coarse fragments stay partly in class
B = [[0.30, 0.0, 0.0],
     [0.45, 0.25, 0.0],
     [0.25, 0.75, 1.0]]
for t, dt in [(2.0, 0.001)]:
    w_euler = batch_grind_euler(w0, s_rates, B, dt, int(t / dt))
    w_reid = reid_solution(w0, s_rates, B, t)
    for k in range(n):
        _approx(f"Euler vs Reid class {k} at t={t}", w_euler[k], w_reid[k], rel=0.03)
    _approx("Euler mass conservation", sum(w_euler), 1.0, rel=1e-9)
    _approx("Reid mass conservation", sum(w_reid), 1.0, rel=1e-6)
# coarse class decays, fines grow
assert w_reid[0] < w0[0] and w_reid[2] > w0[2]

if FAILED:
    print("FAILED checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
print("All perry-size-reduction tests passed.")
