"""Tests for perry-drying, validated against Perry's worked examples.

- Example 1 (wet-bulb vs adiabatic-saturation), Perry p. 12-4:
  t = 85 F, t_w = 72 F -> H = 0.0140 lb/lb; t_as = 72.1 F.
- Example 2 (moist-air properties), Perry p. 12-4:
  t = 80 F, t_w = 67 F -> H ~ 0.011 lb/lb (chart: 78 gr/lb).
- Drying-time equations units checks (Eqs. 12-34, 12-36).

Run: python3 tests/test_perry_drying.py
"""
import json
import math
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))

import drying
import psychrometry as psy


def _approx(a, b, rel=0.03):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_p_sat_anchor_points():
    # Perry Example 1 uses p_s(72 F) = 20.07 mmHg and lambda = 1051.6 Btu/lb
    _approx(psy.p_sat_water_kpa((72 - 32) / 1.8) * 7.50062, 20.07, rel=0.01)
    _approx(psy.latent_heat_btu_lb(72.0), 1051.6, rel=0.003)


def test_example1_wet_bulb_and_adiabatic():
    # Perry Example 1, p. 12-4: H = 0.0140; adiabatic-saturation 72.1 F
    H = psy.humidity_from_wet_bulb(85.0, 72.0, hk=0.221)
    _approx(H, 0.0140, rel=0.02)
    t_as = psy.adiabatic_saturation_temperature(85.0, H)
    assert abs(t_as - 72.1) < 1.0, t_as
    # for the air-water system t_as ~ t_w (psychrometric ratio ~ 1, p. 12-4)
    assert abs(t_as - 72.0) < 1.0


def test_example2_moist_air_properties():
    # Perry Example 2, p. 12-4: chart values H = 0.011, RH = 51%,
    # dew point 60.3 F, enthalpy ~31.5 Btu/lb.
    # With the psychrometric ratio 1 the wet-bulb line IS the adiabatic line:
    # H from Eq. (12-2) with t_s = 67 F.
    H = psy.humidity_from_wet_bulb(
        80.0, 67.0,
        hk=psy.humid_heat_btu_lbF(0.011))  # h/k' = c_s -> Eq. (12-2) form
    _approx(H, 0.011, rel=0.05)
    RH = psy.relative_humidity((80 - 32) / 1.8, H)
    _approx(RH, 0.51, rel=0.10)
    T_dew_C = psy.dew_point((80 - 32) / 1.8, H)
    _approx(T_dew_C * 9 / 5 + 32, 60.3, rel=0.03)
    _approx(psy.enthalpy_btu_lb(80.0, H), 31.5, rel=0.03)


def test_humidity_conversions_roundtrip():
    T_C = 25.0
    H = psy.humidity_from_RH(T_C, 0.50)
    RH_back = psy.relative_humidity(T_C, H)
    _approx(RH_back, 0.50, rel=1e-9)
    T_dew = psy.dew_point(T_C, H)
    assert T_dew < T_C
    _approx(psy.p_sat_water_kpa(T_dew), 0.50 * psy.p_sat_water_kpa(T_C),
            rel=1e-6)


def test_constant_rate_time_units():
    # theta_c = lambda rho d (W1-Wc)/(h dT): hand check
    # rho=600 kg/m3, d=0.05 m, h=30 W/m2K, t=140F, tw=100F, W1=0.30, Wc=0.15
    lam_J = psy.latent_heat_btu_lb(100.0) * 2326.0
    expected = lam_J * 600 * 0.05 * 0.15 / (30 * (40 / 1.8))
    theta = drying.constant_rate_time(0.30, 0.15, 600.0, 0.05, 30.0,
                                      140.0, 100.0)
    _approx(theta, expected, rel=1e-9)


def test_falling_rate_equations():
    # Diffusion Eq. (12-34): theta = 4 d^2/(D pi^2) ln[(Wc-We)/(W-We)]
    theta = drying.falling_rate_time_diffusion(0.15, 0.02, 0.05, 0.025,
                                               2.0e-9)
    expected = 4 * 0.025**2 / (2.0e-9 * math.pi**2) * math.log(0.13 / 0.03)
    _approx(theta, expected, rel=1e-9)
    # the same physical case with the capillary equation must be of the same
    # order (both share the ln ratio structure)
    theta_cap = drying.falling_rate_time_capillary(
        0.15, 0.02, 0.05, 600.0, 0.05, 30.0, 140.0, 100.0)
    lam_J = psy.latent_heat_btu_lb(100.0) * 2326.0
    theta_c_ref = lam_J * 600 * 0.05 / (30 * (40 / 1.8))   # (Wc-We)=1 basis
    _approx(theta_cap, theta_c_ref * 0.13 * math.log(0.13 / 0.03), rel=1e-9)


def test_total_drying_time_combines_periods():
    res = drying.total_drying_time(W_1=0.30, W_c=0.15, W_e=0.02, W=0.05,
                                   rho_s=600.0, d=0.05, h=30.0,
                                   t_F=140.0, t_wF=100.0, D_t=2.0e-9)
    assert len(res["periods"]) == 2
    _approx(res["theta_total_s"],
            res["periods"][0][1] + res["periods"][1][1], rel=1e-9)
    # starting below the critical moisture: falling rate only
    res2 = drying.total_drying_time(W_1=0.10, W_c=0.15, W_e=0.02, W=0.05,
                                    rho_s=600.0, d=0.05, h=30.0,
                                    t_F=140.0, t_wF=100.0, D_t=2.0e-9)
    assert len(res2["periods"]) == 1 and "falling" in res2["periods"][0][0]


def test_critical_moisture_table():
    with open(os.path.join(BASE, "data", "critical_moisture_contents.json")) as f:
        table = json.load(f)
    assert table["source"].startswith("Perry")
    rows = {r["material"]: r for r in table["rows"]}
    _approx(rows["Brick clay"]["critical_moisture_pct"], 14, rel=1e-9)
    _approx(rows["Sand, 50-150 mesh"]["critical_moisture_pct"], 5, rel=1e-9)
    assert len(table["rows"]) >= 40


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
