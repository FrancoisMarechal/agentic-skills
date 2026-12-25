"""Tests for perry-liquid-extraction, validated against Perry's worked
example.

- Example 3 (shortcut calculation, case A), Perry p. 15-18:
  acetic acid water -> MIBK, F' = 80, S' = 199.8, X_f = 0.25, X_r = 0.01,
  Y_s = 0.001: Y_e = 0.097, m_1 = 0.833, m_r = 0.656, E = 1.85, N = 4.3.
- Eq. (15-9) crosscurrent units check and Eq. (15-17) round trip.

Run: python3 tests/test_perry_lle.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import equilibrium as eq
import stages as st


def _approx(a, b, rel=0.02):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


# ---- Perry Example 3 data (p. 15-18) -----------------------------------
A_HAND, B_HAND = 0.930, 1.10   # Y = 0.930 X^1.10, X 0.03-0.25 (Table 15-3)
F_PRIME = 80.0                  # kg water/h
S_PRIME = 199.8                 # kg MIBK/h
X_F = 0.25                      # kg acetic acid / kg water
X_R = 0.01
Y_S = 0.001                     # kg acetic acid / kg MIBK


def test_example3_bancroft_conversion():
    # X_f = 0.2/0.8, X_r = 0.01/0.99, Y_s = 0.2/199.8 (Perry Example 3)
    _approx(eq.to_bancroft(0.20, 0.80), 0.25, rel=1e-9)
    _approx(eq.to_bancroft(0.01, 0.99), 0.0101, rel=0.01)
    _approx(eq.to_bancroft(0.2, 199.8), 0.001, rel=0.02)


def test_example3_extract_composition():
    # Eq. (15-13): Y_e = 0.097 kg acetic acid/kg MIBK
    Y_e = st.operating_line_Y_from_balance(F_PRIME, S_PRIME, X_F, X_R, Y_S)
    _approx(Y_e, 0.097, rel=0.01)
    # Hand inversion: X_1 = (Y_e/A)^(1/b) = 0.128
    X_1 = eq.hand_X_from_Y(Y_e, A_HAND, B_HAND)
    _approx(X_1, 0.128, rel=0.01)
    return Y_e


def test_example3_slopes_and_factor():
    # m_1 = 0.833 at X = 0.128; m_r = K' = 0.656 at the raffinate end;
    # geometric mean m = 0.739; E = 1.85 (Perry p. 15-18)
    m_1 = eq.hand_slope(0.128, A_HAND, B_HAND)
    _approx(m_1, 0.833, rel=0.01)
    m_r = 0.656
    m = eq.geometric_mean_slope(m_1, m_r)
    _approx(m, 0.739, rel=0.01)
    E = st.extraction_factor(m, S_PRIME, F_PRIME)
    _approx(E, 1.85, rel=0.02)
    return E


def test_example3_stage_count():
    # Eq. (15-14): N = 4.3 theoretical stages
    E = test_example3_slopes_and_factor()
    m = eq.geometric_mean_slope(eq.hand_slope(0.128, A_HAND, B_HAND), 0.656)
    N = st.countercurrent_stages(X_F, X_R, Y_S, m, E)
    _approx(N, 4.3, rel=0.02)
    # consistent with the right-triangular result of Example 2: ~4+ stages


def test_crosscurrent_equation():
    # Eq. (15-9) units check: X_f/X_r = 25, K'S'/F' = 1 -> N = log25/log2
    _approx(st.crosscurrent_stages(0.25, 0.01, 0.4008, 0.5),
            math.log(25.0) / math.log(1.2004), rel=1e-9)


def test_kremser_roundtrip():
    # Eq. (15-17) must invert Eq. (15-14)
    E, m, N = 1.85, 0.739, 4.3
    X_r = st.raffinate_from_stages(X_F, Y_S, m, E, N)
    _approx(X_r, 0.01, rel=0.03)
    _approx(st.countercurrent_stages(X_F, X_r, Y_S, m, E), N, rel=0.02)
    # E = 1 branch, Eq. (15-15)/(15-18)
    X_r1 = st.raffinate_from_stages(0.25, 0.001, 1.0, 1.0, 4.0)
    _approx(X_r1, 0.001 + 0.249 / 5.0, rel=1e-9)
    _approx(st.countercurrent_stages(0.25, X_r1, 0.001, 1.0, 1.0), 4.0,
            rel=1e-9)


def test_single_stage_and_mix_point():
    # Eq. (15-8): F = 100, R = 90, E = 10, x_f = 0.2, x_r = 0.1
    _approx(st.single_stage_K(100.0, 90.0, 10.0, 0.2, 0.1),
            9.0 * (100.0 / 90.0 * 2.0 - 1.0), rel=1e-9)
    # Eq. (15-10) Example 2 mix point: z_m = 0.0673
    _approx(st.mix_point(100.0, 0.20, 200.0, 0.001), 0.0673, rel=0.01)


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
