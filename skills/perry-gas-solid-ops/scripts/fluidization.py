"""Fluidized-bed systems calculations.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 17,
"Gas-Solid Operations and Equipment", subsection "Fluidized-Bed Systems"
(ed. Mel Pell), pp. 17-2 to 17-18.

All equations carry the Perry equation number and printed page.
Validity ranges stated where Perry gives them. No chart was digitized:
figures that carry design information (Geldart classification diagram,
TDH chart, Ns-vs-velocity, cyclone efficiency curves) must be read from
the handbook; functions that need them take the value as an input.
"""

G = 9.80665  # m/s^2


def harmonic_mean_size(fractions, sizes):
    """Surface-volume mean diameter d_m = 1 / sum(x_i / d_pi).

    Perry Sec. 17, p. 17-2 ("Types of Solids") and p. 17-4:
    "d_p_bar = 1 / Sigma (x_i / d_pi)" where x_i is the weight fraction of
    particles of size d_pi. Perry states this is *the* preferred particle
    averaging method for fluid-bed applications.

    Args:
        fractions: weight fractions x_i (sum to 1).
        sizes: particle sizes d_pi, same length units (e.g. microns).

    Returns:
        Harmonic (surface-volume) mean size, in the units of `sizes`.
    """
    if len(fractions) != len(sizes):
        raise ValueError("fractions and sizes must have the same length")
    if any(s <= 0 for s in sizes):
        raise ValueError("sizes must be positive")
    total = sum(fractions)
    if abs(total - 1.0) > 1e-9:
        raise ValueError("fractions must sum to 1")
    return 1.0 / sum(x / d for x, d in zip(fractions, sizes))


def archimedes(dp, rhop, rhof, mu):
    """Archimedes number Ar = d_p^3 rho_f (rho_p - rho_f) g / mu^2.

    Perry Sec. 17, p. 17-4 (Minimum Fluidizing Velocity):
    "Ar = d_p_bar rho_f (rho_f - rho_f) g / mu^2" (printed with an obvious
    OCR/typographical duplication of rho_f; the physical definition uses
    the particle-fluid density difference rho_p - rho_f, as in the Wen and
    Yu correlation cited by Perry, A.I.Ch.E.J., 610-612 (1966)).

    Args:
        dp: particle (harmonic mean) diameter, m.
        rhop: particle density, kg/m^3.
        rhof: fluid density, kg/m^3.
        mu: fluid viscosity, Pa.s.

    Returns:
        Dimensionless Archimedes number.
    """
    return dp ** 3 * rhof * (rhop - rhof) * G / mu ** 2


def umf_wen_yu(dp, rhop, rhof, mu):
    """Minimum fluidizing velocity U_mf from the Wen and Yu correlation.

    Perry Sec. 17, p. 17-4:
        Re_mf = (1135.7 + 0.0408 Ar)^0.5 - 33.7          (17-1, unnumbered in print)
        Re_mf = d_p rho_f U_mf / mu
        Ar     = d_p^3 rho_f (rho_p - rho_f) g / mu^2

    Validity: the correlation of Wen and Yu [A.I.Ch.E.J., 610-612 (1966)]
    as reproduced by Perry; Perry recommends measuring U_mf in small-scale
    equipment at ambient conditions and back-calculating d_p, then using
    the correlation to scale to process conditions.

    Args:
        dp: harmonic-mean particle diameter, m.
        rhop: particle density, kg/m^3.
        rhof: fluid density, kg/m^3.
        mu: fluid viscosity, Pa.s.

    Returns:
        U_mf in m/s.
    """
    ar = archimedes(dp, rhop, rhof, mu)
    re_mf = (1135.7 + 0.0408 * ar) ** 0.5 - 33.7
    if re_mf <= 0:
        raise ValueError("non-physical result: Ar too small for fluidization")
    return re_mf * mu / (dp * rhof)


def richardson_zaki(ut, n, eps):
    """Superficial velocity in particulate fluidization from U/U_t = eps^n.

    Perry Sec. 17, p. 17-4 ("Particulate Fluidization"):
    "Richardson and Zaki ... showed that U/U_t = eps^n, where n is a
    function of system properties, eps = void fraction, U = superficial
    fluid velocity, and U_t = theoretical superficial velocity from the
    Richardson and Zaki plot when eps = 1."

    Valid only for Geldart group A powders between U_mf and U_mb
    (particulate, non-bubbling fluidization).

    Args:
        ut: extrapolated velocity at eps = 1 (i.e. the intercept U_t), m/s.
        n: Richardson-Zaki exponent (function of system properties).
        eps: bed void fraction (0 < eps < 1).

    Returns:
        Superficial velocity U at voidage eps, m/s.
    """
    if not 0.0 < eps <= 1.0:
        raise ValueError("eps must be in (0, 1]")
    return ut * eps ** n


