"""Liquid-liquid equilibrium: distribution ratios and Hand correlation.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 15:
- Equilibrium Partition Ratios (distribution coefficients K = y/x in
  weight fractions, K' = Y/X in Bancroft coordinates), p. 15-6,
  Eqs. (15-2), (15-3);
- Hand-type equilibrium correlation Y = A X^b on log-log coordinates
  (Fig. 15-9 and Table 15-3, e.g. Y = 0.930 X^1.10 for acetic acid
  water/MIBK between X = 0.03 and 0.25), pp. 15-9/15-17;
- slope of the equilibrium line m = dY/dX, Eq. (15-4), and Treybal's
  geometric-mean slope recommendation for curved equilibrium lines,
  p. 15-18.
"""
import math


def distribution_coefficient(y, x):
    """K = y/x (weight fractions in extract / raffinate), Perry p. 15-6."""
    if x <= 0:
        raise ValueError("Raffinate solute fraction must be positive.")
    return y / x


def bancroft_K_prime(Y, X):
    """K' = Y/X in Bancroft (solute-free solvent) coordinates,
    Perry Eq. (15-3), p. 15-6."""
    if X <= 0:
        raise ValueError("Bancroft X must be positive.")
    return Y / X


def to_bancroft(w_solute, w_carrier):
    """Convert weight fractions to Bancroft (solute-free) coordinates:
    X = w_solute / w_carrier, both on any consistent basis
    (Perry Example 3, p. 15-18: X_f = 0.2/0.8)."""
    if w_carrier <= 0:
        raise ValueError("Carrier weight fraction must be positive.")
    return w_solute / w_carrier


def hand_correlation(X, A, b):
    """Hand-type equilibrium Y = A X^b (log-log straight line),
    Perry Table 15-3 / Fig. 15-9, p. 15-9."""
    if X <= 0:
        raise ValueError("X must be positive.")
    return A * X**b


def hand_X_from_Y(Y, A, b):
    """Invert the Hand correlation: X = (Y/A)^(1/b).
    Perry Example 3, p. 15-18: X_1 = (0.097/0.930)^(1/1.10) = 0.128."""
    if Y < 0 or A <= 0:
        raise ValueError("Y must be non-negative and A positive.")
    return (Y / A) ** (1.0 / b)


def hand_slope(X, A, b):
    """Slope of the equilibrium line m = dY/dX = A b X^(b-1),
    Perry Eq. (15-4) applied to the Hand correlation, p. 15-18:
    m_1 = 0.930 x 1.10 x 0.128^0.10 = 0.833."""
    if X <= 0:
        raise ValueError("X must be positive.")
    return A * b * X ** (b - 1.0)


def geometric_mean_slope(m_1, m_r):
    """Treybal's geometric-mean slope for curved equilibrium lines,
    Perry p. 15-18: m = sqrt(m_1 m_r) with m_1 at the feed stage and m_r
    at the raffinate stage."""
    if m_1 <= 0 or m_r <= 0:
        raise ValueError("Slopes must be positive.")
    return math.sqrt(m_1 * m_r)
