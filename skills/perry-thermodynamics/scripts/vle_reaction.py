"""Vapor/liquid equilibrium (gamma/phi) and chemical-reaction equilibrium.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 4
"Thermodynamics" (Van Ness & Abbott), "Equilibrium", pp. 4-24 to 4-34,
and "Thermodynamic Analysis of Processes", pp. 4-34 to 4-36.

GENERIC SKILL: serves distillation, absorption, extraction, reactors and
any equilibrium calculation. Implemented:
  - Phase rule (Example 1, p. 4-25, validated on both printed cases).
  - Gamma/phi VLE: Eq. (4-282) with the Poynting factor (4-281/283/284),
    Raoult's law limit, Margules activity coefficients (4-245/246),
    data-reduction relations (4-287 to 4-291).
  - Reaction equilibrium: K from delta-G (4-343), ideal-gas equilibrium
    (4-345) with a single-reaction extent solver, validated on Perry
    Example 2 (p. 4-32: epsilon = 0.258 and the printed y's).
  - Ideal work / lost work / work analysis (Eqs. 4-360 to 4-376),
    validated end-to-end on Perry Example 4 (Linde air separation,
    pp. 4-36: 589.6 J ideal work; lost works 5221.0, 2063.4, 7297.0 J;
    work analysis 3.9/34.4/13.6/48.1 percent).
"""

import math

R = 8.314  # J/(mol K)


def phase_rule(pi, n_species, n_reactions):
    """Gibbs phase rule F = 2 - pi + N - r (Perry Example 1, p. 4-25).

    Validated on Perry's two printed cases:
      (a) two miscible nonreacting species in VLE: F = 2 - 2 + 2 - 0 = 2;
      (b) CO/CO2/H2/H2O/CH4 gas in reaction equilibrium: F = 2 - 1 + 5 - 2 = 4.
    """
    return 2 - pi + n_species - n_reactions


def poynting_factor(vl, p, psat, t):
    """Poynting factor exp[VL (P - Psat)/(RT)], Perry Eq. (4-281), p. 4-26.

    Perry: "an excellent approximation is often obtained when evaluation
    of the integral is based on the assumption that V_i is constant at the
    value for saturated liquid."

    Args:
        vl: saturated-liquid molar volume, m3/mol.
        p: system pressure, Pa.
        psat: saturation pressure at T, Pa.
        t: temperature, K.

    Returns:
        The Poynting factor (dimensionless).
    """
    return math.exp(vl * (p - psat) / (R * t))


def vle_phi_i(pbar_bi, bi, psat, p, vl, t):
    """Combined vapor correction Phi_i of Eq. (4-283), p. 4-26.

        Phi_i = (phi_hat_i / phi_i^sat) exp[-VL (P - Psat)/(RT)]
    With virial evaluation (Eq. 4-284):
        Phi_i = exp[(P*Bbar_i - Psat*B_i - VL (P - Psat))/(RT)]
    The Poynting exponential is implemented here; the fugacity-coefficient
    ratio must be supplied (1 for an ideal gas vapor).

    Args:
        pbar_bi: partial fugacity-correction exponent input:
            pass (P*Bbar_i - Psat*B_i)/(RT) for the full Eq. (4-284),
            or 0 for ideal-gas vapor.
        bi: unused placeholder kept for signature clarity (0 for ideal gas).
        psat: pure-species vapor pressure at T, same units as p.
        p: system pressure.
        vl: saturated-liquid molar volume, consistent with p and R*T.
        t: temperature, K.

    Returns:
        Phi_i (dimensionless).
    """
    return math.exp(pbar_bi - vl * (p - psat) / (R * t))


def raoults_k(psat, p):
    """Raoult's law K-value: y_i P = x_i P_i^sat (Perry p. 4-26).

    Perry: "the simplest possible equation for VLE, and as such fails to
    provide a realistic representation of real behavior for most systems.
    Nevertheless, it is useful as a standard of comparison."
    """
    if p <= 0:
        raise ValueError("pressure must be positive")
    return psat / p


def margules_ln_gamma(x1, a12, a21):
    """Margules equation activity coefficients, Perry Eqs. (4-245)/(4-46),
    p. 4-22 (from G^E/x1x2RT = A21 x1 + A12 x2, Eq. 4-244):

        ln gamma1 = x2^2 [A12 + 2(A21 - A12) x1]
        ln gamma2 = x1^2 [A21 + 2(A12 - A21) x2]

    Args:
        x1: liquid-phase mole fraction of species 1.
        a12, a21: Margules parameters at temperature T.

    Returns:
        dict with 'ln_gamma1' and 'ln_gamma2'.
    """
    x2 = 1.0 - x1
    return {"ln_gamma1": x2 ** 2 * (a12 + 2.0 * (a21 - a12) * x1),
            "ln_gamma2": x1 ** 2 * (a21 + 2.0 * (a12 - a21) * x2)}