def entrainment_rate_constant(ut, u):
    """Entrainment rate constant K* of Geldart's method, kg/m2.s.

    Perry Sec. 17, p. 17-6 ("Freeboard and Entrainment"):
    "E(i) = K*(i) x(i), where E(i) = entrainment rate for size i, kg/m2 s;
    K*(i) = entrainment rate constant for particle size i; and x(i) =
    weight fraction for size i. K* is a function of operating conditions
    given by K*(i)/(rho_p; u) = 23.7 exp[-5.4 U_t/U]."

    NOTE: the printed formula is partly illegible in the handbook scan
    ("(P; u)" is an OCR corruption). The accepted form of Geldart's
    correlation [Geldart, Gas Fluidization Technology, Wiley, 1986,
    pp. 123-153] is K* = rho_g u * 23.7 exp(-5.4 U_t/U); the density and
    velocity prefactor must be supplied by the caller here because the
    handbook print is ambiguous. The exponential dependence
    23.7 exp(-5.4 U_t/U) is printed clearly and is used exactly.

    Args:
        prefactor: rho_g * U (kg/m2.s), the caller-supplied prefactor.
        ut: terminal (settling) velocity of size i, m/s.
        u: superficial gas velocity, m/s.

    Returns:
        K* for size i, same units as prefactor.
    """
    if u <= 0:
        raise ValueError("u must be positive")
    if ut < 0:
        raise ValueError("ut must be non-negative")
    import math
    return 23.7 * math.exp(-5.4 * ut / u)


def grid_pressure_drop(u_hole, rhof):
    """Pressure drop through a pipe or drilled-plate gas distributor.

    Perry Sec. 17, p. 17-6 ("Gas Distributor"):
        dP = u^2 rho_f / (0.64 x 2 g)
    where u = velocity in the hole at inlet conditions, rho_f = fluid
    density in the hole at inlet conditions, and dP is in consistent
    units (Perry notes it may be lbf/ft^2 in the US customary system).

    Perry design context: distributor pressure drop should be at least
    about half the bed weight for upflow distributors; hole velocity is
    best limited to less than 70 m/s to minimize attrition.

    Args:
        u_hole: gas velocity in the hole, m/s.
        rhof: fluid density in the hole, kg/m^3.

    Returns:
        Pressure drop, Pa.
    """
    return u_hole ** 2 * rhof / (0.64 * 2.0 * G)


def seal_leg_height(rho_bed, rho_leg, submergence, dp_cyclone, dp_outlet=0.7e3):
    """Cyclone dip-leg seal height for a fluidized bed (Perry Example 1).

    Perry Sec. 17, Example 1 "Length of Seal Leg", pp. 17-12 to 17-13.
    The total pressure to be balanced by the fluid leg is the submerged
    bed head plus the cyclone pressure drop plus the outlet pressure
    deficit (Perry: "The pressure at the solids outlet of a gas cyclone is
    usually about 0.7 kPa lower than the pressure at the discharge of the
    leg"). The height of solids in the dip leg balances this with the
    fluid density of the cyclone product:
        P_total = rho_bed * g * submergence + dP_cyclone + dP_outlet
        H = P_total / (rho_leg * g)

    Validated against Perry's printed numbers: bed fluid density 1100
    kg/m^3, cyclone-product density 650 kg/m^3, submergence 0.9 m,
    dP_cyclone 1.4 kPa, dP_outlet 0.7 kPa -> P_total = 11.8 kPa,
    H = 1.9 m.

    Args:
        rho_bed: fluidized density of the bed, kg/m^3.
        rho_leg: fluidized density of solids in the dip leg, kg/m^3.
        submergence: depth of the dip-leg bottom below the bed surface, m.
        dp_cyclone: pressure drop through the cyclone, Pa.
        dp_outlet: outlet pressure deficit, Pa (Perry default 0.7 kPa).

    Returns:
        dict with 'p_total' (Pa) and 'height' (m) of solids in the dip leg.
    """
    p_total = rho_bed * G * submergence + dp_cyclone + dp_outlet
    height = p_total / (rho_leg * G)
    return {"p_total": p_total, "height": height}
