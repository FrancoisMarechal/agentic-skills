---
name: perry-bulk-solids-handling
description: Handling of bulk solids and packaging from Perry's Chemical Engineers' Handbook 7th ed. Section 21 - screw-conveyor capacity and motor sizing (Tables 21-5/21-6), belt-conveyor lump-size rules, pneumatic-conveying air velocities (Table 21-13), Jenike bin and hopper flow criteria (mass vs funnel flow, arch strength vs induced stress, conical outlet approximation), and multiwall paper-bag sizing (bag volume, correction factors, tube dimensions). Use when selecting or sizing conveyors, specifying bins/hoppers for reliable gravity flow, estimating pneumatic conveying air requirements, or sizing product bags, with every table and equation cited to Perry (page).
---

# perry-bulk-solids-handling

Chemical engineering data and methods from **Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 21 "Handling of Bulk Solids and Packaging of Solids and Liquids"** (Grantges J. Raymus), applied to bulk-solids handling and packaging. Every function docstring cites the Perry table or rule and its printed page.

## Sources
- Perry's Chemical Engineers' Handbook, 7th ed., Sec. 21 (pp. 21-1 to 21-76).
- Sub-references printed in Perry: Jenike, "Gravity Flow of Bulk Solids", Univ. of Utah Bull. 108 (1961) and Bull. 123 (1964); FMC Corporation and Fairfield Engineering conveyor data; Flotronics pneumatic-conveying data.

## Functions (AGIR workflow)

### 1. Explain theory (ANALYSE)
Explain the capacity definitions of handling equipment (instantaneous, hourly, shift rates, p. 21-3) and why they matter in vendor guarantees; conveyor selection factors (p. 21-4, Tables 21-1 to 21-4); mass flow vs funnel flow in bins and the Jenike criterion (pp. 21-27 to 21-30); and the physical-distribution systems concept (p. 21-3).

### 2. Apply problem-solving (GENERATE)
Work handling problems with `scripts/conveyors.py` and `scripts/bins_packaging.py`:
- Screw conveyor capacity vs diameter/speed/loading from Table 21-5 and motor hp vs length from Table 21-6 (both digitized exactly as printed, interpolation for preliminary design).
- Belt-conveyor lump-size rules (p. 21-8).
- Pneumatic conveying entry air velocity vs bulk density (Table 21-13); the five design nomographs are charts and are not digitized.
- Jenike flow/no-flow criterion and the printed conical-outlet approximation (with its units inconsistency flagged).
- Bag sizing: required volume, Table 21-24 correction factors, pasted-valve tube dimensions (Perry Example 1, pp. 21-48).

### 3. Program literate code + data (INTERPRET)
Printed tables are digitized exactly (including the non-round implied maximum rpm of Table 21-5 and the printed Example 1 anchor values 2470/1.07/2650/30/21.3). The printed formula B = 22f/alpha (p. 21-30) is reproduced as-is with its dimensional inconsistency flagged rather than silently corrected.

### 4. Teach students (REPORT)
Use `teaching/questions.md` for Socratic questioning on conveyor selection, bin flow, and packaging.

## Honesty rules
- Belt-conveyor power, bucket elevators and the pneumatic-conveyor nomographs are chart/manufacturer data in the handbook and are not digitized; no power formula is invented for them.
- Table 21-6 horsepowers are for a 50 lb/ft3 material of average conveyability: scale with caution outside that basis, per Perry's own footnotes.
