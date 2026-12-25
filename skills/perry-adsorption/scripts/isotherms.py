"""Sorption equilibrium isotherms.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 16 (Adsorption
and Ion Exchange, eds. M. D. LeVan and G. Carta), "Sorption Equilibrium -
Flat-Surface Isotherm Equations" and "Pore-Filling Isotherm Equations",
pp. 16-12/16-13:
- Langmuir isotherm, Eq. (16-13);
- BET isotherm, Eq. (16-14);
- Freundlich isotherm, Eq. (16-15);
- Toth isotherm, Eq. (16-16);
- Sips isotherm / loading ratio correlation, Eq. (16-18);
- Polanyi adsorption potential, Eq. (16-21);
- Dubinin-Radushkevich, Eq. (16-22), and Dubinin-Astakhov, Eq. (16-23).

Thermodynamics requires every isotherm to approach the linear Henry's-law
region at small concentration (Perry p. 16-13); `henry_limit` reports the
limiting slope where it exists.
"""
import math

R_GAS = 8314.0  # J/(kmol K)


def langmuir(c, n_s, K_a):
    """Langmuir isotherm, Eq. (16-13): n = n_s K c/(1 + K c)."""
    _check(c)
    return n_s * K_a * c / (1.0 + K_a * c)


def langmuir_henry_limit(n_s, K_a):
    """Henry's-law slope dn/dc -> n_s K as c -> 0 (Perry p. 16-13)."""
    return n_s * K_a


def bet(p, P_s, n_s, K_a):
    """BET isotherm, Eq. (16-14):
    n = n_s K p / ([1 + K p - p/P_s][1 - p/P_s]).
    p: adsorbate pressure; P_s: vapor pressure at T."""
    _check(p)
    if p >= P_s:
        raise ValueError("p must be below the vapor pressure "
                         "(condensation regime, Perry p. 16-13).")
    return (n_s * K_a * p
            / ((1.0 + K_a * p - p / P_s) * (1.0 - p / P_s)))


def freundlich(c, K_a, m):
    """Freundlich isotherm, Eq. (16-15): n = K c^m, m positive, generally
    not an integer. Perry notes it lacks the linear Henry's-law limit."""
    _check(c)
    if m <= 0:
        raise ValueError("Freundlich exponent m must be positive.")
    return K_a * c**m


def toth(p, n_s, K_t, m):
    """Toth isotherm, Eq. (16-16):
    n = n_s p / [(1/K) + p^m]^(1/m). Linear in the Henry region and
    reduces to Langmuir for m = 1 (Perry p. 16-13)."""
    _check(p)
    if m <= 0 or K_t <= 0:
        raise ValueError("m and K must be positive.")
    return n_s * p / (1.0 / K_t + p**m) ** (1.0 / m)


def sips(p, n_s, K_a, m):
    """Sips isotherm / loading ratio correlation, Eq. (16-18):
    n = n_s (K p)^m / [1 + (K p)^m]."""
    _check(p)
    if m <= 0:
        raise ValueError("Sips exponent m must be positive.")
    x = (K_a * p) ** m
    return n_s * x / (1.0 + x)


def polanyi_potential(p, P_s, T):
    """Polanyi adsorption potential, Eq. (16-21):
    epsilon = R T ln(P_s/p) [J/kmol], Perry p. 16-13."""
    if p <= 0 or p >= P_s:
        raise ValueError("p must lie in (0, P_s).")
    return R_GAS * T * math.log(P_s / p)


def dubinin_radushkevich(epsilon, W_0, k, beta=1.0):
    """Dubinin-Radushkevich equation, Eq. (16-22):
    W/W_0 = exp[-k (epsilon/beta)^2]. Returns adsorbed volume W [m3/kg]."""
    if k < 0:
        raise ValueError("k must be non-negative.")
    return W_0 * math.exp(-k * (epsilon / beta) ** 2)


def dubinin_astakhov(epsilon, W_0, k, n, beta=1.0):
    """Dubinin-Astakhov equation, Eq. (16-23):
    W/W_0 = exp[-k (epsilon/beta)^n]."""
    if k < 0 or n <= 0:
        raise ValueError("k non-negative, n positive.")
    return W_0 * math.exp(-k * (epsilon / beta) ** n)


def _check(c):
    if c < 0:
        raise ValueError("Concentration/pressure must be non-negative.")
