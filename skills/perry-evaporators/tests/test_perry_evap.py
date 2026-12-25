"""Tests for perry-evaporators.

Perry Sec. 11's evaporator subsection states its equations but carries no
fully numerical worked example, so validation is by units checks,
hand-reproduced balances and handbook-stated plausibility bands
(economy < number of effects; single-effect economy near 1 for warm
feed; flash evaporator behavior, Eq. 11-124).

Run: python3 tests/test_perry_evap.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import multiple_effect as me
import single_effect as se


def _approx(a, b, rel=0.02):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_evaporation_material_balance():
    # F = 1 kg/s from 10% to 50% solids: V = 1 - 0.1/0.5 = 0.8 kg/s
    _approx(se.evaporation_from_concentration(1.0, 0.10, 0.50), 0.80,
            rel=1e-9)
    try:
        se.evaporation_from_concentration(1.0, 0.5, 0.1)
        raise AssertionError("x_p < x_f must raise")
    except ValueError:
        pass


def test_latent_heat_anchor():
    # steam-table anchors: 100 C -> 2257 kJ/kg; 50 C -> 2383 kJ/kg
    _approx(se.latent_heat_water(100.0) / 1e3, 2257, rel=0.01)
    _approx(se.latent_heat_water(50.0) / 1e3, 2383, rel=0.01)


def test_single_effect_economy():
    # F = 1 kg/s, 10 -> 50% solids, feed at boiling (no sensible duty):
    # V = 0.8 kg/s at 100 C vapor head, steam at 120 C
    V = se.evaporation_from_concentration(1.0, 0.10, 0.50)
    Q = se.heat_requirement(1.0, 4180.0, 100.0, 100.0, V)
    S = se.steam_consumption(Q, 120.0)
    _approx(se.steam_economy(V, S), se.latent_heat_water(120.0)
            / se.latent_heat_water(100.0), rel=1e-9)
    assert 0.85 < se.steam_economy(V, S) < 1.0  # warm feed: near-unity
    # with a 25 C subcooled feed the economy drops
    Q_cold = se.heat_requirement(1.0, 4180.0, 75.0, 100.0, V)
    S_cold = se.steam_consumption(Q_cold, 120.0)
    assert se.steam_economy(V, S_cold) < se.steam_economy(V, S)


def test_multiple_effect_economy_band():
    # 3 equal effects, water-like liquor: economy must land between 2 and 3
    res = me.forward_feed_effects(
        F=1.0, x_f=0.10, x_p=0.50, T_steam=120.0, T_last_vapor=60.0,
        U=[2500.0, 2000.0, 1500.0], T_feed=100.0)
    assert 2.0 < res["economy"] < 3.0, res["economy"]
    # product concentration reached
    _approx(res["product_fraction"], 0.50, rel=1e-4)
    # more effects -> higher economy (Perry's core incentive, p. 11-113)
    res5 = me.forward_feed_effects(
        F=1.0, x_f=0.10, x_p=0.50, T_steam=120.0, T_last_vapor=60.0,
        U=[2500.0] * 5, T_feed=100.0)
    assert res5["economy"] > res["economy"]
    assert res5["economy"] < 5.0  # economy stays below the effect count
    # total vapor = 0.8 kg/s in both cases
    _approx(sum(res["vapor_flows"]), 0.80, rel=1e-3)
    _approx(sum(res5["vapor_flows"]), 0.80, rel=1e-3)


def test_multiple_effect_temperature_distribution():
    # equal U -> equal temperature drops (Perry step 1, p. 11-116)
    res = me.forward_feed_effects(
        F=1.0, x_f=0.10, x_p=0.50, T_steam=120.0, T_last_vapor=60.0,
        U=[2000.0] * 3, T_feed=100.0)
    drops = [res["liquor_temperatures"][i] - res["liquor_temperatures"][i + 1]
             for i in range(2)]
    _approx(drops[0], drops[1], rel=0.05)
    # BPE consumes temperature difference: it costs AREA, not economy
    # (lower vapor temperatures carry slightly higher latent heats)
    res_bpe = me.forward_feed_effects(
        F=1.0, x_f=0.10, x_p=0.50, T_steam=120.0, T_last_vapor=60.0,
        U=[2000.0] * 3, bpe=[1.0, 2.0, 4.0], T_feed=100.0)
    assert sum(res_bpe["areas_m2"]) >= sum(res["areas_m2"]) * 0.98
    assert max(res_bpe["areas_m2"]) >= max(res["areas_m2"])


def test_flash_evaporator_equations():
    # Eq. (11-124): units check with dT = 60 C, N = 20, Y = 5, R = 2:
    # E = (1 - 60/1250) 60/(5 + 2 + 3)
    _approx(me.flash_economy(60.0, 20, 5.0, 2.0),
            (1.0 - 60.0 / 1250.0) * 60.0 / (5.0 + 2.0 + 3.0), rel=1e-9)
    # more stages -> better economy
    assert me.flash_economy(60.0, 40, 5.0, 2.0) > me.flash_economy(60.0, 20, 5.0, 2.0)
    # Eq. (11-125) consistency: dt decreases with N
    E20 = me.flash_economy(60.0, 20, 5.0, 2.0)
    dt20 = me.flash_mean_dt(60.0, 20, E20, 2.0)
    assert dt20 > 0
    E40 = me.flash_economy(60.0, 40, 5.0, 2.0)
    assert me.flash_mean_dt(60.0, 40, E40, 2.0) < dt20


def test_condenser_water_ratio():
    # Eq. (11-126): H_c = 2600 kJ/kg, h1 = 105, h2 = 300
    _approx(me.condenser_water_ratio(2600.0, 105.0, 300.0),
            (2600.0 - 300.0) / (300.0 - 105.0), rel=1e-9)


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
