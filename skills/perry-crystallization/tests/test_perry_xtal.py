"""Tests for perry-crystallization, validated against Perry's worked
examples (Sec. 18).

- Example 1 (yield by cooling), p. 18-36: 10,000 lb of 32.5% MgSO4
  cooled to 70 F, solubility 26.3 lb/100 lb: crystals ~2750 lb,
  hydrate-equivalent fractions 0.6655 (feed) and 0.5385 (mother liquor).
- Example 3 (MSMPR kinetics), p. 18-43: urea crystallizer, M_T = 450 g/L,
  rho_c = 1.335 g/cm3, t = 3.38 h, k_v = 1: ln n values 10.698...
  18.099 -> slope -9.127, intercept 19.781, G = 0.0324 mm/h,
  B0 = 12.65e6 no./(L h), L_D = 0.40 mm, M_T check 455 g/L;
  W_f at x = 7.70 -> 0.944.

Run: python3 tests/test_perry_xtal.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import msmpr
import crystal_yield as yt


def _approx(a, b, rel=0.02):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_example1_hydrate_conversion():
    _approx(yt.hydrate_fraction(0.325, 246.49, 120.38), 0.6655, rel=0.005)
    _approx(yt.hydrate_fraction(0.263, 246.49, 120.38), 0.5385, rel=0.005)


def test_example1_yield():
    res = yt.example1_mgso4()
    _approx(res["hydrate_in_feed"], 6655.0, rel=0.005)
    # dissolved hydrate = free water x 0.5385/0.4615 ~ 3900 lb
    _approx(res["dissolved_hydrate"], 3903.0, rel=0.01)
    # crystals = 6655 - 3903 ~ 2752 lb
    _approx(res["crystals"], 2752.0, rel=0.01)
    assert 0.27 < res["yield_fraction"] < 0.28


def test_example1_evaporation_reduces_dissolved_load():
    # evaporating water lowers the mother-liquor holdup of solute and
    # raises the yield (Perry Example 2 direction, evaporative cooling)
    res_evap = yt.yield_cooling(10000.0, 0.325, 0.263, 246.49, 120.38,
                                water_evaporated=500.0)
    assert res_evap["crystals"] > yt.example1_mgso4()["crystals"]


# ---- Perry Example 3 data (p. 18-43) ------------------------------------
SIZES = [0.178, 0.251, 0.356, 0.503, 0.711, 1.000]     # mm
LN_N = [18.099, 17.452, 16.778, 15.131, 13.224, 10.698]
WEIGHT_FRACTIONS = [0.074, 0.155, 0.316, 0.242, 0.144, 0.044]
T_H = 3.38
M_T = 450.0
RHO_C = 1.335 / 1000.0    # g/mm3


def test_example3_population_density_first_point():
    # n = M_T w /(k_v rho L^3 dL) at the 14/20 mesh increment:
    # w = 0.044, L_bar = 1.00 mm, dL = 0.335 mm -> ln n = 10.698
    n = msmpr.population_density(M_T, 0.044, 1.0, RHO_C, 1.000, 0.335)
    _approx(math.log(n), 10.698, rel=0.01)


def test_example3_growth_and_nucleation():
    fit = msmpr.fit_growth_rate(SIZES, LN_N, T_H)
    _approx(fit["slope"], -9.127, rel=0.02)
    _approx(fit["intercept"], 19.781, rel=0.01)
    _approx(fit["G_mm_per_h"], 0.0324, rel=0.02)
    _approx(fit["B0"], 12.65e6, rel=0.03)
    # dominant size L_D = 3.67 G t = 0.40 mm
    _approx(msmpr.dominant_size(fit["G_mm_per_h"], T_H), 0.40, rel=0.02)
    # magma consistency check M_T = 6 k_v rho n0 (G t)^4 = 455 g/L
    M_check = msmpr.magma_consistency(1.0, RHO_C, fit["n0"],
                                       fit["G_mm_per_h"], T_H)
    _approx(M_check, 455.0, rel=0.02)
    return fit


def test_example3_weight_distribution():
    # W_f at the 20-mesh size: x = 0.833/0.1095 = 7.70 -> W_f = 0.944
    G = 0.0324
    W = msmpr.cumulative_weight_fraction(0.833, G, T_H)
    _approx(W, 0.944, rel=0.01)
    # and at 48 mesh: x = 0.295/0.1095 = 2.70 -> W_f = 0.286
    _approx(msmpr.cumulative_weight_fraction(0.295, G, T_H), 0.286, rel=0.01)
    # monotone check
    assert msmpr.cumulative_weight_fraction(0.147, G, T_H) < W


def test_population_density_units_guard():
    try:
        msmpr.population_density(450.0, 0.0, 1.0, RHO_C, 1.0, 0.335)
        raise AssertionError("zero screen fraction must raise")
    except ValueError:
        pass


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
