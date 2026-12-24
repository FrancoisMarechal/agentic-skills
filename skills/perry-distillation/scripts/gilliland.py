"""Gilliland correlation (Molokanov fit) relating N, R, N_min and R_min.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 13, p. 13-35,
Eq. (13-30) and Fig. 13-41.

Psi = (R - R_m)/(R + 1);  (N - N_m)/(N + 1) = 1 - exp[(1+54.4 Psi)/(11+117.2 Psi)
* (Psi - 1)/sqrt(Psi)]
The fit satisfies the end points (total reflux Psi=1 -> N=N_m; minimum reflux
Psi=0 -> N=inf).
"""
import math


def stages_from_reflux(R, R_min, N_min):
    """Equilibrium stages N at reflux ratio R, from Eq. (13-30).

    Requires R > R_min (at R = R_min the column needs infinite stages).
    """
    if R <= R_min:
        raise ValueError("R must exceed R_min (infinite stages at minimum reflux).")
    psi = (R - R_min) / (R + 1.0)
    if psi <= 0 or psi >= 1:
        raise ValueError("Psi outside (0,1): check R and R_min.")
    lhs = 1.0 - math.exp(((1.0 + 54.4 * psi) / (11.0 + 117.2 * psi))
                         * ((psi - 1.0) / math.sqrt(psi)))
    # lhs = (N - N_m)/(N + 1)  ->  N = (N_m + lhs)/(1 - lhs)
    return (N_min + lhs) / (1.0 - lhs)


def reflux_from_stages(N, N_min, R_min):
    """Reflux ratio R for a given number of stages N, by inverting Eq. (13-30).

    Bisection on R in (R_min, 1000). Raises if N < N_min (infeasible).
    """
    if N <= N_min:
        raise ValueError("N must exceed N_min (total-reflux minimum stages).")

    def lhs_of_r(R):
        psi = (R - R_min) / (R + 1.0)
        return 1.0 - math.exp(((1.0 + 54.4 * psi) / (11.0 + 117.2 * psi))
                              * ((psi - 1.0) / math.sqrt(psi)))

    target = (N - N_min) / (N + 1.0)
    lo, hi = R_min * 1.000001, 1e4
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        if lhs_of_r(mid) > target:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-10 * max(1.0, lo):
            break
    return 0.5 * (lo + hi)
