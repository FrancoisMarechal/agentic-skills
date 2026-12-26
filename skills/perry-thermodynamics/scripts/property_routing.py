"""Compound-property routing: where each thermophysical input comes from.

The thermodynamic state calculations of this skill need compound data:
critical constants, acentric factors (for the Pitzer/cubic-EOS route),
PC-SAFT parameters (m, sigma, epsilon/kB, plus k_ij for mixtures), and
pure-fluid Helmholtz parameters (inside CoolProp). This module documents
and decides the retrieval chain, linking to the platform skills:

  1. PRINTED TABLES: Perry Sec. 2 (perry-physical-data for the digitized
     water tables; the handbook for the rest - critical constants
     Table 2-164, acentric factors Table 2-164, vapor pressures).
  2. DATABASES via the chemical-compound-properties skill: DIPPR 801,
     NIST TDE/ThermoML, NIST WebBook, DETHERM - the preferred route for
     experimental constants.
  3. ESTIMATION via chemical-compound-properties: group contribution
     (Joback, Benson, Constantinou-Gani) when no data exist.
  4. PC-SAFT PARAMETERS: dedicated databases and papers (e.g. Gross &
     Sadowski 2001 and subsequent parameter tables); or fitted to liquid
     density + vapor pressure data (the standard fitting basis).
  5. COOLPROP BUILT-INS: the CoolProp HEOS fluids carry their own
     multiparameter parameters; its PC-SAFT backend carries a parameter
     database - no retrieval needed, but no citation beyond CoolProp.

Honesty rule: every property used in a calculation carries its source
and provenance; nothing is silently defaulted.
"""


def route(what, compound=None, context=None):
    """Decide the retrieval route for a compound property.

    Args:
        what: one of 'critical-constants', 'acentric-factor',
            'vapor-pressure', 'water-properties', 'pcsaft-parameters',
            'kij-parameter', 'helholtz-parameters' (typo-guarded),
            'density', 'heat-capacity'.
        compound: compound name, or None for general guidance.
        context: optional calculation context (e.g. 'pcsaft', 'cubic-eos',
            'coolprop') to sharpen the recommendation.

    Returns:
        dict with 'route' (numbered chain), 'recommended' (the first
        choice), 'skill' (the platform skill to engage, if any) and
        'note'.
    """
    what = what.strip().lower()
    routes = {
        "water-properties": {
            "recommended": "perry-physical-data (Tables 2-5/2-28 digitized)",
            "skill": "perry-physical-data",
            "note": "printed Perry tables, digitized exactly with page "
                    "citations; refuse outside 0-100 C",
        },
        "critical-constants": {
            "recommended": "chemical-compound-properties (DIPPR/NIST)",
            "skill": "chemical-compound-properties",
            "note": "Perry Table 2-164 (p. 2-136) is the printed fallback; "
                    "always cite the source actually used",
        },
        "acentric-factor": {
            "recommended": "chemical-compound-properties (DIPPR/NIST)",
            "skill": "chemical-compound-properties",
            "note": "needed by the Pitzer correlation and the SRK/PR "
                    "alpha functions of this skill",
        },
        "vapor-pressure": {
            "recommended": "perry-physical-data for water; "
                           "chemical-compound-properties otherwise",
            "skill": "chemical-compound-properties",
            "note": "CoolProp HEOS also provides saturation states for its "
                    "supported fluids",
        },
        "pcsaft-parameters": {
            "recommended": "chemical-compound-properties routing to "
                           "published PC-SAFT parameter tables (Gross & "
                           "Sadowski 2001 and successors), or CoolProp's "
                           "built-in PC-SAFT database",
            "skill": "chemical-compound-properties",
            "note": "the standard fitting basis is liquid density + vapor "
                    "pressure data; never invent parameters",
        },
        "kij-parameter": {
            "recommended": "fitted to binary VLE data (or set to 0 only as "
                           "an explicitly-flagged first estimate)",
            "skill": "chemical-compound-properties",
            "note": "a binary interaction parameter is an experimental "
                    "quantity; k_ij = 0 is an assumption, not a default",
        },
        "density": {
            "recommended": "perry-physical-data for water; "
                           "chemical-compound-properties otherwise",
            "skill": "chemical-compound-properties",
            "note": "CoolProp Dmass for its supported fluids",
        },
        "heat-capacity": {
            "recommended": "chemical-compound-properties (DIPPR/NIST, or "
                           "Joback/UNIFAC estimation)",
            "skill": "chemical-compound-properties",
            "note": "Perry Sec. 2 Tables 2-194+ are the printed fallback",
        },
    }
    if what in ("helholtz-parameters", "helmholtz-parameters"):
        return {
            "recommended": "CoolProp HEOS built-in (no retrieval needed)",
            "skill": None,
            "note": "the multiparameter parameters live inside CoolProp; "
                    "cite CoolProp (Bell et al. 2014) and the specific "
                    "fluid's equation-of-state reference",
        }
    if what not in routes:
        raise ValueError(f"unknown property {what!r}; available: "
                         f"{sorted(routes)}")
    entry = dict(routes[what])
    entry["property"] = what
    if compound:
        entry["compound"] = compound
    if context:
        entry["context"] = context
    return entry


def engine_choice(kind, conditions=None):
    """Which thermodynamic engine should a calculation use?

    Args:
        kind: 'teaching', 'pure-fluid', 'mixture', 'complex-mixture',
            'second-law-analysis'.
        conditions: optional dict with pressure/temperature hints.

    Returns:
        dict with the recommended engine, the fallback chain and the
        reason. The engines are: 'perry-equations' (this skill's Perry-
        anchored modules), 'coolprop-heos', 'coolprop-pcsaft', and the
        'pcsaft.py' transparent machinery.
    """
    choices = {
        "teaching": ("perry-equations",
                     "Perry-printed equations with printed examples as "
                     "anchors; switch to CoolProp only for comparison"),
        "pure-fluid": ("coolprop-heos",
                       "multiparameter Helmholtz EOS is design-grade; "
                       "perry-equations (Pitzer/cubic) as the transparent "
                       "cross-check"),
        "mixture": ("coolprop-heos",
                    "CoolProp mixture Helmholtz model; SRK/PR from this "
                    "skill as the rough cross-check"),
        "complex-mixture": ("coolprop-pcsaft",
                            "PC-SAFT handles polar/associating and "
                            "high-pressure mixture states where cubic EOS "
                            "fail; cross-validate against coolprop-heos "
                            "via cross_validate()"),
        "second-law-analysis": ("perry-equations",
                                "lost-work analysis is arithmetic on "
                                "stream properties - use the same source "
                                "for H and S of every stream"),
    }
    if kind not in choices:
        raise ValueError(f"unknown kind {kind!r}; available: {sorted(choices)}")
    engine, reason = choices[kind]
    return {"engine": engine, "reason": reason, "kind": kind,
            "conditions": conditions}
