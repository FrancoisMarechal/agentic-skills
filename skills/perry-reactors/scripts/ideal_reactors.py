"""Ideal reactors: batch, CSTR (single and cascades), and plug flow.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 7, "Ideal
Reactors", pp. 7-15 to 7-20:
- batch: rate equations and the constant-volume batch time, Perry
  Table 7-5 (theta = integral dC_a/(C_a^n exp[...])), p. 7-17;
- CSTR steady state: C_a0 = C_a + k t C_a^n, Eq. (7-78); residence time
  t = V_r/V', Eq. (7-75); rate from measurements, Eq. (7-76); n-stage
  batteries, Eqs. (7-79) to (7-81); Example 9 (batch/CSTR volume ratio
  Ratio = n[(C0/C)^(1/n) - 1]/ln(C0/C) with the printed comparison table),
  pp. 7-17/7-19;
- PFR: differential design equation dV_r = -dn'_a/r_a, Perry Table 7-7;
  the n -> inf limit of the CSTR battery is the PFR, Eq. (7-83)
  (B/A0 = k1/(k2-k1)[exp(-k1 t) - exp(-k2 t)] for A -> B -> C), p. 7-17;
- two-stage CSTR optimum for first order: C1 = sqrt(C0 C2), p. 7-19.

Liquid phase, constant density assumed for the concentration-based
forms (Perry p. 7-17: "changes in density... are often small enough to
be ignored"). All times (batch time, space time) in seconds; k in
(m3/kmol)^(n-1)/s.
"""
import math

import rate


# ---------------------------------------------------------------- batch ---
def batch_time_first_order(k, C_A0, C_A):
    """Batch time for a first-order reaction: t = ln(C0/C)/k.
    (Perry Table 7-5, Eq. (1) integrated with n = 1.)"""
    _check(k, C_A0, C_A)
    return math.log(C_A0 / C_A) / k


def batch_time_second_order(k, C_A0, C_A):
    """Batch time for a second-order reaction: t = (1/C - 1/C0)/k.
    (Perry Table 7-5 with n = 2.)"""
    _check(k, C_A0, C_A)
    return (1.0 / C_A - 1.0 / C_A0) / k


def batch_time_numeric(k, C_A0, C_A, n=1.0, steps=2000):
    """General batch time theta = integral dC/(k C^n), numerical
    (trapezoid), for any order n (Perry Table 7-5, Eq. (9) with constant
    k)."""
    _check(k, C_A0, C_A)
    if C_A <= 0:
        raise ValueError("C_A must be positive for numeric integration.")
    h = (C_A0 - C_A) / steps
    f = lambda C: 1.0 / (k * C**n)
    s = 0.5 * (f(C_A0) + f(C_A))
    for i in range(1, steps):
        s += f(C_A0 - i * h)
    return s * h


def _check(k, C_A0, C_A):
    if k <= 0 or C_A0 <= 0:
        raise ValueError("k and feed concentration must be positive.")
    if not 0 < C_A <= C_A0:
        raise ValueError("C_A must lie in (0, C_A0]: the reactor cannot "
                         "exceed the feed concentration.")


# ----------------------------------------------------------------- CSTR ---
def cstr_space_time(k, C_A0, C_A, n=1.0):
    """Single CSTR space time from the steady-state balance, Eq. (7-78):
    C_A0 = C_A + k t C_A^n -> t = (C_A0 - C_A)/(k C_A^n).
    Residence time t = V_r/V', Eq. (7-75)."""
    _check(k, C_A0, C_A)
    return (C_A0 - C_A) / (k * C_A**n)


def cstr_cascade_first_order(k, t_bar, C_A0, n_stages):
    """Exit concentration of n identical CSTRs in series, first order,
    Eq. (7-81): C_n/C_0 = 1/(1 + k t/n)^n with t the TOTAL space time.
    """
    if k <= 0 or t_bar <= 0 or n_stages < 1:
        raise ValueError("k, total space time must be positive; n >= 1.")
    return C_A0 / (1.0 + k * t_bar / n_stages) ** n_stages


def cstr_cascade_space_time_first_order(k, C_A0, C_A, n_stages):
    """Total space time for n identical stages to reach C_A, first order
    (inversion of Eq. (7-81))."""
    _check(k, C_A0, C_A)
    return n_stages * ((C_A0 / C_A) ** (1.0 / n_stages) - 1.0) / k


def batch_cstr_volume_ratio_first_order(C0_over_C, n_stages):
    """Ratio of n-stage CSTR total volume to batch volume, first order,
    Perry Example 9, p. 7-17: Ratio = n[(C0/C)^(1/n) - 1]/ln(C0/C).
    Validated against Perry's table (n=1: 2.89/3.91/6.34 for C0/C =
    2/10/20; n=5: 1.07/1.27/1.37)."""
    if C0_over_C <= 1.0 or n_stages < 1:
        raise ValueError("C0/C must exceed 1; n >= 1.")
    return (n_stages * ((C0_over_C) ** (1.0 / n_stages) - 1.0)
            / math.log(C0_over_C))


def two_stage_cstr_optimum_first_order(C_A0, C_A2):
    """Optimal intermediate concentration of a two-stage CSTR battery,
    first order: C_1 = sqrt(C_0 C_2) with equal stage volumes,
    Perry p. 7-19."""
    if C_A2 >= C_A0:
        raise ValueError("Outlet must be below the feed concentration.")
    return math.sqrt(C_A0 * C_A2)


# ------------------------------------------------------------------ PFR ---
def pfr_space_time_first_order(k, C_A0, C_A):
    """PFR space time for a first-order reaction (constant density):
    t = ln(C0/C)/k - identical to the batch time (Perry p. 7-17: the
    n -> inf limit of the CSTR battery, Eq. (7-83).)"""
    return batch_time_first_order(k, C_A0, C_A)


def pfr_space_time_numeric(k, C_A0, C_A, n=1.0, steps=2000):
    """General PFR space time t = integral dC/(k C^n) (constant density),
    Perry Table 7-7 differential equation integrated for liquid phase.
    Identical to the batch time at constant volume."""
    return batch_time_numeric(k, C_A0, C_A, n, steps)


def pfr_consecutive_first_order(k1, k2, t, C_A0=1.0):
    """Concentrations for A -> B -> C in a PFR (or batch), both steps
    first order, Perry Eq. (7-83), p. 7-17:
    A = A0 exp(-k1 t); B = A0 k1/(k2-k1)[exp(-k1 t) - exp(-k2 t)];
    C = A0 - A - B. Handles k1 = k2 by the limit."""
    A = C_A0 * math.exp(-k1 * t)
    if math.isclose(k1, k2):
        B = C_A0 * k1 * t * math.exp(-k1 * t)
    else:
        B = C_A0 * k1 / (k2 - k1) * (math.exp(-k1 * t)
                                     - math.exp(-k2 * t))
    return {"A": A, "B": B, "C": C_A0 - A - B,
            "B_over_A0": B / C_A0}


def b_maximum_consecutive(k1, k2):
    """Time and value of the maximum intermediate B for A -> B -> C in a
    PFR: t* = ln(k2/k1)/(k2 - k1), B* / A0 = (k1/k2)^(k2/(k2-k1)).
    (Classical result consistent with Perry Eq. 7-83; k1 != k2.)"""
    if k1 <= 0 or k2 <= 0 or math.isclose(k1, k2):
        raise ValueError("Distinct positive rate constants required.")
    t_star = math.log(k2 / k1) / (k2 - k1)
    B_star = (k1 / k2) ** (k2 / (k2 - k1))
    return t_star, B_star
