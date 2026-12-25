# Teaching question bank: adsorption and ion exchange (Perry Sec. 16)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why does thermodynamics require every isotherm to approach a
linear Henry's-law region, and which popular isotherm violates this?
*(Perry p. 16-13)* - At small loadings, adsorbate-adsorbate interactions
vanish and uptake is proportional to concentration. The Freundlich
isotherm n = K c^m has no linear limit (its slope diverges for m < 1 as
c -> 0), yet it correlates heterogeneous data well over wide ranges.

**Q2.** What is the physical content of the Polanyi potential, and why
do isotherms measured at different temperatures collapse onto one
characteristic curve?
*(Perry p. 16-13, Eq. 16-21)* - epsilon = R T ln(P_s/p) is the work to
compress the solute from its partial pressure to saturation; the
equipotential surfaces (adsorbed volume W) are assumed temperature-
independent, so W vs epsilon is a temperature-invariant curve for a
given pair.

**Q3.** What is the partition ratio Lambda, and what does a value of
10,000 tell you about the bed?
*(Perry Eq. 16-125, p. 16-30)* - Lambda = rho_b n*/c* is the volumetric
bed capacity divided by the feed concentration: the bed stores 10,000
bed volumes of feed solute, so the front is strongly sharpened and the
fluid hold-up term is negligible.

**Q4.** Why is the linear driving force approximation used, and when is
it exact?
*(Perry p. 16-22, Glueckauf)* - It collapses intraparticle diffusion
into a single rate coefficient k_a (15 D/r_p^2 form), making bed
calculations tractable. It is exact for nonlinear systems only when
external film transfer controls; for pore/solid diffusion it is a
good approximation.

**Q5.** Perry warns that MTZ lengths cannot be reliably transferred
between systems. What dimensionless quantity *can* you use to compare
bed sharpness across scales?
*(Perry pp. 16-30/16-7)* - The number of transfer units NT = k_a Lambda
L/u (with the throughput parameter in empty bed volumes): NT >> 1 means
a sharp constant-pattern front regardless of scale.

## Applied numerical (G - Generate level)

**Q6.** A carbon bed has rho_b = 500 kg/m3, equilibrium loading
n* = 0.20 kg/kg at feed c* = 0.01 kg/m3, eps_b = 0.4. Compute Lambda and
the stoichiometric capacity.
*(Lambda = 500 x 0.2/0.01 = 10,000; capacity = 10,000.4 bed volumes.)*

**Q7.** For a 1-m bed at u = 0.2 m/s, what is the stoichiometric
breakthrough time?
*(t_st = (10,000.4) x 1/0.2 ~ 50,000 s ~ 13.9 h.)*

**Q8.** With solid diffusivity 2e-12 m2/s in 1-mm radius particles, what
is the LDF coefficient and the bed transfer units of Q7's bed?
*(k_a = 15 x 2e-12/1e-6 = 3e-2 1/s; NT = 3e-2 x 1e4 x 1/0.2 = 1500 - a
sharp front.)*

**Q9.** A vapor at p = 10 kPa with P_s = 100 kPa at 300 K: compute the
Polanyi potential.
*(Eq. 16-21: epsilon = 8314 x 300 x ln(10) ~ 5.7 MJ/kmol.)*

## Interpretation (I - Interpret level)

**Q10.** Your regenerated carbon loses 20% capacity per year of cyclic
service. How does that propagate into the design?
*(Perry p. 16-7)* - Capacity loss shortens cycles and moves the
breakthrough earlier: design with an aging margin on Lambda, monitor
breakthrough curves over service life, and plan for sorbent replacement
or milder regeneration; mass-transfer resistances may also increase
over time.

## Common mistakes to diagnose

- Applying the Freundlich isotherm in the dilute region without checking
  the Henry-law violation (Perry p. 16-13).
- Using an MTZ length measured on another system as a design number
  (Perry p. 16-7: experience only, never transferable).
- Forgetting the void-filling fraction (eps_b) in the stoichiometric
  capacity - negligible for large Lambda, not for small.
- Ignoring entering-stream humidity in solvent-recovery service
  (Perry p. 16-7).
