"""Mean temperature difference (MTD) for heat exchangers.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 11
"Mean Temperature Difference", Eqs. (11-5a), (11-5b), p. 11-4/11-5.
F_T for 1-shell-pass exchangers: analytical form of the Bowman-Mueller-Nagle
charts (Fig. 11-4a), p. 11-5. Perry states F_T < 0.75 is generally unacceptable
(0.8 recommended minimum), p. 11-5.

Units: any consistent temperature unit.
"""
import math


def lmtd_counter(T1_in, T1_out, T2_in, T2_out):
    """Logarithmic-mean temperature difference, countercurrent flow.

    Perry Eq. (11-5a), p. 11-4: LMTD = (dt1 - dt2) / ln(dt1/dt2) where
    dt1 = T1_in - T2_out and dt2 = T1_out - T2_in (hot stream 1, cold stream 2).

    Returns (lmtd, dt1, dt2). Raises ValueError if temperature cross
    (non-positive terminal temperature difference).
    """
    dt1 = T1_in - T2_out
    dt2 = T1_out - T2_in
    if dt1 <= 0 or dt2 <= 0:
        raise ValueError(
            "Temperature cross: terminal temperature differences must be "
            "positive for pure countercurrent LMTD (Perry p. 11-4, assumption set)."
        )
    if math.isclose(dt1, dt2, rel_tol=1e-9):
        return dt1, dt1, dt2
    return (dt1 - dt2) / math.log(dt1 / dt2), dt1, dt2


def lmtd_cocurrent(T1_in, T1_out, T2_in, T2_out):
    """Logarithmic-mean temperature difference, cocurrent flow.

    Perry Eq. (11-5b), p. 11-4: dt1 = T1_in - T2_in, dt2 = T1_out - T2_out.
    """
    dt1 = T1_in - T2_in
    dt2 = T1_out - T2_out
    if dt1 <= 0 or dt2 <= 0:
        raise ValueError("Cocurrent LMTD requires both terminal "
                         "temperature differences positive (Perry Eq. 11-5b).")
    if math.isclose(dt1, dt2, rel_tol=1e-9):
        return dt1
    return (dt1 - dt2) / math.log(dt1 / dt2)


def ft_factor_1_shell_pass(R, S):
    """F_T correction factor, one shell pass / 2 or more tube passes.

    Analytical equivalent of Perry Fig. 11-4a, p. 11-5 (Bowman, Mueller,
    Nagle 1940), with R = (T1-T2)/(t2-t1) and S = (t2-t1)/(T1-t1):
        F_T = sqrt(R^2+1) ln[(1-S)/(1-RS)] /
              ((R-1) ln[(2 - S(R+1-sqrt(R^2+1))) / (2 - S(R+1+sqrt(R^2+1)))])
    R = 1 case handled by limit. Perry p. 11-5: reject designs with F_T < 0.75.
    """
    if not (0 <= S < 1):
        raise ValueError("S = (t2-t1)/(T1-t1) must lie in [0, 1).")
    if R < 0:
        raise ValueError("R must be non-negative.")
    w = math.sqrt(R * R + 1.0)
    if math.isclose(R, 1.0, rel_tol=1e-9):
        # R -> 1 limit: F_T = S*w / (1-S) / ln(...) collapses to closed form
        # F_T = sqrt(2)*S / ((1-S)*ln((2-S(2-sqrt2))/(2-S(2+sqrt2))))
        arg = (2.0 - S * (2.0 - math.sqrt(2))) / (2.0 - S * (2.0 + math.sqrt(2)))
        if arg <= 0:
            raise ValueError("No feasible solution: temperature cross (R = 1).")
        return math.sqrt(2) * S / ((1.0 - S) * math.log(arg))
    if R * S >= 1:
        raise ValueError(
            "R*S >= 1: temperature cross, infeasible 1-shell-pass design."
        )
    arg = (2.0 - S * (R + 1.0 - w)) / (2.0 - S * (R + 1.0 + w))
    if arg <= 0:
        raise ValueError("Temperature cross: infeasible 1-shell-pass design.")
    return w / (R - 1.0) * math.log((1.0 - S) / (1.0 - R * S)) / math.log(arg)


def mtd_1_shell_pass(T1_in, T1_out, T2_in, T2_out, ft_min=0.75):
    """MTD for a 1-shell-pass, 2-or-more-tube-pass exchanger (1-2 type).

    Returns dict with lmtd_counter, R, S, F_T, mtd and an acceptability flag
    per Perry p. 11-5 (F_T >= 0.75, 0.8 recommended).
    """
    lmtd, dt1, dt2 = lmtd_counter(T1_in, T1_out, T2_in, T2_out)
    R = (T1_in - T1_out) / (T2_out - T2_in)
    S = (T2_out - T2_in) / (T1_in - T2_in)
    ft = ft_factor_1_shell_pass(R, S)
    return {
        "lmtd_counter": lmtd,
        "dt1": dt1,
        "dt2": dt2,
        "R": R,
        "S": S,
        "F_T": ft,
        "MTD": ft * lmtd,
        "acceptable": ft >= ft_min,
    }
