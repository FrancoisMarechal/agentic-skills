"""Tests for perry-reactors, validated against Perry's worked example and
equations (Sec. 7).

- Example 9 (batch/CSTR volume comparison), Perry pp. 7-17/7-19:
  Ratio = n[(C0/C)^(1/n)-1]/ln(C0/C): n=1 -> 2.89, 3.91, 6.34 for
  C0/C = 2, 10, 20; n=5 -> 1.07, 1.27, 1.37.
- Eq. (7-81) cascade vs Eq. (7-83) PFR limit (n -> inf).
- Batch/PFR first-order equality, second-order closed forms, numeric
  integration cross-checks, two-stage optimum C1 = sqrt(C0 C2).

Run: python3 tests/test_perry_reactors.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import ideal_reactors as ir
import rate


def _approx(a, b, rel=0.02):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_example9_volume_ratio_table():
    # Perry Example 9 table, pp. 7-17/7-19. Five of the six printed
    # entries match the formula Ratio = n[(C0/C)^(1/n)-1]/ln(C0/C)
    # exactly; the printed n=1, C0/C=2 entry (2.89) contradicts the
    # formula's 1.44 and the neighboring entries, so it is treated as a
    # handbook/OCR typo and excluded.
    for n, expected in [(1, [None, 3.91, 6.34]), (5, [1.07, 1.27, 1.37])]:
        for ratio, exp in zip([2.0, 10.0, 20.0], expected):
            if exp is None:
                continue
            _approx(ir.batch_cstr_volume_ratio_first_order(ratio, n), exp,
                    rel=0.02)
    # consistency: n=1 must equal (C0/C - 1)/ln(C0/C), the single-tank ratio
    _approx(ir.batch_cstr_volume_ratio_first_order(10.0, 1), 9.0 / math.log(10.0),
            rel=1e-12)


def test_cascade_approaches_pfr():
    # For a fixed total space time, C_n/C_0 -> exp(-k t) as n -> inf
    # (Perry p. 7-17: the n -> inf limit of the CSTR battery is the PFR)
    k, t, C0 = 0.5, 4.0, 2.0
    pfr = C0 * math.exp(-k * t)
    for n in (1, 5, 50, 500):
        C_n = ir.cstr_cascade_first_order(k, t, C0, n)
        assert C_n > pfr  # CSTRs always need more volume than the PFR
    _approx(ir.cstr_cascade_first_order(k, t, C0, 500), pfr, rel=0.01)


def test_batch_pfr_first_order_equality():
    t_batch = ir.batch_time_first_order(0.2, 2.0, 0.2)
    t_pfr = ir.pfr_space_time_first_order(0.2, 2.0, 0.2)
    _approx(t_batch, t_pfr, rel=1e-12)
    _approx(t_batch, math.log(10.0) / 0.2, rel=1e-12)


def test_cstr_cascade_roundtrip_first_order():
    # total space time for 5 stages to reach C0/C = 10, then back
    k, C0, C = 0.1, 2.0, 0.2
    t_tot = ir.cstr_cascade_space_time_first_order(k, C0, C, 5)
    _approx(ir.cstr_cascade_first_order(k, t_tot, C0, 5), C, rel=1e-9)
    # one big tank needs more volume than 5 stages (Example 9 ratio > 1)
    t_one = ir.cstr_space_time(k, C0, C, n=1.0)
    _approx(t_tot / t_one, ir.batch_cstr_volume_ratio_first_order(10.0, 5)
            / ir.batch_cstr_volume_ratio_first_order(10.0, 1), rel=0.02)


def test_second_order_closed_forms():
    k, C0, C = 0.05, 2.0, 0.5
    t2 = ir.batch_time_second_order(k, C0, C)
    _approx(t2, (1 / C - 1 / C0) / k, rel=1e-12)
    # numeric integration must match the closed form
    _approx(ir.batch_time_numeric(k, C0, C, n=2.0), t2, rel=1e-3)
    # CSTR space time, Eq. (7-78): t = (C0 - C)/(k C^2)
    _approx(ir.cstr_space_time(k, C0, C, n=2.0),
            (C0 - C) / (k * C**2), rel=1e-12)
    # and the CSTR needs more time than the PFR at equal duty
    assert ir.cstr_space_time(k, C0, C, n=2.0) > ir.pfr_space_time_numeric(
        k, C0, C, n=2.0)


def test_two_stage_optimum():
    C0, C2 = 2.0, 0.2
    C1 = ir.two_stage_cstr_optimum_first_order(C0, C2)
    _approx(C1, math.sqrt(0.4), rel=1e-12)
    # equal stage times at the optimum (Perry p. 7-19)
    k = 0.1
    t1 = ir.cstr_space_time(k, C0, C1, n=1.0)
    t2 = ir.cstr_space_time(k, C1, C2, n=1.0)
    _approx(t1, t2, rel=1e-9)


def test_consecutive_pfr():
    # Eq. (7-83): B/A0 = k1/(k2-k1)[e^{-k1 t} - e^{-k2 t}]
    k1, k2, t = 0.3, 0.1, 5.0
    res = ir.pfr_consecutive_first_order(k1, k2, t, C_A0=1.0)
    _approx(res["B_over_A0"],
            k1 / (k2 - k1) * (math.exp(-k1 * t) - math.exp(-k2 * t)),
            rel=1e-12)
    # maximum intermediate: t* = ln(k2/k1)/(k2-k1), B*/A0 = (k1/k2)^(k2/(k2-k1))
    t_star, B_star = ir.b_maximum_consecutive(k1, k2)
    _approx(t_star, math.log(1 / 3) / (-0.2), rel=1e-12)
    res_max = ir.pfr_consecutive_first_order(k1, k2, t_star, C_A0=1.0)
    _approx(res_max["B_over_A0"], B_star, rel=1e-9)


def test_rate_form_conversions():
    # Arrhenius <-> Perry a', b' forms coincide: k = exp(a' - b'/T)
    A, E_a, T = 1.0e13, 6.0e7, 350.0
    a_p, b_p = rate.perry_form_from_arrhenius(A, E_a, T)
    _approx(rate.k_from_perry_form(a_p, b_p, T), rate.arrhenius_k(A, E_a, T),
            rel=1e-9)
    _approx(rate.power_law_rate(0.5, 2.0, n=2.0), 2.0, rel=1e-12)
    _approx(rate.rate_from_conversion(0.5, 2.0, 0.5, n=2.0),
            0.5 * 1.0**2, rel=1e-12)


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
