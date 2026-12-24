"""Psychrometric properties of moist air (air-water system, ideal gas).

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 12,
"Psychrometry", pp. 12-3/12-4:
- Terminology (absolute humidity, percentage humidity, RH, dew point,
  humid heat, humid volume), p. 12-3;
- wet-bulb equation Eq. (12-1b); adiabatic-saturation line Eq. (12-2);
  psychrometric ratio ~ 1 for the air-water system, p. 12-4;
- worked Examples 1 (85/72 F) and 2 (80/67 F), pp. 12-4.

The saturation vapor pressure of water is computed with the Magnus/AL-B
correlation (p_sat[kPa] = 0.61121 exp(17.625 T/(T + 243.04)), T in C),
documented as a close approximation (within ~0.5%) of Perry Table 12-1 and
the chart basis (Figs. 12-1 to 12-3). Latent heat is approximated by
lambda = 1093 - 0.55 t_F Btu/lb.

SI interface: temperatures K or C (functions state which), pressures kPa.
The Perry examples are in US units; internal helpers carry the unit
conventions of the cited equations.
"""
import math

M_W = 18.015        # water molar mass, kg/kmol
M_A = 28.964        # dry air molar mass
P_ATM_KPA = 101.325


def p_sat_water_kpa(T_C):
    """Saturation vapor pressure of water [kPa] at T_C [deg C].
    Magnus/AL-B approximation of Perry Table 12-1 (flagged in the module
    docstring): within about 0.5% between 0 and 100 C."""
    return 0.61121 * math.exp(17.625 * T_C / (T_C + 243.04))


def latent_heat_btu_lb(t_F):
    """Latent heat of vaporization of water [Btu/lb] at t_F [F]:
    lambda = 1093 - 0.55 t_F (approximation consistent with Perry
    Example 1's 1051.6 Btu/lb at 72 F)."""
    return 1093.0 - 0.55 * t_F


def c_to_f(T_C):
    return T_C * 9.0 / 5.0 + 32.0


def f_to_c(t_F):
    return (t_F - 32.0) * 5.0 / 9.0


def absolute_humidity(p_kpa, P_kpa=P_ATM_KPA):
    """Absolute humidity H [kg water / kg dry air] from the water-vapor
    partial pressure, Perry p. 12-3: H = M_w p / (M_a (P - p))."""
    if p_kpa >= P_kpa:
        raise ValueError("Vapor partial pressure must be below the total "
                         "pressure (no unsaturated state exists).")
    return M_W / M_A * p_kpa / (P_kpa - p_kpa)


def humidity_from_RH(T_C, RH, P_kpa=P_ATM_KPA):
    """H from dry-bulb temperature and relative humidity RH in [0,1]
    (RH = p/p_s, Perry p. 12-3)."""
    if not 0.0 < RH <= 1.0:
        raise ValueError("RH must be in (0, 1].")
    return absolute_humidity(RH * p_sat_water_kpa(T_C), P_kpa)


def relative_humidity(T_C, H, P_kpa=P_ATM_KPA):
    """RH from H: p = H P /(M_w/M_a + H), then RH = p/p_s (Perry p. 12-3)."""
    p = H * P_kpa / (M_W / M_A + H)
    return p / p_sat_water_kpa(T_C)


def percentage_humidity(T_C, H, P_kpa=P_ATM_KPA):
    """Percentage absolute humidity 100 H/H_s, Perry p. 12-3."""
    Hs = absolute_humidity(p_sat_water_kpa(T_C), P_kpa)
    return 100.0 * H / Hs


def dew_point(T_C, H, P_kpa=P_ATM_KPA):
    """Dew point [C]: the temperature at which p_sat equals the current
    vapor partial pressure (Perry p. 12-3). Inverted Magnus."""
    p = H * P_kpa / (M_W / M_A + H)
    T = 243.04 * math.log(p / 0.61121) / (17.625 - math.log(p / 0.61121))
    if p <= 0.61121:
        # below the correlation anchor: bisect on the direct function
        lo, hi = -40.0, 0.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if p_sat_water_kpa(mid) < p:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    return T


