"""Centrifugation: G-level, Stokes settling under centrifugal field, transient theory.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 18
(Centrifuges, ed. W. Leung), pp. 18-106 to 18-112:
- centripetal/centrifugal acceleration and the G-level,
  Eqs. (18-78)/(18-79): G/g = Omega^2 r/g = 0.000559 Omega_rpm^2 D[m],
  with the stated machine ranges (100g baskets to 15,000g disks), p. 18-107;
- Ekman layer thickness, Eq. (18-81): delta = sqrt((mu/rho)/Omega)
  (Perry's own anchor: water at 3000 rpm gives 0.05 mm), and the Ekman
  and Rossby numbers, Eqs. (18-82)/(18-83), p. 18-107;
- Stokes terminal velocity under centrifugal gravity, Eq. (18-100),
  p. 18-110;
- cake yield stress from the spin-tube rod penetration, Eq. (18-101),
  p. 18-111;
- transient centrifugation theory, pp. 18-111/18-112:
  liquid-slurry interface, Eq. (18-102): r_s/r_L = sqrt(phi_ss/phi_s);
  cake-slurry interface, Eq. (18-105):
  r_c/r_b = sqrt((eps_c - phi_ss)/(eps_c - phi_s));
  completion of sedimentation, Eqs. (18-106)/(18-107) - validated
  against Perry's worked example (calcium carbonate, table p. 18-112).

SI units: radii [m], Omega [rad/s] unless rpm stated, viscosities
[Pa s], densities [kg/m3], velocities [m/s], time [s].
"""
import math

G_EARTH = 9.81


def g_level(Omega, r):
    """Centrifugal acceleration as a multiple of g, Eq. (18-78):
    G/g = Omega^2 r/g, Omega in rad/s."""
    if min(Omega, r) <= 0:
        raise ValueError("Omega and r must be positive.")
    return Omega**2 * r / G_EARTH


def g_level_from_rpm(rpm, D):
    """G/g from rotational speed in rpm and bowl diameter D [m],
    Eq. (18-79): G/g = 0.000559 Omega^2 D."""
    if min(rpm, D) <= 0:
        raise ValueError("Speed and diameter must be positive.")
    return 0.000559 * rpm**2 * D


def stokes_velocity_centrifugal(Omega, r, rho_s, rho_L, d, mu):
    """Stokes terminal velocity in a centrifugal field, Eq. (18-100):
    V_t = (1/18 mu) Omega^2 r (rho_s - rho_L) d^2."""
    if rho_s <= rho_L:
        raise ValueError("Particle must be denser than the liquid "
                         "for sedimenting-centrifuge separation.")
    if min(Omega, r, d, mu) <= 0:
        raise ValueError("Omega, r, d and mu must be positive.")
    return Omega**2 * r * (rho_s - rho_L) * d**2 / (18.0 * mu)


def ekman_layer(kinematic_viscosity, Omega):
    """Ekman layer thickness, Eq. (18-81):
    delta = sqrt((mu/rho)/Omega) [m]. Perry's anchor (p. 18-107):
    water (1e-6 m2/s) at 3000 rpm gives 0.05 mm."""
    if min(kinematic_viscosity, Omega) <= 0:
        raise ValueError("Kinematic viscosity and Omega must be positive.")
    return math.sqrt(kinematic_viscosity / Omega)


def ekman_number(kinematic_viscosity, Omega, L):
    """Ekman number, Eq. (18-82): Ek = (mu/rho)/(Omega L^2) - the scale
    of the viscous effect vs the bulk flow (typically <= 1e-6)."""
    if min(kinematic_viscosity, Omega, L) <= 0:
        raise ValueError("All arguments must be positive.")
    return kinematic_viscosity / (Omega * L**2)


def rossby_number(u, Omega, L):
    """Rossby number, Eq. (18-83): Ro = u/(Omega L) - the scale of
    fluid inertia (typically O(1))."""
    if min(u, Omega, L) <= 0:
        raise ValueError("All arguments must be positive.")
    return u / (Omega * L)


