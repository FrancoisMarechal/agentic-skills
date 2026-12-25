"""Theoretical-stage calculations for liquid-liquid extraction.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 15,
"Calculation Methods", pp. 15-16 to 15-18:
- single-stage distribution coefficient, Eq. (15-8);
- crosscurrent stages, Eq. (15-9): N = log(X_f/X_r)/log(K'S'/F' + 1);
- countercurrent cascade operating lines, Eqs. (15-11) to (15-13);
- Kremser-type shortcut equations, Eqs. (15-14)/(15-15) for the stage
  count and Eqs. (15-17)/(15-18) for the raffinate concentration;
- extraction factor E = m S'/F', Eq. (15-16);
- mix point of the right-triangular method, Eq. (15-10), p. 15-17.

All concentrations in Bancroft coordinates (solute-free basis):
X = kg solute / kg feed solvent, Y = kg solute / kg extraction solvent.
F', S' are solute-free carrier flows (kg/h). Validation case: Perry
Example 3 (acetic acid water -> MIBK): N = 4.3 stages, Y_e = 0.097,
E = 1.85, p. 15-18.
"""
import math


def mix_point(F, x_f, S, y_s):
    """Mix point z_m = (F x_f + S y_s)/(F + S), Eq. (15-10), p. 15-17
    (right-triangular method)."""
    if F + S <= 0:
        raise ValueError("Total feed plus solvent must be positive.")
    return (F * x_f + S * y_s) / (F + S)


def single_stage_K(F, R, E, x_f, x_r):
    """Distribution coefficient from a single-stage material balance,
    Eq. (15-8), p. 15-16 (fresh solvent assumed):
    K = (R/E)[(F/R)(x_f/x_r) - 1]. Perry recommends direct analysis of
    y and x instead when available."""
    if min(F, R, E, x_r) <= 0:
        raise ValueError("Flows and raffinate composition must be positive.")
    return (R / E) * ((F / R) * (x_f / x_r) - 1.0)


def crosscurrent_stages(X_f, X_r, K_prime, S_over_F):
    """Number of crosscurrent stages with fresh solvent each time,
    Eq. (15-9), p. 15-16: N = log(X_f/X_r)/log(K' S'/F' + 1)."""
    if X_f <= X_r or X_r <= 0:
        raise ValueError("Need X_f > X_r > 0.")
    if K_prime * S_over_F <= 0:
        raise ValueError("Extraction factor term must be positive.")
    return math.log(X_f / X_r) / math.log(K_prime * S_over_F + 1.0)


def operating_line_Y_from_balance(F_prime, S_prime, X_f, X_r, Y_s):
    """Final extract composition from the overall balance, Eq. (15-13),
    p. 15-17 (case A, immiscible solvents, R' = F', E' = S'):
    Y_e = (F' X_f + S' Y_s - F' X_r)/S'.
    """
    if S_prime <= 0:
        raise ValueError("Extraction-solvent rate must be positive.")
    return (F_prime * X_f + S_prime * Y_s - F_prime * X_r) / S_prime


def extraction_factor(m, S_prime, F_prime):
    """Extraction factor E = m S'/F', Eq. (15-16), p. 15-18."""
    if min(m, S_prime, F_prime) <= 0:
        raise ValueError("m, S' and F' must be positive.")
    return m * S_prime / F_prime


def countercurrent_stages(X_f, X_r, Y_s, m, E):
    """Number of countercurrent theoretical stages, Kremser-type
    Eq. (15-14), p. 15-18:
    N = ln[((X_f - Y_s/m)/(X_r - Y_s/m))(1 - 1/E) + 1/E] / ln E,
    and Eq. (15-15) for E = 1: N = (X_f - Y_s/m)/(X_r - Y_s/m) - 1.
    """
    _stage_check(X_f, X_r, Y_s, m)
    ratio = (X_f - Y_s / m) / (X_r - Y_s / m)
    if math.isclose(E, 1.0):
        return ratio - 1.0
    if E <= 1.0:
        raise ValueError("Extraction factor must exceed 1 for the "
                         "specified raffinate (Perry Fig. 15-14 pinch).")
    return math.log(ratio * (1.0 - 1.0 / E) + 1.0 / E) / math.log(E)


def raffinate_from_stages(X_f, Y_s, m, E, N):
    """Raffinate composition for a given number of stages, Eq. (15-17):
    (X_r - Y_s/m)/(X_f - Y_s/m) = (E - 1)/(E^(N+1) - 1),
    and Eq. (15-18) for E = 1."""
    if X_f - Y_s / m <= 0:
        raise ValueError("Driving-force term must be positive.")
    if math.isclose(E, 1.0):
        frac = 1.0 / (N + 1.0)
    else:
        frac = (E - 1.0) / (E ** (N + 1.0) - 1.0)
    return Y_s / m + frac * (X_f - Y_s / m)


def _stage_check(X_f, X_r, Y_s, m):
    if min(X_f, X_r, m) <= 0:
        raise ValueError("Compositions and m must be positive.")
    if X_r >= X_f:
        raise ValueError("Need X_f > X_r for extraction.")
    if X_r - Y_s / m <= 0:
        raise ValueError("Raffinate below the entering-solvent equilibrium "
                         "value: the specification is infeasible.")
