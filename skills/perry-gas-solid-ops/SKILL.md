---
name: perry-gas-solid-ops
description: Gas-solid operations and equipment from Perry's Chemical Engineers' Handbook 7th ed. Section 17 - fluidized-bed design (Geldart classification context, Wen-Yu minimum fluidizing velocity, Richardson-Zaki particulate fluidization, entrainment, gas distributor pressure drop, cyclone dip-leg seal height) and gas-solid separations (gravity settling chambers, cyclone cut diameter and five-loss pressure drop). Use when sizing fluidized beds, estimating U_mf or entrainment, designing gas distributors, seal legs, settling chambers or cyclones, with every equation cited to Perry (equation number and page).
---

# perry-gas-solid-ops

Chemical engineering methods and data from **Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 17 "Gas-Solid Operations and Equipment"** (Fluidized-Bed Systems by Mel Pell; Gas-Solid Separations by James B. Dunson), applied to sizing gas-solid process unit operations. Every function docstring cites the Perry equation number and printed page and states its validity.

## Sources
- Perry's Chemical Engineers' Handbook, 7th ed., Sec. 17 (pp. 17-1 to 17-55).
- Sub-references printed in Perry: Wen and Yu, AIChE J. 610-612 (1966); Geldart, Powder Technol. 7, 285-292 (1973); Richardson and Zaki, Trans. Inst. Chem. Eng. 32, 35 (1954); Zenz, API Manual on Disposal of Refinery Wastes, chap. 11 (1975) / PSRI method.

## Functions (AGIR workflow)

### 1. Explain theory (ANALYSE)
Explain the fluidization regime map (particulate, bubbling, turbulent, fast, transport; Perry Figs. 17-2 to 17-5), Geldart powder groups A/B/C/D (Fig. 17-1, not digitized), the role of the harmonic (surface-volume) mean particle size, the difference between U_mf and U_mb, why cyclone dip legs need sealing, and the six dust-collection mechanisms (Perry Table 17-2).

### 2. Apply problem-solving (GENERATE)
Work fluidized-bed and dust-collection sizing problems with `scripts/fluidization.py` and `scripts/cyclones.py`:
- U_mf from the Wen-Yu correlation (p. 17-4) and bed expansion via Richardson-Zaki (p. 17-4).
- Entrainment estimation by Geldart's K* method (p. 17-6) and gas-distributor pressure drop (p. 17-6).
- Cyclone dip-leg seal height, following Perry Example 1 (pp. 17-12/13).
- Gravity settling chamber efficiency and minimum collected size (Eqs. 17-1, 17-2, pp. 17-26/27).
- Cyclone theoretical cut size (p. 17-28) and five-loss pressure drop (pp. 17-28/29).

### 3. Program literate code + data (INTERPRET)
Every script is executable documentation: the docstring carries the Perry equation number, page, and validity; chart-only information (Figs. 17-38, 17-39, 17-40/41, TDH Fig. 17-8) is deliberately NOT digitized and must be supplied as measured/handbook-read inputs. Tests anchor every printed number Perry provides (notably the seal-leg Example 1).

### 4. Teach students (REPORT)
Use `teaching/questions.md` for Socratic questioning on fluidization regimes, entrainment, and cyclone design.

## Honesty rules
- Figures 17-1 (Geldart), 17-8 (TDH), 17-38 (N_s), 17-39 (grade efficiency), 17-40/41 (loading effect), 17-42 (pressure-drop loading correction) are charts and are not digitized: no numbers are invented for them.
- The handbook scan shows a typographical/OCR corruption in the Ar definition (p. 17-4) and in the K* prefactor (p. 17-6); the accepted physical form is documented in the docstrings.
