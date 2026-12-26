---
name: perry-size-reduction
description: Size reduction and size enlargement from Perry's Chemical Engineers' Handbook 7th ed. Section 20 - particle-size distribution models (log-normal, Gates-Gaudin-Schuhmann, Rosin-Rammler, Gaudin-Meloy, with least-squares fitting), energy laws (Kick, Rittinger, Bond with work-index table and correction factors), and mill-circuit simulation by the population balance (batch grinding Euler/matrix method, Reid analytical solution, classifier selectivity, closed-circuit recycle ratio). Use when characterizing particle-size distributions, estimating grinding energy or work indices, or simulating milling circuits, with every equation cited to Perry (equation number and page).
---

# perry-size-reduction

Chemical engineering methods and data from **Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 20 "Size Reduction and Size Enlargement"** (particle-size analysis by Terry Allen; principles of size reduction by Richard H. Snow), applied to particle characterization and grinding-circuit calculations. Every function docstring cites the Perry equation number and printed page and states its validity.

## Sources
- Perry's Chemical Engineers' Handbook, 7th ed., Sec. 20 (pp. 20-1 to 20-89).
- Sub-references printed in Perry: Reid, Chem. Eng. Sci. 20, 953-963 (1965); Bond, Trans. AIME 193, 484 (1952); Rosin and Rammler (1933); Gaudin and Meloy (1962); Schumann, AIME TP 1189 (1940).

## Functions (AGIR workflow)

### 1. Explain theory (ANALYSE)
Explain why size-distribution data are reduced to straight-line laws (Eqs. 20-1 to 20-4, p. 20-5) and the caution Perry attaches to double-log fitting; the Walker general energy law (Eq. 20-10) and its special cases Kick (20-11), Rittinger (n=2) and Bond (20-13); why Perry calls the energy laws "mainly of historical interest" yet still useful for rough mill sizing via the work index; and how the population balance (Eqs. 20-21 to 20-29) separates grinding into a rate function S and a breakage function B.

### 2. Apply problem-solving (GENERATE)
Work particle characterization and grinding problems with `scripts/distributions.py`, `scripts/energy.py`, `scripts/mill_simulation.py`:
- Fit and evaluate size-distribution models, round-trip tested on Perry Table 20-1 data.
- Bond energy with dry/open-circuit/fine-product corrections and the Eq. 20-14 crusher work-index estimate; work indices from the digitized Table 20-4 (Allis-Chalmers averages, 2088 tests).
- Batch grinding by the Euler/matrix method and by Reid's analytical solution (cross-validated against each other), classifier selectivity (Eq. 20-19) and the closed-circuit recycle ratio (Eq. 20-20).

### 3. Program literate code + data (INTERPRET)
Documented OCR ambiguities are flagged, not hidden: the Bond constant prints as "100 Ei" in the scan while the standard Bond factor is 10 (the implemented choice, with rationale); Perry's printed Eq. 20-12 and Eq. 20-27 have typesetting duplications/garbling and the forms consistent with the general law / the balance equation are implemented and cross-validated. No printed numeric example exists for the batch grinding equations; validation is by Euler-vs-Reid cross-validation and mass conservation.

### 4. Teach students (REPORT)
Use `teaching/questions.md` for Socratic questioning on distributions, energy laws and mill simulation.

## Honesty rules
- Table 20-4 work indices are printed averages: Perry's caution ("individual variations ... may be quite large") is enforced by raising an error rather than guessing for unknown materials.
- The size-enlargement half of Sec. 20 (agglomeration, granulation, compaction, Eqs. 20-47/48 Stokes numbers) is not implemented in this skill; chart-based and equipment-oriented content is left to the handbook.