def cake_yield_stress(rho_rod, L_rod, h_pen, rho_L, r_rod):
    """Cake yield stress from the rod-penetration spin-tube test,
    Eq. (18-101):
    tau_y = 0.5 (rho_rod L/h - rho_L) g r_rod  [Pa].
    rho_rod: rod density; L_rod: rod length; h_pen: penetration into
    the cake; rho_L: liquid density; r_rod: rod radius."""
    if min(rho_rod, L_rod, h_pen, r_rod) <= 0 or rho_L < 0:
        raise ValueError("Rod and penetration quantities must be "
                         "positive; liquid density non-negative.")
    return 0.5 * (rho_rod * L_rod / h_pen - rho_L) * G_EARTH * r_rod


# ---- transient centrifugation, pp. 18-111/18-112 ----------------------
def slurry_liquid_interface(r_L, phi_ss, phi_s):
    """Liquid-slurry interface radius, Eq. (18-102):
    r_s/r_L = sqrt(phi_ss/phi_s). Validated on Perry's example table
    (p. 18-112): phi_s = 0.1196 -> r_s = 0.053 m."""
    if min(phi_ss, phi_s) <= 0:
        raise ValueError("Solids concentrations must be positive.")
    if phi_s > phi_ss:
        raise ValueError("Slurry layer dilutes with time: phi_s <= "
                         "phi_ss (Eq. 18-103 behavior).")
    return r_L * math.sqrt(phi_ss / phi_s)


def cake_slurry_interface(r_b, eps_c, phi_ss, phi_s):
    """Cake-slurry interface radius, Eq. (18-105):
    r_c/r_b = sqrt((eps_c - phi_ss)/(eps_c - phi_s)). Validated on
    Perry's example: phi_s = 0.0754 -> r_c = 0.095 m."""
    if min(r_b, eps_c, phi_ss) <= 0 or phi_s <= 0:
        raise ValueError("Concentrations and radius must be positive.")
    if phi_s >= eps_c:
        raise ValueError("phi_s must stay below the cake concentration.")
    return r_b * math.sqrt((eps_c - phi_ss) / (eps_c - phi_s))


def completion_concentration(phi_ss, eps_c, r_b, r_L):
    """Slurry concentration at completion of sedimentation, Eq. (18-106):
    1/phi_s* = 1/eps_c + (r_b/r_L)^2 (1/phi_ss - 1/eps_c).
    Validated: Perry's example gives phi_s* = 0.04."""
    if min(phi_ss, eps_c, r_b, r_L) <= 0:
        raise ValueError("All arguments must be positive.")
    return 1.0 / (1.0 / eps_c + (r_b / r_L) ** 2
                  * (1.0 / phi_ss - 1.0 / eps_c))


def completion_time(phi_max, phi_ss, phi_s_star, r_b, G_over_g, V_gs):
    """Time to complete the batch sedimentation, Eq. (18-107):
    t* = 0.5 (g r_b/(G V_gs)) ln[(phi_max - phi_s*)/(phi_max - phi_ss)].
    Since G = (G/g) g, the g cancels: t* = 0.5 r_b/((G/g) V_gs) x ln.
    Validated: Perry's example gives t* = 7.65 s (printed 7.6) with
    V_gs = 1.31e-6 m/s, G/g = 2667, r_b = 0.1016 m."""
    if min(phi_max, phi_ss, phi_s_star, r_b, G_over_g, V_gs) <= 0:
        raise ValueError("All arguments must be positive.")
    if phi_max <= phi_ss:
        raise ValueError("phi_max is the maximum (zero-flux) solids "
                         "concentration: it must exceed phi_ss.")
    if phi_s_star >= phi_max:
        raise ValueError("Completion concentration must lie below "
                         "phi_max.")
    return 0.5 * (r_b / (G_over_g * V_gs)) * math.log(
        (phi_max - phi_s_star) / (phi_max - phi_ss))
