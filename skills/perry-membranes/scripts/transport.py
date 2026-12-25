"""Membrane transport: solution-diffusion flux, separation factor, rejection.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 22 (Membrane
Separation Processes, ed. W. Eykamp), pp. 22-38/22-39:
- solution-diffusion flux Eq. (22-62): N_i = (S D_bar/z)(p_f - p_p),
  with permeability defined as the product S D_bar, p. 22-39;
- separation factor Eq. (22-63): alpha = (Ci/Cj)_p / (Ci/Cj)_f;
- rejection Eq. (22-64): R = 1 - C_p/C_f (bulk-feed convention);
- flux unit conversions, Table 22-15, p. 22-39
  (gfd <-> lmh <-> um/s).

SI units unless noted.
"""
import math


def solution_diffusion_flux(permeance, p_feed, p_perm):
    """Flux through a nonporous membrane, Eq. (22-62):
    J = (S D_bar / z)(p_f - p_p) = permeance x delta p.

    permeance: S D_bar/z [kmol/(m2 s Pa)]; partial pressures [Pa].
    Returns flux [kmol/(m2 s)]."""
    if p_feed <= p_perm:
        raise ValueError("Feed-side partial pressure must exceed the "
                         "permeate side.")
    return permeance * (p_feed - p_perm)


def permeability(S, D_bar, z):
    """Permeability P = S D_bar (Perry p. 22-39) and the corresponding
    permeance P/z for thickness z [m]."""
    if min(S, D_bar) <= 0 or z <= 0:
        raise ValueError("S, D_bar and z must be positive.")
    return S * D_bar, S * D_bar / z


def separation_factor(Ci_p, Cj_p, Ci_f, Cj_f):
    """Separation factor, Eq. (22-63): alpha = (Ci/Cj)_p / (Ci/Cj)_f.
    Convention: alpha > 1 (Perry p. 22-39)."""
    if min(Ci_p, Cj_p, Ci_f, Cj_f) <= 0:
        raise ValueError("Concentrations must be positive.")
    return (Ci_p / Cj_p) / (Ci_f / Cj_f)


def rejection(C_perm, C_feed):
    """Rejection / retention, Eq. (22-64): R = 1 - C_p/C_f, with C_f
    measured in the BULK feed (Perry convention, p. 22-39)."""
    if C_feed <= 0:
        raise ValueError("Feed concentration must be positive.")
    if C_perm > C_feed:
        raise ValueError("Permeate concentration above the bulk feed.")
    return 1.0 - C_perm / C_feed


# ---- flux unit conversions, Perry Table 22-15, p. 22-39 ----------------
GFD_TO_LMH = 1.6976      # US gal/(ft2 day) -> L/(m2 h)
GFD_TO_UMS = 0.4715      # gfd -> micrometers/s
LMH_TO_UMS = 0.2778      # lmh -> micrometers/s


def convert_flux(value, frm, to):
    """Convert liquid flux between 'gfd', 'lmh' and 'um_s' using the
    factors of Perry Table 22-15 (p. 22-39)."""
    units = {"gfd": 1.0, "lmh": GFD_TO_LMH, "um_s": GFD_TO_UMS}
    if frm not in units or to not in units:
        raise ValueError("Units must be 'gfd', 'lmh' or 'um_s'.")
    # units[u] = multiplier taking a value in gfd to unit u
    return value / units[frm] * units[to]
