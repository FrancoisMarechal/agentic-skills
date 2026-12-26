"""CoolProp adapter: design-grade thermodynamic states for pure fluids,
mixtures and PC-SAFT systems.

CoolProp is the open-source thermophysical property library:
Bell, I. H., Wronski, J., Quoilin, S., and Lemort, V., "Pure and
pseudo-pure fluid thermophysical property evaluation and the open-source
thermophysical property library CoolProp", Ind. Eng. Chem. Res. 53 (2014)
2498-2508. Its backends include:

  - HEOS: multiparameter Helmholtz-energy equations of state for ~100+
    pure fluids and predefined mixtures (design-grade accuracy).
  - PC-SAFT (CoolProp >= 6.6): the Gross & Sadowski (2001) model with a
    built-in parameter database, for complex mixtures where cubic
    equations of state fail.

This module is an ADAPTER: it does not reimplement CoolProp, it exposes
it through the same interface as the Perry-anchored modules of this
skill, so the AGIR workflow can pick the engine per problem:

  - Perry printed equations (teaching, anchoring, citation discipline);
  - CoolProp HEOS (design-grade pure fluids and mixtures);
  - CoolProp PC-SAFT (complex mixtures: polar, associating, high pressure).

If CoolProp is not installed, every function raises CoolPropUnavailable
with install instructions; the tests skip with a clear message in that
case (the sandbox of this skill's development environment has no
internet, so verification of the values happens on the user's machine
where CoolProp is pip-installable).
"""


class CoolPropUnavailable(ImportError):
    """Raised when the optional CoolProp dependency is not installed."""
    INSTALL_HINT = ("pip install coolprop  (CoolProp >= 6.6 needed for the "
                    "PC-SAFT backend)")


def available():
    """True if CoolProp is importable."""
    try:
        import CoolProp  # noqa: F401
        return True
    except ImportError:
        return False


def _props():
    try:
        import CoolProp.CoolProp as CP
        return CP
    except ImportError as e:
        raise CoolPropUnavailable(CoolPropUnavailable.INSTALL_HINT) from e


def pure_props(fluid, t, p, outputs=("Z", "H", "S", "Cpmass", "Dmass")):
    """Design-grade pure-fluid properties via CoolProp HEOS.

    Args:
        fluid: CoolProp fluid name (e.g. "Methane", "Water", "R134a").
        t: temperature, K.
        p: pressure, Pa.
        outputs: iterable of CoolProp output strings.

    Returns:
        dict of {output: value} plus the citation keys 'engine' and
        'source' for the report phase.
    """
    cp = _props()
    res = {o: cp.PropsSI(o, "T", t, "P", p, fluid) for o in outputs}
    res["engine"] = "CoolProp HEOS"
    res["source"] = ("CoolProp (Bell et al., Ind. Eng. Chem. Res. 53 "
                     "(2014) 2498); multiparameter Helmholtz EOS")
    return res


def mixture_props(fluids, fractions, t, p, outputs=("Z", "Dmass")):
    """Mixture properties via CoolProp HEOS with composition.

    Args:
        fluids: list of CoolProp component names.
        fractions: mole fractions (same length; sum to 1).
        t: temperature, K.
        p: pressure, Pa.

    Returns:
        dict of properties plus engine/source keys.
    """
    cp = _props()
    names = "&".join(fluids)
    res = {o: cp.PropsSI(o, "T", t, "P", p, names,
                         [f / sum(fractions) for f in fractions])
           for o in outputs}
    res["engine"] = "CoolProp HEOS (mixture)"
    res["source"] = ("CoolProp mixture Helmholtz EOS (Bell et al. 2014); "
                     "reducing-function mixing rules per CoolProp docs")
    return res


def pcsaft_props(fluids, fractions, t, p, outputs=("Z", "Dmass")):
    """Mixture properties via CoolProp's PC-SAFT backend.

    Uses the Gross & Sadowski (2001) PC-SAFT model as implemented in
    CoolProp >= 6.6, with CoolProp's built-in PC-SAFT parameter database.
    For custom PC-SAFT parameters or k_ij values, use CoolProp's
    set/update API directly (see the CoolProp PC-SAFT documentation) or
    the pcsaft.py module of this skill for the transparent equation
    machinery.

    Args:
        fluids: list of CoolProp component names with PC-SAFT parameters.
        fractions: mole fractions.
        t: temperature, K.
        p: pressure, Pa.

    Returns:
        dict of properties plus engine/source keys.
    """
    cp = _props()
    if not hasattr(cp.AbstractState, "factory") and not hasattr(cp, "AbstractState"):
        raise CoolPropUnavailable("CoolProp version too old for backends; "
                                  "upgrade to >= 6.6")
    names = "&".join(fluids)
    fr = [f / sum(fractions) for f in fractions]
    res = {}
    try:
        for o in outputs:
            res[o] = cp.PropsSI(o, "T", t, "P", p, names, fr,
                                "PC-SAFT")
    except Exception as e:  # pragma: no cover - depends on CoolProp build
        raise RuntimeError(f"CoolProp PC-SAFT backend call failed: {e}")
    res["engine"] = "CoolProp PC-SAFT"
    res["source"] = ("PC-SAFT (Gross & Sadowski, Ind. Eng. Chem. Res. 40 "
                     "(2001) 1244) via the CoolProp backend, CoolProp "
                     "built-in parameter database")
    return res


def cross_validate(fluids, fractions, t, p):
    """Engine cross-check: compare HEOS mixture vs PC-SAFT backend Z.

    A transparency tool for the INTERPRET phase: the agreement (or
    disagreement) between the multiparameter Helmholtz mixture model and
    PC-SAFT is itself information about the system and the parameter
    quality. Neither engine is silently trusted.
    """
    heos = mixture_props(fluids, fractions, t, p, outputs=("Z",))
    try:
        saft = pcsaft_props(fluids, fractions, t, p, outputs=("Z",))
    except (CoolPropUnavailable, RuntimeError) as e:
        return {"heos_z": heos["Z"], "pcsaft_z": None, "note": str(e)}
    return {"heos_z": heos["Z"], "pcsaft_z": saft["Z"],
            "rel_diff": abs(saft["Z"] - heos["Z"]) / heos["Z"]}
