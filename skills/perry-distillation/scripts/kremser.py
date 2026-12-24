"""Kremser group method for simple absorbers and strippers.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 13,
"Kremser Group Method", pp. 13-37/13-38, Eqs. (13-39) to (13-43), with the
Example 2 worked case (p. 13-39).

Phi_A: fraction of a vapor component not absorbed; Phi_S: fraction of a
liquid component not stripped. A = L/(K V), S = 1/A.
"""
import math


def absorption_factor(L, V, K):
    """Effective absorption factor A_i = (L / K_i V), Eq. (13-42), p. 13-37."""
    if K <= 0:
        raise ValueError("K must be positive.")
    return L / (K * V)


def fraction_not_absorbed(A, N):
    """Phi_A = (A - 1)/(A^(N+1) - 1), Eq. (13-40), p. 13-37."""
    if math.isclose(A, 1.0):
        return 1.0 / (N + 1.0)
    return (A - 1.0) / (A ** (N + 1.0) - 1.0)


def fraction_not_stripped(A, N):
    """Phi_x = (S - 1)/(S^(N+1) - 1) with S = 1/A, Eq. (13-41), p. 13-37."""
    S = 1.0 / A
    if math.isclose(S, 1.0):
        return 1.0 / (N + 1.0)
    return (S - 1.0) / (S ** (N + 1.0) - 1.0)


def stage_out(v_in, l_in, L, V, K, N):
    """Kremser cascade rating, Eq. (13-39), p. 13-37.

    v_in: entering vapor flow of the component [mol], l_in: entering liquid
    flow [mol], L and V: total molar flows, K: equilibrium ratio, N stages.
    Returns dict with v_out (leaving vapor) and l_out (leaving liquid).
    """
    A = absorption_factor(L, V, K)
    phi_a = fraction_not_absorbed(A, N)
    phi_x = fraction_not_stripped(A, N)
    v_out = v_in * phi_a + l_in * (1.0 - phi_x)
    l_out = v_in * (1.0 - phi_a) + l_in * phi_x
    return {"A": A, "Phi_A": phi_a, "Phi_x": phi_x,
            "v_out": v_out, "l_out": l_out}


def stages_for_recovery(L, V, K, recovery):
    """Number of theoretical stages to absorb the fraction `recovery` of a
    vapor component, by inverting Eq. (13-40) on N (uses the Kremser group
    equation; solve (A-1)/(A^(N+1)-1) = 1 - recovery for N)."""
    A = absorption_factor(L, V, K)
    phi_target = 1.0 - recovery
    if A <= 1.0:
        raise ValueError("Recovery requires A > 1 for full absorption.")
    lo, hi = 1, 200
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if fraction_not_absorbed(A, mid) > phi_target:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-6:
            break
    return 0.5 * (lo + hi)