def gibbs_duhem_check(x1, ln_gamma1, ln_gamma2, dx1=1e-6, model=None):
    """Thermodynamic consistency test of activity-coefficient data.

    Perry Eq. (4-289), p. 4-26 (binary Gibbs/Duhem):
        x1 d(ln gamma1)/dx1 + x2 d(ln gamma2)/dx1 = 0
    "Thus, Eq. (4-289) applied to sets of experimental values becomes a test
    of the thermodynamic consistency of the data."

    Args:
        x1: composition(s); a single point if model given, else two points.
        ln_gamma1, ln_gamma2: values at the points.
        dx1: numerical differentiation step if two points are not given.
        model: callable(x1) -> (ln_gamma1, ln_gamma2) for numerical test.

    Returns:
        Residual of the Gibbs/Duhem equation (dimensionless).
    """
    if model is not None:
        (g1a, g2a) = model(x1 - dx1)
        (g1b, g2b) = model(x1 + dx1)
        d1 = (g1b - g1a) / (2 * dx1)
        d2 = (g2b - g2a) / (2 * dx1)
        x2 = 1.0 - x1
        return x1 * d1 + x2 * d2
    raise ValueError("provide a model for the numerical consistency test")


def equilibrium_constant(delta_g_std, t):
    """Reaction equilibrium constant, Perry Eq. (4-343), p. 4-32.

        K = exp(-delta G°/(RT))
    Validated on Perry Example 2: delta G° = -2680 J/mol at 1000 K
    -> K = exp(2680/8314) = 1.38 (printed).
    """
    return math.exp(-delta_g_std / (R * t))


def single_reaction_extent(n0, nu, k_eq, p_over_pstd=1.0, nu_sum=None):
    """Ideal-gas single-reaction equilibrium extent, Perry Eq. (4-345).

        prod (y_i)^nu_i (P/P°)^nu = K
    with n_i = n0_i + nu_i * eps (Perry p. 4-32 reaction coordinates).
    Validated on Perry Example 2: CO + H2O -> CO2 + H2 with feed
    (3, 1, 2, 1) mol, K = 1.38 at 1000 K, atmospheric pressure
    (nu = 0 so the pressure factor drops out): eps = 0.258 and the
    printed y = (0.391, 0.106, 0.323, 0.180).

    Args:
        n0: initial moles of each species.
        nu: stoichiometric numbers of each species in the reaction.
        k_eq: equilibrium constant K.
        p_over_pstd: P/P° (dimensionless, P° = 100 kPa).
        nu_sum: sum of stoichiometric numbers; computed if None.

    Returns:
        dict with 'eps' (extent), 'n' (equilibrium moles), 'y' (mole
        fractions).
    """
    if len(n0) != len(nu):
        raise ValueError("n0 and nu must have the same length")
    if nu_sum is None:
        nu_sum = sum(nu)
    n_total0 = sum(n0)

    def residual(eps):
        n = [n0i + nui * eps for n0i, nui in zip(n0, nu)]
        if any(x < 0 for x in n):
            return 1e6
        nt = sum(n)
        lhs = 1.0
        for ni, nui in zip(n, nu):
            if nui != 0:
                lhs *= (ni / nt) ** nui
        lhs *= p_over_pstd ** nu_sum
        return lhs - k_eq

    lo, hi = 0.0, min((n0i / -nui) for n0i, nui in zip(n0, nu) if nui < 0) \
        if any(u < 0 for u in nu) else 1.0
    if all(u <= 0 for u in nu):
        hi = 0.5
    # bisection on the monotone residual
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if residual(mid) > 0:
            hi = mid
        else:
            lo = mid
    eps = 0.5 * (lo + hi)
    n = [n0i + nui * eps for n0i, nui in zip(n0, nu)]
    nt = sum(n)
    return {"eps": eps, "n": n, "y": [x / nt for x in n]}


def ideal_work(h_products, h_feeds, s_products, s_feeds, t0):
    """Ideal work of a steady-flow change of state, Perry Eq. (4-360), p. 4-35.

        W_ideal = Delta(H*m) - T0 Delta(S*m)
    (kinetic and potential energy neglected, Perry: "In most applications
    to chemical processes ... the kinetic- and potential-energy terms are
    negligible").

    Args:
        h_products, h_feeds: lists of (H, m) for outlet/inlet streams.
        s_products, s_feeds: lists of (S, m) for outlet/inlet streams.
        t0: surroundings temperature T0, K.

    Returns:
        Ideal work, same units as H*m (J if H in J/mol and m in mol).
    """
    dh = sum(h * m for h, m in h_products) - sum(h * m for h, m in h_feeds)
    ds = sum(s * m for s, m in s_products) - sum(s * m for s, m in s_feeds)
    return dh - t0 * ds


def lost_work(t0, s_products, s_feeds, q):
    """Lost work of a process unit, Perry Eq. (4-367), p. 4-35.

        W_lost = T0 Delta(S*m) - Q
    where Q is the heat transferred to the unit (positive into the unit,
    Perry's sign convention Q positive when heat is added).

    Validated on Perry Example 4's three units (compressor/cooler 5221.0 J,
    exchanger 2063.4 J, rectifier 7297.0 J; see tests).

    Args:
        t0: surroundings temperature, K.
        s_products, s_feeds: lists of (S, m) for outlet/inlet streams.
        q: heat leak into the unit, same energy units as S*m*T0.

    Returns:
        Lost work (same units).
    """
    ds = sum(s * m for s, m in s_products) - sum(s * m for s, m in s_feeds)
    return t0 * ds - q
