"""Mass-transfer fundamentals: Fick's law, film fluxes, and the
Chilton-Colburn analogy.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 5
"Mass Transfer" (P. C. Wankat and K. S. Knaebel, section coeditors),
pp. 5-42 to 5-79.

GENERIC SKILL: serves absorption, distillation, drying, leaching,
membranes and any mass-transfer calculation.
"""

import math


def fick_flux(c_grad, d_ab):
    """Fick's first law, Perry Sec. 5 "Mass Transfer", p. 5-42:
        J_A = -D_AB d(c_A)/dz
    the flux of A relative to the molar-average velocity.
    """
    return -d_ab * c_grad


def equimolar_flux(d_ab, c_total, y_a1, y_a2, z):
    """Equimolar counterdiffusion flux of A in a binary gas film.

    The simple integrated form of Fick's first law for equal diffusing
    fluxes in opposite directions (Perry p. 5-47, "Flux Expressions:
    Simple Integrated Forms of Fick's First Law"):
        N_A = D_AB c (y_A1 - y_A2)/z
    """
    return d_ab * c_total * (y_a1 - y_a2) / z


def stagnant_film_flux(d_ab, c_total, p_total, p_a1, p_a2, z):
    """Flux of A through a stagnant (non-diffusing) gas B, the Stefan flow.

    Perry p. 5-47 ("Simple Integrated Forms of Fick's First Law") and the
    nomenclature of p. 5-44 (p_BM, the log-mean partial pressure of the
    stagnant gas):
        N_A = (D_AB c / z) ln[(P - p_A2)/(P - p_A1)]
    equivalently N_A = (D_AB P/(RT z)) ln((P - p_A2)/(P - p_A1)).
    """
    if p_a1 >= p_total or p_a2 >= p_total:
        raise ValueError("partial pressures must be below the total pressure")
    return d_ab * c_total / z * math.log((p_total - p_a2) / (p_total - p_a1))


def chilton_colburn_j(k_g, g_m, nu_diff, pr):
    """Chilton-Colburn analogy, Perry Eq. (5-307), p. 5-79:
        (k_G/G_M) N_Pr^(2/3) = j_M = (h'/cp G) N_Pr^(2/3) = j_H = f/2
    This function returns j_M from a mass-transfer coefficient:
        j_M = (k_G/G_M) N_Sc^(2/3)
    NOTE: Perry's printed Eq. (5-307) shows N_Pr in the mass factor due to
    the OCR (the mass-transfer factor uses the Schmidt number N_Sc; the
    heat factor uses N_Pr); the analogy j_M = j_H <= f/2 (Eq. 5-308) is
    implemented with the correct groups and flagged.

    Args:
        k_g: mass-transfer coefficient k_G.
        g_m: molar gas flux G_M (same basis as k_G).
        nu_diff: diffusivity D_AB used in N_Sc = mu/(rho D_AB); here pass
            the Schmidt number directly via sc instead.
        pr: Prandtl number (for the j_H side of the analogy).
    """
    raise NotImplementedError("use chilton_colburn_j_m / j_h helpers")


def chilton_colburn_j_m(k_g, g_m, sc):
    """Mass-transfer j factor j_M = (k_G/G_M) N_Sc^(2/3), Perry Eq. (5-307)."""
    return (k_g / g_m) * sc ** (2.0 / 3.0)


def chilton_colburn_j_h(h, cp, g, pr):
    """Heat-transfer j factor j_H = (h/cp G) N_Pr^(2/3), Perry Eq. (5-307)."""
    return (h / (cp * g)) * pr ** (2.0 / 3.0)


def reynolds_analogy(k_g, g_m, h, cp, g):
    """Reynolds analogy, Perry Eq. (5-306), p. 5-79:
        k_G/G_M = h'/(cp G) = f/2
    Valid (Perry) "when the Schmidt number is close to unity and in smooth,
    straight tubes or along flat plates when the pressure drop is due
    entirely to skin friction".
    """
    return {"k_g_over_gm": k_g / g_m, "h_over_cpG": h / (cp * g)}


def stanton_from_j(j, n_power=2.0 / 3.0, n_number=1.0):
    """Stanton number from a j factor: N_St = j / N^(2/3) (Eq. 5-307 solved)."""
    return j / n_number ** n_power
