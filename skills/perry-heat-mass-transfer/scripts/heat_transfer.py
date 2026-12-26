"""Heat-transfer fundamentals: conduction, convection, and the j-factor
analogy.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 5
"Heat and Mass Transfer" (J. G. Knudsen et al.), pp. 5-8 to 5-22.

GENERIC SKILL: serves heat exchangers, dryers, evaporators, reactors and
any thermal calculation; it is not tied to one unit operation.
"""

import math


def series_resistance(k, a, x):
    """Thermal resistance R = x/(k A), Perry Eq. (5-12), p. 5-10.

    For n resistances in series, R_T = sum R_i (Eq. 5-16) and
    q = sum(delta t)/R_T (Eq. 5-15).
    """
    return x / (k * a)


def series_heat_flow(dt_total, resistances):
    """Heat flow through series resistances, Perry Eq. (5-15), p. 5-10."""
    rt = sum(resistances)
    if rt <= 0:
        raise ValueError("total resistance must be positive")
    return dt_total / rt


def parallel_heat_flow(dt, conductances):
    """Heat flow through parallel conductances, Perry Eq. (5-17c), p. 5-10:
    q = sum(C_i) * delta t."""
    return sum(conductances) * dt


def plane_wall_generation_qmax(t_max, t_coolant, h, k, x_fuel, x_clad):
    """Maximum heat generation in a plate fuel element with cladding.

    Perry Sec. 5, Example 1, pp. 5-10 to 5-11. Integrating Eq. (5-4a) for
    the fuel (parabolic profile, dt/dx = 0 at the midplane) and the
    cladding (linear profile), with continuity of temperature and flux at
    the interface and a convective boundary at the coolant.

    The three boundary conditions (Perry's own, p. 5-10):
      fuel:   t_f(x) = t_max - q' x^2/(2k),  x = 0 at the midplane
      interface x1: t_f = t_c and flux continuity -> c1 = -q' x1/k
      coolant x2:   t_c(x2) - t_coolant = q' x1/h
    Elimination gives
      q' = (t_max - t_coolant) / [ (x1/k)(x2 - x1/2) + x1/h ]

    Perry's printed example: fuel half-thickness x1 = 1.6e-3 m, cladding
    0.6e-3 m (x2 = 2.2e-3 m), k = 21 J/(m s K) both materials,
    h = 42600 J/(m2 s K), t_max = 570 C, coolant 200 C ->
    q' = 2.53e9 J/(m3 s), c2 = 724 C. NOTE on c1: the handbook prints
    c1 = -(1.92)(10^9), but its own arithmetic gives c1 = -q'x1/k =
    -1.93e5 K/m (and the printed c2 = 724 is only consistent with the
    10^5 exponent); the scan exponent is flagged and the arithmetic
    value is the authority here.

    Args:
        t_max: maximum (midplane) fuel temperature, C.
        t_coolant: coolant bulk temperature, C.
        h: coolant heat-transfer coefficient, J/(m2 s K).
        k: thermal conductivity (fuel and cladding), J/(m s K).
        x_fuel: fuel half-thickness (midplane to interface), m.
        x_clad: cladding thickness, m.

    Returns:
        dict with 'qmax' (J/(m3 s)), 'c1', 'c2' (cladding profile
        t_c = c1 x + c2).
    """
    x1 = x_fuel
    x2 = x_fuel + x_clad
    denom = (x1 / k) * (x2 - x1 / 2.0) + x1 / h
    qmax = (t_max - t_coolant) / denom
    c1 = -qmax * x1 / k
    c2 = t_max + qmax * x1 ** 2 / (2.0 * k)
    return {"qmax": qmax, "c1": c1, "c2": c2}


# ------------------------------------------------------------------ convection

def nusselt_equation(a, m, gr, pr):
    """Nusselt equation for natural convection, Perry Eq. (5-32), p. 5-13:
        N_Nu = a (N_Gr N_Pr)^m
    with a, m from Table 5-1 (digitized below). Fluid properties at
    tj = (tc + t')/2 (Perry).
    """
    return a * (gr * pr) ** m


# Table 5-1, Perry p. 5-13: values of a and m for Eq. (5-32).
# (configuration, Y-range) -> (a, m). As printed; the OCR of some Y
# boundaries is garbled in the scan (10^3 < Y < 10^9 rows), and the
# well-established McAdams ranges are annotated in the keys.
TABLE_5_1 = {
    ("vertical surfaces", "1e3-1e9"): (0.59, 0.25),
    ("vertical surfaces", ">1e9"): (0.13, 0.5),
    ("horizontal cylinder", "1e-3-1"): (1.09, 0.10),
    ("horizontal cylinder", "1-1e9"): (0.53, 0.25),
    ("horizontal cylinder", ">1e9"): (0.13, 0.5),
    ("horizontal flat, facing up", "1e4-1e7"): (0.54, 0.25),
    ("horizontal flat, facing up", ">1e7"): (0.14, 0.5),
    ("horizontal flat, facing down", "1e5-1e7"): (0.27, 0.25),
}


def natural_convection_h(config, gr, pr, k, length):
    """Natural-convection coefficient from Eq. (5-32) with Table 5-1."""
    y = gr * pr
    # pick the row by Y range
    if config not in {c for c, _ in TABLE_5_1}:
        raise ValueError(f"unknown configuration {config!r}")
    candidates = [(rng, a, m) for (c, rng), (a, m) in TABLE_5_1.items()
                   if c == config]
    lo_hi = []
    for rng, a, m in candidates:
        if rng.startswith(">"):
            lo_hi.append((float(rng[1:]), float("inf"), a, m))
        else:
            lo, hi = rng.split("-")
            lo_hi.append((float(lo), float(hi), a, m))
    for lo, hi, a, m in lo_hi:
        if lo <= y <= hi:
            nu = nusselt_equation(a, m, gr, pr)
            return {"nu": nu, "h": nu * k / length, "a": a, "m": m}
    raise ValueError(f"Y = {y:g} outside the printed Table 5-1 ranges")


