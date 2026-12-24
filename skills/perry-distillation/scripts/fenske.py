"""Fenske total-reflux equation and component distribution.

Source: Perry's Chemical Engineers' Handbook, 7th ed., Sec. 13,
"Fenske-Underwood-Gilliland (FUG) Shortcut Method", pp. 13-35/13-36,
Eqs. (13-31) to (13-36).

All compositions are mole fractions or mol amounts in consistent units.
"""
import math


def n_min(z_D_lk, z_B_lk, z_D_hk, z_B_hk, alpha_lk_hk):
    """Minimum equilibrium stages at total reflux, Eq. (13-32), p. 13-35.

    N_m = log[ (D x_D/B x_B)_lk (B x_B/D x_D)_hk ] / log(alpha_lk/hk)
    Feed mole fractions may be used in place of D,B flows when a single
    basis is used consistently.
    """
    if alpha_lk_hk <= 1.0:
        raise ValueError("Relative volatility of LK to HK must exceed 1.")
    split = (z_D_lk / z_B_lk) * (z_B_hk / z_D_hk)
    if split <= 1.0:
        raise ValueError("Non-sharp split: LK must concentrate in D, HK in B.")
    return math.log(split) / math.log(alpha_lk_hk)


def effective_alpha(alpha_top, alpha_bottom, alpha_middle=None):
    """Effective relative volatility, Eqs. (13-35)/(13-36), p. 13-35.

    Two-point geometric mean (top, bottom) or three-point (with feed stage).
    """
    if alpha_middle is None:
        return math.sqrt(alpha_top * alpha_bottom)
    return (alpha_top * alpha_middle * alpha_bottom) ** (1.0 / 3.0)


def component_distribution(alpha_i, alpha_ref, split_ref, N_m):
    """Component split from the Fenske equation at total reflux.

    Perry p. 13-36 (Example 1 rearrangement of Eq. 13-31):
        (D x_D / B x_B)_i = alpha_i^N_m * (D x_D / B x_B)_ref
    where alpha values are relative to the reference component (the heavy key,
    alpha_hk = 1) and `split_ref` = (Dx_D/Bx_B) for the reference component.

    Returns the split ratio (Dx/Bx) for component i.
    """
    return alpha_i ** N_m * split_ref


def fenske_distribution(components, N_m):
    """Distribute a feed over distillate and bottoms at total reflux.

    `components`: list of dicts with keys
        name, z_F (feed mole fraction), alpha (relative to the heavy key).
    `N_m`: minimum stage count (Perry: use 0.4N-0.6N as first estimate when
    sizing, p. 13-35).
    Returns dicts with D and B mole amounts per component plus x_D, x_B,
    and the resulting D and B totals (feed totalled to 1.0 basis).

    Method: Perry Example 1, p. 13-36:
        (Dx_D/Bx_B)_i = alpha_i^Nm * (Dx_D/Bx_B)_ref, reference = heavy key.
    The heavy-key split must be supplied via its 'split_D_over_B' key (the
    assumed or specified Dx/Bx for the reference component).
    """
    ref = [c for c in components if c.get("is_ref")]
    if len(ref) != 1:
        raise ValueError("Exactly one component must carry is_ref=true "
                         "(the reference, usually the heavy key).")
    ref = ref[0]
    rows = []
    for c in components:
        ratio = component_distribution(c["alpha"], 1.0, ref["split_D_over_B"], N_m)
        D_i = c["z_F"] * ratio / (1.0 + ratio)
        B_i = c["z_F"] - D_i
        rows.append(dict(name=c["name"], alpha=c["alpha"], z_F=c["z_F"],
                         D=D_i, B=B_i))
    D_tot = sum(r["D"] for r in rows)
    B_tot = sum(r["B"] for r in rows)
    for r in rows:
        r["x_D"] = r["D"] / D_tot
        r["x_B"] = r["B"] / B_tot
    return {"rows": rows, "D_total": D_tot, "B_total": B_tot}
