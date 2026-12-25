# Teaching question bank: crystallization from solution (Perry Sec. 18)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why does Perry compute hydrate crystallization yields on a
"free-water" basis instead of working with the anhydrous salt directly?
*(Perry Example 1, p. 18-36)* - The free water is the tie substance: its
amount is fixed (except for evaporation) while the solute redistributes
between crystals and mother liquor. Converting everything to
hydrate-equivalent fractions makes the balance linear.

**Q2.** What sets the yield of a crystallization, and what sets the
crystal size distribution?
*(Perry pp. 18-36/18-38)* - The yield is fixed by thermodynamics (feed
and final mother-liquor concentrations, i.e., solubility at the final
temperature). The size distribution depends on the competition between
nucleation and growth: many nuclei -> small crystals.

**Q3.** Why is the MSMPR size distribution exponential in ln n vs L,
and what does the slope measure physically?
*(Perry p. 18-43)* - Perfectly mixed product removal gives a residence-
time distribution; crystals leaving at size L grew for time L/G, and
the exponential decay of population with size reflects the drawdown.
Slope = -1/(G t): it measures the growth rate at fixed residence time.

**Q4.** What is the dominant size L_D = 3.67 G t, and why does fines
removal coarsen the product?
*(Perry p. 18-43)* - L_D is the mode of the mass distribution. Fines
removal strips the small end of the population (steeper line F in
Fig. 18-62), leaving a product line P with a lower effective nucleation
rate at zero size -> fewer, larger crystals.

**Q5.** What is the coefficient of variation, and what value does an
MSMPR product show?
*(Perry Eq. 18-23, p. 18-38; p. 18-39)* - CV = 100 (PD_84 - PD_16)/(2
PD_50), read from a log-probability plot; ~50% for MSMPR product
(Randolph and Larson). Deviations (Example 3's 47.5% vs 52%) show
fines-removal or non-ideal behavior.

## Applied numerical (G - Generate level)

**Q6.** A 10,000-lb batch of 32.5% MgSO4 solution is cooled from 120 F
to 70 F where solubility is 26.3 lb/100 lb. What hydrate-equivalent
fractions do the feed and mother liquor have?
*(Perry Example 1: 0.6655 and 0.5385 using MW 246.49/120.38.)*

**Q7.** Compute the crystal yield of that batch.
*(Free water 3345 lb; dissolved hydrate 3345 x 0.5385/0.4615 ~ 3903 lb;
crystals ~ 2752 lb of MgSO4.7H2O, ~27.5% of the batch.)*

**Q8.** In the urea crystallizer of Example 3, the 14/20 mesh increment
carries 4.4% of a 450 g/L magma (rho_c = 1.335 g/cm3, k_v = 1). Compute
the population density at L = 1.00 mm.
*(n = 450 x 0.044/(1 x 0.001335 x 1.0^3 x 0.335) ~ 44,300 no./(L mm);
ln n ~ 10.7.)*

**Q9.** The ln n vs L regression gives slope -9.127 and intercept
19.781 with t = 3.38 h. Find G, B0 and the dominant size.
*(G = 1/(9.127 x 3.38) = 0.0324 mm/h; B0 = G n0 ~ 12.65e6 no./(L h);
L_D = 3.67 x 0.0324 x 3.38 = 0.40 mm.)*

## Interpretation (I - Interpret level)

**Q10.** Your plant screen analysis regresses with M_T predicted at
620 g/L but the measured magma is 450 g/L. What does Perry say this
means?
*(Perry Example 3's consistency check, p. 18-43)* - The ln n line
misrepresents the population below the measured sizes: suspect fines
removal, crystal breakage (Bujacian behavior, Fig. 18-60), or a
non-MSMPR vessel; take finer screen cuts or a sample of the fines loop.

## Common mistakes to diagnose

- Mixing anhydrous and hydrate bases in the yield balance (always convert
  via MW ratios first).
- Reading solubility at the wrong temperature basis (per 100 lb solution
  vs per 100 lb water).
- Using the ln n slope sign wrong: slope = -1/(G t) is negative.
- Expecting CV << 50% from an MSMPR without fines removal - that is the
  equipment modification, not the model.
