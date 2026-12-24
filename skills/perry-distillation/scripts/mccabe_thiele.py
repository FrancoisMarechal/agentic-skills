"""Binary McCabe-Thiele method (numerical staircase).

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 13, "Graphical
Methods for Binary Distillation", pp. 13-26 to 13-34:
- equilibrium data and y-x diagrams, p. 13-27;
- rectifying/stripping operating lines, p. 13-27;
- thermal condition of the feed (q-line), p. 13-28;
- stage construction and total-column construction, pp. 13-29 to 13-32;
- minimum stages (total reflux) and minimum reflux, p. 13-32;
- optimum reflux ratio (rule of thumb R ~ 1.2-1.5 R_m region), p. 13-32;
- stage efficiency (Murphree), p. 13-34.

Numerical construction: constant relative volatility y = alpha x/(1+(alpha-1)x)
or a user-supplied equilibrium function y_eq(x).
"""
import math


def y_from_x(x, alpha):
    """Constant-relative-volatility equilibrium curve, Perry p. 13-10..13-16
    (Eq. (13-2) form y_i = K_i x_i / sum K_j x_j reduces to this in binary)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return alpha * x / (1.0 + (alpha - 1.0) * x)


def x_from_y(y, alpha):
    """Inverse of the constant-relative-volatility equilibrium curve."""
    if y <= 0:
        return 0.0
    if y >= 1:
        return 1.0
    return y / (alpha - (alpha - 1.0) * y)


def q_line(q, x):
    """Feed q-line y = q/(q-1) x - z_F/(q-1), Perry p. 13-28."""
    if math.isclose(q, 1.0):
        return x  # vertical line at z_F: caller handles q=1 specially
    return q / (q - 1.0) * x - None


def q_line_point(q, z_F, x):
    """y on the q-line at abscissa x (q=1 -> vertical at z_F)."""
    if math.isclose(q, 1.0):
        return None
    return q / (q - 1.0) * x - z_F / (q - 1.0)


def intersection_q_line_rectifying(alpha, z_F, q, x_D, R):
    """Intersection point of the q-line and the rectifying line.
    Returns (x, y). Rectifying line: y = R/(R+1) x + x_D/(R+1), Perry p. 13-27.
    """
    # rect: y = m x + b with m = R/(R+1), b = x_D/(R+1)
    m_r, b_r = R / (R + 1.0), x_D / (R + 1.0)
    if math.isclose(q, 1.0):
        x = z_F
        return x, m_r * x + b_r
    m_q = q / (q - 1.0)
    b_q = -z_F / (q - 1.0)
    x = (b_q - b_r) / (m_r - m_q)
    return x, m_r * x + b_r


def min_reflux_binary(alpha, z_F, x_D, q=1.0):
    """Minimum reflux ratio for a binary (pinch at the feed point on the
    equilibrium curve), Perry p. 13-32. For q=1 (bubble feed) the pinch is
    at (z_F, y_eq(z_F)); general q uses the q-line/equilibrium intersection.
    """
    if math.isclose(q, 1.0):
        y_p = y_from_x(z_F, alpha)
    else:
        # find intersection of q-line and equilibrium curve by bisection
        lo, hi = 0.0, 1.0
        def resid(x):
            yq = q_line_point(q, z_F, x)
            return yq - y_from_x(x, alpha)
        r_lo, r_hi = resid(lo), resid(hi)
        x = None
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            rm = resid(mid)
            if abs(rm) < 1e-10:
                x = mid
                break
            if (rm < 0) == (r_lo < 0):
                lo, r_lo = mid, rm
            else:
                hi, r_hi = mid, rm
        if x is None:
            x = 0.5 * (lo + hi)
        y_p = y_from_x(x, alpha)
    if math.isclose(y_p, x_D):
        raise ValueError("Feed pinch equals distillate composition.")
    return (x_D - y_p) / (y_p - z_F) if math.isclose(q, 1.0) else _R_from_pinch(x, y_p, z_F, x_D, q)


def _R_from_pinch(x_p, y_p, z_F, x_D, q):
    """R_min from a pinch point (x_p, y_p) on the rectifying line:
    y_p = R/(R+1) x_p + x_D/(R+1)."""
    if math.isclose(x_p, x_D):
        raise ValueError("Degenerate pinch.")
    return (x_D - y_p) / (y_p - x_p)


def min_stages_binary(alpha, x_D, x_B):
    """Minimum stages at total reflux, Fenske form for binaries:
    N_m = log[(x_D/(1-x_D)) ((1-x_B)/x_B)] / log(alpha), consistent with
    Perry Eq. (13-32), p. 13-35."""
    if not 0 < x_D < 1 or not 0 < x_B < 1:
        raise ValueError("x_D and x_B must be mole fractions in (0,1).")
    return math.log((x_D / (1.0 - x_D)) * ((1.0 - x_B) / x_B)) / math.log(alpha)


def count_stages(alpha, z_F, x_D, x_B, R, q=1.0, y_eq=None):
    """Number of theoretical stages by staircase construction,
    Perry pp. 13-29 to 13-32.

    Stepping from the distillate (x_D) down to x_B with the rectifying line
    y = R/(R+1) x + x_D/(R+1), the stripping line through (x_B, x_B) and the
    q-line/rectifying intersection, and the equilibrium curve y_eq(x)
    (default: constant alpha). Reboiler counts as one stage (partial
    reboiler, Perry p. 13-29). Returns dict with N, feed_stage (1-based from
    the top, stage index where the operating line switches) and the pinch
    flag if x_B is not reachable.
    """
    if y_eq is None:
        y_eq = lambda x: y_from_x(x, alpha)
    xf, yf = intersection_q_line_rectifying(alpha, z_F, q, x_D, R)
    if yf is None:
        xf = z_F
        yf = y_eq(z_F)
    m_r, b_r = R / (R + 1.0), x_D / (R + 1.0)
    # stripping line through (x_B, x_B) and (xf, yf)
    m_s = (yf - x_B) / (xf - x_B) if xf != x_B else float("inf")
    b_s = x_B - m_s * x_B
    x, y = x_D, x_D
    N = 0.0
    feed_stage = None
    n_max = 500
    while x > x_B and N < n_max:
        # horizontal to equilibrium curve: solve y_eq(x_new) = y
        x_new = _solve_eq_x(y_eq, y)
        if x_new is None or x_new >= x:
            return {"N": None, "converged": False,
                    "reason": "pinch before x_B: increase R or stages"}
        x = x_new
        # vertical down to operating line
        if x > xf:
            y = m_r * x + b_r
        else:
            if feed_stage is None:
                feed_stage = math.ceil(N)
            y = m_s * x + b_s
        N += 1.0
    if y < x_B - 1e-9 and x <= x_B:
        N -= 0.0
    total = N if x <= x_B else None
    # the last step crosses x_B: subtract the fractional overshoot
    return {"N": total, "converged": total is not None,
            "feed_stage": feed_stage}


def _solve_eq_x(y_eq, y):
    """Invert the equilibrium curve by bisection; returns None on failure."""
    lo, hi = 0.0, 1.0
    f_lo = y_eq(lo) - y
    f_hi = y_eq(hi) - y
    if f_lo > 0 or f_hi < 0:
        return None
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        fm = y_eq(mid) - y
        if abs(fm) < 1e-12:
            return mid
        if (fm < 0) == (f_lo < 0):
            lo, f_lo = mid, fm
        else:
            hi, f_hi = mid, fm
    return 0.5 * (lo + hi)
