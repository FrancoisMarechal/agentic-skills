"""Gas solubility and Henry's-law calculations.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 14,
"Selection of Solubility Data", p. 14-5, Eqs. (14-1), (14-2), with the
worked Example 1 (hydrogen solubility in water, p. 14-5).

Henry's law: p_A = H x_A  (H in kPa per mole fraction) or p_A = H' c_A
(H' in kPa per kmol/m3). Valid for partial pressures below about 100 kPa;
check temperature extrapolation against Schultz and Paukot (cited p. 14-5).
"""
import math


def mole_fraction_from_H(p_A, H):
    """x_A = p_A / H, Eq. (14-1), p. 14-5."""
    if H <= 0:
        raise ValueError("Henry coefficient must be positive.")
    return p_A / H


def ppmw_from_mole_fraction(x_A, M_A, M_w):
    """Weight ppm of solute A in solvent w from mole fraction, following
    Perry Example 1, p. 14-5: ppmw = x/(1-x) * M_A/M_w * 100 (parts per
    hundred weights) * 1e4? No: Perry computes weights per 100 weights,
    i.e. ppmw = (x_A/(1 - x_A)) * (M_A/M_w) * 1e6 / 1e2... The example:
    (3.86e-6/(1-3.86e-6)) * (2.02/18.02) * 100 = 4.33e-5 parts per hundred
    weights = 0.43 parts per million weight. So ppmw = ratio * 1e6/100 * 100
    -> simply: ppmw = (x/(1-x)) * (M_A/M_w) * 1e4 * 100 = *1e6/100.

    Direct: parts per 100 weights = (x/(1-x)) * (M_A/M_w) * 100;
    ppmw = parts per 100 weights * 1e4.
    """
    return (x_A / (1.0 - x_A)) * (M_A / M_w) * 100.0 * 1e4


def henry_H_from_molar_concentration(H_prime):
    """Convert H' [kPa per kmol/m3] to H [kPa per mole fraction] using the
    total molar concentration of the solution. For dilute aqueous solutions
    at 20 C, C_tot ~ 55.5 kmol/m3 (water), so H = H' * C_tot."""
    return H_prime * 55.5


def equilibrium_slope_m(H, P_total):
    """Slope of the equilibrium line m = y*/x for Henry systems:
    y* = p_A/P_total = H x / P_total, so m = H / P_total (Perry p. 14-5,
    consistent with Example 3 p. 14-10 where m equals the Henry coefficient
    in atm for atmospheric stripping)."""
    if P_total <= 0:
        raise ValueError("Total pressure must be positive.")
    return H / P_total


def example1_hydrogen_solubility():
    """Perry Example 1, p. 14-5: H2 in water at 20 C, total pressure
    101.3 kPa, p_H2 = 26.7 kPa, H = 6.92e6 kPa. Expected: x = 3.86e-6 and
    0.43 ppm by weight."""
    x = mole_fraction_from_H(26.7, 6.92e6)
    ppm = ppmw_from_mole_fraction(x, M_A=2.02, M_w=18.02)
    return {"x_H2": x, "ppm_weight": ppm}
