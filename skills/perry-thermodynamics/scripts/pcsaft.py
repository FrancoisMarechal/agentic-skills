"""PC-SAFT (perturbed-chain statistical associating fluid theory) equation
machinery for complex thermodynamic states of mixtures.

Model source: Gross, J., and G. Sadowski, "Perturbed-Chain SAFT: An
Equation of State Based on a Perturbation Theory for Chain Molecules",
Ind. Eng. Chem. Res. 40 (2001) 1244-1260. Open-source implementations of
the same model: the CoolProp "PC-SAFT" backend (CoolProp >= 6.6) and
ThermoPack.

DESIGN AND HONESTY NOTES (read before use):

1. The hard-chain reference machinery (BMCSL hard-sphere mixture,
   contact values g_ij, chain term) is implemented exactly and is
   VALIDATED offline in the tests against the Carnahan-Starling
   pure-component limit and against internal identities (Z from the
   Helmholtz energy, fugacity coefficients from partial molar residuals).

2. The dispersion term I1, I2 of Gross & Sadowski are universal power
   series whose coefficient matrices (Tables of the 2001 paper) are NOT
   hard-coded here: they are passed as a `dispersion_coefficients`
   argument. Rationale: the skill never ships constants it cannot verify
   offline. Obtain the coefficients from the Gross & Sadowski paper, or
   from the CoolProp/ThermoPack source, or cross-validate the whole model
   against CoolProp's PC-SAFT backend (see coolprop_bridge.py).

3. Pure-component PC-SAFT parameters (m_i, sigma_i, epsilon_i/kB) and
   binary interaction parameters k_ij are fitted quantities: route their
   retrieval to the chemical-compound-properties skill (parameter
   databases) or fit them to liquid density + vapor pressure data.

4. The association term of PC-SAFT is not implemented; polar terms
   (PCP-SAFT) are not implemented. Both are routed.
"""

import math

KB = 1.380649e-23  # J/K
NA = 6.02214076e23  # 1/mol


def segment_diameter(sigma, epsilon_over_kb, t):
    """Temperature-dependent segment diameter, Gross & Sadowski (2001):

        d_i(T) = sigma_i [1 - 0.12 exp(-3 epsilon_i/(k_B T))]
    with sigma in the same length unit used everywhere (m) and
    epsilon/k_B in K.
    """
    return sigma * (1.0 - 0.12 * math.exp(-3.0 * epsilon_over_kb / t))


def mixing_sigma(sigma_i, sigma_j):
    """Lorentz combining rule sigma_ij = (sigma_i + sigma_j)/2."""
    return 0.5 * (sigma_i + sigma_j)


def mixing_epsilon(eps_i, eps_j, k_ij=0.0):
    """Berthelot rule with the binary interaction parameter k_ij:
    epsilon_ij = sqrt(epsilon_i epsilon_j) (1 - k_ij)."""
    return math.sqrt(eps_i * eps_j) * (1.0 - k_ij)


def packing_fractions(rho, x, m, d):
    """Packing fractions zeta_n = (pi/6) rho sum_i x_i m_i d_i^n,
    n = 0..3 (Gross & Sadowski 2001). rho is the molecular number
    density (1/m3), d the temperature-dependent segment diameters (m).
    """
    pref = math.pi / 6.0 * rho
    return [pref * sum(xi * mi * di ** n for xi, mi, di in zip(x, m, d))
            for n in range(4)]


def contact_value(d_i, d_j, zeta):
    """Hard-sphere mixture radial distribution function at contact,
    Gross & Sadowski (2001):

        g_ij = 1/(1-zeta3) + (d_i d_j/(d_i+d_j)) 3 zeta2/(1-zeta3)^2
               + (d_i d_j/(d_i+d_j))^2 2 zeta2^2/(1-zeta3)^3
    """
    z2, z3 = zeta[2], zeta[3]
    dd = d_i * d_j / (d_i + d_j)
    return (1.0 / (1.0 - z3) + dd * 3.0 * z2 / (1.0 - z3) ** 2
            + dd * dd * 2.0 * z2 ** 2 / (1.0 - z3) ** 3)


