"""Tests for perry-leaching.

Perry Sec. 18's leaching subsection gives Eq. (18-42) and the algebraic
method but no fully numerical worked example, so validation is by
units/limit checks and cross-validation between the two independent
implementations (Eq. 18-42 and the stage-by-stage recursion):

- unity-slope equilibrium consistency (p. 18-55);
- the a = O (equal retention and overflow) case: x_N = x_feed/(N+1);
- Eq. (18-42) vs the stage-by-stage model on the same duty;
- terminal-stream balance closure.

Run: python3 tests/test_perry_leach.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

import stages as st


def _approx(a, b, rel=1e-3):
    assert math.isclose(a, b, rel_tol=rel), f"{a} != {b}"


def test_terminal_streams_balance():
    # 100 kg/h inerts, feed carries 50 kg/h solution at 0.10 solute,
    # 100 kg/h fresh solvent, retention 0.5 kg solution/kg inert
    ts = st.terminal_streams(100.0, 50.0, 0.10, 100.0, retention=0.5)
    _approx(ts["underflow_solution"], 50.0, rel=1e-9)
    _approx(ts["overflow"], 100.0, rel=1e-9)
    # total solute conserved: 5 kg/h in must appear in the mixed outflow
    _approx(ts["total_solute"], 5.0, rel=1e-9)
    _approx((ts["overflow"] + ts["underflow_solution"])
            * ts["x_mixed_out"], 5.0, rel=1e-9)


def test_equal_retention_half_each_stage():
    # a = O: each ideal stage halves the solute fraction; after N
    # stages x_N = x_feed/(N+1) (constant underflow, y = x).
    # With retention 0.5 on 100 kg inerts, a = 50; feed solution 50 and
    # solvent 50 give O = 50 = a.
    for N in (1, 3, 5):
        res = st.stage_by_stage(inerts=100.0, feed_solution=50.0,
                                x_feed=0.10, solvent_flow=50.0,
                                retention=0.5, n_stages=N)
        _approx(res["x_raffinate_underflow"], 0.10 / (N + 1), rel=1e-4)


def test_equation_18_42_matches_recursion():
    # Same duty both ways: 5-stage battery, a = 50, O = 100, x_f = 0.10.
    # Operating-line terminals: feed end (x_b, y_b) = (x_feed, extract);
    # solvent end (x_s, y_s) = (raffinate underflow, fresh solvent = 0).
    N = 5
    res = st.stage_by_stage(inerts=100.0, feed_solution=50.0, x_feed=0.10,
                            solvent_flow=100.0, retention=0.5, n_stages=N)
    x_b, y_b = 0.10, res["y_extract"]
    x_s, y_s = res["x_raffinate_underflow"], 0.0
    _approx(st.stages_equation_18_42(y_b, x_b, y_s, x_s), N, rel=0.01)
    # The a = O case (E = 1) is the degenerate limit of the log form
    # (like Kremser at E = 1); the stage-by-stage recursion covers it.


def test_stage_search_roundtrip():
    # find the stages for a target raffinate, then verify
    N = st.stages_for_raffinate(100.0, 50.0, 0.10, 100.0, 0.5,
                                x_target=0.017)
    res = st.stage_by_stage(100.0, 50.0, 0.10, 100.0, 0.5, N)
    assert res["x_raffinate_underflow"] <= 0.017
    res_prev = st.stage_by_stage(100.0, 50.0, 0.10, 100.0, 0.5, N - 1)
    assert res_prev["x_raffinate_underflow"] > 0.017
    # more solvent -> fewer stages for the same target
    N_wet = st.stages_for_raffinate(100.0, 50.0, 0.10, 200.0, 0.5,
                                    x_target=0.017)
    assert N_wet <= N


def test_more_stages_better_recovery():
    res1 = st.stage_by_stage(100.0, 50.0, 0.10, 100.0, 0.5, 1)
    res5 = st.stage_by_stage(100.0, 50.0, 0.10, 100.0, 0.5, 5)
    assert res5["recovery"] > res1["recovery"]
    assert res5["x_raffinate_underflow"] < res1["x_raffinate_underflow"]


def _main():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"PASS {fn.__name__}")
    print(f"\n{len(fns)} tests passed.")


if __name__ == "__main__":
    _main()
