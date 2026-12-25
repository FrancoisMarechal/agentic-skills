# Teaching question bank: ideal reactor design (Perry Sec. 7)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why is a single large CSTR always bigger than a PFR for the same
positive-order conversion duty?
*(Perry pp. 7-17/7-19, Example 9)* - The CSTR runs entirely at the final
(lowest) concentration, the PFR sees the whole concentration profile;
rate is proportional to C^n so the mixed tank spends its volume at the
worst rate.

**Q2.** Why does adding identical CSTR stages in series reduce total
volume, and why does Perry recommend only 3 to 6?
*(Perry p. 7-17)* - The cascade approaches plug flow (Eq. 7-81 ->
exp(-k t) as n grows); the volume benefit drops off sharply while
agitators, pumps and controls add cost per stage.

**Q3.** In what sense is the PFR the limit of an infinite CSTR battery,
and what equation makes this visible?
*(Perry p. 7-17, Eqs. 7-81/7-83)* - Eq. (7-81) with n -> inf becomes
exp(-k t), the PFR solution; Eq. (7-83) for consecutive reactions is
derived as that same limit.

**Q4.** Why can a CSTR be used to measure reaction rates without
integrating anything?
*(Perry Eq. 7-76)* - At steady state, r_a = (C_a0 - C_a)/t: the tank
balance *is* the rate equation evaluated at the outlet conditions.

**Q5.** What makes a batch reactor's time equal to a PFR's space time,
and when does the equality fail?
*(Perry Table 7-5 vs 7-7)* - Constant density: both integrate
dC/(k C^n) over the same concentration span. It fails with gas-phase
expansion (changing volumetric flow) or variable temperature.

## Applied numerical (G - Generate level)

**Q6.** A first-order reaction (k = 0.2 1/s) must go from C0 = 2.0 to
C = 0.2 kmol/m3. Compute the batch/PFR time.
*(t = ln(10)/0.2 = 11.5 s.)*

**Q7.** Compute the single-CSTR space time for the same duty, and the
ratio to the batch volume.
*(t = (2 - 0.2)/(0.2*0.2) = 45 s; ratio = 45/11.5 = 3.9 - Perry's table
value for C0/C = 10, n = 1.)*

**Q8.** How much total volume do 5 identical CSTR stages need for the
same duty?
*(Perry Example 9: ratio 1.27 -> t_total = 1.27 * 11.5 ~ 14.6 s vs
45 s for one tank.)*

**Q9.** In a PFR with A -> B -> C (k1 = 0.3, k2 = 0.1 1/s), at what time
is B maximal, and what is B/A0 there?
*(t* = ln(k2/k1)/(k2 - k1) = 5.5 s; B*/A0 = (k1/k2)^(k2/(k2-k1)) ~
0.53 - the selectivity sweet spot for intermediate recovery.)*

## Interpretation (I - Interpret level)

**Q10.** Your process needs the intermediate B from A -> B -> C.
Compare a single CSTR and a PFR at the t* of Q9. Which do you choose and
why?
*(Perry pp. 7-17/7-19)* - The PFR: it reaches a higher B peak (the CSTR
smears residence times, cutting the maximum and over-converting part of
the feed to C); operated at t*, it maximizes B yield.

## Common mistakes to diagnose

- Inventing rate constants or reaction orders: they come from data
  (CSTR rates via Eq. 7-76, batch integrals, half-times).
- Applying concentration-based forms to gas-phase reactions with
  expansion (Perry p. 7-17 density note).
- Forgetting the 3-to-6 stage economic band when designing cascades.
- Confusing space time with residence time in non-ideal vessels (RTD,
  Perry p. 7-24).