def colburn_j_h(re):
    """Colburn heat-transfer factor for turbulent tubes, Eq. (5-50c), p. 5-16:
        j_H = N_St N_Pr^(2/3) = 0.023 N_Re^-0.2   (Re > 10,000)
    """
    return 0.023 * re ** -0.2


def dittus_boelter_nu(re, pr, heating=True):
    """Dittus-Boelter equation, Perry Eqs. (5-50a)/(5-50b), p. 5-16.

        heating:  N_Nu = 0.0243 Re^0.8 Pr^0.4 (mu/mu_w)^0.14
        cooling:  N_Nu = 0.0265 Re^0.8 Pr^0.3 (mu/mu_w)^0.14
    Valid for N_Re > 10,000, 0.7 < N_Pr < 170, properties at bulk
    temperature (Perry). The viscosity ratio defaults to 1.
    """
    if re <= 10000:
        raise ValueError("Dittus-Boelter requires Re > 10,000 (Perry)")
    if not 0.7 <= pr <= 170:
        raise ValueError("Dittus-Boelter requires 0.7 < Pr < 170 (Perry)")
    c = 0.0243 if heating else 0.0265
    pw = 0.4 if heating else 0.3
    return c * re ** 0.8 * pr ** pw


def gnielinski_nu(re, pr, d_over_l=0.0):
    """Gnielinski equation, Perry Eq. (5-51a), p. 5-17.

        N_Nu = (f/2)(Re - 1000) Pr / [1 + 12.7 (f/2)^0.5 (Pr^0.5 - 1)]
               x (1 + (D/L)^2.75)
    with the Filonenko friction factor, Eq. (5-51b):
        f = 0.25 (1.82 log10 Re - 1.64)^-2
    Valid for 0 < D/L < 1, 0.6 < Pr < 2000, 2300 < Re < 1e4 (transition).
    """
    if not 2300 < re < 1e4:
        raise ValueError("Gnielinski range is 2300 < Re < 1e4 (Perry)")
    f = 0.25 * (1.82 * math.log10(re) - 1.64) ** -2
    return ((f / 2.0) * (re - 1000.0) * pr
            / (1.0 + 12.7 * (f / 2.0) ** 0.5 * (pr ** 0.5 - 1.0))
            * (1.0 + d_over_l ** 2.75))


def annulus_lambda_m(r1, r2):
    """Max-velocity position function of an annulus, Perry Eq. (5-62), p. 5-17.

    lambda_m = (r2^2 - r1^2) / (2 ln(r2/r1))

    IMPORTANT: Perry's lambda_m has units of m^2 - it is the SQUARE of the
    max-velocity radius (lambda = sqrt(lambda_m) lies between r1 and r2).
    Perry's Example 2 arithmetic (lambda_m = 4.621e-4 for r1 = 0.0127,
    r2 = 0.03175 m) confirms this form (the printed equation is garbled
    in the scan; the example numbers are the authority).
    """
    return (r2 ** 2 - r1 ** 2) / (2.0 * math.log(r2 / r1))


def annulus_reynolds(r_max_pos_sq, r2, v, nu_kinematic):
    """Annulus outer-portion Reynolds number of Example 2, p. 5-18:
        Re2 = 2 (r2^2 - lambda_m) V rho / (r2 mu)
    with lambda_m the squared max-velocity position (m^2, see
    annulus_lambda_m) and mu/rho the kinematic viscosity.
    """
    return 2.0 * (r2 ** 2 - r_max_pos_sq) * v / (r2 * nu_kinematic)


def annulus_j_factors(f2, lam, r1, r2):
    """Colburn j factors for both annulus walls, Perry Eqs. (5-61a/b)
    and (5-63), p. 5-18, with lambda_m the squared max-velocity position:
        j_H2 = f2/2 (outer wall)
        f1 = f2 r2 (lambda_m - r1^2) / (r1 (r2^2 - lambda_m))   (Eq. 5-63)
        j_H1 = f1/2 (inner wall)
    Validated on Perry Example 2: f2 = 0.0055 -> j_H2 = 0.00275,
    f1 = 0.00754 -> j_H1 = 0.00377 ("the heat-transfer coefficient on the
    inner tube is about 40 percent greater than on the outer tube").
    """
    j_h2 = f2 / 2.0
    f1 = f2 * r2 * (lam - r1 ** 2) / (r1 * (r2 ** 2 - lam))
    return {"j_h2": j_h2, "f1": f1, "j_h1": f1 / 2.0}


def dimensional_gas_h(velocity, d, medium="air"):
    """Simplified dimensional equations for turbulent tube flow, p. 5-17.

        air (Eq. 5-54):  h = 3.52 V^0.8 / D^0.2            (SI)
        water (Eq. 5-55a): h = 1057 (1.352 + 0.02 t) V^0.8 / D^0.2 (SI, t in C)
        organic liquids (Eq. 5-56): h = 423 V^0.8 / D^0.2  (SI)
    """
    if medium == "air":
        return 3.52 * velocity ** 0.8 / d ** 0.2
    if medium == "organic":
        return 423.0 * velocity ** 0.8 / d ** 0.2
    raise ValueError("medium must be 'air' or 'organic' (water needs t; "
                     "use dimensional_water_h)")


def dimensional_water_h(velocity, d, t_c):
    """Water dimensional equation, Perry Eq. (5-55a), p. 5-17 (SI, 5-104 C)."""
    return 1057.0 * (1.352 + 0.02 * t_c) * velocity ** 0.8 / d ** 0.2
