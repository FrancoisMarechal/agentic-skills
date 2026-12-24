"""Tests for the perry-heat-exchangers skill modules.

Validates the code against (a) hand calculations of the Perry equations and
(b) the worked example documented in examples/2026-12-24-kerosene-cooler.md.

Run: python3 -m pytest tests/ -q   (or python3 tests/test_perry_hx.py)
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import mtd
import overall_u
import shell_geometry as geom
import shell_side
import tube_side
import design


def _approx(a, b, rel=2e-3):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_lmtd_counter():
    # Hand check: dt1=75, dt2=25 -> LMTD = 50/ln(3) = 45.512
    lmtd, _, _ = mtd.lmtd_counter(120.0, 50.0, 25.0, 45.0)
    _approx(lmtd, 50.0 / math.log(3.0))
    # Equal terminal differences -> arithmetic value (no log blow-up)
    lmtd2, _, _ = mtd.lmtd_counter(100.0, 50.0, 30.0, 80.0)
    _approx(lmtd2, 20.0, rel=1e-6)


def test_lmtd_temperature_cross_rejected():
    # Hot out 20 C below cold out 45 C: countercurrent terminal dt2 = -25 -> cross
    for bad in [(100.0, 20.0, 25.0, 45.0)]:
        try:
            mtd.lmtd_counter(*bad)
            raise AssertionError("temperature cross must raise")
        except ValueError:
            pass


def test_ft_1_shell_pass():
    # Bowman chart 1-2 exchanger, R=3.5, S=0.2105: F_T ~ 0.81
    ft = mtd.ft_factor_1_shell_pass(3.5, 0.2105)
    assert 0.75 <= ft <= 0.90, ft
    # R = 1 branch
    ft_r1 = mtd.ft_factor_1_shell_pass(1.0, 0.30)
    assert 0.80 <= ft_r1 <= 1.01, ft_r1
    # F_T -> 1 for very small S (counterflow limit)
    _approx(mtd.ft_factor_1_shell_pass(2.0, 0.01), 1.0, rel=0.02)


def test_overall_u_series_resistance():
    # Hand check: h_o=1000, h_i=2000, no fouling, D_o=25.4mm, D_i=20.6mm,
    # steel k=50: wall term = x*D_o/(k*D_lm)
    x = (0.0254 - 0.0206) / 2
    d_lm = (0.0254 - 0.0206) / math.log(0.0254 / 0.0206)
    inv = 1 / 1000 + x * 0.0254 / (50 * d_lm) + (0.0254 / 0.0206) / 2000
    _approx(overall_u.overall_u(1000.0, 2000.0, k_wall=50.0), 1 / inv)


def test_typical_U_lookup():
    hits = overall_u.lookup_typical_U("kerosene or gas oil", "water")
    assert hits, "Table 11-3 must contain kerosene/water (Perry p. 11-25)"
    row = hits[0]
    _approx(row["U_min_W_m2K"], 25 * 5.6783, rel=5e-3)
    assert row["total_dirt_m2K_W"] > 0


def test_tube_count_formula():
    # Perry Eqs. 11-74/11-75, p. 11-41: 19 mm tubes, 0.737 m bundle, triangular,
    # 2 passes -> C = 0.75*(0.737/0.01905) - 36 = -7 (approx)
    N, C = geom.tube_count(0.737, 0.01905, "triangular", 2)
    assert 700 <= N <= 900, N  # Perry Eq. 11-74b for a 0.737 m bundle, 2 passes
    _approx(C, 0.75 * (0.737 / 0.01905) - 36.0, rel=1e-9)
    N1, _ = geom.tube_count(0.737, 0.01905, "triangular", 1)
    assert N1 > N  # fewer passes -> more tubes


def test_shell_geometry_delaware():
    # Eq. (11-7): N_c for D_s=0.59, l_c=0.147 (25% cut), p_p=0.0234/... use p_p
    p_p, p_n = geom.tube_pitches(0.02381, "triangular", 0.01905)
    _approx(p_p, 0.02381 * math.sqrt(3) / 2, rel=1e-9)
    N_c = geom.rows_crossed(0.59, 0.147, p_p)
    assert 5 <= N_c <= 25, N_c
    F_c = geom.fraction_tubes_crossflow(0.59, 0.147, 0.55)
    assert 0.5 <= F_c <= 1.0, F_c


def test_tube_side_film():
    # Water, v=1 m/s, 3/4 in 16 BWG tube: Re ~ 1e4*1.6e-2 -> turbulent check
    d_i = 0.01656
    h = tube_side.tube_film_coefficient(
        rho=995.0, v=1.2, d_i=d_i, mu=8.0e-4, c_p=4180.0, k=0.61)
    assert h["Re"] > 1e4
    assert 2000 <= h["h_i"] <= 12000, h["h_i"]  # typical water range (Perry Sec. 5)
    try:
        tube_side.tube_film_coefficient(rho=900.0, v=0.05, d_i=d_i,
                                         mu=5.0e-2, c_p=2000.0, k=0.15)
        raise AssertionError("laminar Re must be rejected in turbulent mode")
    except ValueError:
        pass


def test_shell_side_beta_flags():
    # The shell-side module must disclose its basis when chart factors are absent
    res = shell_side.shell_film_coefficient(
        W=5.0, S_m=0.03, c_p=2100.0, k=0.13, mu_b=1.2e-3, mu_w=1.0e-3,
        Re=15000.0, pitch_prime=0.02381, d_out=0.01905)
    assert res["basis"] == "default_factors"
    assert res["h_s"] < res["h_ideal"]  # correction factors < 1 reduce h


def test_worked_example_kerosene_cooler():
    """examples/2026-12-24-kerosene-cooler.md: 1.5 kg/s kerosene 120->50 C,
    water 25->45 C, 1-2 exchanger. Documented results must be reproduced."""
    est = design.sizing_estimate(
        W_hot=1.5, cp_hot=2000.0, T_hot_in=120.0, T_hot_out=50.0,
        W_cold=210000.0 / (4180.0 * 20.0), cp_cold=4180.0, T_cold_in=25.0, T_cold_out=45.0,
        U=0.225e3)
    _approx(est["Q_W"], 1.5 * 2000 * 70.0, rel=1e-9)          # 210 kW
    _approx(est["LMTD_K"], 50 / math.log(3.0), rel=1e-6)      # 45.51 K
    assert est["F_T_acceptable"], est["F_T"]                    # F_T >= 0.75
    # Area ~ 210 kW / (225 * MTD) with F_T ~ 0.81
    assert 18.0 < est["A_m2"] < 26.0, est["A_m2"]


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