def a_hs_segment(x_seg, zeta):
    """BMCSL hard-sphere mixture Helmholtz energy PER SEGMENT.

    beta A_hs/(N_seg kT) = -ln(1-zeta3)
        + (3 zeta1 zeta2 / zeta0) [1/(1-zeta3) - 1]
        + (zeta2^3/(zeta0 zeta3^2)) [1/(1-zeta3)^2 - 1/(1-zeta3)
                                     + ln(1-zeta3)]

    Derived by integrating the BMCSL compressibility factor
        Z = 1/(1-zeta3) + 3 zeta1 zeta2/(zeta0 (1-zeta3)^2)
            + zeta2^3 (3 - zeta3)/(zeta0 (1-zeta3)^3)
    along the congruent path (zeta_n proportional to density at fixed
    composition); VALIDATED in the tests against the exact
    Carnahan-Starling pure limits
        a_hs = (4 eta - 3 eta^2)/(1-eta)^2   and
        Z = (1 + eta + eta^2 - eta^3)/(1-eta)^3.
    """
    z0, z1, z2, z3 = zeta
    if z3 >= 1.0:
        raise ValueError("packing fraction >= 1: unphysical state")
    one_m = 1.0 - z3
    t1 = -math.log(one_m)
    t2 = (3.0 * z1 * z2 / (z0 * z3)) * (1.0 / one_m - 1.0)
    t3 = (z2 ** 3 / (z0 * z3 ** 2)) * (1.0 / one_m ** 2 - 1.0 / one_m
                                       + math.log(one_m))
    return t1 + t2 + t3


def a_hc(rho, x, m, d):
    """Hard-chain reference Helmholtz energy per molecule (dimensionless),
    Gross & Sadowski (2001):

        a_hc = m_bar * a_hs_seg - sum_i x_i (m_i - 1) ln g_ii(d_ii)

    where a_hs_seg uses segment fractions x_i^seg = x_i m_i / m_bar.
    """
    m_bar = sum(xi * mi for xi, mi in zip(x, m))
    zeta = packing_fractions(rho, x, m, d)
    x_seg = [xi * mi / m_bar for xi, mi in zip(x, m)]
    a_hs = a_hs_segment(x_seg, zeta)
    chain = sum(xi * (mi - 1.0) * math.log(contact_value(di, di, zeta))
                for xi, mi, di in zip(x, m, d))
    return m_bar * a_hs - chain


def a_disp(rho, x, m, sigma, eps_ij, t, dispersion_coefficients):
    """Dispersion Helmholtz energy per molecule (dimensionless),
    Gross & Sadowski (2001):

        a_disp = -2 pi rho I1 sum_ij x_i x_j m_i m_j (eps_ij/kT) sigma_ij^3
                 - pi rho I2 sum_ij x_i x_j m_i m_j (eps_ij/kT)^2 sigma_ij^3

    with the power-series integrals I1 and I2 in the mean segment number
    m_bar and the packing fraction zeta3:

        I1 = sum_a sum_b C[a][b] m_bar^a zeta3^b
        I2 = sum_a sum_b B[a][b] m_bar^a zeta3^b

    The coefficient matrices C and B are the universal constants of the
    model as published by Gross & Sadowski (2001). THEY ARE NOT BUILT IN:
    pass them via `dispersion_coefficients` = {'C': [[...]], 'B': [[...]]}
    obtained from the paper, from the CoolProp or ThermoPack source, or
    cross-validated against CoolProp's PC-SAFT backend. The matrices are
    indexed [a][b] with a the m_bar power and b the zeta3 power.
    """
    if dispersion_coefficients is None:
        raise ValueError(
            "dispersion coefficient matrices not supplied: obtain the "
            "published Gross & Sadowski (2001) constants (or CoolProp/"
            "ThermoPack source values) - this skill does not ship "
            "unverified constants")
    m_bar = sum(xi * mi for xi, mi in zip(x, m))
    # zeta3 uses the temperature-dependent diameters d(T):
    d = [segment_diameter(s, eps_ij[i][i], t) for i, s in enumerate(sigma)]
    zeta = packing_fractions(rho, x, m, d)
    c = dispersion_coefficients["C"]
    b_m = dispersion_coefficients["B"]
    i1 = sum(c[a][bp] * m_bar ** a * zeta[3] ** bp
             for a in range(len(c)) for bp in range(len(c[a])))
    i2 = sum(b_m[a][bp] * m_bar ** a * zeta[3] ** bp
             for a in range(len(b_m)) for bp in range(len(b_m[a])))
    s1 = 0.0
    s2 = 0.0
    n = len(x)
    for i in range(n):
        for j in range(n):
            sig_ij = mixing_sigma(sigma[i], sigma[j])
            e_ij = eps_ij[i][j]
            common = x[i] * x[j] * m[i] * m[j] * sig_ij ** 3
            s1 += common * (e_ij / t)
            s2 += common * (e_ij / t) ** 2
    return -2.0 * math.pi * rho * i1 * s1 - math.pi * rho * i2 * s2


