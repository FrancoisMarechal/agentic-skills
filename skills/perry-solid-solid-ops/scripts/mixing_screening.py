"""Solids mixing statistics and screening performance formulas.

Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 19,
"Solid-Solid Operations and Equipment": "Mixing" (Richard Hogg),
pp. 19-10 to 19-18, and "Screening" performance formulas, p. 19-23.
"""

import math


def expected_variance_binary(p, n):
    """Expected variance among spot samples of a random binary mixture.

    Perry Sec. 19, Eq. (19-1), p. 19-11:
        sigma^2 = p(1 - p)/n
    where p is the overall fraction of one (black or white) component in
    the mixture and n is the number of particles per sample. The result is
    the variance of the sample composition fraction for a fully random
    (Lacey) mixture.

    Args:
        p: overall fraction of the tracer component, in (0, 1).
        n: number of particles per spot sample.

    Returns:
        Expected sample variance sigma^2 (fraction^2).
    """
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0,1)")
    if n <= 0:
        raise ValueError("n must be positive")
    return p * (1.0 - p) / n


def observed_variance(p_i):
    """Observed variance among m spot samples.

    Perry Sec. 19, Eq. (19-2), p. 19-11:
        S^2 = 1/(m-1) [ sum(p_i^2) - (1/m)(sum(p_i))^2 ]
    where p_i is the fraction of the tracer in sample i and m the number
    of samples.

    Args:
        p_i: list of observed tracer fractions in the spot samples.

    Returns:
        Observed variance S^2 (fraction^2).
    """
    m = len(p_i)
    if m < 2:
        raise ValueError("need at least two samples")
    total = sum(p_i)
    return (sum(x * x for x in p_i) - total * total / m) / (m - 1)


def expected_variance_multi(f0, w_ij, mean_particle_mass, sample_mass):
    """Expected variance for multicomponent, multi-size mixtures.

    Perry Sec. 19, Eq. (19-3), p. 19-11 (from Stange; Hamby):
        sigma^2 = [ f0(1-f0) w_ij + f0^2 (w_bar - w_ij) ] / M
    where f0 is the overall mass fraction of the (size i, composition j)
    material, w_ij the mass of a single particle of that class, w_bar the
    mean particle mass [Eq. (19-4): w_bar = sum f_ij w_ij] and M the sample
    mass.

    Args:
        f0: overall mass fraction of the class of interest.
        w_ij: mass of one particle of that class.
        mean_particle_mass: w_bar from Eq. (19-4).
        sample_mass: sample mass M.

    Returns:
        Expected variance sigma^2 (fraction^2).
    """
    if sample_mass <= 0:
        raise ValueError("sample mass must be positive")
    return (f0 * (1.0 - f0) * w_ij + f0 ** 2 * (mean_particle_mass - w_ij)) / sample_mass


def mean_particle_mass(fractions, masses):
    """Mean particle mass w_bar = sum(f_ij w_ij), Perry Eq. (19-4), p. 19-11."""
    if len(fractions) != len(masses):
        raise ValueError("fractions and masses must have the same length")
    return sum(f * w for f, w in zip(fractions, masses))


def f_ratio(observed, expected):
    """F-ratio S^2/sigma^2 for the homogeneity test of Perry p. 19-11."""
    if expected <= 0:
        raise ValueError("expected variance must be positive")
    return observed / expected


def screen_efficiency_undersize(r_fines, d_fines, b_feed):
    """Screen efficiency when the through-screen material is the product.

    Perry Sec. 19, Eq. (19-5), p. 19-23 (W. S. Tyler Sieve Handbook
    method): "efficiency is the ratio of the amount of undersize obtained
    to the amount of undersize in the feed":
        E = (R x d)/b
    where R = percent of feed that went through the screen, d = percent
    finer than the designated size in the fines (screened product), and
    b = percent finer than the designated size in the feed.

    Args:
        r_fines: percent of feed reporting to the fines (R).
        d_fines: percent finer than cut size in the fines (d).
        b_feed: percent finer than cut size in the feed (b).

    Returns:
        Efficiency E (dimensionless; 1.0 = perfect removal of undersize).
    """
    if b_feed <= 0:
        raise ValueError("b_feed must be positive")
    return (r_fines * d_fines) / b_feed


def screen_efficiency_oversize(o_oversize, c_oversize, a_feed):
    """Screen efficiency when the over-screen material is the product.

    Perry Sec. 19, Eq. (19-6), p. 19-23: efficiency as the ratio of the
    amount of oversize obtained to the amount of true oversize:
        E = (O x c)/a
    where O = percent of feed reporting to the oversize, c = percent
    coarser than the designated size in the oversize, and a = percent
    coarser than the designated size in the feed.

    Args:
        o_oversize: percent of feed reporting to the oversize (O).
        c_oversize: percent coarser than cut size in the oversize (c).
        a_feed: percent coarser than cut size in the feed (a).

    Returns:
        Efficiency E (dimensionless).
    """
    if a_feed <= 0:
        raise ValueError("a_feed must be positive")
    return (o_oversize * c_oversize) / a_feed


def taggart_efficiency(c_feed, c_oversize):
    """Screen efficiency by the Taggart formula.

    Perry Sec. 19, p. 19-23 (Taggart, Handbook of Mineral Dressing):
        E = 100 x [100(c - u)] / [c(100 - u)]
    where c is the percentage of undersize in the feed and u the
    percentage of undersize in the screen oversize. (Perry's printed
    formula shows "c" twice due to a typesetting ambiguity; the standard
    Taggart form uses feed and oversize undersize contents, c and u.)

    Args:
        c_feed: percentage of undersize in the feed, 0-100.
        c_oversize: percentage of undersize in the screen oversize, 0-100.

    Returns:
        Efficiency E in percent.
    """
    if not 0 < c_feed < 100:
        raise ValueError("c_feed must be in (0,100)")
    if not 0 <= c_oversize < 100:
        raise ValueError("c_oversize must be in [0,100)")
    return 100.0 * 100.0 * (c_feed - c_oversize) / (c_feed * (100.0 - c_oversize))


def screen_balance_check(b_feed, d_fines, c_oversize, r_fines):
    """Consistency check of a screen split by overall mass balance.

    With feed fraction undersize b, fines (through) fraction undersize d,
    oversize fraction undersize u and fines split R (fraction of feed to
    the fines), the undersize balance requires:
        b = R d + (1 - R) u
    This validates a reported screen analysis (Perry p. 19-22 notes size
    analyses should be checked by material balance).

    Args:
        b_feed: fraction undersize in the feed.
        d_fines: fraction undersize in the fines.
        c_oversize: fraction undersize in the oversize (u).
        r_fines: fraction of the feed mass reporting to the fines.

    Returns:
        Absolute residual of the undersize mass balance (dimensionless).
    """
    return abs(b_feed - (r_fines * d_fines + (1.0 - r_fines) * c_oversize))
