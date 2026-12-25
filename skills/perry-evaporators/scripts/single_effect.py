"""Single-effect evaporator: material balance, heat requirement, economy.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 11,
"Evaporator Calculations - Single-Effect Evaporators", p. 11-115:
- heat requirement = sensible heat to raise the feed to the boiling
  temperature + latent heat of the water evaporated, with the latent
  heat taken at the VAPOR-HEAD pressure (Perry's partial compensation
  for heat of solution);
- steam economy = kg solvent evaporated per kg steam used, p. 11-107;
- latent heat of water approximated by lambda(T) = 2.501e6 - 2370 T
  [J/kg] (a ~1% fit to the steam tables between 30 and 150 C, flagged as
  an approximation; Perry uses steam-table data).

SI units: flows kg/s, temperatures C or K (lambda takes C), cp J/(kg K).
"""
import math


def latent_heat_water(T_C):
    """Latent heat of vaporization of water [J/kg] at T_C, approximation
    of the steam tables (Perry p. 11-115 uses table values)."""
    if not 0.0 <= T_C <= 200.0:
        raise ValueError("Correlation intended for 0-200 C; use steam "
                         "tables outside this range.")
    return 2.501e6 - 2370.0 * T_C


def evaporation_from_concentration(F, x_f, x_p):
    """Solvent evaporated [kg/s] by a solids balance:
    V = F (1 - x_f/x_p). F: feed [kg/s]; x_f, x_p: solids mass fractions
    in feed and product."""
    if min(F, x_f, x_p) <= 0 or x_p <= x_f:
        raise ValueError("Need F > 0 and 0 < x_f < x_p <= 1.")
    if x_p > 1.0:
        raise ValueError("x_p is a mass fraction (<= 1).")
    return F * (1.0 - x_f / x_p)


def heat_requirement(F, cp, T_feed, T_boil, V, T_vapor_head=None):
    """Single-effect heat duty [W], Perry p. 11-115:
    Q = F cp (T_boil - T_feed) + V lambda(T_vapor_head).
    T_vapor_head defaults to T_boil (no boiling-point rise)."""
    if T_vapor_head is None:
        T_vapor_head = T_boil
    if V < 0:
        raise ValueError("Evaporation must be non-negative.")
    sensible = F * cp * (T_boil - T_feed)
    return sensible + V * latent_heat_water(T_vapor_head)


def steam_consumption(Q, T_steam):
    """Saturated steam consumption [kg/s] at T_steam for duty Q [W]
    (steam condensed at its saturation temperature, latent heat only)."""
    return Q / latent_heat_water(T_steam)


def steam_economy(V, S):
    """Economy = kg solvent evaporated per kg steam, Perry p. 11-107."""
    if S <= 0:
        raise ValueError("Steam consumption must be positive.")
    return V / S


def area_required(Q, U, dT):
    """Heating surface A = Q/(U dT) [m2]. Perry p. 11-107: the heating
    surface is the largest part of evaporator cost."""
    if min(U, dT) <= 0:
        raise ValueError("U and the temperature difference must be positive.")
    return Q / (U * dT)
