# Teaching question bank: centrifuges (Perry Sec. 18)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** Why does the settling velocity under centrifugal field increase
with radius while gravitational settling has no such dependence?
*(Perry Eq. 18-100, p. 18-110)* - The centrifugal acceleration
G = Omega^2 r grows linearly with r (unlike constant g): separation is
better at the bowl wall, which is why cylindrical area and radius matter.

**Q2.** What are the two dimensionless numbers of rotating flow, and
what do they tell you physically?
*(Perry Eqs. 18-82/18-83, p. 18-107)* - Ekman number Ek = nu/(Omega L^2):
viscous vs bulk scale (<= 1e-6, so viscosity hides in thin Ekman
layers); Rossby number Ro = u/(Omega L): inertia vs rotation (order 1).

**Q3.** Why are Ekman layers only ~0.05 mm in water at 3000 rpm, yet so
consequential?
*(Perry Eq. 18-81, p. 18-107)* - delta = sqrt(nu/Omega): the layers are
thin, but they are the only place angular momentum transfers between
rotating surfaces and the fluid - they drive the whole flow during
acceleration and discharge.

**Q4.** What are the five levers for faster centrifugal separation, and
which two dominate?
*(Perry p. 18-110)* - Speed, particle size, density difference, radius,
and (inverse) viscosity - speed and particle size dominate, both as the
square; flocculation is the practical fix when particles are too
small.

**Q5.** During batch transient centrifugation, why does the slurry
layer DILUTE with time instead of staying at the feed concentration?
*(Perry pp. 18-111/18-112)* - G grows with radius while the cylindrical
area also grows radially: particles leave through an ever-larger
surface into an ever-stronger field, depleting the layer uniformly -
unlike 1-g settling where the slurry layer stays at phi_ss.

## Applied numerical (G - Generate level)

**Q6.** Compute the G-level of a 0.2-m bowl at 3000 rpm.
*(Eq. 18-79: 0.000559 x 9e6 x 0.2 ~ 1000g.)*

**Q7.** A 5-micron particle (rho_s = 2600, rho_L = 1000, mu = 1 mPa s)
in a 1000g field at r = 0.1 m: what is the Stokes velocity?
*(Eq. 18-100: V = 9810 x 0.1 x 1600 x 25e-12/0.018 ~ 2.2 mm/s.)*

**Q8.** In Perry's calcium carbonate example (phi_ss = 0.13, phi_max =
0.26, eps_c = 0.52, r_L = 50.8 mm, r_b = 101.6 mm), at what slurry
concentration does sedimentation complete, and when does it finish?
*(Eq. 18-106: phi_s* ~ 0.04; Eq. 18-107 with V_gs = 1.31e-6 m/s and
G/g = 2667: t* = 7.65 s - Perry's printed 7.6 s, interfaces meeting at
91 mm.)*

**Q9.** The same example at t = 5 s has phi_s = 0.0754: where are the
two interfaces?
*(Eq. 18-102: r_s = 50.8 sqrt(0.13/0.0754) = 67 mm; Eq. 18-105:
r_c = 101.6 sqrt(0.39/0.445) = 95 mm - both matching Perry's table.)*

## Interpretation (I - Interpret level)

**Q10.** Your decanter cannot reach design cake dryness even at
maximum speed. Which levers remain, and in what order?
*(Perry pp. 18-107..18-110)* - Check the stress limit of the rotor
(speed ceiling), raise temperature (viscosity drops), flocculate to
build particle size (the squared lever), and review the G-level vs
throughput trade at the gearbox; beyond that, change machine class
(smaller bowl, higher G) - tip speed, not G alone, is the constraint.

## Common mistakes to diagnose

- Forgetting the g cancellation in Eq. (18-107): with G/g given, the
  formula needs no extra g factor.
- Using bowl diameter where radius is meant (or vice versa) in the
  G-level constants.
- Expecting the slurry layer to hold phi_ss in the centrifugal
  transient (it dilutes, p. 18-111).
- Treating Coriolis as negligible in the rotating frame: it distorts
  trajectories at Ro ~ 1 (p. 18-107).
