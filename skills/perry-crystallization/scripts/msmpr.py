"""MSMPR crystallizer: population balance, growth and nucleation rates.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 18,
"Crystal Nucleation and Growth" and Example 3 (population density,
growth and nucleation rates for a urea crystallizer, data of Bennett and
Van Buren), pp. 18-39 to 18-43:
- population density from a screen analysis:
  n = (M_T w_i)/(k_v rho_c L_bar^3 dL)   [number per unit length per
  slurry volume] (Example 3 computation, p. 18-43);
- the exponential MSMPR distribution: ln n = ln n0 - L/(G t), slope
  -1/(G t), p. 18-43;
- nucleation rate B0 = G n0, dominant size L_D = 3.67 G t, magma
  consistency M_T = 6 k_v rho_c n0 (G t)^4;
- cumulative weight-fraction distribution
  W_f = 1 - e^-x (x^3/6 + x^2/2 + x + 1) with x = L/(G t), p. 18-43.

Units follow Perry Example 3: masses in g, volumes in L, lengths in mm,
times in h (n in number/(L mm), G in mm/h, B0 in number/(L h)).
"""
import math


def population_density(M_T, w_i, k_v, rho_c, L_bar, dL):
    """Population density n at the midpoint size L_bar of a screen
    increment, from the Example 3 balance (Perry p. 18-43):
    n = M_T w_i / (k_v rho_c L_bar^3 dL).

    M_T: slurry (magma) density [g/L]; w_i: mass fraction on the screen
    increment; k_v: volume shape factor; rho_c: crystal density
    [g/mm3] (divide g/cm3 by 1000); L_bar: average size [mm];
    dL: size span of the increment [mm].
    """
    if min(M_T, L_bar, dL) <= 0 or not 0.0 < w_i <= 1.0:
        raise ValueError("M_T, L_bar, dL positive; w_i a mass fraction.")
    return M_T * w_i / (k_v * rho_c * L_bar**3 * dL)


def fit_growth_rate(sizes_mm, ln_n, drawdown_time_h):
    """Regress ln n vs L (least squares) and recover the MSMPR kinetics:
    slope = -1/(G t) -> G; intercept = ln n0. Returns G, n0 and B0
    (Perry Example 3: slope -9.127, intercept 19.781, t = 3.38 h ->
    G = 0.0324 mm/h, B0 = 12.65e6 number/(L h))."""
    if len(sizes_mm) != len(ln_n) or len(sizes_mm) < 2:
        raise ValueError("Need matched size / ln n lists of length >= 2.")
    n = len(sizes_mm)
    sx = sum(sizes_mm)
    sy = sum(ln_n)
    sxx = sum(x * x for x in sizes_mm)
    sxy = sum(x * y for x, y in zip(sizes_mm, ln_n))
    denom = n * sxx - sx * sx
    if denom == 0:
        raise ValueError("Degenerate size data.")
    slope = (n * sxy - sx * sy) / denom
    intercept = (sy - slope * sx) / n
    if drawdown_time_h <= 0:
        raise ValueError("Drawdown time must be positive.")
    if slope >= 0:
        raise ValueError("ln n must decrease with size: check the data "
                         "(MSMPR distribution, Perry p. 18-43).")
    G = -1.0 / (slope * drawdown_time_h)
    n0 = math.exp(intercept)
    return {"slope": slope, "intercept": intercept, "G_mm_per_h": G,
            "n0": n0, "B0": G * n0}


def dominant_size(G, t):
    """Dominant (mode) size of the MSMPR mass distribution:
    L_D = 3.67 G t (Perry Example 3: 0.40 mm)."""
    return 3.67 * G * t


def magma_consistency(k_v, rho_c, n0, G, t):
    """Magma-density consistency check, Perry Example 3 (p. 18-43):
    M_T = 6 k_v rho_c n0 (G t)^4 [g/L]."""
    return 6.0 * k_v * rho_c * n0 * (G * t) ** 4


def cumulative_weight_fraction(L, G, t):
    """Cumulative weight fraction up to size L for the MSMPR
    distribution, Perry p. 18-43:
    W_f = 1 - e^-x (x^3/6 + x^2/2 + x + 1), x = L/(G t)."""
    if min(L, G, t) <= 0:
        raise ValueError("L, G and t must be positive.")
    x = L / (G * t)
    return 1.0 - math.exp(-x) * (x**3 / 6.0 + x**2 / 2.0 + x + 1.0)
