# Example 2026-12-26: Sampling a 1000 t bentonite transload for silica QC

Validated worked example with AGIR trace, following the template of the
perry-* skill collection. Source: Perry 7th ed., Sec. 19, Example 1.

## ANALYSE
A 1000 metric ton transload of 3/8 in (9.4 mm) nominal top-size bentonite
must be sampled for silica content with an accuracy of plus or minus 3
percent for two standard errors (one s.e. = 1.5 percent). Expected silica
content: 0.5 wt%. Silica density 2.4 g/cm3, bentonite 2.6 g/cm3. A mineral
factor of 0.28 was established from a previous 10 mesh (1.65 mm) top-size
shipment.

## GENERATE
1. Scale the mineral factor by the cube of top size (Perry p. 19-5):
   0.28 x (9.4/1.65)^3 = 51.9 (Perry prints 52).
2. Gy equation with V = 0.015^2 = 0.000225, F = 0.005:
   bracket = (0.995/0.005) x (0.995 x 2.6 + 0.005 x 2.4) = 517.2
   0.000225 = [1/W1 - 1/1e9 g] x 517.2 x (52/1000)
   W1 = 119 kg (Perry prints 110 kg; the equation with Perry's printed
   inputs evaluates to 119 kg - an internal rounding inconsistency of the
   handbook, documented rather than hidden).

## INTERPRET
The minimum sample is about 110-120 kg, which for a 1000 t lot is one
increment in roughly 10^4: a mechanical multi-increment sampling system is
mandatory, not a scoop. If the lot were crushed to 10 mesh first, the
required sample would drop by the cube of the size reduction: at 1.65 mm
the same variance needs only about 0.66 kg (W x d^3 scaling) - the
quantitative argument for size reduction before splitting.

## REPORT
Script: scripts/sampling.py (gy_scaled_mineral_factor, gy_min_sample_weight),
validated in tests/test_solid_solid_ops.py together with Perry Examples 2-7
(all printed anchors reproduced; the two handbook rounding inconsistencies
are noted in the test). Teaching questions: teaching/questions.md.
