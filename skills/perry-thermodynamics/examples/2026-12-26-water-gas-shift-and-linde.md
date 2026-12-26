# Example 2026-12-26: Water-gas shift equilibrium and Linde lost-work analysis

Validated worked example with AGIR trace, following the template of the
perry-* skill collection. Source: Perry 7th ed., Sec. 4, Examples 2 and 4.

## ANALYSE
Two generic thermodynamic questions: (a) the equilibrium composition of
CO + H2O -> CO2 + H2 at 1000 K, 1 atm, fed 3 mol CO, 1 mol H2O, 2 mol CO2
per mol H2 (Perry Example 2); (b) the work analysis of a simple Linde air
separation unit with the printed state table (Perry Example 4).

## GENERATE
**(a) Reaction equilibrium (Eqs. 4-343/4-345, p. 4-32):**
K = exp(-(-2680)/(8.314 x 1000)) = 1.3806 (Perry prints 1.38).
With nu = 0 the pressure factor drops out:
(2+eps)(1+eps)/((3-eps)(1-eps)) = 1.3806 -> eps = 0.2545.
NOTE: Perry prints eps = 0.258; the printed equation with the printed
inputs evaluates to 0.2545, and Perry's printed mole fractions
(y_CO = 0.391, y_H2O = 0.106, y_CO2 = 0.323, y_H2 = 0.180) are consistent
with the equation value - a handbook rounding difference, documented in
the tests rather than fudged.

**(b) Lost-work analysis (Eqs. 4-360/4-367, p. 4-35/36):**
Nitrogen balance: x = 0.8636 mol N2 product, 0.1364 mol O2.
Delta(Hm) = -144 J, Delta(Sm) = -2.4453 J/K ->
W_ideal = -144 - 300 x (-2.4453) = 589.6 J (printed: 589.6).
Lost work per unit (T0 Delta S - Q, with the heat leaks INTO the units):
compressor/cooler 5221.0 J, exchanger 2060.9 J (printed 2063.4),
rectifier 7297.8 J (printed 7297.0). Work analysis vs Ws = 15171 J:
3.9 / 34.4 / 13.6 / 48.1 percent - all four printed percentages
reproduced.

## INTERPRET
The shift reaction at these conditions converts only about a quarter mole
per 7 mol mixture: Le Chatelier says only temperature moves nu = 0
reactions. The Linde analysis localizes the destruction of work: the
rectifier alone wastes 48 percent, the compressor 34 percent - a
second-law diagnosis invisible to an energy balance.

## REPORT
Scripts: scripts/vle_reaction.py (equilibrium_constant,
single_reaction_extent, ideal_work, lost_work); validated in
tests/test_thermodynamics.py together with Example 1 (phase rule),
the Pitzer correlation identities, the cubic-EOS polynomial-residual
checks and the finite-difference verification of the flagged dB1/dTr
exponent.
