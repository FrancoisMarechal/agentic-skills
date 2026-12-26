---
name: perry-solid-solid-ops
description: Solid-solid operations from Perry's Chemical Engineers' Handbook 7th ed. Section 19 - sampling of dry solids and slurries (Gy fundamental sampling theory, Gayle screen-size model, moisture sampling, mechanical cutter increment calculations), solids mixing statistics (Lacey random-mixture variance, F-test homogeneity, multicomponent variance), and screening performance (Tyler undersize/oversize efficiency, Taggart efficiency). Use when estimating minimum sample weights, designing mechanical samplers, evaluating solids-mix uniformity, or computing screen efficiency, with every equation cited to Perry (equation number and page).
---

# perry-solid-solid-ops

Chemical engineering methods and data from **Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 19 "Solid-Solid Operations and Equipment"** (sampling by Harrison Cooper; mixing by Richard Hogg; screening performance formulas on p. 19-23), applied to solid-solid process operations. Every function docstring cites the Perry equation number and printed page and states its validity.

## Sources
- Perry's Chemical Engineers' Handbook, 7th ed., Sec. 19 (pp. 19-1 to 19-63).
- Sub-references printed in Perry: Gy, Sampling of Particulate Materials (1979); Pitard, Pierre Gy's Sampling Theory and Practice (1995); Gayle, U.S. Bureau of Mines R.I. 4993 (1952); Lacey, Trans. Inst. Chem. Eng. 21, 52 (1943); Taggart, Handbook of Mineral Dressing.

## Functions (AGIR workflow)

### 1. Explain theory (ANALYSE)
Explain why sampling particulate solids is fundamentally different from sampling liquids (inherent heterogeneity, Perry p. 19-4), the Gy sampling-theory factors (f, g, b, d), the principle of through-stream extraction and cutter design criteria (pp. 19-6 to 19-8), the random-mixture (Lacey) model of solids mixing and the two-level micro/macro-homogeneity procedure (p. 19-11), and the ambiguity of "screen efficiency" (p. 19-23).

### 2. Apply problem-solving (GENERATE)
Work sampling, mixing and screening problems with `scripts/sampling.py` and `scripts/mixing_screening.py`:
- Minimum sample weight for composition quality control (Gy, p. 19-5, with top-size scaling of the mineral factor).
- Error vs sample size (W1V1 = W2V2), screen-size sample weight (Gayle), surface-moisture sample weight.
- Cutter increments for linear traversing, rotary slurry and cross-belt samplers (Perry Examples 5-7, p. 19-9).
- Random-mixture expected variances (Eqs. 19-1 to 19-4) and the F-ratio homogeneity test.
- Screen efficiencies (Eqs. 19-5, 19-6, Taggart) with a mass-balance validation check.

### 3. Program literate code + data (INTERPRET)
All seven printed examples of the Perry sampling subsection are implemented as validation anchors (Example 1: 1000 t bentonite; Examples 5-7: 1.38 lb, 0.055 gal, 1.93 kg increments). Documented handbook inconsistencies are preserved, not hidden: Perry Example 1 prints 110 kg while its own equation evaluates to 119 kg; Example 6 prints 0.055 gal vs 0.0556.

### 4. Teach students (REPORT)
Use `teaching/questions.md` for Socratic questioning on sampling theory, mixing statistics, and screening.

## Honesty rules
- The gravity-concentration, dense-media, magnetic/electrostatic and flotation subsections of Sec. 19 are qualitative/equipment-oriented in the 7th edition and are not implemented as numeric methods; only the printed quantitative models (sampling, mixing statistics, screening efficiency) are coded.
- Perry's printed rounding inconsistencies (Example 1 and 6) are documented in tests and docstrings rather than corrected silently.
