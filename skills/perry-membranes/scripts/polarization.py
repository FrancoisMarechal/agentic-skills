"""Concentration polarization, mass transfer and gel-limited flux.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 22
(Membrane Separation Processes), pp. 22-50/22-54:
- osmotic pressure importance in RO/NF and the rule-of-thumb anchor
  "0.5 N inlet, Pi = 2.5 MPa, 5 MPa at 50% conversion", p. 22-50;
- concentration polarization Eq. (22-91):
  C_wall - C_perm = (C_bulk - C_perm) exp(J/k), p. 22-54;
- turbulent-flow gel flux Eq. (22-86): J ~ Q^0.8 D^0.7/(d^1.8 v^0.5);
- laminar Leveque relations Eqs. (22-87)/(22-88):
  Sh = 1.62 (Re Sc d/l)^0.33 (printed 0.55 exponent is an OCR artifact;
  the Leveque relation is cube-root, consistent with Eq. 22-88),
  k = 1.62 (V D^2/(l d))^0.33, p. 22-54.

SI units: flux m/s, k m/s, diffusivity m2/s, kinematic viscosity m2/s,
hydraulic diameter m.
"""
import math


def wall_concentration(C_bulk, C_perm, J, k):
    """Wall concentration from the polarization film model,
    Eq. (22-91): C_wall - C_perm = (C_bulk - C_perm) exp(J/k).
    J: permeate flux [m/s]; k: feed-side mass-transfer coefficient [m/s]."""
    if k <= 0 or J < 0:
        raise ValueError("k must be positive; J non-negative.")
    if C_bulk <= C_perm:
        raise ValueError("Bulk concentration must exceed the permeate "
                         "concentration (rejection convention).")
    return C_perm + (C_bulk - C_perm) * math.exp(J / k)


def polarization_ratio(J, k):
    """exp(J/k): the polarization multiplier (Perry p. 22-53 recommends
    operating with J/k close to 1 for characterization tests)."""
    if k <= 0 or J < 0:
        raise ValueError("k positive; J non-negative.")
    return math.exp(J / k)


def osmotic_pressure_vant_hoff(C, T, i=1.0, R=8.314):
    """Van't Hoff osmotic pressure [Pa] for dilute solutions:
    Pi = i C R T with C in mol/m3 (Perry p. 22-50 anchors RO practice:
    0.5 N ~ 500 mol/m3 gives Pi ~ 2.5 MPa for a dissociated salt)."""
    if C < 0 or T <= 0:
        raise ValueError("Concentration non-negative; temperature positive.")
    return i * C * R * T


def mass_transfer_coefficient_laminar(V, D, l, d):
    """Leveque laminar mass-transfer coefficient, Eq. (22-88):
    k = 1.62 (V D^2/(l d))^0.33, with l the distance from the channel
    entrance and d the hydraulic diameter (Perry p. 22-54)."""
    if min(V, D, l, d) <= 0:
        raise ValueError("V, D, l and d must be positive.")
    return 1.62 * (V * D**2 / (l * d)) ** 0.33


def gel_limited_flux(C_wall, C_perm, C_bulk, k):
    """Gel-polarization limited flux from the film model
    (inverted Eq. 22-91): J = k ln((C_wall - C_perm)/(C_bulk - C_perm)).
    In the pressure-independent UF regime C_wall is the invariant gel
    concentration (Perry p. 22-54)."""
    if min(C_wall, C_bulk) <= 0:
        raise ValueError("Concentrations must be positive.")
    if C_perm >= C_bulk:
        raise ValueError("Permeate concentration must be below the bulk "
                         "value.")
    if C_perm >= C_wall:
        raise ValueError("Permeate concentration above the wall/gel value.")
    return k * math.log((C_wall - C_perm) / (C_bulk - C_perm))
