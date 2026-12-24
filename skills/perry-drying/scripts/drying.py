"""Solids-drying kinetics: drying-rate periods and drying times.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 12,
"Solids-Drying Fundamentals", pp. 12-31 to 12-34:
- constant-rate period, Eq. (12-25) general rate, Eqs. (12-26)/(12-27)
  for tray and through-circulation drying, p. 12-32;
- falling-rate period: liquid diffusion Eqs. (12-30) to (12-34) and
  capillary theory Eqs. (12-35)/(12-36), pp. 12-33;
- critical and equilibrium moisture contents, Table 12-7, p. 12-34;
- classification of materials between Eqs. (12-34)/(12-36), Table 12-6,
  p. 12-33.

Moisture contents W are dry basis [kg water/kg dry solid]. In the
constant-rate period with purely convective heat transfer, the evaporating
surface is at the wet-bulb temperature (Perry p. 12-32).
"""
import math

import psychrometry as psy


def constant_rate_evaporation(t_F, t_wF, h, P_kpa=psy.P_ATM_KPA, A=1.0):
    """Constant-rate drying flux, Eq. (12-25)/(12-26), p. 12-32:
    R_c = h A (t - t_s) / lambda  [kg water/s].

    t_F: gas dry-bulb temperature [F]; t_wF: evaporating-surface
    temperature [F] (wet-bulb for convective drying); h: total heat
    transfer coefficient [W/m2-K]; A: exposed area [m2].
    """
    if t_F <= t_wF:
        raise ValueError("Gas temperature must exceed the surface "
                         "(wet-bulb) temperature.")
    dT_K = (t_F - t_wF) / 1.8
    lam = psy.latent_heat_btu_lb(t_wF) * 2326.0    # Btu/lb -> J/kg
    return h * A * dT_K / lam


def constant_rate_time(W_1, W_c, rho_s, d, h, t_F, t_wF):
    """Constant-rate-period drying time [s] for a tray (slab), from the
    integral of Eq. (12-26), p. 12-32:
    theta_c = lambda rho_s d (W_1 - W_c) / (h (t - t_s)).

    W_1: initial moisture (dry basis); W_c: critical moisture; rho_s: dry
    bulk density [kg/m3]; d: bed thickness [m]; h: coefficient [W/m2-K];
    temperatures in F.
    """
    if W_1 <= W_c:
        raise ValueError("Initial moisture must exceed the critical value "
                         "for a constant-rate period to exist.")
    dT_K = (t_F - t_wF) / 1.8
    lam = psy.latent_heat_btu_lb(t_wF) * 2326.0
    return lam * rho_s * d * (W_1 - W_c) / (h * dT_K)


def falling_rate_time_diffusion(W_c, W_e, W, d, D_t):
    """Falling-rate drying time [s], liquid diffusion controlling,
    Perry Eq. (12-34), p. 12-33:
    theta_f = 4 d^2 / (D_t pi^2) * ln[(W_c - W_e)/(W - W_e)].

    Applies to single-phase solids (soap, gelatin, glue), wood below fiber
    saturation, and bound-water removal (Perry Table 12-6). d = half
    thickness for two-sided drying (total thickness for one-sided,
    Perry p. 12-33). D_t [m2/s].
    """
    if W <= W_e:
        raise ValueError("Target moisture must exceed the equilibrium "
                         "moisture content (unreachable otherwise).")
    if W >= W_c:
        raise ValueError("Target moisture above critical: use the "
                         "constant-rate equation first.")
    return 4.0 * d**2 / (D_t * math.pi**2) * math.log(
        (W_c - W_e) / (W - W_e))


def falling_rate_time_capillary(W_c, W_e, W, rho_s, d, h, t_F, t_wF):
    """Falling-rate drying time [s], capillary flow controlling,
    Perry Eq. (12-36), p. 12-33:
    theta_f = rho_s d lambda (W_c - W_e) / (h (t - t_s))
              * ln[(W_c - W_e)/(W - W_e)].

    Applies to coarse granular solids (sand, pigments, minerals) drying
    above atmospheric equilibrium (Perry Table 12-6)."""
    if W <= W_e:
        raise ValueError("Target moisture must exceed the equilibrium "
                         "moisture content.")
    if W >= W_c:
        raise ValueError("Target moisture above critical.")
    dT_K = (t_F - t_wF) / 1.8
    lam = psy.latent_heat_btu_lb(t_wF) * 2326.0
    return (rho_s * d * lam * (W_c - W_e) / (h * dT_K)
            * math.log((W_c - W_e) / (W - W_e)))


def total_drying_time(W_1, W_c, W_e, W, rho_s, d, h, t_F, t_wF,
                       D_t=None):
    """Estimation of total drying time, following 'Estimations for Total
    Drying Time', Perry p. 12-34: constant-rate part down to W_c plus the
    falling-rate part, using the diffusion equation (give D_t) or the
    capillary equation (omit D_t) for the falling period.
    """
    theta = 0.0
    periods = []
    if W_1 > W_c:
        theta_c = constant_rate_time(W_1, W_c, rho_s, d, h, t_F, t_wF)
        theta += theta_c
        periods.append(("constant", theta_c))
    if W < W_c:
        if D_t is not None:
            theta_f = falling_rate_time_diffusion(W_c, W_e, W, d, D_t)
        else:
            theta_f = falling_rate_time_capillary(W_c, W_e, W, rho_s, d,
                                                   h, t_F, t_wF)
        theta += theta_f
        periods.append(("falling (diffusion)" if D_t else "falling (capillary)",
                        theta_f))
    return {"theta_total_s": theta, "periods": periods}
