"""Fixed-bed adsorber design: capacity, stoichiometric time, LDF kinetics.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 16:
- dimensionless bed analysis: throughput parameter tau = eps v t / L
  (empty bed volumes of feed, Eq. 16-120), partition ratio
  Lambda = rho_b n*/c*, Eq. (16-125), and the stoichiometric capacity
  "exactly equal to Lambda empty bed volumes of feed ... plus a
  fraction of a bed volume to fill the voids", p. 16-30;
- linear driving force (LDF) approximation, p. 16-22 (Glueckauf 1955),
  with combined intraparticle resistances, Eq. (16-84):
  k_a = 15 psi_s D_s/r_p^2 + 15(1-eps) psi_s eps_p D_p/(Lambda r_p^2);
- practical aspects (aging, MTZ uncertainty, scale-up judgment), p. 16-7.

SI units: u superficial velocity [m/s], L bed length [m], rho_b bulk
density [kg/m3], n* equilibrium loading [kg/kg], c* feed concentration
[kg/m3], k_a [1/s].
"""
import math


def partition_ratio(rho_b, n_star, c_star):
    """Lambda = rho_b n*/c*, Eq. (16-125), p. 16-30: volumetric bed
    capacity divided by the feed concentration (dimensionless)."""
    if min(rho_b, c_star) <= 0 or n_star < 0:
        raise ValueError("rho_b and c* positive; n* non-negative.")
    return rho_b * n_star / c_star


def stoichiometric_bed_volumes(Lambda, eps_b):
    """Stoichiometric capacity in empty bed volumes of feed:
    Lambda + eps_b (Perry p. 16-30). eps_b: interparticle bed porosity."""
    return Lambda + eps_b


def stoichiometric_time(L, u, Lambda, eps_b):
    """Stoichiometric (breakthrough-capacity) time [s]:
    t_st = (Lambda + eps_b) L/u, with u the superficial velocity
    (Perry p. 16-30: tau = u t/L empty bed volumes)."""
    if L <= 0 or u <= 0:
        raise ValueError("Bed length and superficial velocity must be "
                         "positive.")
    return stoichiometric_bed_volumes(Lambda, eps_b) * L / u


def ldf_rate_coefficient(r_p, D_s=None, D_p=None, eps=0.4, eps_p=0.5,
                         Lambda=100.0, psi_s=1.0):
    """Combined-intraparticle LDF rate coefficient k_a [1/s], Eq. (16-84),
    p. 16-22 (psi corrections of Perry Table 16-12 default to 1; supply
    them from the table for constant-separation-factor systems):

    k_a = 15 psi_s D_s/r_p^2 + 15(1-eps) psi_s eps_p D_p/(Lambda r_p^2)

    D_s: solid diffusivity [m2/s]; D_p: pore diffusivity [m2/s]; give one
    or both. Lambda = partition ratio."""
    if r_p <= 0:
        raise ValueError("Particle radius must be positive.")
    if D_s is None and D_p is None:
        raise ValueError("Give a solid and/or pore diffusivity.")
    if Lambda <= 0:
        raise ValueError("Lambda must be positive.")
    k = 0.0
    if D_s is not None:
        k += 15.0 * psi_s * D_s / r_p**2
    if D_p is not None:
        k += 15.0 * (1.0 - eps) * psi_s * eps_p * D_p / (Lambda * r_p**2)
    return k


def bed_transfer_units(L, u, k_a, Lambda):
    """Dimensionless number of transfer units of the bed:
    NT = k_a Lambda L/u. Larger NT means a sharper (deeper-bed)
    breakthrough front; NT >> 1 is the constant-pattern regime of Perry's
    fixed-bed transition analysis (pp. 16-30/16-7). Perry p. 16-7 warns
    that MTZ lengths cannot be reliably transferred between systems; NT
    is the scale-free quantity, use it for sharpness assessment only."""
    if min(L, u, k_a, Lambda) <= 0:
        raise ValueError("L, u, k_a and Lambda must be positive.")
    return k_a * Lambda * L / u
