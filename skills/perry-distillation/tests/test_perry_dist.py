"""Tests for perry-distillation, validated against Perry's own worked examples.

- Example 1 (FUG): butane-pentane splitter, Perry pp. 13-36/13-37.
  Converged values: N_m ~ 6.85, theta ~ 1.3647, R_m ~ 0.978, R ~ 2.52,
  x_D(i-C5) ~ 0.070, x_B(n-C4) ~ 0.017.
- Fenske/Underwood/Gilliland units checks and Kremser units checks.

Run: python3 tests/test_perry_dist.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import fenske
import gilliland
import kremser
import mccabe_thiele as mt
import underwood
import fug


def _approx(a, b, rel=0.03):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


# ---- Perry Example 1 data (p. 13-36, final converged table), F = 100 basis
ALPHAS = {"C3": 4.98, "iC4": 2.61, "nC4": 2.02, "iC5": 1.00, "nC5": 0.851}
Z_F = {"C3": 5.0, "iC4": 15.0, "nC4": 25.0, "iC5": 20.0, "nC5": 35.0}


def _example1_components():
    return [
        dict(name="C3", z_F=5.0, alpha=ALPHAS["C3"]),
        dict(name="iC4", z_F=15.0, alpha=ALPHAS["iC4"]),
        dict(name="nC4", z_F=25.0, alpha=ALPHAS["nC4"], is_lk=True),
        dict(name="iC5", z_F=20.0, alpha=ALPHAS["iC5"], is_ref=True),
        dict(name="nC5", z_F=35.0, alpha=ALPHAS["nC5"]),
    ]


def test_fenske_distribution_example1():
    # Fenske distribution at N_m = 7.0 with i-C5 split 3.48/16.52 (p. 13-37
    # final table): D total should be ~49.8, x_D(iC5) ~ 0.070,
    # x_D(nC4) ~ 0.485, x_B(nC5) ~ 0.653.
    comps = _example1_components()
    for c in comps:
        if c.get("is_ref"):
            c["split_D_over_B"] = 3.48 / 16.52
    dist = fenske.fenske_distribution(comps, 7.0)
    _approx(dist["D_total"], 49.78, rel=0.02)
    row = {r["name"]: r for r in dist["rows"]}
    _approx(row["iC5"]["x_D"], 0.0700, rel=0.03)
    _approx(row["nC4"]["x_D"], 0.4852, rel=0.03)
    _approx(row["nC5"]["x_B"], 0.6532, rel=0.02)


def test_underwood_example1():
    # Perry Table 13-8: theta = 1.3647, R_m = 0.9426 with the first-trial
    # x_D values (N_m = 6 distribution, D = 49.2).
    x_D = {"C3": 0.102, "iC4": 0.301, "nC4": 0.473, "iC5": 0.069, "nC5": 0.055}
    theta = underwood.underwood_theta(ALPHAS, Z_F, q=1.0)
    _approx(theta, 1.3647, rel=0.01)
    R_m = underwood.min_reflux(ALPHAS, x_D, theta)
    _approx(R_m, 0.9426, rel=0.02)


def test_gilliland_example1():
    # Perry p. 13-37: with R = 2.557, R_m = 0.9426, N = 10 the back-calculated
    # N_m is 6.95; with R = 2.519, R_m = 0.9782 it is 6.85.
    lhs = (lambda R, Rm: 1 - math.exp(
        ((1 + 54.4 * ((R - Rm) / (R + 1))) / (11 + 117.2 * ((R - Rm) / (R + 1))))
        * ((((R - Rm) / (R + 1)) - 1) / math.sqrt((R - Rm) / (R + 1)))))
    _approx(10 - lhs(2.557, 0.9426) * 11, 6.95, rel=0.01)
    _approx(10 - lhs(2.519, 0.9782) * 11, 6.85, rel=0.01)


def test_fug_rating_example1():
    """Full rating of the 10-stage splitter (Perry Example 1):
    N=10 stages, V=175 (lb mol/h basis), HK split 3.48/16.52.
    Converged: N_min ~ 6.85, R_min ~ 0.98, R ~ 2.52, D ~ 49.8."""
    res = fug.fug_rating(
        _example1_components(), q=1.0, N=10, V=175.0,
        hk_split=3.48 / 16.52)
    assert res["converged"], res
    _approx(res["N_min"], 6.85, rel=0.04)
    _approx(res["R_min"], 0.978, rel=0.05)
    _approx(res["R"], 2.52, rel=0.05)
    _approx(res["D_total"], 49.78, rel=0.02)


def test_fug_design_keys():
    # Design with key splits nC4 Dx/Bx = 24.16/0.84 and iC5 3.48/16.52:
    # N_min = log(28.76 * 0.2087/0.2099...)/log(2.02) ~ 4.6 -> use exact:
    # split_lk = 24.16/0.84 = 28.76, split_hk = 3.48/16.52 = 0.2107
    # N_m = log[(28.762/0.2107)]/log(2.02) = 6.99. Note: Perry's converged
    # 6.85 in Example 1 comes from the Gilliland rating back-calculation,
    # not from the key-split Fenske equation; 6.99 is the Fenske value.
    res = fug.fug_design(
        _example1_components(), q=1.0, R=2.52, lk_split=24.16 / 0.84,
        hk_split=3.48 / 16.52)
    _approx(res["N_min"], 6.99, rel=0.01)
    assert res["R_min"] > 0.5
    assert res["N"] > 8  # Gilliland: R close to minimum -> many stages


def test_mccabe_thiele_binary():
    # Benzene-toluene type binary, alpha = 2.5, z_F = 0.5, x_D = 0.95,
    # x_B = 0.05, total reflux stages:
    _approx(mt.min_stages_binary(2.5, 0.95, 0.05),
            math.log(19.0 * 19.0) / math.log(2.5), rel=1e-9)
    # Minimum reflux, bubble feed: pinch (0.5, y_eq(0.5)=0.714):
    R_m = mt.min_reflux_binary(2.5, 0.5, 0.95, q=1.0)
    _approx(R_m, (0.95 - 5 / 7) / (5 / 7 - 0.5), rel=1e-6)
    # Stages at R = 1.5 R_m: must exceed the total-reflux count
    res = mt.count_stages(2.5, 0.5, 0.95, 0.05, R=1.5 * R_m, q=1.0)
    assert res["converged"] and res["N"] > mt.min_stages_binary(2.5, 0.95, 0.05)


def test_kremser():
    # Units check of Eqs. (13-40)/(13-41): A = 2, N = 3
    # Phi_A = 1/(2^4 - 1) = 1/15
    _approx(kremser.fraction_not_absorbed(2.0, 3), 1.0 / 15.0, rel=1e-9)
    _approx(kremser.fraction_not_stripped(2.0, 3), 8.0 / 15.0, rel=1e-9)
    # Cascade: v_in = 100, l_in = 0 -> v_out = 100/15 = 6.67 absorbed 93.3%
    out = kremser.stage_out(v_in=100.0, l_in=0.0, L=100.0, V=100.0, K=0.5, N=3)
    _approx(out["v_out"], 100.0 / 15.0, rel=1e-9)
    # Stages for 90% recovery with A = 2: Phi_A = 0.1 -> N ~ 2.8
    N = kremser.stages_for_recovery(L=100.0, V=100.0, K=0.5, recovery=0.90)
    assert 2.0 < N < 4.0, N


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