def humid_heat_btu_lbF(H):
    """Humid heat c_s = 0.24 + 0.45 H [Btu/(lb dry air F)], Perry p. 12-3
    (c_s = 1.005 + 1.88 H in kJ/(kg K))."""
    return 0.24 + 0.45 * H


def humid_volume_m3_kg(T_C, H, P_kpa=P_ATM_KPA):
    """Humid volume [m3 per kg dry air]: ideal gas, humid air mass
    (1 + H)/M_A kg per kmole of dry air."""
    T = T_C + 273.15
    return 8314.0 / M_A * T / P_kpa * (1.0 + H / (M_A / M_W)) / 1000.0


def enthalpy_btu_lb(t_F, H):
    """Enthalpy of moist air [Btu per lb dry air], reference liquid water
    at 0 F: h = 0.24 t + H (1061 + 0.44 t). Consistent with the saturated
    enthalpies printed on Perry Figs. 12-1 to 12-3 (Example 2: h = 31.3 vs
    chart h' = 31.6, the small difference is the enthalpy deviation D)."""
    return 0.24 * t_F + H * (1061.0 + 0.44 * t_F)


def humidity_from_wet_bulb(t_F, t_wF, P_kpa=P_ATM_KPA, hk=None):
    """Absolute humidity from dry-bulb and wet-bulb temperatures,
    Perry wet-bulb Eq. (12-1b): H_s(t_w) - H = (h/k')/lambda (t - t_w).

    hk: the ratio h/k' [Btu/(h ft2 F)/(lb/(h ft2))]. Default uses the
    Bedingfield-Drew correlation, Perry Eq. (12-4):
    h/k' = 0.294 Sc^0.56 with Sc = 0.60 for moist air -> 0.221.
    Iterates on the humid heat since H_s depends on H through lambda only
    weakly; a single fixed-point pass converges (c_s = 0.24 + 0.45 H).
    """
    if t_wF >= t_F:
        raise ValueError("Wet-bulb temperature must be below dry-bulb.")
    if hk is None:
        hk = 0.294 * 0.60 ** 0.56   # Perry Eq. (12-4) with Sc = 0.60 -> 0.221
    p_w = p_sat_water_kpa(f_to_c(t_wF)) * 7.50062   # kPa -> mmHg
    p_atm_mm = P_kpa * 7.50062
    H_s = M_W / M_A * p_w / (p_atm_mm - p_w)         # saturation at t_w
    lam = latent_heat_btu_lb(t_wF)
    H = 0.0
    for _ in range(50):
        H_new = H_s - hk / lam * (t_F - t_wF)
        if abs(H_new - H) < 1e-12:
            H = H_new
            break
        H = H_new
    if H < 0:
        raise ValueError("Negative humidity: check the temperature pair.")
    return H


def adiabatic_saturation_temperature(t_F, H, P_kpa=P_ATM_KPA):
    """Adiabatic-saturation temperature t_s [F] from Eq. (12-2):
    H_s(t_s) - H = (c_s/lambda)(t - t_s), solved by bisection.

    For the air-water system (psychrometric ratio ~ 1) t_s is very close
    to the wet-bulb temperature (Perry Example 1: 72.1 vs 72 F).
    """
    def resid(twF):
        p_w = p_sat_water_kpa(f_to_c(twF)) * 7.50062
        p_atm_mm = P_kpa * 7.50062
        H_s = M_W / M_A * p_w / (p_atm_mm - p_w)
        lam = latent_heat_btu_lb(twF)
        return (H_s - H) - (humid_heat_btu_lbF(H) / lam) * (t_F - twF)

    lo, hi = 32.0, t_F  # bisection in F space from 32 F to t
    # resid(tw) increases with tw: negative at the anchor (low H_s),
    # positive when the air is unsaturated at t. Root in between.
    if resid(hi) < 0:
        raise ValueError("Humidity too high: air is already saturated.")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        rm = resid(mid)
        if abs(rm) < 1e-10:
            return mid
        if rm < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
