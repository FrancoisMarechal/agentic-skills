# Example 2026-12-26: Water property anchors for a drying calculation

Validated worked example with AGIR trace, following the template of the
perry-* skill collection. Source: Perry 7th ed., Sec. 2, Tables 2-5/2-28.

## ANALYSE
A solids-drying calculation needs trustworthy water anchors: the vapor
pressure at ambient and at the wet-bulb region, and the density for
liquid-phase loads, each with a table citation. Question: what values
does the handbook itself print, and how closely does the perry-drying
psychrometry module's vapor-pressure fit agree?

## GENERATE
From the digitized tables (integer degrees Celsius, as printed):
- Psat(0) = 4.579 mmHg (608 Pa); Psat(25) = 23.756 mmHg (3167 Pa);
  Psat(50) = 92.51 mmHg; Psat(100) = 760.00 mmHg (101325 Pa, exact).
- rho(0) = 999.839; rho(4) = 999.972 (the maximum); rho(20) = 998.204;
  rho(100) = 958.365 kg/m3.
- Interpolated example: Psat(25.5) between the printed 23.756 (25 C) and
  25.209 mmHg (26 C).

## INTERPRET
Every anchor carries a table citation (2-5 or 2-28, page 2-49 or
2-91/92). The tests additionally verify the physical structure of the
tables: vapor pressure strictly increasing, density decreasing above 4 C,
the maximum exactly at 4 C, and refusal of extrapolation outside 0-100 C.
The perry-drying psychrometry module's Antoine-family fit agrees with
these printed values to about 0.5 percent - the documented deviation of
that fit, for which this table is now the citable reference.

## REPORT
Script: scripts/water_properties.py (vapor_pressure, vapor_pressure_pa,
density, max_density_temperature); validated in
tests/test_physical_data.py (all printed anchors, monotonicity,
completeness 0..100 C, range refusal).
