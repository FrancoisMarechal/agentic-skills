"""Centrifugal pump performance: heads, power, efficiency, NPSH.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 10,
"Pumping of Liquids and Gases", pp. 10-22/10-23:
- head definitions and gauge corrections, Eqs. (10-41) to (10-44);
- velocity relation Q = A v, Eq. (10-45);
- pump power output Eqs. (10-49) (SI head in N m/kg), (10-50) (SI head in
  Pa), (10-51) (US), (10-52);
- pump efficiency Eq. (10-53);
- available NPSH Eqs. (10-54)/(10-55) and the cavitation discussion;
- hydrocarbon/high-temperature-water NPSH reduction chart Fig. 10-25 with
  the one-half rule and worked Example 1 (propane at 55 F), p. 10-23.

Heads are columns of liquid (m or ft). NPSH_A must exceed the
manufacturer's NPSH_R (Perry p. 10-23).
"""
import math

G = 9.806  # m/s2


def velocity(Q_m3h, D_m):
    """Mean pipe velocity [m/s] from capacity and pipe diameter,
    Eq. (10-45): Q = A v."""
    A = math.pi / 4.0 * D_m**2
    return Q_m3h / 3600.0 / A


def total_suction_head_estimate(h_ss, h_fs):
    """Estimated total suction head before installation,
    Eq. (10-42): h_s = h_ss - h_fs (static suction head less suction
    friction head)."""
    return h_ss - h_fs


def total_dynamic_head(h_d, h_s):
    """Total dynamic head H = h_d - h_s (Perry p. 10-22)."""
    if h_d <= h_s:
        raise ValueError("Total dynamic head must be positive: discharge "
                         "head must exceed suction head.")
    return h_d - h_s


def pump_power_kw(H_m, Q_m3h, rho):
    """Pump power output [kW], SI form of Eq. (10-49):
    kW = H Q rho / 3.670e6 with H in N m/kg (m of column),
    Q in m3/h, rho in kg/m3.

    H_m: total dynamic head as a liquid column [m]; multiply by g to get
    N m/kg per Perry's unit convention.
    """
    if min(H_m, Q_m3h, rho) <= 0:
        raise ValueError("H, Q and rho must be positive.")
    return H_m * G * Q_m3h * rho / 3.670e6


def pump_power_hp(H_ft, Q_gpm, s):
    """Pump power output [hp], US form, Eq. (10-51):
    hp = H Q s / 3960 with H in ft of liquid, Q in US gal/min, s the
    specific gravity."""
    if min(H_ft, Q_gpm, s) <= 0:
        raise ValueError("H, Q and s must be positive.")
    return H_ft * Q_gpm * s / 3960.0


def brake_power(power_output, efficiency):
    """Power input (brake power) from the efficiency relation,
    Eq. (10-53): efficiency = output/input."""
    if not 0.0 < efficiency <= 1.0:
        raise ValueError("Efficiency must be in (0, 1].")
    return power_output / efficiency


def npsh_available(h_ss, h_fs, p_vap):
    """Available NPSH for a new installation, Eq. (10-54):
    (NPSH)_A = h_ss - h_fs - p_vap, all as columns of the pumped liquid.

    h_ss: static suction head (free-surface elevation + absolute surface
    pressure, as liquid column, referenced to the pump centerline);
    h_fs: suction friction head; p_vap: vapor pressure expressed as a
    liquid column. Returns NPSH_A as a liquid column.
    """
    npsh = h_ss - h_fs - p_vap
    if npsh <= 0:
        raise ValueError("NPSH_A is non-positive: the pump will cavitate "
                         "for sure (Perry p. 10-23).")
    return npsh


def npsh_hydrocarbon_correction(npsh_cold_water, npsh_reduction):
    """NPSH correction for hydrocarbons and hot water, per the rules of
    the Hydraulic Institute chart (Perry Fig. 10-25, p. 10-23):
    if the chart reduction exceeds one-half of the cold-water NPSH,
    deduct one-half of the cold-water NPSH; otherwise deduct the chart
    value. Perry Example 1: 16 ft cold water, 9.5 ft reduction (propane,
    55 F) -> corrected NPSH = 8 ft.
    """
    if npsh_reduction < 0.5 * npsh_cold_water:
        return npsh_cold_water - npsh_reduction
    return 0.5 * npsh_cold_water


def example1_propane_npsh():
    """Perry Example 1, p. 10-23: pump requires 16 ft NPSH on cold water;
    propane at 55 F gives a chart reduction of 9.5 ft (> 8 = half of 16),
    so the corrected required NPSH is 8 ft."""
    return npsh_hydrocarbon_correction(16.0, 9.5)
