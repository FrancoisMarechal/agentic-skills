"""Tests for perry-gas-absorption, validated against Perry's worked examples.

- Example 1 (gas solubility), Perry p. 14-5: x_H2 = 3.86e-6, 0.43 ppmw.
- Example 3 (air stripping of TCE), Perry p. 14-10: N_OL = 3.75 -> 1.51 ppb.
- Colburn/Souders-Brown/Edmister units checks, Eqs. (14-23), (14-31) to (14-34),
  (14-36) to (14-38).

Run: python3 tests/test_perry_abs.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import henry
import packed_tower as pt
import plate_tower as plt


def _approx(a, b, rel=0.03):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_example1_hydrogen_solubility():
    res = henry.example1_hydrogen_solubility()
    _approx(res["x_H2"], 3.86e-6, rel=0.02)
    _approx(res["ppm_weight"], 0.43, rel=0.05)


def test_example3_tce_stripping():
    res = pt.example3_tce_stripping()
    _approx(res["N_OL"], 3.75, rel=1e-9)
    _approx(res["ppb_out"], 1.51, rel=0.10)


def test_colburn_n_og_units():
    # Hand check of Eq. (14-23): y1=0.05, y2=0.005, x2=0, m=20,
    # G/L = 1/40 -> mG/L = 0.5:
    N = pt.n_og_colburn(y1=0.05, y2=0.005, x2=0.0, m=20.0,
                        G_M=1.0, L_M=40.0)
    expected = 2.0 * math.log(0.5 * (0.05 / 0.005) + 0.5)
    _approx(N, expected, rel=1e-9)
    # below-minimum liquid rate must be rejected
    try:
        pt.n_og_colburn(0.05, 0.001, 0.0, 20.0, 1.0, 30.0)  # mG/L = 0.667 ok
        pt.n_og_colburn(0.05, 0.001, 0.0, 20.0, 1.0, 10.0)  # mG/L = 2 -> error
        raise AssertionError("mG/L >= 1 must raise")
    except ValueError as e:
        assert "minimum" in str(e) or "impossible" in str(e)


def test_n_ol_stripping_units():
    # Eq. (14-28) hand check: rich liquid in at top = 38 ppm basis, lean out
    # 0.0015, zero gas at the bottom, L/(mG) = 0.057 (stripping regime,
    # S = 17.6, Example 3's mG/L = 417/23.7):
    s = 0.057
    N = pt.n_ol_strip_colburn(38.0, 0.0015, 0.0, m=1.0, G_M=1.0, L_M=0.057)
    expected = (1.0 / (1.0 - s)) * math.log((1.0 - s) * (38.0 / 0.0015) + s)
    _approx(N, expected, rel=1e-9)
    # must reject an absorption-regime L/(mG) > 1
    try:
        pt.n_ol_strip_colburn(38.0, 0.0015, 0.0, 1.0, 1.0, 30.0)
        raise AssertionError("L/(mG) > 1 must raise for stripping")
    except ValueError as e:
        assert "impossible" in str(e)


def test_souders_brown_and_colburn_consistency():
    # Eq. (14-31) with A=1.2, N=5 vs Colburn Eq. (14-33) round trip:
    A, N, y1, y2s = 1.2, 5.0, 0.10, 0.0
    frac = plt.recovery_souders_brown(y1, y2s, A, N)
    y2 = y1 - frac * (y1 - y2s)
    N_back = plt.plates_colburn(y1, y2, y2s, A)
    _approx(N_back, N, rel=1e-9)
    # A = 1 limit, Eq. (14-32): fraction = N/(N+1)
    _approx(plt.recovery_souders_brown(0.1, 0.0, 1.0, 4.0), 4.0 / 5.0, rel=1e-9)


def test_edmister_factors():
    # Eqs. (14-37)/(14-38) hand check with A1 = 2, A2 = 1.5:
    A_star, A_prime = plt.edmister_effective_factors(2.0, 1.5)
    _approx(A_star, math.sqrt(2.0 * 2.5 + 0.25) - 0.5, rel=1e-12)
    _approx(A_prime, 2.0 * 2.5 / 3.0, rel=1e-12)


def test_hog_hetp_relations():
    # Eq. (14-19a) dilute form and Eq. (14-29):
    _approx(pt.h_og_from_phases(0.5, 0.3, 1.0, 2.0, 1.5), 0.5 + 0.75 * 0.3,
            rel=1e-12)
    # Eq. (14-29): for absorption (mG/L = 0.75 < 1) HETP > H_OG, and the
    # ratio equals ln(r)/(r-1):
    _approx(pt.hetp_from_hog(1.0, 1.0, 2.0, 1.5),
            math.log(0.75) / (0.75 - 1.0), rel=1e-12)
    # limit mG/L -> 1
    _approx(pt.hetp_from_hog(1.0, 1.0, 1.0, 1.0 + 1e-9), 1.0, rel=1e-6)


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
