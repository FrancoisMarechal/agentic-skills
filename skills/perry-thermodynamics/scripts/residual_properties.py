"""Residual properties and equations of state.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 4
"Thermodynamics" (Hendrick C. Van Ness and Michael M. Abbott),
"Evaluation of Properties", pp. 4-14 to 4-23.

GENERIC SKILL: this module serves any process calculation; it is not tied
to one unit operation. Implemented:
  - The generalized Pitzer correlation for the second virial coefficient
    (Eqs. 4-203 to 4-211, p. 4-20): Z, ln phi, H^R, S^R.
  - The cubic-equation-of-state family (Eq. 4-230, p. 4-21): SRK and PR
    alpha functions and constants; Z-factor solution.

Validity (Perry): the virial/Pitzer correlation is "limited to pressures
where the two-term virial equation in pressure has approximate validity"
but "is applicable to most chemical-processing conditions. As with all
generalized correlations, it is least accurate for polar and associating
molecules." Cubic EOS are "designed specifically to yield reasonable
vapor pressures for pure fluids"; "there is no assurance that molar
volumes calculated by these equations are more accurate than values
given by the original Redlich/Kwong equation."
"""

import math

R = 8.314  # J/(mol K)


def b0(tr):
    """B0 = 0.083 - 0.422/Tr^1.6, Perry Eq. (4-208), p. 4-20."""
    return 0.083 - 0.422 / tr ** 1.6


def b1(tr):
    """B1 = 0.139 - 0.172/Tr^4.2, Perry Eq. (4-209), p. 4-20."""
    return 0.139 - 0.172 / tr ** 4.2


def db0_dtr(tr):
    """dB0/dTr = 0.675/Tr^2.6, Perry Eq. (4-210), p. 4-20."""
    return 0.675 / tr ** 2.6


def db1_dtr(tr):
    """dB1/dTr = 0.722/Tr^5.2, Perry Eq. (4-211), p. 4-20.

    NOTE: the printed exponent (3.2) is dimensionally inconsistent with
    the derivative of Eq. (4-209): d(Tr^-4.2)/dTr = -4.2 Tr^-5.2, so the
    derivative consistent with B1 is 0.172 x 4.2 / Tr^5.2 = 0.7224/Tr^5.2.
    Perry's printed 0.722 with the -4.2 exponent of Eq. (4-209) implies
    the exponent here must be 5.2; the OCR "3.2" is flagged as an
    ambiguity and the self-consistent form is implemented (validated by
    the finite-difference check in the tests).
    """
    return 0.172 * 4.2 / tr ** 5.2


def pitzer_z(t, p, tc, pc, omega):
    """Compressibility factor from the Pitzer virial correlation.

    Perry Eq. (4-204), p. 4-20:
        Z = 1 + (B0 + omega B1) Pr/Tr

    Args:
        t: temperature, K.
        p: pressure, same units as pc.
        tc: critical temperature, K.
        pc: critical pressure, same units as p.
        omega: acentric factor.

    Returns:
        Compressibility factor Z (dimensionless).
    """
    tr, pr = t / tc, p / pc
    return 1.0 + (b0(tr) + omega * b1(tr)) * pr / tr


def pitzer_ln_phi(t, p, tc, pc, omega):
    """Pure-species fugacity coefficient from the Pitzer correlation.

    Perry Eq. (4-205), p. 4-20:
        ln phi = (B0 + omega B1) Pr/Tr

    Returns:
        ln phi (dimensionless).
    """
    tr, pr = t / tc, p / pc
    return (b0(tr) + omega * b1(tr)) * pr / tr


def pitzer_residual(t, p, tc, pc, omega):
    """Residual enthalpy and entropy from the Pitzer correlation.

    Perry Eqs. (4-206) and (4-207), p. 4-20:
        H^R/(R*Tc) = Pr [B0 - Tr dB0/dTr + omega (B1 - Tr dB1/dTr)]
        S^R/R = -Pr (dB0/dTr + omega dB1/dTr)

    Returns:
        dict with 'hr' = H^R (J/mol), 'sr' = S^R (J/(mol K)).
    """
    tr, pr = t / tc, p / pc
    hr_over_rtc = pr * (b0(tr) - tr * db0_dtr(tr)
                        + omega * (b1(tr) - tr * db1_dtr(tr)))
    sr_over_r = -pr * (db0_dtr(tr) + omega * db1_dtr(tr))
    return {"hr": hr_over_rtc * R * tc, "sr": sr_over_r * R}


