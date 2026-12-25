# Teaching question bank: membrane separations (Perry Sec. 22)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why does the membrane industry obsess over making the separating
layer as thin as possible, and why is the separation quality nearly
independent of thickness?
*(Perry p. 22-39)* - The rate is inversely proportional to z but the
selectivity (permeability ratio) is not: a thinner skin gives more flux
at the same separation, which is why commercial membranes are asymmetric
composites.

**Q2.** Contrast the transport mechanisms of Fig. 22-48: which membranes
are porous and which are solution-diffusion?
*(Perry p. 22-39)* - MF/UF are porous (viscous flow, 3 nm-3 um pores);
gas, RO, NF, ED and pervaporation membranes are nonporous
solution-diffusion (or ionic conduction); NF is probably charged-porous.

**Q3.** What is the difference between rejection and separation factor,
and why is C_f measured in the bulk rather than at the membrane?
*(Perry Eqs. 22-63/22-64, p. 22-39)* - R = 1 - C_p/C_f is a rate-based,
nonequilibrium quantity (RO/NF trade term); alpha compares composition
ratios on both sides. The bulk-feed convention simplifies yield and
material-balance work; the wall concentration follows from Eq. (22-91).

**Q4.** In the pressure-independent UF regime, why does raising the
pressure not raise the flux, and what does Eq. (22-86) say controls it
instead?
*(Perry p. 22-54)* - The wall (gel) concentration is invariant: flux
becomes mass-transfer limited, scaling as Q^0.8 D^0.7/(d^1.8 v^0.5) in
turbulent cross flow - cross-flow velocity and channel geometry govern.

**Q5.** What is fouling (vs compaction), and why does Perry call a
fouling decline "irreversible" even though cleaning restores output?
*(Perry p. 22-40)* - Fouling is a decline from interaction with feed
components not recovered by restoring the previous process conditions
(though cleaning helps); compaction is polymer creep - permanent but
not fouling.

## Applied numerical (G - Generate level)

**Q6.** Convert a 25 gfd RO membrane flux into lmh and um/s.
*(Table 22-15: 25 x 1.6976 = 42.4 lmh; 25 x 0.4715 = 11.8 um/s.)*

**Q7.** A membrane is characterized at C_bulk = 10 g/L with
k = 5e-6 m/s and J = 5e-6 m/s. What is the wall concentration
(C_perm ~ 0), and what is the polarization multiplier?
*(Eq. 22-91: C_wall = 10 exp(1) = 27.2 g/L; multiplier e ~ 2.72.)*

**Q8.** For a gel concentration of 250 g/L, bulk 25 g/L and
k = 2e-6 m/s, what is the limiting UF flux?
*(J = k ln(250/25) = 2e-6 x ln 10 = 4.6e-6 m/s = 16.6 lmh.)*

**Q9.** A brine feed at 0.5 N: what osmotic pressure must the RO
pressure exceed, and what at 50% conversion?
*(Perry p. 22-50 anchor: ~2.5 MPa inlet, ~5 MPa concentrate; van't Hoff
with i = 2 reproduces both within 2%.)*

## Interpretation (I - Interpret level)

**Q10.** Your UF plant flux declined 20% in a week at constant pressure.
The pilot curve says the system is pressure-independent. Diagnose and
prescribe.
*(Perry pp. 22-40/22-54)* - Fouling (or feed change raising C_bulk or
lowering k): clean the membrane, check the feed, and verify the
operating point on the characteristic curve; raising pressure will not
restore mass-transfer-limited flux - raise cross-flow velocity or
backwash instead.

## Common mistakes to diagnose

- Using feed-side rather than bulk-feed concentration for rejection
  (Perry convention, p. 22-39).
- Ignoring polarization: the rejection you measure at high J/k is the
  boundary layer's, not the membrane's (p. 22-53).
- Expecting more pressure to fix a gel-limited UF flux (Eq. 22-86).
- Forgetting that the RO concentrate osmotic pressure is roughly twice
  the inlet value at 50% conversion (p. 22-50).
