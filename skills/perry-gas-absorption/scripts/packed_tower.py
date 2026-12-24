"""Packed-tower absorber and stripper design (transfer units).

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 14,
"Use of Operating Curve" and "Calculation of Transfer Units", pp. 14-8 to
14-10:
- operating curve Eq. (14-12), dilute straight line Eq. (14-13);
- N_OG definition Eq. (14-18), H_OG combination Eq. (14-19a);
- Wiegand approximation Eqs. (14-21)/(14-22), p. 14-9;
- Colburn dilute-solution equation Eq. (14-23), p. 14-9;
- stripping N_OL Eq. (14-25) and dilute form Eq. (14-28), p. 14-10;
- HETP relation Eq. (14-29), p. 14-10;
- liquid-to-gas rules of thumb p. 14-6: L/G = 1.2 to 1.5 x (L/G)_min,
  or m G_M/L_M ~ 0.7; design at 60-80% of flooding, p. 14-6.

Worked validation case: Perry Example 3 (air stripping of TCE from water,
p. 14-10): N_OL = 3.75 -> outlet 1.51 ppb.
"""
import math


def operating_line_dilute(y, G_M, L_M, y2, x2):
    """Dilute operating line, Eq. (14-13): x = x2 + (G_M/L_M)(y - y2)."""
    return x2 + (G_M / L_M) * (y - y2)


def absorption_factor(G_M, L_M, m):
    """A = L_M/(m G_M), Perry p. 14-11 (reciprocal of m G_M/L_M)."""
    if m <= 0:
        raise ValueError("Equilibrium slope m must be positive.")
    return L_M / (m * G_M)


def n_og_colburn(y1, y2, x2, m, G_M, L_M):
    """Number of overall gas-phase transfer units for dilute absorption,
    Colburn Eq. (14-23), p. 14-9.

    y1: inlet (bottom) gas solute mole fraction; y2: outlet (top) gas;
    x2: inlet solvent composition; m: equilibrium slope (y* = m x);
    G_M, L_M: gas and liquid molar fluxes (any consistent unit).
    """
    r = m * G_M / L_M  # = 1/A
    if math.isclose(r, 1.0):
        raise ValueError("m G/L = 1: pinch, infinite transfer units.")
    if r >= 1.0:
        raise ValueError("m G/L >= 1: liquid rate below minimum, "
                         "specified separation impossible (Perry p. 14-6).")
    if y2 - m * x2 <= 0:
        raise ValueError("y2 must exceed the equilibrium value m x2.")
    return (1.0 / (1.0 - r)) * math.log(
        (1.0 - r) * ((y1 - m * x2) / (y2 - m * x2)) + r)


def n_og_wiegand(y1, y2, driving_force):
    """Wiegand correction, Eq. (14-22), p. 14-9:
    N_OG = 0.5 ln((1-y2)/(1-y1)) + integral dy/(y - y*).

    The dilute integral term is supplied by `driving_force`, a callable
    returning y - y* at a given y (from the operating line x(y) and the
    equilibrium curve y*(x)). Evaluated by adaptive Simpson integration.
    """
    def f(y):
        return 1.0 / driving_force(y)
    lo, hi = min(y2, y1), max(y2, y1)
    integral = _simpson(f, lo, hi, 400)
    return 0.5 * math.log((1.0 - y2) / (1.0 - y1)) + (integral if y1 > y2 else -integral)


def _simpson(f, a, b, n):
    if n % 2:
        n += 1
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += f(a + i * h) * (4 if i % 2 else 2)
    return s * h / 3.0


def tower_height(N, H):
    """Packed height, Eq. (14-15): h_T = H N (H_OG N_OG or H_OL N_OL)."""
    if N <= 0 or H <= 0:
        raise ValueError("N and H must be positive.")
    return N * H


def h_og_from_phases(H_G, H_L, G_M, L_M, m):
    """Overall gas-phase HTU from phase HTUs, Eq. (14-19a), p. 14-9
    (dilute form, y_BM terms ~ 1): H_OG = H_G + (m G_M/L_M) H_L."""
    return H_G + (m * G_M / L_M) * H_L


def hetp_from_hog(H_OG, G_M, L_M, m):
    """HETP from H_OG, Eq. (14-29), p. 14-10:
    HETP = H_OG ln(mG/L) / (mG/L - 1)."""
    r = m * G_M / L_M
    if math.isclose(r, 1.0):
        return H_OG  # limit of ln(r)/(r-1) -> 1
    return H_OG * math.log(r) / (r - 1.0)


def n_ol_strip_colburn(x_top_in, x_bottom_out, y_bottom_in, m, G_M, L_M):
    """Number of overall liquid-phase transfer units for dilute stripping,
    Eq. (14-28), p. 14-10.

    Perry's nomenclature (Fig. 14-3): 1 = bottom, 2 = top. The rich liquid
    enters at the TOP (x_top_in = x_2) and leaves lean at the BOTTOM
    (x_bottom_out = x_1); the stripping gas enters at the bottom
    (y_bottom_in = y_1). Eq. (14-28):
    N_OL = 1/(1 - L/(mG)) ln[(1 - L/(mG)) (x_2 - y_1/m)/(x_1 - y_1/m)
          + L/(mG)]
    For stripping, L/(mG) < 1 (stripping factor S = mG/L > 1; Perry p. 14-6
    rule of thumb: S ~ 1.4 for physical desorption).
    """
    s = L_M / (m * G_M)
    if math.isclose(s, 1.0):
        raise ValueError("L/(mG) = 1: pinch, infinite transfer units.")
    if s > 1.0:
        raise ValueError("L/(mG) > 1: stripping factor mG/L < 1, specified "
                         "removal impossible (Perry p. 14-6: use S ~ 1.4).")
    if x_bottom_out - y_bottom_in / m <= 0:
        raise ValueError("x_bottom_out must exceed the equilibrium value "
                         "y_bottom_in/m.")
    return (1.0 / (1.0 - s)) * math.log(
        (1.0 - s) * ((x_top_in - y_bottom_in / m)
                     / (x_bottom_out - y_bottom_in / m)) + s)


def stripping_outlet_from_ntu(x_in, N_OL):
    """Solve the dilute stripper NTU relation for the outlet concentration,
    following Perry Example 3 (p. 14-10): N_OL = (c_in - c_out) /
    ln(c_in/c_out) for ppm concentrations with a zero-gas baseline.

    With W = ln(c_in/c_out): N = c_in (1 - e^-W)/W, i.e.
    (1 - e^-W)/W = N/c_in, solved by bisection on W (g(W) decreases
    monotonically from 1 to 0). Returns c_out = c_in exp(-W).
    """
    if N_OL <= 0 or x_in <= 0:
        raise ValueError("N_OL and c_in must be positive.")
    target = N_OL / x_in
    if not 0 < target < 1:
        raise ValueError("N/c_in must lie in (0,1) for this relation.")
    lo, hi = 1e-12, 1e3
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        g = (1.0 - math.exp(-mid)) / mid
        if g > target:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-12:
            break
    W = 0.5 * (lo + hi)
    return x_in * math.exp(-W)


def example3_tce_stripping():
    """Perry Example 3, p. 14-10: TCE stripping from water, h_T = 3.0 m,
    H_OL = 0.8 m -> N_OL = 3.75; inlet 38 ppmw -> expected ~1.51 ppb."""
    N = 3.0 / 0.8
    c_out = stripping_outlet_from_ntu(38.0, N)
    return {"N_OL": N, "ppm_out": c_out, "ppb_out": c_out * 1e3}
