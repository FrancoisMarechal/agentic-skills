"""Compression of gases: polytropic/adiabatic head, power, discharge temperature.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 10,
"Compression of Gases - Theory of Compression", pp. 10-37/10-39:
- polytropic path p V^n = const, Eq. (10-59); work W = integral p dV,
  Eq. (10-60): minimum work at n = 1 (isothermal), adiabatic n = k;
- perfect-gas relations Eqs. (10-61) to (10-63);
- adiabatic head Eq. (10-64a) [SI]: H_ad = k R T1/(k-1) [(p2/p1)^((k-1)/k)-1];
- adiabatic power Eqs. (10-65a)/(10-66a) [SI];
- adiabatic discharge temperature Eq. (10-67): T2 = T1 (p2/p1)^((k-1)/k).

SI units: pressures kPa (absolute), temperatures K, R = 8314/MW J/(kg K).
"""
import math

R_UNIVERSAL = 8314.0  # J/(kmol K)


def gas_constant(MW):
    """R = 8314 / MW [J/(kg K)], Perry p. 10-37."""
    if MW <= 0:
        raise ValueError("Molecular weight must be positive.")
    return R_UNIVERSAL / MW


def adiabatic_discharge_temperature(T1, p2_over_p1, k):
    """T2 = T1 (p2/p1)^((k-1)/k), Eq. (10-67), p. 10-39."""
    if p2_over_p1 <= 1.0:
        raise ValueError("Pressure ratio must exceed 1 for compression.")
    if k <= 1.0:
        raise ValueError("k must exceed 1.")
    return T1 * p2_over_p1 ** ((k - 1.0) / k)


def adiabatic_head(T1, p2_over_p1, k, MW):
    """Adiabatic head [N m/kg = J/kg], Eq. (10-64a), p. 10-37:
    H_ad = k R T1/(k-1) [(p2/p1)^((k-1)/k) - 1]."""
    if p2_over_p1 <= 1.0:
        raise ValueError("Pressure ratio must exceed 1.")
    if k <= 1.0:
        raise ValueError("k must exceed 1.")
    R = gas_constant(MW)
    return k * R * T1 / (k - 1.0) * (p2_over_p1 ** ((k - 1.0) / k) - 1.0)


def adiabatic_power_kw(W_kgs, T1, p2_over_p1, k, MW):
    """Adiabatic power [kW], Eq. (10-65a), p. 10-39:
    kW_ad = W H_ad / 10^3 with W in kg/s (Perry's W carries the 9.806
    N/kg conversion; using SI mass flow directly gives W H_ad [W]).

    W_kgs: mass flow [kg/s].
    """
    H_ad = adiabatic_head(T1, p2_over_p1, k, MW)
    return W_kgs * H_ad / 1.0e3


def adiabatic_power_kw_from_Q(Q1_m3h, p1_kPa, p2_over_p1, k):
    """Adiabatic power [kW] from inlet volume flow, Eq. (10-66a), p. 10-39:
    kW_ad = 2.78e-4 k/(k-1) Q1 p1 [(p2/p1)^((k-1)/k) - 1],
    Q1 in m3/h at inlet conditions, p1 in kPa."""
    if min(Q1_m3h, p1_kPa) <= 0:
        raise ValueError("Q1 and p1 must be positive.")
    return (2.78e-4 * k / (k - 1.0) * Q1_m3h * p1_kPa
            * (p2_over_p1 ** ((k - 1.0) / k) - 1.0))


def polytropic_exponent_from_pressure_temperature(p2_over_p1, T2, T1):
    """Invert Eq. (10-63) for the effective exponent:
    p2/p1 = (T2/T1)^(n/(n-1)) -> n = ln(p2/p1) / (ln(p2/p1) - ln(T2/T1))."""
    if T2 <= T1 or p2_over_p1 <= 1.0:
        raise ValueError("Compression must raise both pressure and "
                         "absolute temperature.")
    a, b = math.log(p2_over_p1), math.log(T2 / T1)
    return a / (a - b)
