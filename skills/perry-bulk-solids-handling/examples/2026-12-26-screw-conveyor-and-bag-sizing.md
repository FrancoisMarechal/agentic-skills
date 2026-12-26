# Example 2026-12-26: Screw conveyor for 25 t/h, plus pasted-valve bag sizing

Validated worked example with AGIR trace, following the template of the
perry-* skill collection. Source: Perry 7th ed., Sec. 21.

## ANALYSE
A free-flowing material of average conveyability (bulk density 50 lb/ft3,
Table 21-5 material class A) must be conveyed 45 ft horizontally at
25 short tons/h. Downstream, the product is packed in 55.1 lb (25 kg) bags
for palletizing in a 5-bag pattern on 48 x 40 in pallets. Questions:
(a) screw size, speed and motor power, (b) proper pasted-valve bag size.

## GENERATE
**Screw conveyor (Tables 21-5/21-6, pp. 21-7/21-8):**
25 t/h of 50 lb/ft3 material = 1000 ft3/h. With 45 percent trough loading
(class A material), a 12-in screw at its 2700 ft3/h rating is short of the
duty; a 14-in screw carries 30.8 ft3/h per rpm: 1000 ft3/h needs 32.5 rpm,
well inside its 4000 ft3/h economical maximum (129.9 rpm). Motor size from
Table 21-6: the 25 t/h row gives hp at 45 ft interpolated between the 45-ft
(4.93) and 60-ft (5.63) entries: 4.93 + (0/15) x ... i.e. exactly the 45-ft
column: 4.93 hp -> install the next standard motor, 5 hp.

**Bag sizing (Example 1 method, pp. 21-46 to 21-48):**
Plastic pellets, bulk density 38.5 lb/ft3:
Vb = 55.1 x 1728 / 38.5 = 2473 in3 (Perry prints 2470; the scan's "(50/35)"
is an OCR corruption of 55.1/38.5).
Correction factors (Table 21-24 via Example 1): 2-mil PE barrier 1.05,
fluidizing filler 1.02, pellets 1.00, 24 h storage 1.00 -> overall 1.071
(Perry prints 1.07); corrected volume = 2473 x 1.071 = 2650 in3.
With Tc = 640 read from Fig. 21-41 (chart, given as input), T_f = T_d = 6 in
and L_f = 23 in: L_c = 23 + 6 + 1 = 30 in, W_c = 640/30 = 21.3 in - a
21.3 x 30 in pasted-valve tube, matching Perry's printed answer.

## INTERPRET
The conveyor duty sits comfortably inside the 14-in screw's economical
range at 32.5 rpm (25 percent of max), leaving headroom for feed surges -
consistent with Perry's advice to size the conveyor well above the maximum
feed rate. The bag result is exactly Perry Example 1's answer, validated
end-to-end by the tests (2470/1.07/2650/30/21.3 all reproduced within
rounding). Bin/hopper checks for the feed hopper above the conveyor use
the Jenike criterion module (f vs s from shear-test data).

## REPORT
Scripts: scripts/conveyors.py (screw_capacity, screw_motor_hp),
scripts/bins_packaging.py (bag_volume, bag_corrected_volume,
bag_tube_dimensions, jenike_flow_criterion). Tests:
tests/test_bulk_solids_handling.py - all pass, anchored on the printed
Table 21-5/21-6/21-13 rows and Example 1 values.
