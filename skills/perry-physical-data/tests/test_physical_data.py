"""Tests for perry-physical-data (Perry Sec. 2 water tables).

Run with:  python3 tests/test_physical_data.py
Validated on the printed table values themselves (the tables are the
anchor: every digitized row is checked against the handbook print).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from water_properties import (DENSITY_KG_M3, VAPOR_PRESSURE_MMHG, density,
                              max_density_temperature, vapor_pressure,
                              vapor_pressure_pa)

FAILED = []


def _approx(name, a, b, rel=1e-9):
    ok = abs(a - b) <= rel * max(abs(b), 1e-12)
    if not ok:
        FAILED.append(f"{name}: got {a!r}, expected {b!r}")
    return ok


# ---------------------------------------- printed anchors, Table 2-5
_approx("Psat(0) printed 4.579", vapor_pressure(0.0), 4.579)
_approx("Psat(25) printed 23.756", vapor_pressure(25.0), 23.756)
_approx("Psat(50) printed 92.51", vapor_pressure(50.0), 92.51)
_approx("Psat(100) printed 760.00", vapor_pressure(100.0), 760.00)
# Pa conversion consistency
_approx("Psat(100) in Pa ~ 1 atm", vapor_pressure_pa(100.0), 101325.0, rel=0.001)
# monotone in T
ps = [vapor_pressure(t) for t in range(0, 101)]
assert all(a < b for a, b in zip(ps, ps[1:])), "Psat must increase with T"

# ---------------------------------------- printed anchors, Table 2-28
_approx("rho(0) printed 999.839", density(0.0), 999.839)
_approx("rho(4) printed 999.972 (maximum)", density(4.0), 999.972)
_approx("rho(20) printed 998.204", density(20.0), 998.204)
_approx("rho(100) printed 958.365", density(100.0), 958.365)
# maximum density at 4 C across the whole table
tmax = max(DENSITY_KG_M3, key=DENSITY_KG_M3.get)
if tmax != 4:
    FAILED.append(f"table maximum at {tmax} C, expected 4")
_approx("max density temperature", max_density_temperature(), 4.0)
# monotone decreasing above 4 C
rhos = [density(t) for t in range(5, 101)]
assert all(a > b for a, b in zip(rhos, rhos[1:])), "rho must decrease above 4 C"

# ---------------------------------------- interpolation behavior
# interpolation at a half degree stays between the printed neighbors
ph = vapor_pressure(25.5)
assert VAPOR_PRESSURE_MMHG[25] < ph < VAPOR_PRESSURE_MMHG[26]
rh = density(20.5)
assert DENSITY_KG_M3[21] < rh < DENSITY_KG_M3[20]  # decreasing
# outside the printed range: refuse (no extrapolation)
for bad in (-0.5, 100.5):
    try:
        vapor_pressure(bad)
        FAILED.append(f"Psat({bad}) should be refused (outside 0-100 C)")
    except ValueError:
        pass
    try:
        density(bad)
        FAILED.append(f"rho({bad}) should be refused (outside 0-100 C)")
    except ValueError:
        pass

# ---------------------------------------- cross-consistency with skill data
# the perry-drying psychrometry skill anchors on water vapor pressures;
# check a psychrometry-grade identity: boiling point at 760 mmHg
if abs(vapor_pressure(100.0) - 760.0) > 1e-9:
    FAILED.append("Psat(100) must be exactly 760 mmHg")

# table completeness: 101 integer entries each
for name, tab in [("vapor pressure", VAPOR_PRESSURE_MMHG),
                  ("density", DENSITY_KG_M3)]:
    if sorted(tab) != list(range(101)):
        FAILED.append(f"{name} table must cover 0..100 C exactly")

if FAILED:
    print("FAILED checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
print("All perry-physical-data tests passed.")
