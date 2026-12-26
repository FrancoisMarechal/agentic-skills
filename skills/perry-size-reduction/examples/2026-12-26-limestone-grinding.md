# Example 2026-12-26: Grinding energy and batch simulation for a limestone duty

Validated worked example with AGIR trace, following the template of the
perry-* skill collection. Source: Perry 7th ed., Sec. 20.

## ANALYSE
A limestone (Table 20-4 work index Ei = 11.61 kWh/ton) is to be ground
from a 1 cm feed (80% passing 10000 micrometers) to 80% passing
100 micrometers, closed circuit and wet. Questions: (a) specific energy,
(b) how the answer moves for dry open-circuit grinding to a very fine
product, (c) how the product distribution evolves in a batch mill.

## GENERATE
**Bond energy (Eq. 20-13, p. 20-13; standard factor 10, see docstring):**
E = 10 x 11.61 x (1/sqrt(100) - 1/sqrt(10000)) = 10 x 11.61 x 0.09
  = 10.4 kWh/ton.
Cross-check with the Walker general law at n = 1.5 and C = 5 Ei: identical
(both implemented in scripts/energy.py, equality asserted in the tests).

**Corrections (p. 20-13):** dry grinding x1.34, open circuit x1.34; for a
45 micrometers product a further (10.3 + 45)/(1.145 x 45) = 1.073:
E_corrected = 10.4 x 1.34 x 1.34 x 1.073 = 20.0 kWh/ton - roughly double.

**Batch simulation (Eqs. 20-24/25, pp. 20-18):** a 3-class model with
S = [0.5, 0.3, 0.2] 1/time, normalized breakage with dB_00 = 0.30, and
w0 = [0.6, 0.3, 0.1] gives, after t = 2 (Euler with dt = 0.001):
w = [0.222, 0.420, 0.358]. The Reid analytical solution reproduces each
class within 3% and both conserve mass exactly - the two independent
solutions of the printed equations agree.

## INTERPRET
The Bond estimate of about 10 kWh/ton (wet, closed circuit) is the
benchmark for mill selection; the correction chain shows why fine dry
open-circuit grinding roughly doubles the bill. The batch simulation
quantifies the displacement of mass toward the fines class; in a real
circuit the classifier selectivity (Eq. 20-19) determines the circulating
load, and the constancy of the recycle ratio across sizes (Eq. 20-20)
provides the plant-survey validation.

## REPORT
Scripts: scripts/energy.py (bond_energy, bond_corrections, walker_general,
lookup_work_index), scripts/mill_simulation.py (batch_grind_euler,
reid_solution), scripts/distributions.py (model fitting). Tests:
tests/test_size_reduction.py - all pass, including the Euler-vs-Reid
cross-validation and the Table 20-4 lookups.
