---
name: perry-thermodynamics
description: GENERIC skill - thermodynamic property evaluation and equilibrium from Perry's Chemical Engineers' Handbook 7th ed. Section 4 (Van Ness & Abbott), extended with CoolProp (multiparameter Helmholtz EOS for pure fluids and mixtures) and PC-SAFT (Gross & Sadowski 2001, complex mixture states) - Pitzer generalized correlation (Z, fugacity coefficient, residual enthalpy and entropy), SRK and Peng-Robinson cubic equations of state, phase rule, vapor/liquid equilibrium by the gamma/phi approach with Poynting factors and Margules activity coefficients, Gibbs/Duhem consistency, chemical-reaction equilibrium constants and extents, ideal work, lost work and work analysis of processes, plus the compound-property routing chain (printed Perry tables, chemical-compound-properties skill, PC-SAFT parameter retrieval and fitting). Use for any thermodynamic property, VLE, reaction equilibrium, complex mixture state or second-law analysis, with every equation cited to Perry (equation number and page) or to the open-source source (CoolProp, Gross & Sadowski).
---

# perry-thermodynamics

Chemical engineering methods from **Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 4 "Thermodynamics" (Hendrick C. Van Ness and Michael M. Abbott)**. This is a **generic** skill: it serves every other skill that needs property relations or equilibrium, rather than one unit operation.

## Sources
- Perry Sec. 4, pp. 4-1 to 4-36; sub-references printed by Perry: Smith, Van Ness & Abbott, Introduction to Chemical Engineering Thermodynamics, 5th ed. (1996); Prausnitz, Lichtenthaler & de Azevedo (1986); Soave (1972); Peng & Robinson (1976); Redlich & Kwong (1949).

## Functions (AGIR workflow)

### 1. Explain theory (ANALYSE)
The five postulates (pp. 4-3/4), fundamental property relations and residual/excess properties (pp. 4-5 to 4-13), the hierarchy of property evaluation (virial, generalized correlations, cubic EOS), the gamma/phi VLE framework, reaction equilibrium via activities, and ideal/lost work as the second-law accounting of processes.

### 2. Apply problem-solving (GENERATE)
- `scripts/residual_properties.py`: Pitzer correlation (Eqs. 4-203 to 4-211, p. 4-20) for Z, ln phi, H^R, S^R; SRK/PR cubic EOS family (Eq. 4-230, p. 4-21) with robust root finding.
- `scripts/vle_reaction.py`: phase rule (Example 1), Poynting factor (4-281), Phi_i (4-283/284), Raoult's law, Margules activity coefficients (4-245/246), Gibbs/Duhem consistency test (4-289), equilibrium constant (4-343) and single-reaction extents (4-345), ideal work (4-360), lost work (4-367).
- `scripts/coolprop_bridge.py`: design-grade states via the open-source CoolProp library - pure fluids (HEOS multiparameter Helmholtz EOS), mixtures, and CoolProp's PC-SAFT backend (Gross & Sadowski model with its built-in parameter database) for complex mixture states; engine cross-validation (HEOS vs PC-SAFT); graceful refusal with install instructions when CoolProp is absent.
- `scripts/pcsaft.py`: transparent PC-SAFT equation machinery (Gross & Sadowski, Ind. Eng. Chem. Res. 40 (2001) 1244) - temperature-dependent segment diameters, Lorentz-Berthelot + k_ij mixing rules, BMCSL hard-sphere mixture (exactly validated against the Carnahan-Starling pure limit), hard-chain reference, dispersion term (I1/I2 series taking the published coefficient matrices as verified inputs), Z factor and fugacity coefficients (validated against the Gibbs partial-molar identity).
- `scripts/property_routing.py`: the compound-property chain - which source supplies each input (perry-physical-data for the printed water tables; chemical-compound-properties for DIPPR/NIST data, group-contribution estimation and PC-SAFT parameter retrieval/fitting; CoolProp built-ins), and the engine-choice contract per problem type (teaching / pure-fluid / mixture / complex-mixture / second-law analysis).

### 3. Program literate code + data (INTERPRET)
Validated on Perry's printed Examples 1 (phase rule, both cases), 2 (water-gas shift: K = 1.38, extent and the printed y's) and 4 (Linde air separation: ideal work 589.6 J, lost works 5221.0/2063.4/7297.0 J, work analysis 3.9/34.4/13.6/48.1 percent - all reproduced). The critical point of a cubic EOS is a triple root by construction; validation there uses EOS polynomial residuals instead. Documented handbook/OCR issues: the dB1/dTr exponent (4-211) is inconsistent with its own integral (flagged, self-consistent form implemented and finite-difference checked); Perry's Example 2 extent prints 0.258 where the printed equation gives 0.2545.

### 4. Teach students (REPORT)
`teaching/questions.md`.

## Engine selection (which calculator, when)
1. **Perry equations** (this skill's Perry-anchored modules): teaching, anchoring, citation discipline, transparent cross-checks.
2. **CoolProp HEOS** (via `coolprop_bridge.py`): design-grade pure fluids and mixtures (multiparameter Helmholtz EOS).
3. **CoolProp PC-SAFT** (via `coolprop_bridge.pcsaft_props`): complex mixture states - polar, associating, high-pressure - where cubic EOS fail.
4. **pcsaft.py transparent machinery**: when the equations themselves must be inspected, extended with custom parameters, or cross-validated.

The compound properties feeding any engine follow the `property_routing.py` chain: printed Perry tables -> chemical-compound-properties (DIPPR/NIST, group contribution, PC-SAFT parameter tables or fitting) -> CoolProp built-ins; every value carries its provenance.

## Honesty rules
- Interaction parameters k_ij and activity-coefficient parameters are experimental inputs, never invented; unknown materials raise errors.
- The critical region is ill-conditioned for cubic EOS by construction (flagged in docstrings and tests).
- PC-SAFT: the hard-chain machinery is validated offline against exact anchors (Carnahan-Starling limit, Gibbs partial-molar identity); the published dispersion coefficient matrices and pure-component parameters are NOT shipped unverified - they are passed in as arguments obtained from the Gross & Sadowski paper, from the CoolProp/ThermoPack source, or cross-validated against CoolProp's PC-SAFT backend. The association and polar terms are routed, not computed.
- CoolProp: when installed, its values carry the CoolProp citation (Bell, Wronski, Quoilin and Lemort, Ind. Eng. Chem. Res. 53 (2014) 2498) and the specific EOS reference of the fluid; no Perry citation is fabricated for CoolProp-sourced numbers, and no CoolProp number is passed off as a Perry number.
- Every compound property used in a calculation carries its provenance (printed table, database, estimation or fit) via the property_routing chain.
