"""Plate-tower absorber and stripper design (theoretical plates).

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 14,
"Plate-Tower Design - Algebraic Methods", pp. 14-11/14-12:
- Souders-Brown equation Eq. (14-31) and the A = 1 limit Eq. (14-32);
- Colburn plate equation Eq. (14-33);
- N_OG/N relation Eq. (14-34);
- Edmister effective absorption factors for concentrated gases,
  Eqs. (14-36) to (14-38);
- plate stripping equations Eq. (14-39) and its Colburn analogue.
"""
import math


def absorption_factor(L_M, G_M, m):
    """A = L_M/(m G_M), Perry p. 14-11."""
    if m <= 0:
        raise ValueError("m must be positive.")
    return L_M / (m * G_M)


def recovery_souders_brown(y1, y2_star, A, N):
    """Fractional approach (y1 - y2)/(y1 - y2*) for N theoretical plates,
    Souders-Brown Eq. (14-31), p. 14-11. y2* = m x2 (equilibrium with the
    entering solvent, zero for pure solvent)."""
    if math.isclose(A, 1.0):
        return N / (N + 1.0)  # Eq. (14-32)
    AN = A ** (N + 1.0)
    return (AN - A) / (AN - 1.0)


def plates_colburn(y1, y2, y2_star, A):
    """Number of theoretical plates for a specified absorption,
    Colburn Eq. (14-33), p. 14-11."""
    if y2 - y2_star <= 0:
        raise ValueError("y2 must exceed y2* (equilibrium with the solvent).")
    if A <= 1.0:
        raise ValueError("A must exceed 1 for complete absorption "
                         "(L/G above its minimum, Perry p. 14-6).")
    num = (1.0 - 1.0 / A) * ((y1 - y2_star) / (y2 - y2_star)) + 1.0 / A
    return math.log(num) / math.log(A)


def n_og_over_n(A):
    """Relation between transfer units and plates, Eq. (14-34):
    N_OG/N = ln(A)/(1 - A^-1)."""
    if math.isclose(A, 1.0):
        return 1.0
    return math.log(A) / (1.0 - 1.0 / A)


def stripping_recovery(x2, x1_star, S, N):
    """Fractional removal in a plate stripper, Eq. (14-39), p. 14-12:
    (x2 - x1)/(x2 - x1*) = (S^(N+1) - S)/(S^(N+1) - 1), with
    x1* = y1/m and S = m G_M/L_M = 1/A."""
    if math.isclose(S, 1.0):
        return N / (N + 1.0)
    SN = S ** (N + 1.0)
    return (SN - S) / (SN - 1.0)


def edmister_effective_factors(A1, A2):
    """Edmister effective absorption factors for concentrated gases,
    Eqs. (14-37)/(14-38), p. 14-11. A1, A2: absorption factors at the
    bottom and top of the tower."""
    A_star = math.sqrt(A1 * (A2 + 1.0) + 0.25) - 0.5
    A_prime = A1 * (A2 + 1.0) / (A1 + 1.0)
    return A_star, A_prime


def edmister_recovery(y1, y2, L_M, G_M, x2, A_star, A_prime, N):
    """Edmister absorption Eq. (14-36), p. 14-11: returns the achieved
    fractional removal (y1 - y2)/y1 for N plates with effective factors."""
    first = 1.0 - (1.0 / A_prime) * (L_M * x2) / (G_M * y1)
    second = (A_star ** (N + 1.0) - A_star) / (A_star ** (N + 1.0) - 1.0)
    return first * second
