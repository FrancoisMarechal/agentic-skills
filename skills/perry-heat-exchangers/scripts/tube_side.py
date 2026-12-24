"""Tube-side film coefficient and pressure drop.

Film-coefficient correlations as cross-referenced by Perry's Handbook 7th
ed., Sec. 11 p. 11-5 ("Thermal Design for Single-Phase Heat Transfer" refers
to Sec. 5 and Sec. 6 for the base correlations and friction data):

- Dittus-Boelter: Perry Sec. 5, turbulent flow in circular tubes,
  Nu = 0.023 Re^0.8 Pr^n (n = 0.4 heating, 0.3 cooling), Re > 10^4.
- Sieder-Tate: Perry Sec. 5, turbulent, viscosity-ratio correction,
  Nu = 0.027 Re^0.8 Pr^(1/3) (mu_b/mu_w)^0.14.
- Laminar (Graetz/Sieder-Tate): Nu = 1.86 (Re Pr D/L)^(1/3) (mu_b/mu_w)^0.14,
  for developing flow with entrance effects, valid Re < 2100 approx. Perry
  p. 11-5 warns that in laminar flow natural convection can raise the pure
  Graetz prediction by a factor 3-4 for fully developed flows.
- Pressure drop: straight-tube friction (Sec. 6) plus 2.5 velocity heads
  per tube pass for the return losses (standard design practice).

SI units: h [W/m2-K], dP [Pa], velocity [m/s], viscosity [Pa-s].
"""
import math


def tube_reynolds(rho, v, d_i, mu):
    """Tube-side Reynolds number Re = rho v d_i / mu."""
    return rho * v * d_i / mu


def tube_film_coefficient(rho, v, d_i, mu, c_p, k, mu_w=None, L=None,
                          mode="sieder_tate", heating=True):
    """Tube-side film coefficient h_i [W/m2-K].

    mode='dittus_boelter': Nu = 0.023 Re^0.8 Pr^n (Perry Sec. 5).
    mode='sieder_tate' (default): Nu = 0.027 Re^0.8 Pr^(1/3) (mu_b/mu_w)^0.14.
    mode='laminar': Nu = 1.86 (Re Pr d_i/L)^(1/3) (mu_b/mu_w)^0.14 (requires L;
    Perry p. 11-5 warns natural convection may multiply this by 3-4).
    """
    Re = tube_reynolds(rho, v, d_i, mu)
    Pr = c_p * mu / k
    if mode == "dittus_boelter":
        if Re < 1e4:
            raise ValueError("Dittus-Boelter valid for Re > 10^4 (Perry Sec. 5).")
        n = 0.4 if heating else 0.3
        Nu = 0.023 * Re**0.8 * Pr**n
    elif mode == "sieder_tate":
        if Re < 1e4:
            raise ValueError("Sieder-Tate turbulent form valid for Re > 10^4 "
                             "(Perry Sec. 5); use mode='laminar' for Re < 2100.")
        corr = (mu / mu_w) ** 0.14 if mu_w else 1.0
        Nu = 0.027 * Re**0.8 * Pr ** (1.0 / 3.0) * corr
    elif mode == "laminar":
        if Re >= 2100:
            raise ValueError("Laminar correlation is for Re < 2100 (Perry Sec. 5).")
        if L is None:
            raise ValueError("Laminar mode requires tube length L.")
        corr = (mu / mu_w) ** 0.14 if mu_w else 1.0
        Nu = 1.86 * (Re * Pr * d_i / L) ** (1.0 / 3.0) * corr
    else:
        raise ValueError("mode must be 'dittus_boelter', 'sieder_tate' or 'laminar'.")
    return {"h_i": Nu * k / d_i, "Re": Re, "Pr": Pr, "Nu": Nu, "mode": mode}


def tube_velocity(W, rho, d_i, N_tubes_per_pass):
    """Tube-side velocity [m/s] from mass flow W [kg/s] and pass tube count."""
    a_flow = math.pi / 4.0 * d_i**2 * N_tubes_per_pass
    return W / (rho * a_flow), a_flow


def tube_pressure_drop(rho, v, d_i, L_per_pass, mu, eps=4.5e-5,
                       n_passes=1, extra_velocity_heads=2.5,
                       f=None):
    """Tube-side pressure drop [Pa], straight friction + return losses.

    Friction factor per Perry Sec. 6; default f from the fully turbulent
    Blasius-type approximation f = 0.0014 + 0.125 Re^-0.32 (Moody, smooth tube).
    Return losses: 2.5 velocity heads per pass (standard practice).
    eps (roughness) is accepted for future Churchill-type evaluation.
    """
    Re = rho * v * d_i / mu
    if f is None:
        if Re < 1e4:
            raise ValueError("Default friction factor is turbulent; supply f "
                             "from Perry Sec. 6 for Re < 10^4.")
        f = 0.0014 + 0.125 * Re ** -0.32
    dP_straight = n_passes * f * L_per_pass / d_i * rho * v**2 / 2.0
    dP_returns = n_passes * extra_velocity_heads * rho * v**2 / 2.0
    return {"dP_tube_Pa": dP_straight + dP_returns,
            "dP_straight_Pa": dP_straight,
            "dP_returns_Pa": dP_returns,
            "Re": Re, "f": f}
