"""Shell-side geometry for segmentally baffled shell-and-tube exchangers.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 11,
"Baffled Shell-and-Tube Exchangers", "Calculation of Shell-Side Geometrical
Parameters", Eqs. (11-7) to (11-19), pp. 11-7 to 11-8 (Delaware method
geometry); tube-count estimates Eqs. (11-74), (11-75), p. 11-41.

Tube layout pitches from Fig. 11-5, p. 11-7 are provided in
data/tube_layouts.json for the standard layouts.
"""
import json
import math
import os

_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def tube_pitches(pitch_prime, layout, d_out):
    """Pitch parallel (p_p) and normal (p_n) to flow, from Fig. 11-5, p. 11-7.

    layout: 'square' (90 deg, in-line), 'rotated_square' (45 deg),
    'triangular' (30 deg / 60 deg). All lengths in the same unit.
    """
    if layout == "square":
        return pitch_prime, pitch_prime
    if layout == "rotated_square":
        return pitch_prime / math.sqrt(2), pitch_prime / math.sqrt(2)
    if layout == "triangular":
        return pitch_prime * math.sqrt(3) / 2, pitch_prime / 2
    raise ValueError("layout must be 'square', 'rotated_square' or 'triangular'.")


def rows_crossed(D_s, l_c, p_p):
    """Number of tube rows crossed in one cross-flow section, Eq. (11-7), p. 11-7.

    D_s: shell inside diameter; l_c: baffle cut; p_p: pitch parallel to flow.
    """
    return D_s * (1.0 - 2.0 * l_c / D_s) / p_p


def fraction_tubes_crossflow(D_s, l_c, D_otl):
    """Fraction of total tubes in cross-flow F_c, Eq. (11-8), p. 11-7.

    D_otl: outer tube limit (bundle diameter).
    """
    x = (D_s - 2.0 * l_c) / D_otl
    theta = math.acos(max(-1.0, min(1.0, x)))
    return (
        1.0
        / math.pi
        * (math.pi + 2.0 * x * math.sin(theta) - 2.0 * theta)
    )


def rows_in_window(l_c, p_p):
    """Effective tube rows in each window, N_cw, Eq. (11-9), p. 11-7."""
    return 0.8 * l_c / p_p


def crossflow_area(D_s, D_otl, l_b, pitch_prime, p_n, d_out, layout):
    """Cross-flow area at centerline for one cross-flow section S_m.

    Eq. (11-10a) for square/rotated square layouts and (11-10b) for
    triangular layouts, p. 11-8. l_b: baffle spacing.
    """
    if layout in ("square", "rotated_square"):
        return l_b * (D_s - D_otl + (D_otl - D_s) / p_n * (pitch_prime - d_out))
    if layout == "triangular":
        return l_b * (D_s - D_otl + (D_otl - D_s) / pitch_prime * (pitch_prime - d_out))
    raise ValueError("layout must be 'square', 'rotated_square' or 'triangular'.")


def bypass_fraction(D_s, D_otl, l_b, S_m):
    """Fraction of cross-flow area available for bypass flow, Eq. (11-11), p. 11-8."""
    return (D_s - D_otl) * l_b / S_m


def tube_baffle_leak_area(d_out, N_t, F_c):
    """Tube-to-baffle leakage area for one baffle S_tb, Eq. (11-12), p. 11-8.

    TEMA Class R (1/16 in diametral clearance): b = 6.223e-4 in SI units.
    """
    b = 6.223e-4
    return b * d_out * N_t * (1.0 + F_c)


def shell_baffle_leak_area(D_s, l_c, delta_sb):
    """Shell-to-baffle leakage area for one baffle S_sb, Eq. (11-13), p. 11-8.

    delta_sb: diametral shell-baffle clearance. Use TEMA Class R values from
    Fig. 11-7, p. 11-8 when the clearance is not known.
    """
    return D_s * delta_sb / 2.0 * (
        math.pi - math.acos(max(-1.0, min(1.0, 1.0 - 2.0 * l_c / D_s)))
    )


def window_area(D_s, l_c, N_t, F_c, d_out):
    """Net flow area through one baffle window S_w, Eqs. (11-14)-(11-16), p. 11-8."""
    x = 1.0 - 2.0 * l_c / D_s
    theta = math.acos(max(-1.0, min(1.0, x)))
    S_wg = D_s**2 / 4.0 * (theta - x * math.sqrt(max(0.0, 1.0 - x * x)))
    S_wt = (N_t / 8.0) * (1.0 - F_c) * math.pi * d_out**2
    return S_wg - S_wt, S_wg, S_wt


def baffle_angle(D_s, l_c):
    """Baffle-cut angle theta_b [rad], Eq. (11-18), p. 11-8."""
    return 2.0 * math.acos(max(-1.0, min(1.0, 1.0 - 2.0 * l_c / D_s)))


def window_equiv_diameter(D_s, l_c, N_t, F_c, d_out, S_w):
    """Window equivalent diameter D_w, Eq. (11-17), p. 11-8 (laminar shell flow)."""
    return 4.0 * S_w / (
        math.pi / 2.0 * N_t * (1.0 - F_c) * d_out + D_s * baffle_angle(D_s, l_c)
    )


def n_baffles(L, l_b, l_be=None):
    """Number of baffles N_b, Eq. (11-19), p. 11-8.

    L: effective tube length; l_b: central baffle spacing; l_be: entrance/exit
    baffle spacing (often larger than l_b).
    """
    if l_be is None:
        l_be = l_b
    return (L - 2.0 * l_be) / l_b + 1.0


def tube_count(D_bundle, d_out, layout="triangular", n_passes=2):
    """Estimated tube count, Eqs. (11-74)/(11-75), p. 11-41.

    Valid for pitch = 1.25 x tube OD and -24 <= C <= 24. D_bundle is the
    bundle OD in the same unit as d_out. Estimates only (Perry p. 11-41).
    """
    if layout == "triangular":
        C = 0.75 * (D_bundle / d_out) - 36.0
        coefs = {
            1: (1298.0, 74.86, 1.283, -0.0078, -0.0006),
            2: (1266.0, 73.58, 1.234, -0.0071, -0.0005),
            4: (1196.0, 70.79, 1.180, -0.0059, -0.0004),
            6: (1166.0, 70.72, 1.269, -0.0074, -0.0006),
        }
    elif layout == "square":
        C = (D_bundle / d_out) - 36.0
        coefs = {
            1: (593.6, 33.52, 0.3782, -0.0012, 0.0001),
            2: (578.8, 33.36, 0.3847, -0.0013, 0.0001),
            4: (562.0, 33.04, 0.3661, -0.0016, 0.0002),
            6: (550.4, 32.49, 0.3873, -0.0013, 0.0001),
        }
    else:
        raise ValueError("layout must be 'triangular' or 'square'.")
    if n_passes not in coefs:
        raise ValueError("n_passes must be 1, 2, 4 or 6.")
    if not -24.0 <= C <= 24.0:
        raise ValueError(f"C = {C:.1f} outside the -24..24 validity range "
                         "of Perry Eqs. (11-74)/(11-75), p. 11-41.")
    a0, a1, a2, a3, a4 = coefs[n_passes]
    N = a0 + a1 * C + a2 * C**2 + a3 * C**3 + a4 * C**4
    return int(round(N)), C


def load_tube_layouts():
    """Standard tube layout pitches of Fig. 11-5, p. 11-7."""
    with open(os.path.join(_DATA_DIR, "tube_layouts.json")) as f:
        return json.load(f)