def a_res(rho, t, x, params, dispersion_coefficients, k_ij=None):
    """Total residual Helmholtz energy per molecule, a_res = a_hc + a_disp.

    Args:
        rho: molecular number density, 1/m3.
        t: temperature, K.
        x: mole fractions (sum to 1).
        params: list of (m_i, sigma_i [m], epsilon_i/kB [K]) per component.
        dispersion_coefficients: {'C': [[...]], 'B': [[...]]} (see a_disp).
        k_ij: optional n x n matrix of binary interaction parameters.

    Returns:
        Dimensionless a_res = A^res/(N k T).
    """
    n = len(x)
    m = [p[0] for p in params]
    sigma = [p[1] for p in params]
    eps = [p[2] for p in params]
    d = [segment_diameter(s, e, t) for s, e in zip(sigma, eps)]
    eps_ij = [[mixing_epsilon(eps[i], eps[j],
                              k_ij[i][j] if k_ij else 0.0)
               for j in range(n)] for i in range(n)]
    return (a_hc(rho, x, m, d)
            + a_disp(rho, x, m, sigma, eps_ij, t, dispersion_coefficients))


def z_factor(rho, t, x, params, dispersion_coefficients, k_ij=None,
             drho_rel=1e-4):
    """Compressibility factor Z = 1 + rho d(a_res)/d(rho) at fixed T, x.

    Central finite difference; validated in the tests against the exact
    Carnahan-Starling Z for the hard-sphere limit.
    """
    def f(r):
        return a_res(r, t, x, params, dispersion_coefficients, k_ij)
    step = max(drho_rel * rho, 1e-30)
    return 1.0 + rho * (f(rho + step) - f(rho - step)) / (2.0 * step)


def ln_phi(rho, t, x, params, dispersion_coefficients, k_ij=None,
           dn_rel=1e-4):
    """Fugacity coefficients from the residual chemical potentials:

        ln phi_i = mu_i^res/(k T) - ln Z
    with mu_i^res/(kT) = d(n a_res)/dn_i at fixed T, V (finite
    difference). Validated in the tests against the identity
    sum_i x_i ln phi_i = a_res - ... (the Gibbs relation
    G^res/(NkT) = a_res + Z - 1 - ln Z, with
    sum_i x_i ln phi_i = G^res/(NkT) - ln Z... i.e.
    sum_i x_i ln phi_i = a_res + Z - 1 - ... see tests).
    """
    n = len(x)
    # mu_i^res/(kT) = d(n a_res)/dn_i at T, V
    total = sum(x)
    mus = []
    for i in range(n):
        def a_of(fracs):
            tot = sum(fracs)
            # density of molecules changes with total moles at fixed V:
            # rho = N/V; keep N-V scaling consistent
            return tot * a_res(rho * tot / total, t, [f / tot for f in fracs],
                               params, dispersion_coefficients, k_ij)
        xp = list(x)
        xm = list(x)
        step = max(dn_rel * max(x[i], 1e-12), 1e-12)
        xp[i] += step
        xm[i] -= step
        if xm[i] < 0:
            xm[i] = 0.0
        mus.append((a_of(xp) - a_of(xm)) / (xp[i] - xm[i]))
    z = z_factor(rho, t, x, params, dispersion_coefficients, k_ij)
    return [mu - math.log(z) for mu in mus]
