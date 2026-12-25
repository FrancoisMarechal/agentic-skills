# Teaching question bank: leaching (Perry Sec. 18)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why is the "equilibrium" in leaching not a phase equilibrium,
and what does the equilibrium line look like on a y-x diagram?
*(Perry p. 18-55)* - Overflow and underflow share the same solvent: the
practical equilibrium is simply that the two liquids have the same
composition - a straight line of slope 1 through the origin. True
thermodynamic equilibrium would require all solute dissolved and
uniform.

**Q2.** What are underflow and overflow, and what are their trade
names?
*(Perry p. 18-55)* - Underflow: the solids plus retained solution
(pulp, marc in hydrometallurgy and oil-seed practice). Overflow: the
liquid extract (miscella, leachate, lixiviate).

**Q3.** Why does Perry warn that Eq. (18-42) usually fails for the
first stage, and what is the remedy?
*(Perry p. 18-59)* - The raw feed solids are not premixed to the
underflow retention: the first stage's entering underflow mass differs
from the constant value. Remedy: compute the first stage separately
and apply Eq. (18-42) to the stages after it.

**Q4.** Why does particle size create an optimum rather than "the
smaller the better"?
*(Perry p. 18-55)* - Smaller particles give more surface and shorter
internal diffusion paths (faster, more complete leaching) but slow
percolation, hinder solids separation and degrade product quality.

**Q5.** What is a practical tie line, and when do the tie lines
displace from vertical?
*(Perry p. 18-59)* - Tie lines connect the leaving overflow and
underflow compositions of a stage: vertical (same composition) at
practical equilibrium. Insufficient contact time or preferential
adsorption displaces them; experimentally measured displacements
represent real (non-ideal) stages.

## Applied numerical (G - Generate level)

**Q6.** A battery leaches 100 kg/h of inerts carrying 50 kg/h of
solution at 10% solute, with 100 kg/h fresh solvent; retention is
0.5 kg solution/kg inert. Compute a and O.
*(a = 50 kg/h; O = 50 + 100 - 50 = 100 kg/h.)*

**Q7.** For a = O (equal retention and overflow), what does one ideal
stage do to the solute fraction, and what does an N-stage battery
leave in the raffinate?
*(Each stage halves the driving profile: x_N = x_feed/(N+1).)*

**Q8.** With the Q6 duty and 5 ideal stages, what are the extract and
raffinate compositions?
*(Run the model: x_1 ~ 0.0016 (raffinate), extract ~ 0.049 - recovery
~ 99% of the solute.)*

**Q9.** How many ideal stages for a raffinate at 1.7% of the feed
solute fraction with the Q6 duty?
*(Stage search: 4-5 stages; verify with the recursion, then confirm
with Eq. 18-42 for the non-degenerate E.)*

## Interpretation (I - Interpret level)

**Q10.** Your plant raffinate runs at twice the predicted solute
content. Perry lists the usual suspects - which do you check first?
*(Perry pp. 18-55/18-59)* - Stage efficiency (contact time, percolation
rate), retention higher than assumed (wet solids), channeling/bypass in
percolation beds, and adsorption of solute on the inert (displaced tie
lines). All are settled by small-scale tests on the actual material,
not by model tuning.

## Common mistakes to diagnose

- Expecting a thermodynamic K value: leaching equilibrium is y = x
  (p. 18-55).
- Applying Eq. (18-42) including the unpremixed first stage
  (p. 18-59).
- Confusing the orientation of terminal pairs on the modified
  McCabe-Thiele diagram (extract pairs with the feed, raffinate with
  the fresh solvent).
- Inventing retention or efficiency values: they are experimental data
  (p. 18-55).
