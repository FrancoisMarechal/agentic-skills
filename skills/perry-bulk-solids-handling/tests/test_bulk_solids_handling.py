"""Tests for perry-bulk-solids-handling (Perry Sec. 21).

Run with:  python3 tests/test_bulk_solids_handling.py
Validated against Perry Table 21-5/21-6/21-13 printed rows and Example 1
(p. 21-48) bag-sizing numbers.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from conveyors import belt_lump_size_limit, screw_capacity, screw_motor_hp
from bins_packaging import (bag_corrected_volume, bag_tube_dimensions,
                            bag_volume, jenike_conical_outlet,
                            jenike_flow_criterion,
                            pneumatic_air_velocity, BAG_CORRECTION_FACTORS)

FAILED = []


def _approx(name, a, b, rel=0.02):
    ok = abs(a - b) <= rel * max(abs(b), 1e-12) or abs(a - b) < 1e-9
    if not ok:
        FAILED.append(f"{name}: got {a!r}, expected {b!r}")
    return ok


# ------------------------------------------- screw conveyor (Tables 21-5/21-6)
# Table 21-5 printed anchors (p. 21-7): capacity at 1 rpm and at max rpm.
c = screw_capacity(6, 1, 45)
_approx("Tab 21-5: 6-in 45% at 1 rpm (2.27)", c["capacity_ft3h"], 2.27, rel=1e-9)
c = screw_capacity(6, 999, 45)
_approx("Tab 21-5: 6-in 45% at max rpm (375)", c["capacity_ft3h"], 375.0, rel=0.01)
c = screw_capacity(20, 999, 45)
_approx("Tab 21-5: 20-in 45% at max rpm (10000)", c["capacity_ft3h"], 10000.0, rel=1e-3)
c = screw_capacity(12, 50, 15)
# 15% class: printed max capacity 200 ft3/h (implied max rpm 200/6.7 = 29.9)
_approx("Tab 21-5: 12-in 15% clamped to max capacity (200)", c["capacity_ft3h"],
        200.0, rel=0.01)
assert abs(c["rpm_used"] - 200.0 / 6.7) < 0.05
# linear scaling check
c1 = screw_capacity(14, 10, 30)
c2 = screw_capacity(14, 20, 30)
_approx("Tab 21-5 linear rpm scaling", c2["capacity_ft3h"],
        2 * c1["capacity_ft3h"], rel=1e-12)

# Table 21-6 printed anchors (p. 21-8): 5 tons/h, 9-in flights, 40 rpm,
# hp 0.43 at 15 ft and 2.11 at 75 ft.
r = screw_motor_hp(5, 15)
_approx("Tab 21-6: 5 t/h at 15 ft hp (0.43)", r["motor_hp"], 0.43, rel=1e-9)
assert r["flight_diameter_in"] == 9 and r["rpm"] == 40
r = screw_motor_hp(5, 75)
_approx("Tab 21-6: 5 t/h at 75 ft hp (2.11)", r["motor_hp"], 2.11, rel=1e-9)
# interpolation: midpoint of 15 and 30 ft for the 5 t/h row
r = screw_motor_hp(5, 22.5)
_approx("Tab 21-6 interpolated hp at 22.5 ft", r["motor_hp"], (0.43 + 0.85) / 2, rel=1e-9)
# 40 t/h row
r = screw_motor_hp(40, 45)
_approx("Tab 21-6: 40 t/h at 45 ft hp (6.75)", r["motor_hp"], 6.75, rel=1e-9)

# belt lump-size rules (p. 21-8)
_approx("belt lump 24 in", belt_lump_size_limit(24), 4.0, rel=1e-9)
_approx("belt lump 36 in", belt_lump_size_limit(36), 8.0, rel=1e-9)
_approx("belt lump 24 in with 90% fines", belt_lump_size_limit(24, 0.9), 6.0, rel=1e-9)

# ------------------------------------------------- pneumatic (Table 21-13)
v = pneumatic_air_velocity(50.0)
_approx("Tab 21-13: 50 lb/ft3 air velocity (6500 fpm)", v["air_velocity_ft_min"],
        6500.0, rel=1e-9)
v = pneumatic_air_velocity(10.0)
_approx("Tab 21-13: 10 lb/ft3 (2900 fpm)", v["air_velocity_ft_min"], 2900.0, rel=1e-9)
v = pneumatic_air_velocity(12.5)  # interpolation between 10 and 15
_approx("Tab 21-13 interpolated", v["air_velocity_ft_min"], (2900 + 3590) / 2, rel=1e-9)
assert not v["clamped"]
v = pneumatic_air_velocity(130.0)
assert v["clamped"]

# ----------------------------------------------------- Jenike bin criteria
assert jenike_flow_criterion(1.0, 2.0)["flows"] is True      # f < s
assert jenike_flow_criterion(3.0, 2.0)["flows"] is False     # f > s
assert jenike_flow_criterion(2.0, 2.0)["at_critical_point"] is True
# printed approximation B = 22 f / alpha (units flagged in docstring)
b = jenike_conical_outlet(10.0, 100.0)
_approx("Jenike B = 22 f / alpha (as printed)", b, 22.0 * 10.0 / 100.0, rel=1e-12)

# ---------------------------------------- bag sizing (Example 1, pp. 21-48)
# Vb = 55.1 x 1728 / 38.5 = 2473 (Perry prints 2470)
vb = bag_volume(55.1, 38.5)
_approx("Ex.1 bag volume (Perry prints 2470 in3)", vb, 2470.0, rel=0.002)
# correction factors: 1.05 x 1.02 x 1.00 x 1.00 = 1.071 (Perry prints 1.07)
corr = bag_corrected_volume(vb, [BAG_CORRECTION_FACTORS[k] for k in
                                 ["barrier sheet, 2-mil PE film",
                                  "filling machine, fluidizing type",
                                  "particle size, 1/8-in (3.2-mm) pellets",
                                  "storage and handling 24 h"]])
_approx("Ex.1 overall correction (Perry prints 1.07)", corr["overall_factor"], 1.07, rel=0.005)
_approx("Ex.1 corrected volume (Perry prints 2650 in3)", corr["corrected_volume_in3"],
        2650.0, rel=0.01)
# tube dimensions with Tc = 640 from Fig. 21-41 (chart input):
# L_c = 23 + 6 + 1 = 30 in, W_c = 640/30 = 21.3 in (Perry printed values)
dims = bag_tube_dimensions(640.0, 23.0, 6.0, 6.0)
_approx("Ex.1 tube length L_c (printed 30 in)", dims["tube_length_in"], 30.0, rel=1e-9)
_approx("Ex.1 tube width W_c (printed 21.3 in)", dims["tube_width_in"], 21.3, rel=0.005)

if FAILED:
    print("FAILED checks:")
    for f in FAILED:
        print("  -", f)
    sys.exit(1)
print("All perry-bulk-solids-handling tests passed.")
