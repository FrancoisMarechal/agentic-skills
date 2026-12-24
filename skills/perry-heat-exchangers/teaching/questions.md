# Teaching question bank: heat-exchanger thermal design (Perry Sec. 11)

Socratic questions for students, each tagged with the Perry section that
answers it and an expected answer outline. Use them in the **Teach** function:
ask first, let the student commit to an answer, then reveal and correct.

## Conceptual (A - Analyse level)

**Q1.** Your process needs to cool a stream from 120 °C to 50 °C with cooling
water available at 25 °C. Why is it impossible to reach 50 °C with water
leaving at 45 °C in a *cocurrent* exchanger, and what does the countercurrent
arrangement change?
*(Perry p. 11-4/11-5, Fig. 11-1)* — Cocurrent flow forces the cold outlet
below the hot outlet everywhere; the terminal difference vanishes
asymptotically. Countercurrent flow keeps a finite ΔT at both ends, so the
LMTD is defined and heat can flow "downhill" along the whole length.

**Q2.** Why does Perry reject designs with F_T < 0.75 even when the
arithmetic seems to work?
*(p. 11-5)* — Low F_T means the MTD assumptions (uniform thermal history)
are badly violated by the bypassing of a baffled shell; small violations
make the exchanger inefficient and possibly thermodynamically inoperable,
and the chart becomes inaccurate.

**Q3.** Give two reasons why the overall coefficient U must be referred to a
specific area (inside or outside) and what happens if you mix them.
*(p. 11-4, Eq. 11-2)* — The resistances sit on different areas: h_i acts on
A_i, h_o on A_o, the wall on the log-mean area. Mixing bases inflates or
deflates U by the ratio A_o/A_i; the design area then comes out wrong by the
same factor.

**Q4.** What are the five assumptions behind computing an MTD from terminal
temperatures only?
*(p. 11-4)* — Equal thermal history of all fluid elements, steady state,
constant cp (or isothermal phase change), constant U, negligible heat losses.

## Applied numerical (G - Generate level)

**Q5.** A stream must be cooled 120→50 °C against water 25→45 °C. Compute
the countercurrent LMTD, then decide whether a 1-2 exchanger is acceptable.
*(Expected: LMTD = 50/ln 3 = 45.5 K; R = 3.5, S = 0.211, F_T ≈ 0.87 > 0.75,
acceptable but a 2-shell design is safer.)*

**Q6.** Using the typical U for kerosene/water (Perry Table 11-3), estimate
the area for a 210 kW duty with the MTD of Q5.
*(Table 11-3: 25-50 Btu/h·ft²·°F with 0.005 dirt → take U ≈ 0.2-0.25 kW/m²·K;
A ≈ 210/(0.225 × 39.4) ≈ 24 m².)*

**Q7.** The exchanger of Q5-Q6 has 0.005 (h·ft²·°F)/Btu of total dirt.
Convert this fouling resistance to SI and estimate by how many percent the
*clean* required area would decrease.
*(8.8×10⁻⁴ m²·K/W; clean U rises by roughly 1/(1 − U_fouled·R_d) ≈ 20-25%,
so the clean area is about 20% smaller.)*

## Rating and interpretation (I - Interpret level)

**Q8.** In the Delaware method, why is the shell-side coefficient multiplied
by J_c, J_l, J_b and J_r, and what physical imperfections do they represent?
*(pp. 11-9)* — Baffle configuration/window flow (J_c), tube-to-baffle and
shell-to-baffle leakage (J_l), bundle bypass lanes (J_b), adverse temperature
gradient at low Re (J_r). They correct the ideal-tube-bank value for real
construction clearances.

**Q9.** Why can the same exchanger be "undersized" in the fouled condition
yet "oversized" in clean service, and why is that a problem for a
steam-heated exchanger?
*(p. 11-24)* — Fouling lowers U and raises ΔP; an oversurfaced clean
exchanger may not reach the design MTD split (temperature pinch) and
controls poorly. Oversurfacing can be "almost as much a problem as
undersizing".

**Q10.** When would you recommend an extended-surface (finned) design to
*mitigate fouling*, rather than just raising velocity?
*(p. 11-23, p. 11-22)* — Temperature-driven fouling (polymerization,
precipitation, freezing) is reduced by lowering the wall-to-bulk temperature
difference; fins reduce the surface ΔT even at moderate h, and reduce the
sensitivity to any fouling that does occur.

## Common mistakes to diagnose

- Using the arithmetic mean of terminal ΔTs instead of the LMTD (large error
  when the ratio exceeds ~2: compare Q5 by hand).
- Applying a countercurrent LMTD to a 1-2 exchanger without F_T (up to ~15%
  optimistic).
- Forgetting that Table 11-3 U values already include dirt; adding fouling
  twice double-counts.
- Sizing with cp at the wrong temperature for viscous oils; use mean or
  caloric temperatures (Perry p. 11-5 footnote, Colburn method).
