---
name: perry-physical-data
description: GENERIC skill - printed physical and chemical data tables from Perry's Chemical Engineers' Handbook 7th ed. Section 2, starting with the water tables (vapor pressure of liquid water 0-100 C from Table 2-5 in mmHg, density of water 0-100 C from Table 2-28 in kg/m3, digitized exactly as printed with interpolation), plus explicit routing rules for the rest of Section 2 (solubilities, solution vapor pressures, critical constants, latent heats, heat capacities, thermodynamic property tables) and for the chemical-compound-properties skill. Use when any calculation needs water properties or a Perry-printed data table, with every value cited to Perry (table number and page).
---

# perry-physical-data

Printed data from **Perry's Chemical Engineers' Handbook, 7th ed. (1999), Section 2 "Physical and Chemical Data" (P. E. Liley et al.)**. This is a **generic** data-access skill: it serves every other skill that needs property data rather than one unit operation.

## Sources
- Perry Sec. 2; Table 2-5 source as printed by Perry: Holborn, Scheel and Henning, Wärmetabellen (1909).

## Functions (AGIR workflow)

### 1. Explain theory (ANALYSE)
Why printed handbook tables remain the citable reference for water properties; the precision of a table (here integer degrees Celsius) and what linear interpolation between printed points does and does not promise; why extrapolation beyond a printed range is refused rather than fudged.

### 2. Apply problem-solving (GENERATE)
- `scripts/water_properties.py`: vapor pressure of liquid water (Table 2-5, p. 2-49, mmHg, with a Pa conversion), density of water (Table 2-28, pp. 2-91/92, kg/m3), linear interpolation between printed points, refusal outside 0-100 C, and the 4 C maximum-density anchor.
- Routing rules for the rest of Sec. 2: solubilities (Tables 2-120+), solution vapor pressures, critical constants (Table 2-164), latent heats (2-190/193), heat capacities (2-194+), full thermodynamic property tables (2-226+) - use the handbook directly, or the chemical-compound-properties skill for estimation.

### 3. Program literate code + data (INTERPRET)
The tables are digitized exactly as printed, at printed precision (101 integer-C entries each); the tests anchor the printed values themselves (4.579 mmHg at 0 C, 760.00 at 100 C, 999.839 kg/m3 at 0 C, 999.972 maximum at 4 C, 958.365 at 100 C), check monotonicity, and enforce completeness and range refusal.

### 4. Teach students (REPORT)
`teaching/questions.md`.

## Honesty rules
- Only printed numbers are digitized; no fitted equation silently replaces the table (the perry-drying psychrometry module keeps its own vapor-pressure fit with its documented ~0.5 percent deviation, and this table is the citable reference against which such fits are checked).
- Extrapolation outside 0-100 C raises an error; the rest of Section 2 (374 printed pages) is routed, not guessed.
