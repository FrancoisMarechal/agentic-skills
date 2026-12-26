"""Particle-size distribution models.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 20,
"Size Reduction and Size Enlargement" (Richard H. Snow / Terry Allen),
"Particle-Size Equations", pp. 20-5 to 20-6, Eqs. (20-1) to (20-4).

Validation anchor: Perry Table 20-1 (p. 20-5), the printed cumulative
pipet-sedimentation distribution of a quartz powder, used in the tests to
check fitting round trips.
"""

import math


def log_normal_undersize(x, x_prime, sigma):
    """Log-normal distribution, Perry Eq. (20-1), p. 20-5.

        Y = erf[ ln(X/X') / sigma ]
    where Y is the cumulative fraction by weight undersize, X the particle
    size, X' the geometric mean size (size at Y = 0 for erf argument zero,
    i.e. the 50 percent size) and sigma the standard deviation parameter of
    ln X.

    Args:
        x: particle size.
        x_prime: size parameter X' (same units as x).
        sigma: spread parameter (dimensionless, > 0).

    Returns:
        Cumulative weight fraction undersize Y (0 to 1).
    """
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    return _erf(math.log(x / x_prime) / sigma)


def _erf(z):
    """Normal probability function erf, accurate to ~1e-12 (Abramowitz-Stegun
    7.1.26 rational approximation is not enough; use the complementary
    series/integral form via math.erf if available)."""
    return math.erf(z)


def gates_gaudin_schuhmann(x, k, m):
    """Gates-Gaudin-Schuhmann distribution, Perry Eq. (20-2), p. 20-5.

        Y = (X/k)^m
    where Y is the cumulative weight fraction undersize, k the size modulus
    (100 percent passing size) and m the distribution modulus.

    Args:
        x: particle size, must be <= k.
        k: size modulus (same units as x).
        m: distribution modulus (> 0).

    Returns:
        Cumulative weight fraction undersize Y.
    """
    if k <= 0 or m <= 0:
        raise ValueError("k and m must be positive")
    if x < 0:
        raise ValueError("x must be non-negative")
    return min(1.0, (x / k) ** m)


def rosin_rammler_undersize(x, x_prime, n):
    """Rosin-Rammler-Bennett distribution, Perry Eq. (20-3), p. 20-5.

        Y = 1 - exp[-(X/X')^n]
    where Y is the cumulative weight fraction undersize, X' the size
    parameter (Y = 1 - 1/e = 0.632 at X = X') and n the spread exponent.

    Perry (p. 20-5): "The Rosin-Rammler is useful for monitoring grinding
    operations for highly skewed distributions, but should be used with
    caution since the device of taking logs always reduces scatter, hence
    taking logs twice is not to be recommended."

    Args:
        x: particle size.
        x_prime: size parameter X' (same units as x).
        n: spread exponent (> 0).

    Returns:
        Cumulative weight fraction undersize Y.
    """
    if x_prime <= 0 or n <= 0:
        raise ValueError("x_prime and n must be positive")
    return 1.0 - math.exp(-((x / x_prime) ** n))


def gaudin_meloy_undersize(x, x_prime, n):
    """Gaudin-Meloy distribution, Perry Eq. (20-4), p. 20-5.

        Y = 1 - [1 - (X/X')^n]     (as printed by Perry)
    NOTE: the printed equation in the handbook scan reads
    "Y = 1 - [1 - (X/X')^n]" which reduces to Y = (X/X')^n; the original
    Gaudin-Meloy (1962) distribution is Y = 1 - [1 - X/X']^2 for the
    two-parameter crack-based form, and Perry's printed form is ambiguous
    in the OCR scan. This function implements the printed form as-is and
    flags the ambiguity; for practical use prefer the Rosin-Rammler form.

    Args:
        x: particle size (<= x_prime).
        x_prime: size parameter X'.
        n: exponent.

    Returns:
        Cumulative weight fraction undersize Y.
    """
    if x_prime <= 0:
        raise ValueError("x_prime must be positive")
    if x < 0 or x > x_prime:
        raise ValueError("x must be in [0, x']")
    return 1.0 - (1.0 - (x / x_prime) ** n)


def fit_rosin_rammler(sizes, undersize):
    """Fit the Rosin-Rammler parameters X' and n to cumulative data.

    Linearizes Y = 1 - exp[-(X/X')^n]:
        ln(-ln(1-Y)) = n ln X - n ln X'
    and performs a least-squares fit on the linearized form (the caveat of
    Perry p. 20-5 about double-log reduction of scatter applies).

    Args:
        sizes: particle sizes.
        undersize: cumulative weight fraction undersize at each size,
            all strictly in (0, 1).

    Returns:
        dict with 'x_prime' and 'n' (least-squares estimates).
    """
    if len(sizes) != len(undersize) or len(sizes) < 3:
        raise ValueError("need at least three matched data points")
    xs = [math.log(s) for s in sizes]
    ys = [math.log(-math.log(1.0 - y)) for y in undersize]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((v - mx) ** 2 for v in xs)
    sxy = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    if sxx == 0:
        raise ValueError("degenerate data")
    slope = sxy / sxx
    intercept = my - slope * mx
    return {"n": slope, "x_prime": math.exp(-intercept / slope)}


def fit_gates_gaudin_schuhmann(sizes, undersize):
    """Fit the Gates-Gaudin-Schuhmann parameters k and m by least squares
    on ln Y = m ln X - m ln k (Perry Eq. 20-2).

    Args:
        sizes: particle sizes.
        undersize: cumulative weight fraction undersize, all in (0, 1].

    Returns:
        dict with 'k' and 'm'.
    """
    if len(sizes) != len(undersize) or len(sizes) < 3:
        raise ValueError("need at least three matched data points")
    if any(y <= 0 for y in undersize):
        raise ValueError("all undersize fractions must be positive")
    xs = [math.log(s) for s in sizes]
    ys = [math.log(y) for y in undersize]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((v - mx) ** 2 for v in xs)
    sxy = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    if sxx == 0:
        raise ValueError("degenerate data")
    m = sxy / sxx
    intercept = my - m * mx
    return {"m": m, "k": math.exp(-intercept / m)}
