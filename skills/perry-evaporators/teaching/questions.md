# Teaching question bank: evaporators (Perry Sec. 11, evaporator subsection)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Into which three parts does Perry split the heat requirement of an
evaporator, and which part can be engineered away?
*(Perry pp. 11-107/11-115)* - Preheating the feed to boiling, the minimum
separation energy, and vaporization. The sensible part can be cut by feed
preheat interchange against condensate/product or by lowering the boiling
temperature; the latent part dominates.

**Q2.** Why is the latent heat taken at the vapor-head pressure rather
than the liquor temperature?
*(Perry p. 11-115)* - As partial compensation for the heat of solution
of solutes; with vapor-pressure data the true latent heat follows from
the Duhring-line slope (Othmer, cited p. 11-115).

**Q3.** How does a multiple-effect evaporator raise the steam economy,
and what does it cost?
*(Perry pp. 11-107/11-113)* - Each effect's vapor condenses in the next
at lower pressure, so ~N kg of water evaporate per kg of steam (less
after losses). The cost: more heating surface (the dominant capital
item, p. 11-107), more vessels, pumps, and a smaller Delta T per effect.

**Q4.** Why does a boiling-point rise hit the area rather than the
economy?
*(Perry p. 11-116, step 1)* - BPE consumes available temperature
difference, which must be paid in heating surface; the steam economy is
an energy ratio and even improves marginally because lower-temperature
vapor carries slightly more latent heat.

**Q5.** What governs the optimum number of effects, and what number does
Perry quote for large favorable installations?
*(Perry p. 11-116)* - Steam and water cost against capital, maintenance
and power; about seven effects justify commercially, 12-30 with
government financing (seawater). More effects also force lower Delta T
per effect, excluding natural-circulation types.

## Applied numerical (G - Generate level)

**Q6.** Concentrate 1 kg/s of liquor from 10% to 50% solids. How much
water evaporates?
*(Solids balance: V = F(1 - x_f/x_p) = 0.8 kg/s.)*

**Q7.** Single effect, feed at its boiling point (100 C vapor head),
steam at 120 C: what is the steam economy?
*(Q = V lambda_100; S = Q/lambda_120; economy = lambda_120/lambda_100
~ 0.98 - just under 1.)*

**Q8.** Three effects, equal U, steam 120 C, last effect vapor 60 C:
roughly what is the temperature drop per effect and the expected economy?
*(Delta T total = 60 C -> ~20 C per effect; economy lands between 2 and
3 - run the solver for exact numbers.)*

**Q9.** A 20-stage flash evaporator with total flash range 60 C,
approach 5 C and BPE/short-circuit 2 C: estimate the economy from
Eq. (11-124).
*(E = (1 - 60/1250) 60/(5 + 2 + 3) ~ 5.7 kg/kg of 1055-kJ steam.)*

## Interpretation (I - Interpret level)

**Q10.** Your 3-effect evaporator shows effect 3 with half the area of
the others and the economy is below 2. What is happening?
*(Perry p. 11-116 steps 5-6)* - The temperature distribution (inversely
proportional to U, equal surfaces) or the U estimates are off: likely
viscosity/BPE in the last effect depresses its coefficient. Redistribute
Delta T or surface, revise U with concentration data, and recheck the
balances; if fouling is suspected, plan cleaning cycles.

## Common mistakes to diagnose

- Using the product temperature for the latent heat instead of the
  vapor-head pressure (Perry p. 11-115 rule).
- Expecting economy = N exactly (feed preheating and BPE losses cut it).
- Distributing Delta T equally when the effect coefficients differ
  (equal areas => Delta T inversely proportional to U, p. 11-116).
- Ignoring noncondensables venting (Perry p. 11-117: they blanket heat
  surfaces; vent effect-to-effect to conserve economy).
