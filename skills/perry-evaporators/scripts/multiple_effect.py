"""Multiple-effect evaporator: forward-feed solver and flash evaporator economy.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 11,
"Multiple-Effect Evaporation" and "Evaporator Calculations", pp. 11-113
to 11-116:
- multiple-effect principle (vapor of one effect heats the next at lower
  temperature/pressure), p. 11-107/11-113;
- the six-step calculation procedure, p. 11-116, of which this module
  implements steps 1-4 with iteration on the steam rate: temperature
  distribution inversely proportional to the effect heat-transfer
  coefficients (equal surfaces), sequential heat balances per effect,
  and iteration until the total evaporation matches the concentration
  specification;
- number of effects economics (about seven effects justified at large
  scale; more with government financing), p. 11-116;
- flash evaporator steam economy, Eq. (11-124), and the mean effective
  temperature difference, Eq. (11-125), p. 11-115/11-116;
- barometric-condenser water ratio, Eq. (11-126), p. 11-117.

Assumptions stated by the module: forward feed, no condensate flash, no
feed heaters, latent heats from the water approximation of
`single_effect.latent_heat_water` (steam-table data preferred when
available), boiling-point rises supplied per effect (default 0).
"""
import math

import single_effect as se


def flash_economy(dT_total, N, Y, R):
    """Flash evaporator steam economy, Eq. (11-124), p. 11-115:
    E = (1 - dT/1250) dT/(Y + R + dT/N), with dT the total flash range [C],
    N the number of flash stages, Y the heater approach [C] and R the sum
    of boiling-point rise and short-circuiting loss [C]."""
    if min(dT_total, N, Y) <= 0 or R < 0:
        raise ValueError("dT, N, Y positive; R non-negative.")
    return (1.0 - dT_total / 1250.0) * dT_total / (Y + R + dT_total / N)


def flash_mean_dt(dT_total, N, E, R):
    """Mean effective temperature difference of a flash evaporator,
    Eq. (11-125), p. 11-116:
    dt = dT / (N ln[(1 - dT/1250 - RE/dT)/(1 - dT/1250 - RE/dT - E/N)])."""
    if min(dT_total, N, E) <= 0:
        raise ValueError("dT, N, E positive.")
    a = 1.0 - dT_total / 1250.0 - R * E / dT_total
    if a <= 0 or a - E / N <= 0:
        raise ValueError("Eq. (11-125) argument out of range: check "
                         "economy and flash range consistency.")
    return dT_total / (N * math.log(a / (a - E / N)))


def condenser_water_ratio(H_vapor, h_water_in, h_water_out):
    """Barometric condenser water/vapor ratio, Eq. (11-126), p. 11-117:
    W/V = (H_c - h_2)/(h_2 - h_1). Enthalpies in any consistent basis."""
    if h_water_out <= h_water_in:
        raise ValueError("Cooling water must gain enthalpy.")
    return (H_vapor - h_water_out) / (h_water_out - h_water_in)


def forward_feed_effects(F, x_f, x_p, T_steam, T_last_vapor, U,
                         bpe=None, cp=4180.0, T_feed=None, tol=1e-6,
                         max_iter=100):
    """Forward-feed N-effect evaporator rating, implementing Perry's
    steps 1-4 (p. 11-116).

    F [kg/s], x_f/x_p feed/product solids fractions; T_steam: heating
    steam saturation temperature [C]; T_last_vapor: vapor-head temperature
    of the last effect [C]; U: list of N effect coefficients [W/m2-K]
    (given at the expected concentrations); bpe: list of N boiling-point
    rises [C] (default 0); cp: liquor specific heat.

    Iterates the first-effect steam rate until the product concentration
    is met. Returns per-effect vapor flows, liquor flows and
    concentrations, heat duties, areas (equal-surface temperature
    distribution) and the steam economy.
    """
    N = len(U)
    if bpe is None:
        bpe = [0.0] * N
    if len(bpe) != N:
        raise ValueError("bpe list must match the number of effects.")
    if T_feed is None:
        T_feed = None
    if x_p <= x_f:
        raise ValueError("Need x_p > x_f.")
    V_total = se.evaporation_from_concentration(F, x_f, x_p)

    invU = [1.0 / u for u in U]
    s = sum(invU)
    dT_total = T_steam - T_last_vapor - sum(bpe)
    if dT_total <= 0:
        raise ValueError("No available temperature difference: check the "
                         "steam and last-effect temperatures and BPEs.")
    # step 1: temperature drops inversely proportional to U (equal areas)
    Tvap = []
    T_prev = T_steam
    for i in range(N):
        dTi = dT_total * invU[i] / s
        T_v = T_prev - dTi - bpe[i]
        Tvap.append(T_v)
        T_prev = T_v
    lam = [se.latent_heat_water(T) for T in Tvap]
    T_liquor = [Tvap[i] + bpe[i] for i in range(N)]

    # step 4: iterate the steam rate to match the total evaporation
    lam_steam = se.latent_heat_water(T_steam)

    def profile(S):
        vap = []
        F_l = F
        x_l = x_f
        # feed temperature into effect 1
        T_in = T_feed if T_feed is not None else T_liquor[0]
        Q = []
        for i in range(N):
            if i == 0:
                Q_in = S * lam_steam
            else:
                Q_in = vap[i - 1] * lam[i - 1]
            if i > 0:
                T_in = T_liquor[i - 1]  # liquor flows forward, flashes
            sensible = F_l * cp * max(0.0, T_in - T_liquor[i])
            V_i = (Q_in - sensible) / lam[i]
            if V_i < 0:
                V_i = 0.0
            vap.append(V_i)
            F_l = F_l - V_i
            Q.append(Q_in)
            T_in = T_liquor[i]
        return vap, F_l, Q

    S_lo, S_hi = V_total / N, 3.0 * V_total
    for _ in range(max_iter):
        S = 0.5 * (S_lo + S_hi)
        vap, F_out, Q = profile(S)
        if abs(sum(vap) - V_total) < tol * V_total:
            break
        if sum(vap) < V_total:
            S_lo = S
        else:
            S_hi = S
    vap, F_out, Q = profile(S)

    areas = []
    T_cond = [T_steam] + Tvap[:-1]  # condensing side of each effect
    for i in range(N):
        dT_i = T_cond[i] - T_liquor[i]
        areas.append(Q[i] / (U[i] * dT_i) if dT_i > 0 else float("inf"))

    # concentrations after each effect
    F_l = F
    concs = []
    for i in range(N):
        F_l -= vap[i]
        concs.append(F * x_f / F_l)
    return {
        "steam_kg_s": S,
        "economy": sum(vap) / S,
        "vapor_flows": vap,
        "liquor_flow_out": F_out,
        "concentrations": concs,
        "vapor_temperatures": Tvap,
        "liquor_temperatures": T_liquor,
        "duties": Q,
        "areas_m2": areas,
        "product_fraction": F * x_f / F_out,
    }
