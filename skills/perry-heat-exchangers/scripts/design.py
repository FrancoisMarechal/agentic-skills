"""Sizing workflow for single-phase shell-and-tube exchangers.

Implements the design procedure of Perry's Chemical Engineers' Handbook,
7th ed., Sec. 11, "Approach to Heat-Exchanger Design", p. 11-4
(the 8 design steps 1-8), using the modules of this skill:

1. specify process conditions      -> user input
2. physical properties             -> user input
3. exchanger type                 -> user choice (TEMA types, Perry pp. 11-33..11-36)
4. preliminary size estimate      -> typical U (Table 11-3, p. 11-25)
5. first design                   -> geometry from shell_geometry
6. rating                         -> shell_side + tube_side + overall_u
7. resize                         -> iterate on the results
8. final design at lowest cost    -> AGIR report

`sizing_estimate` performs steps 1-4 analytically (no iteration);
`rate` performs a full rating of a specified geometry (steps 5-6).
"""
import math

import mtd
import overall_u
import shell_geometry as geom
import shell_side
import tube_side


def sizing_estimate(W_hot, cp_hot, T_hot_in, T_hot_out,
                    W_cold=None, cp_cold=None, T_cold_in=None, T_cold_out=None,
                    U=None, typical_shell_fluid=None, typical_tube_fluid=None,
                    margin=0.0, ft_min=0.75):
    """Preliminary sizing: duty Q, MTD, and required area (Perry steps 1-4, p. 11-4).

    Either give U directly or a typical-U pair (Perry Table 11-3, p. 11-25)
    via typical_shell_fluid / typical_tube_fluid keywords.
    The duty may also be fixed by specifying both cold-stream ends.
    Returns Q, LMTD, F_T (1-2 exchanger), MTD, area and the typical-U basis.
    """
    if not (W_cold and cp_cold and T_cold_in is not None):
        raise ValueError("Cold stream must be fully specified.")
    Q = W_hot * cp_hot * (T_hot_in - T_hot_out)
    if Q <= 0:
        raise ValueError("Hot stream must be cooled (T_hot_in > T_hot_out).")
    if T_cold_out is None:
        T_cold_out = T_cold_in + Q / (W_cold * cp_cold)
    else:
        Q_check = W_cold * cp_cold * (T_cold_out - T_cold_in)
        if not math.isclose(Q, Q_check, rel_tol=0.02):
            raise ValueError("Hot and cold duties differ by more than 2%: "
                             "check the energy balance (Perry step 1).")
    m = mtd.mtd_1_shell_pass(T_hot_in, T_hot_out, T_cold_in, T_cold_out,
                             ft_min=ft_min)
    basis = None
    if U is None:
        if typical_shell_fluid is None or typical_tube_fluid is None:
            raise ValueError("Give U or a typical-U fluid pair (Perry Table 11-3).")
        hits = overall_u.lookup_typical_U(typical_shell_fluid, typical_tube_fluid)
        u_min = min(h["U_min_W_m2K"] for h in hits)
        u_max = max(h["U_max_W_m2K"] for h in hits)
        basis = {"matches": hits, "U_min": u_min, "U_max": u_max,
                 "note": "Perry Table 11-3, p. 11-25: preliminary estimates only."}
        U = math.sqrt(u_min * u_max)
    A = overall_u.area_required(Q, U, m["MTD"], margin=margin)
    return {
        "Q_W": Q,
        "T_cold_out": T_cold_out,
        "LMTD_K": m["lmtd_counter"],
        "F_T": m["F_T"],
        "F_T_acceptable": m["acceptable"],
        "MTD_K": m["MTD"],
        "U_W_m2K": U,
        "U_basis": basis,
        "A_m2": A,
        "oversurface_margin": margin,
    }


def rate(geometry, props_hot, props_cold, hot_on="shell", n_passes=2,
         J_factors=None, R_factors=None, f_ideal=None, mu_w_hot=None,
         mu_w_cold=None, k_wall=50.0, wall=None):
    """Rate a fully specified exchanger (Perry steps 5-6, pp. 11-4..11-10).

    geometry: dict with keys
        d_out, d_in [m]; pitch_prime, layout; N_t; L [m];
        D_s, D_otl, l_c [m]; l_b [m], l_be [m]
    props_*: dicts with keys W [kg/s], rho, mu, c_p, k (SI, at bulk temperature).
    hot_on: 'shell' or 'tube'.
    Returns h_s, h_i, U, MTD, area available, duty capability, pressure drops.
    """
    g = geometry
    p_p, p_n = geom.tube_pitches(g["pitch_prime"], g["layout"], g["d_out"])
    N_c = geom.rows_crossed(g["D_s"], g["l_c"], p_p)
    F_c = geom.fraction_tubes_crossflow(g["D_s"], g["l_c"], g["D_otl"])
    N_cw = geom.rows_in_window(g["l_c"], p_p)
    S_m = geom.crossflow_area(g["D_s"], g["D_otl"], g["l_b"],
                              g["pitch_prime"], p_n, g["d_out"], g["layout"])
    S_w, _, _ = geom.window_area(g["D_s"], g["l_c"], g["N_t"], F_c, g["d_out"])
    N_b = geom.n_baffles(g["L"], g["l_b"], g.get("l_be"))

    sh = props_hot if hot_on == "shell" else props_cold
    tu = props_cold if hot_on == "shell" else props_hot
    mu_w_s = (mu_w_hot if hot_on == "shell" else mu_w_cold) or sh["mu"]

    Re_s = shell_side.shell_reynolds(sh["W"], g["d_out"], S_m, sh["mu"])
    hs = shell_side.shell_film_coefficient(
        sh["W"], S_m, sh["c_p"], sh["k"], sh["mu"], mu_w_s, Re_s,
        g["pitch_prime"], g["d_out"],
        **(J_factors or {}))
    n_t_pass = g["N_t"] / n_passes
    v_i, _ = tube_side.tube_velocity(tu["W"], tu["rho"], g["d_in"],
                                     max(1, int(n_t_pass)))
    ht = tube_side.tube_film_coefficient(tu["rho"], v_i, g["d_in"], tu["mu"],
                                         tu["c_p"], tu["k"])
    U = overall_u.overall_u(hs["h_s"], ht["h_i"], k_wall=k_wall,
                            d_out=g["d_out"], d_in=g["d_in"], wall=wall)
    A_avail = math.pi * g["d_out"] * g["L"] * g["N_t"]
    dPs = shell_side.shell_pressure_drop(
        sh["W"], sh["rho"], sh["mu"], mu_w_s, N_b, N_c, N_cw, S_m, S_w,
        Re_s, g["pitch_prime"], g["d_out"], g["l_c"],
        f_ideal=f_ideal, **(R_factors or {}))
    dPt = tube_side.tube_pressure_drop(tu["rho"], v_i, g["d_in"], g["L"],
                                       tu["mu"], n_passes=n_passes)
    return {
        "U_W_m2K": U,
        "h_s_W_m2K": hs["h_s"], "h_i_W_m2K": ht["h_i"],
        "Re_shell": Re_s, "Re_tube": ht["Re"], "v_tube_m_s": v_i,
        "A_available_m2": A_avail,
        "dP_shell_Pa": dPs["dP_shell_Pa"],
        "dP_tube_Pa": dPt["dP_tube_Pa"],
        "shell_h_basis": hs["basis"],
        "dP_basis": dPs["basis"],
        "geometry_derived": {"N_c": N_c, "F_c": F_c, "N_cw": N_cw,
                             "S_m_m2": S_m, "S_w_m2": S_w, "N_b": N_b},
    }
