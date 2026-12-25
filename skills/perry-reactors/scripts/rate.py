"""Rate equations: temperature dependence and power-law kinetics.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 7 (Reaction
Kinetics, ed. S. M. Walas):
- rate of reaction and law of mass action, pp. 7-5..7-8;
- temperature dependence in the form k = exp(a' - b'/T) used throughout
  Perry Tables 7-5/7-6/7-7 (adapted from Walas, 1990);
- equivalence with the Arrhenius form k = A exp(-E_a/RT) (E_a in J/kmol,
  R = 8314 J/(kmol K)).

Concentrations in kmol/m3 (or any consistent basis), T in K, k in
(m3/kmol)^(n-1)/s for order n.
"""
import math

R_GAS = 8314.0  # J/(kmol K)


def k_from_perry_form(a_prime, b_prime, T):
    """k = exp(a' - b'/T), the form of Perry Tables 7-5/7-6/7-7, p. 7-17."""
    if T <= 0:
        raise ValueError("Temperature must be positive (K).")
    return math.exp(a_prime - b_prime / T)


def arrhenius_k(A, E_a, T, R=R_GAS):
    """Arrhenius form k = A exp(-E_a/(R T)), E_a in J/kmol, A the
    pre-exponential factor in the units of k (Perry p. 7-5, "Effect of
    Temperature")."""
    return A * math.exp(-E_a / (R * T))


def perry_form_from_arrhenius(A, E_a, T_ref, R=R_GAS):
    """Convert A, E_a to the Perry a', b' form: b' = E_a/R and
    a' = ln A (exact, since the forms coincide algebraically)."""
    return math.log(A), E_a / R


def power_law_rate(k, C_A, n=1.0):
    """Power-law rate r_a = k C_A^n, Perry Tables 7-5/7-6, rate equation (1)."""
    if C_A < 0:
        raise ValueError("Concentration must be non-negative.")
    return k * C_A**n


def rate_from_conversion(k, C_A0, x, n=1.0):
    """Rate at fractional conversion x: r_a = k C_A0^n (1-x)^n,
    Perry Table 7-6, rate equation (3)."""
    if not 0.0 <= x < 1.0:
        raise ValueError("Conversion must be in [0, 1).")
    return power_law_rate(k, C_A0 * (1.0 - x), n)


def conversion_from_C(C_A, C_A0):
    """x = (C_A0 - C_A)/C_A0, Perry Table 7-6."""
    if C_A0 <= 0:
        raise ValueError("Feed concentration must be positive.")
    if not 0.0 <= C_A <= C_A0:
        raise ValueError("C_A must lie in [0, C_A0].")
    return (C_A0 - C_A) / C_A0
