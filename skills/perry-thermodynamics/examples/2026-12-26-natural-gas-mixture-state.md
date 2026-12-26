# Example 2026-12-26: Thermodynamic state of a natural-gas mixture, three engines

Validated worked example with AGIR trace, following the template of the
perry-* skill collection. Sources: Perry 7th ed. Sec. 4 (equations and
anchors), CoolProp (open-source library, Bell et al. 2014), Gross &
Sadowski (2001) for PC-SAFT.

## ANALYSE
A natural-gas-like mixture (70% methane, 20% ethane, 10% propane, mole
basis) at 250 K and 20 bar must be evaluated for Z, density and component
fugacity coefficients. Question: which engine, and where do the compound
properties come from?

## GENERATE
**Engine selection (property_routing.engine_choice)**: a mixture at
moderate pressure -> CoolProp HEOS as the design-grade engine, with the
Perry-route SRK/PR cubic EOS as the transparent cross-check; if the
composition were polar/associating or the pressure much higher, the
choice would move to CoolProp's PC-SAFT backend
(engine_choice('complex-mixture')).

**Compound properties (property_routing.route)**: critical constants and
acentric factors for the cubic cross-check route to
chemical-compound-properties (DIPPR/NIST; Perry Table 2-164, p. 2-136, as
the printed fallback); CoolProp HEOS carries its own multiparameter
parameters (no retrieval, cite CoolProp and the fluid EOS reference);
PC-SAFT parameters (m, sigma, epsilon/kB, k_ij) route to published
parameter tables or fitting, or to CoolProp's built-in PC-SAFT database.

**Calculation chain**:
1. CoolProp HEOS (coolprop_bridge.mixture_props): Z and density for the
   methane-ethane-propane state (run where CoolProp is installed; the
   adapter refuses with install instructions otherwise).
2. Perry cross-check (residual_properties.cubic_z with PR): per-component
   Z at the mixture temperature/pressure using the mixing rules - the
   Perry Sec. 4 machinery as the transparent sanity check.
3. PC-SAFT (coolprop_bridge.pcsaft_props or pcsaft.py with verified
   parameters): for the complex-mixture extension; cross_validate()
   reports the HEOS-vs-PC-SAFT Z difference as itself information about
   the system and parameter quality - neither engine is silently trusted.

## INTERPRET
The three-engine contract: Perry equations teach and anchor (every number
citable to an equation and page); CoolProp HEOS gives design-grade
multiparameter accuracy for its supported fluids and mixtures; PC-SAFT
extends to systems where cubic EOS fail, with parameters that are always
provenance-tracked (published tables, fits, or CoolProp's database). The
Gibbs partial-molar identity (validated in the pcsaft tests) guarantees
the fugacity machinery, whatever coefficient set is plugged in.

## REPORT
Scripts: scripts/coolprop_bridge.py, scripts/pcsaft.py,
scripts/property_routing.py, scripts/residual_properties.py. Tests:
tests/test_pcsaft_coolprop.py - the BMCSL hard-sphere machinery exactly
matches the Carnahan-Starling pure limit, Z matches the CS factor, the
hard-chain decomposition and fugacity Gibbs identity hold, the
ideal-gas limits hold, unverified dispersion coefficients are refused,
CoolProp tests run when installed (with a Pitzer cross-check for
methane) and skip cleanly otherwise, and the routing chain (including
the k_ij = 0 assumption flag) is verified.
