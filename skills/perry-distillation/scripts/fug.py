"""FUG shortcut design and rating driver.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 13, pp. 13-35 to
13-37, following the iteration logic of Perry Example 1 (butane-pentane
splitter): assume N_min -> Fenske distribution -> Underwood R_min -> actual
reflux R -> Gilliland back-calculation of N_min until self-consistent.

Limitations (Perry p. 13-36): constant molar overflow (Underwood may
under-predict R_min), saturated reflux, optimum feed stage, best for
nearly ideal mixtures.
"""
import math

import fenske
import gilliland
import underwood


def _gilliland_lhs(R, R_min):
    """(N - N_m)/(N + 1) from Eq. (13-30) as a function of R."""
    psi = (R - R_min) / (R + 1.0)
    return 1.0 - math.exp(((1.0 + 54.4 * psi) / (11.0 + 117.2 * psi))
                           * ((psi - 1.0) / math.sqrt(psi)))


def _prepare(components):
    names = set()
    z_F, alphas = {}, {}
    ref_count = 0
    for c in components:
        if c["name"] in names:
            raise ValueError(f"Duplicate component {c['name']}.")
        names.add(c["name"])
        z_F[c["name"]] = c["z_F"]
        alphas[c["name"]] = c["alpha"]
        ref_count += 1 if c.get("is_ref") else 0
    if ref_count != 1:
        raise ValueError("Exactly one reference component (heavy key), "
                         "is_ref=true.")
    return z_F, alphas


def fug_design(components, q, N=None, R=None, R_over_Rmin=None,
               hk_split=None, lk_split=None, max_iter=40, tol=1e-6):
    """Design mode (Perry p. 13-36): N_min and R_min from the specified key
    splits, then N from R (or R from N) via the Gilliland relation.

    components: list of {name, z_F, alpha (HK = 1.0), is_ref} where the
    reference is the heavy key. Specify the separation EITHER by
    `hk_split` (Dx/Bx of the heavy key, Fenske distribution of the other
    components then follows a chosen N_m via Perry's 0.4-0.6N rule) OR by
    giving lk_D and hk_D... In this shortcut the Fenske equation (13-32)
    computes N_min directly from the two key splits:
        N_min = log[(Dx/Bx)_lk (Bx/Dx)_hk] / log(alpha_lk/hk)
    so the clean contract is: `lk_split` and `hk_split` (Dx/Bx ratios for
    the light and heavy keys), both required.

    Then Underwood gives R_min (needs x_D from the Fenske distribution at
    N_min) and Gilliland gives N from R / R_over_Rmin, or R from N.
    """
    if sum(x is not None for x in (R, R_over_Rmin, N)) != 1:
        raise ValueError("Give exactly one of R, R_over_Rmin or N.")
    z_F, alphas = _prepare(components)
    lk = [c for c in components if c.get("is_lk")]
    hk = [c for c in components if c.get("is_ref")]
    if len(lk) != 1 or len(hk) != 1:
        raise ValueError("Exactly one is_lk component and one is_ref (HK).")
    lk, hk = lk[0], hk[0]
    lk_split = lk_split if lk_split is not None else lk.get("split_D_over_B")
    hk_split_val = hk_split if hk_split is not None else hk.get("split_D_over_B")
    if not lk_split or not hk_split_val:
        raise ValueError("Both keys need split_D_over_B (Dx/Bx ratios).")

    alpha_lk = alphas[lk["name"]]
    # N_min from Eq. (13-32) via the key splits:
    #   (Dx/Bx)_lk / (Dx/Bx)_hk = alpha_lk^N_m
    N_m = math.log(lk_split / hk_split_val) / math.log(alpha_lk)

    comps = [dict(c) for c in components]
    for c in comps:
        if c.get("is_ref"):
            c["split_D_over_B"] = hk_split_val
    dist = fenske.fenske_distribution(comps, N_m)
    x_D = {r["name"]: r["x_D"] for r in dist["rows"]}
    theta = underwood.underwood_theta(alphas, z_F, q)
    R_min = underwood.min_reflux(alphas, x_D, theta)
    out = {"N_min": N_m, "theta": theta, "R_min": R_min,
           "D_total": dist["D_total"], "B_total": dist["B_total"],
           "distribution": dist}
    if R is not None or R_over_Rmin is not None:
        R_act = R if R is not None else R_over_Rmin * R_min
        out["R"] = R_act
        out["N"] = gilliland.stages_from_reflux(R_act, R_min, N_m)
    else:
        out["N"] = N
        out["R"] = gilliland.reflux_from_stages(N, N_m, R_min)
    return out


def fug_rating(components, q, N, V, hk_split, max_iter=60, tol=0.02,
               N_m_guess=None):
    """Rating mode (Perry Example 1 logic, p. 13-36/13-37).

    Given a column with N equilibrium stages, top vapor rate V (same molar
    basis as z_F total), and the heavy-key split Dx_D/Bx_B, find the
    self-consistent N_min, R_min, R and the Fenske product distribution.

    Iteration (Perry Example 1): N_m (start 0.6N) -> Fenske distribution at
    N_m with the given HK split -> D -> R = V/D - 1 -> Underwood R_m ->
    Gilliland back-calculated N_m* = N - (N+1)*lhs(R, R_m) -> repeat until
    |N_m* - N_m| < tol.
    """
    z_F, alphas = _prepare(components)
    N_m = N_m_guess if N_m_guess is not None else 0.6 * N
    converged = False
    dist = R_min = R = theta = None
    for _ in range(max_iter):
        comps = [dict(c) for c in components]
        for c in comps:
            if c.get("is_ref"):
                c["split_D_over_B"] = hk_split
        dist = fenske.fenske_distribution(comps, N_m)
        x_D = {r["name"]: r["x_D"] for r in dist["rows"]}
        theta = underwood.underwood_theta(alphas, z_F, q)
        R_min = underwood.min_reflux(alphas, x_D, theta)
        R = V / dist["D_total"] - 1.0
        lhs = _gilliland_lhs(R, R_min)
        N_m_star = N - lhs * (N + 1.0)
        if abs(N_m_star - N_m) < tol:
            N_m = N_m_star
            converged = True
            break
        N_m = N_m + 0.5 * (N_m_star - N_m)
    # final consistent pass
    comps = [dict(c) for c in components]
    for c in comps:
        if c.get("is_ref"):
            c["split_D_over_B"] = hk_split
    dist = fenske.fenske_distribution(comps, N_m)
    x_D = {r["name"]: r["x_D"] for r in dist["rows"]}
    theta = underwood.underwood_theta(alphas, z_F, q)
    R_min = underwood.min_reflux(alphas, x_D, theta)
    R = V / dist["D_total"] - 1.0
    return {
        "N_min": N_m,
        "N": N,
        "theta": theta,
        "R_min": R_min,
        "R": R,
        "D_total": dist["D_total"],
        "B_total": dist["B_total"],
        "distribution": dist,
        "converged": converged,
    }


def stages_from_reflux(R, R_min, N_min):
    """Design shortcut: N from R via Eq. (13-30)."""
    return gilliland.stages_from_reflux(R, R_min, N_min)


def reflux_from_stages(N, N_min, R_min):
    """Design shortcut: R from N via Eq. (13-30) inverted."""
    return gilliland.reflux_from_stages(N, N_min, R_min)
