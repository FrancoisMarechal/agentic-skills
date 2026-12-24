"""Underwood minimum-reflux equations.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 13,
pp. 13-35/13-36, Eqs. (13-37), (13-38). Assumptions: constant molar
overflow, saturated liquid/vapor feed, only the two keys distribute at
minimum reflux (Perry p. 13-36), effective alphas from Eqs. (13-35)/(13-36).

Perry p. 13-36: theta must lie between alpha_hk and alpha_lk and should be
determined to four decimal places.
"""
import math


def underwood_theta(alphas, z_F, q, tol=1e-8):
    """Solve Eq. (13-38): sum(alpha_i z_iF / (alpha_i - theta)) = 1 - q.

    alphas: dict name -> effective relative volatility (HK = 1.0).
    z_F: dict name -> feed mole fraction.
    q: thermal condition (1.0 bubble point, 0.0 saturated vapor, between
    for partial vaporization; q = cp(Tb-Tf)/lambda for liquid feed below
    bubble point, Perry Fig. 13-15 p. 13-28).

    Bisection on theta in (alpha_hk, alpha_lk). Returns theta.
    """
    items = [(a, z_F[k]) for k, a in alphas.items() if z_F.get(k, 0.0) > 0.0]
    if not items:
        raise ValueError("Empty feed composition.")
    z_tot = sum(z for _, z in items)
    if abs(z_tot - 1.0) > 1e-9:  # accept any molar basis, normalize
        items = [(a, z / z_tot) for a, z in items]
    lo = 1.0 + 1e-10          # alpha of the heavy key (reference)
    hi = min(a for a, _ in items if a > 1.0) - 1e-10   # alpha of the light key
    if not hi > lo:
        raise ValueError("Need a light key with alpha > 1 (HK = 1).")

    def f(theta):
        return sum(a * z / (a - theta) for a, z in items) - (1.0 - q)

    flo, fhi = f(lo), f(hi)
    # f(lo) -> -inf term dominates negative for hk..., f(hi) -> +inf for lk
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if abs(fm) < tol or (hi - lo) < 1e-12:
            return mid
        if (fm < 0) == (flo < 0):
            lo, flo = mid, fm
        else:
            hi, fhi = mid, fm
    return 0.5 * (lo + hi)


def min_reflux(alphas, x_D, theta):
    """Minimum reflux ratio from Eq. (13-37): R_m + 1 = sum(alpha_i x_iD/(alpha_i - theta)).

    alphas: dict name -> effective relative volatility (HK = 1.0).
    x_D: dict name -> distillate mole fraction (at minimum reflux; the Fenske
    total-reflux values are used in the shortcut, Perry p. 13-37 notes this
    inconsistency).
    """
    x_tot = sum(v for v in x_D.values() if v > 0.0)
    if abs(x_tot - 1.0) > 1e-9:  # accept any molar basis, normalize
        x_D = {k: v / x_tot for k, v in x_D.items()}
    s = sum(a * x_D[k] / (a - theta) for k, a in alphas.items()
            if x_D.get(k, 0.0) > 0.0 and a > theta)
    # components with alpha < theta (heavier than HK) contribute negatively if
    # present in D; include them per Eq. (13-37)
    s += sum(a * x_D[k] / (a - theta) for k, a in alphas.items()
             if x_D.get(k, 0.0) > 0.0 and a < theta)
    return s - 1.0
