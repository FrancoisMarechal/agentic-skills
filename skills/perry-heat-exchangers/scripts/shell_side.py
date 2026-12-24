"""Shell-side film coefficient and pressure drop (Delaware method).

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 11,
"Baffled Shell-and-Tube Exchangers", pp. 11-7 to 11-10, Eqs. (11-20) to
(11-25), with correction factors J_c, J_l, J_b, J_r from Figs. 11-9 to 11-14
and friction factors from Fig. 11-15.

STATUS (beta): the correction-factor charts are published as figures in
Perry and are NOT digitized here. The module accepts user-supplied J and R
factors (read from the charts or from vendor data). When they are not
supplied, it falls back to documented conservative default values typical of
a well-built exchanger (Delaware study, Univ. Del. Eng. Exp. Sta. Bull. 5,
1963): J_c = 1.0, J_l = 0.8, J_b = 0.9, J_r = 1.0 (turbulent), R_l = 0.6,
R_b = 0.6 for pressure drop. Results carry a `basis: "default_factors"`
flag and should be treated as +/- 20-40% estimates (Perry p. 11-7 quotes
the Palen-Taborek error analysis of this method).

SI units throughout: h [W/m2-K], pressure [Pa], flows [kg/s], geometry [m].
"""
import math

from shell_geometry import (crossflow_area, fraction_tubes_crossflow,
                            rows_crossed, rows_in_window, tube_pitches)


def shell_reynolds(W, d_out, S_m, mu):
    """Shell-side Reynolds number, Eq. (11-20), p. 11-8: Re_s = d_o W / (mu S_m).

    W: mass flow rate [kg/s]; mu: bulk viscosity [Pa-s]; S_m: cross-flow area [m2].
    """
    return d_out * W / (mu * S_m)


def ideal_bank_j(Re, pitch_prime, d_out):
    """Colburn j factor for an ideal tube bank (used in Eq. 11-21, p. 11-9).

    Perry reads j from Fig. 11-9 (Bergelin/Grimison ideal-tube-bank data).
    The figure is not digitized; this uses a documented turbulent-regime
    power-law fit to the ideal-bank data (approximation, +/-25%):
        j = 0.33 (p'/d_o)^0.3 Re^-0.4,  200 <= Re <= 2e5.
    Flag results accordingly or supply a j read from the chart.
    """
    if not 200.0 <= Re <= 2.0e5:
        raise ValueError("Ideal-bank j approximation valid for 200 <= Re <= 2e5 "
                         "(fit to Perry Fig. 11-9 data); read the chart below this range.")
    return 0.33 * (pitch_prime / d_out) ** 0.3 * Re ** -0.4


def shell_film_coefficient(W, S_m, c_p, k, mu_b, mu_w, Re,
                           pitch_prime, d_out,
                           J_c=None, J_l=None, J_b=None, J_r=None):
    """Shell-side coefficient h_s, Eqs. (11-21), (11-22), p. 11-9.

    h_ideal = j c_p (W/S_m) Pr^(2/3) (mu_b/mu_w)^0.14     Eq. (11-21)
    h_s     = h_ideal * J_c * J_l * J_b * J_r             Eq. (11-22)

    J factors: pass values read from Perry Figs. 11-10 to 11-14 for precision.
    None -> conservative defaults (see module docstring).
    """
    j = ideal_bank_j(Re, pitch_prime, d_out)
    h_ideal = j * c_p * (W / S_m) * (k / (c_p * mu_b)) ** (2.0 / 3.0) * (mu_b / mu_w) ** 0.14
    defaults = {"J_c": 1.0, "J_l": 0.8, "J_b": 0.9, "J_r": 1.0}
    factors = {
        key: (val if val is not None else defaults[key])
        for key, val in (("J_c", J_c), ("J_l", J_l), ("J_b", J_b), ("J_r", J_r))
    }
    basis = "chart_factors" if all(v is not None for v in (J_c, J_l, J_b, J_r)) else "default_factors"
    h_s = h_ideal * factors["J_c"] * factors["J_l"] * factors["J_b"] * factors["J_r"]
    return {"h_s": h_s, "h_ideal": h_ideal, "j": j, "factors": factors, "basis": basis}


def shell_pressure_drop(W, rho, mu_b, mu_w, N_b, N_c, N_cw, S_m, S_w,
                        Re, pitch_prime, d_out, l_c, D_w=None,
                        f_ideal=None, R_l=None, R_b=None):
    """Shell-side pressure drop excluding nozzles, Eqs. (11-23) to (11-25), p. 11-10.

    SI form, with b = 2.0e-3 in Eq. (11-23), b = 5.0e-4 in Eq. (11-24a):
        dP_b = b f W^2 N_c / (rho S_m^2) (mu_w/mu_b)^0.14
        dP_w = b W^2 (2 + 0.6 N_cw) / (S_m S_w rho)          [Re >= 100]
        dP_s = [(N_b-1) dP_b R_l + N_b dP_w] R_b
               + 2 dP_b R_b (1 + N_cw/N_c)                  Eq. (11-25)
    f_ideal: ideal-bank friction factor from Perry Fig. 11-15 (not digitized);
    None -> turbulent approximation f = 0.28 Re^-0.2 (fit, +/-30%).
    R_l, R_b: leakage/bypass pressure-drop correction factors from
    Figs. 11-16/11-17; None -> conservative defaults 0.6 / 0.6.
    """
    if f_ideal is None:
        if not 1e3 <= Re <= 1e6:
            raise ValueError("Friction-factor approximation valid for Re >= 1000; "
                             "read Perry Fig. 11-15 for lower Re (laminar window "
                             "regime uses Eq. 11-24b).")
        f_ideal = 0.28 * Re ** -0.2
    b = 2.0e-3
    dP_b = b * f_ideal * W**2 * N_c / (rho * S_m**2) * (mu_w / mu_b) ** 0.14
    if Re >= 100:
        dP_w = 5.0e-4 * W**2 * (2.0 + 0.6 * N_cw) / (S_m * S_w * rho)
    else:
        if D_w is None:
            raise ValueError("Window equivalent diameter D_w required for Re < 100 "
                             "(Perry Eq. 11-24b, p. 11-10).")
        b1, b2 = 1.681e-5, 9.99e-4
        dP_w = (b1 * mu_b * W / (S_m * S_w * rho) * (N_cw / (pitch_prime - d_out)
                + l_c / D_w**2) + b2 * W**2 / (S_m * S_w * rho))
    R_l = 0.6 if R_l is None else R_l
    R_b = 0.6 if R_b is None else R_b
    dP_s = ((N_b - 1) * dP_b * R_l + N_b * dP_w) * R_b \
        + 2.0 * dP_b * R_b * (1.0 + N_cw / N_c)
    return {
        "dP_shell_Pa": dP_s,
        "dP_cross_section_Pa": dP_b,
        "dP_window_Pa": dP_w,
        "R_l": R_l, "R_b": R_b,
        "basis": "chart_factors" if R_l is not None and R_b is not None else "default_factors",
    }
