"""Overall heat-transfer coefficient and area.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 11:
Eqs. (11-1)-(11-4), p. 11-4; fouling resistances from TEMA Standards as
referenced at p. 11-24 ("Fouling Resistances"); typical overall coefficients
Tables 11-3..11-8, p. 11-25 and following (see data/typical_overall_U.json).

SI units: U [W/m2-K], h [W/m2-K], R_fouling [m2-K/W], k [W/m-K], areas [m2].
"""
import json
import math
import os

_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def overall_u(h_out, h_in, r_f_out=0.0, r_f_in=0.0, k_wall=50.0,
              d_out=0.0254, d_in=0.0206, wall=None):
    """Overall coefficient referred to the outside area.

    Perry Eq. (11-2), p. 11-4:
        1/U_o = 1/h_o + R_do + (x_w D_o)/(k_w D_lm) + (D_o/D_i)(1/h_i + R_di)
    where D_lm is the log-mean of D_o and D_i.

    Parameters
    ----------
    h_out, h_in : film coefficients outside / inside [W/m2-K]
    r_f_out, r_f_in : fouling resistances (dirt) [m2-K/W]
    k_wall : tube wall conductivity [W/m-K]
    d_out, d_in : tube outer / inner diameters [m]
    wall : optional explicit wall thickness [m] (else computed from diameters)
    """
    if d_out <= d_in:
        raise ValueError("d_out must exceed d_in.")
    x_w = wall if wall is not None else (d_out - d_in) / 2.0
    d_lm = (d_out - d_in) / math.log(d_out / d_in)
    inv_u = (
        1.0 / h_out
        + r_f_out
        + x_w * d_out / (k_wall * d_lm)
        + (d_out / d_in) * (1.0 / h_in + r_f_in)
    )
    return 1.0 / inv_u


def area_required(Q, U, MTD, margin=0.0):
    """Heat-transfer area from Perry Eq. (11-4), p. 11-4: A = Q / (U * MTD).

    Q [W], U [W/m2-K], MTD [K]. `margin` is an optional design oversurface
    fraction (Perry p. 11-23 recommends 25-30% excess surface in lieu of
    fouling factors for low-fouling exchanger types).
    """
    if Q <= 0 or U <= 0 or MTD <= 0:
        raise ValueError("Q, U and MTD must be positive (Perry Eq. 11-4).")
    return Q / (U * MTD) * (1.0 + margin)


def lookup_typical_U(shell_fluid, tube_fluid):
    """Typical overall U from Perry Table 11-3, p. 11-25 (digitized in
    data/typical_overall_U.json, converted to W/m2-K).

    Returns the list of matches: dicts with 'U_min_W_m2K', 'U_max_W_m2K',
    'total_dirt_m2K_W' (fouling resistance included by the table) and the
    original Btu/(h ft2 F) range.
    """
    path = os.path.join(_DATA_DIR, "typical_overall_U.json")
    with open(path) as f:
        table = json.load(f)
    sh, tu = shell_fluid.lower().strip(), tube_fluid.lower().strip()
    hits = [
        row for row in table["rows"]
        if sh in row["shell_side"].lower() and tu in row["tube_side"].lower()
    ]
    if not hits:
        raise KeyError(
            f"No typical-U match for shell='{shell_fluid}', tube='{tube_fluid}'. "
            "Browse data/typical_overall_U.json (Perry Table 11-3, p. 11-25)."
        )
    return hits