# Cubic equation-of-state family, Perry Eq. (4-230), p. 4-21:
#     P = RT/(V-b) - a(T)/[(V+eps*b)(V+sig*b)]
# with a_i(T) = Omega_a alpha(Tr;omega) R^2 Tc^2/Pc, b_i = Omega_b R Tc/Pc.
EOS_CONSTANTS = {
    # name: (sigma, epsilon, Omega_a, Omega_b) for Eq. (4-230)
    "SRK": (1.0, 0.0, 0.42748, 0.08664),
    "PR": (1.0 - 2.0 ** 0.5, 1.0 + 2.0 ** 0.5, 0.45724, 0.07780),
}


def _alpha(omega, tr, eos):
    """Alpha function of Eq. (4-230), p. 4-21 (printed unnumbered).

    SRK: alpha = [1 + (0.480 + 1.574 omega - 0.176 omega^2)(1 - Tr^0.5)]^2
    PR:  alpha = [1 + (0.37464 + 1.54226 omega - 0.26992 omega^2)(1 - Tr^0.5)]^2
    """
    if eos == "SRK":
        m = 0.480 + 1.574 * omega - 0.176 * omega ** 2
    elif eos == "PR":
        m = 0.37464 + 1.54226 * omega - 0.26992 * omega ** 2
    else:
        raise ValueError("eos must be 'SRK' or 'PR'")
    return (1.0 + m * (1.0 - math.sqrt(tr))) ** 2


def cubic_z(t, p, tc, pc, omega, eos="PR", phase="vapor"):
    """Compressibility factor from the SRK or PR cubic equation of state.

    Perry Eq. (4-230), p. 4-21. The cubic is solved in Z form:
        Z^3 - (1-B*) Z^2 + (A*-3B*^2-2B*) Z - (A*B* - B*^2 - B*^3) = 0
    with A* = aP/(RT)^2 and B* = bP/(RT) (standard Cardano reduction of
    Eq. 4-230; Perry p. 4-21 notes the three roots and their meaning:
    "the middle root is of no significance; the smallest root is a liquid
    ... the largest root is a vapor").

    NOTE: at the exact critical point the three roots coincide and
    root-finding is ill-conditioned by construction; use away from Tc, Pc
    or verify through the EOS polynomial residual instead (see tests).

    Args:
        t: temperature, K.
        p: pressure, same units as pc.
        tc: critical temperature, K.
        pc: critical pressure, same units as p.
        omega: acentric factor.
        eos: 'SRK' or 'PR'.
        phase: 'vapor' (largest root) or 'liquid' (smallest root).

    Returns:
        Z (dimensionless).
    """
    sig, eps, om_a, om_b = EOS_CONSTANTS[eos]
    tr = t / tc
    a = om_a * _alpha(omega, tr, eos) * R ** 2 * tc ** 2 / pc
    b = om_b * R * tc / pc
    a_star = a * p / (R * t) ** 2
    b_star = b * p / (R * t)
    return _solve_z_cubic(a_star, b_star, phase)


def _z_cubic_residual(z, a_star, b_star):
    """Residual of the Z-form cubic EOS at Z (for validation)."""
    return (z ** 3 - (1.0 - b_star) * z ** 2
            + (a_star - 3.0 * b_star ** 2 - 2.0 * b_star) * z
            - (a_star * b_star - b_star ** 2 - b_star ** 3))


def _solve_z_cubic(a_star, b_star, phase):
    """Robust real-root solution of the EOS cubic in Z."""
    c2 = -(1.0 - b_star)
    c1 = a_star - 3.0 * b_star ** 2 - 2.0 * b_star
    c0 = -(a_star * b_star - b_star ** 2 - b_star ** 3)
    # depressed cubic u^3 + q u + r = 0 with Z = u - c2/3
    q = (3.0 * c1 - c2 ** 2) / 9.0
    r = (9.0 * c2 * c1 - 27.0 * c0 - 2.0 * c2 ** 3) / 54.0
    disc = q ** 3 + r ** 2
    roots = []
    if disc > 1e-12:
        s = math.sqrt(disc)
        u = _cbrt(r + s) + _cbrt(r - s)
        roots = [u - c2 / 3.0]
    else:
        # three real roots (trigonometric form)
        if q >= 0 and abs(r) < 1e-14:
            # degenerate: u^3 + r = 0
            roots = [_cbrt(-r) - c2 / 3.0]
        else:
            rho = math.sqrt(max(0.0, -q ** 3))
            s = math.acos(max(-1.0, min(1.0, r / rho))) if rho > 0 else 0.0
            m = 2.0 * math.sqrt(max(0.0, -q))
            for k in range(3):
                roots.append(m * math.cos(s / 3.0 + 2.0 * math.pi * k / 3.0)
                             - c2 / 3.0)
    real = sorted(roots)
    return real[-1] if phase == "vapor" else real[0]


def _cbrt(x):
    """Signed cube root."""
    return math.copysign(abs(x) ** (1.0 / 3.0), x)
