# Teaching question bank: pumps and compressors (Perry Sec. 10)

Socratic questions for students with expected answers and Perry anchors.
Ask one at a time; reveal only after the student commits.

## Conceptual (A - Analyse level)

**Q1.** What is the difference between static head and total head at a
pump flange, and which two corrections convert a gauge reading to total
head?
*(Perry p. 10-22, Eqs. 10-41/10-43)* - Static head is elevation plus
surface pressure; total head adds the velocity head at the gauge point
and uses absolute pressure (gauge + barometer), corrected to the pump
centerline.

**Q2.** Why does cavitation damage pumps, and where exactly does it
strike?
*(Perry p. 10-23)* - Vapor bubbles form where pressure falls below the
vapor pressure, then collapse violently at higher pressure; damage
appears in the pump suction and on the impeller vanes near the inlet
edges, with noise, vibration and efficiency loss.

**Q3.** Why can the required NPSH be *lower* for hydrocarbons or hot
water than for cold water?
*(Perry p. 10-23, Fig. 10-25)* - The Hydraulic Institute chart gives
NPSH reductions because these fluids have smaller vapor-volume
characteristics during bubble collapse; but the reduction is capped by
the one-half rule (never deduct more than half the cold-water NPSH).

**Q4.** Why do compressor calculations use the adiabatic path rather
than the isothermal one, even though isothermal work is the minimum?
*(Perry p. 10-37, Eqs. 10-59/10-60)* - Real machines run too fast for
heat removal to keep T constant: the polytropic path approaches the
adiabatic (n = k), so the adiabatic basis matches reality and is
conservative.

**Q5.** What does the total dynamic head of a pump physically represent,
and why is it expressed as a column of liquid rather than a pressure?
*(Perry pp. 10-22/10-23)* - Energy per unit mass imparted to the fluid;
a column of liquid is density-independent for the machine curve, which
is why pump curves are in meters (or feet) of head.

## Applied numerical (G - Generate level)

**Q6.** Water at 100 m3/h against a 50 m total dynamic head: compute
the pump power output in kW and the motor (brake) power at 70%
efficiency.
*(Eq. 10-49: kW = H Q rho/3.67e6 = 13.6 kW output; brake ~ 19.4 kW.)*

**Q7.** A pump on cold water needs 16 ft of NPSH. What is the corrected
requirement for propane at 55 F (chart reduction 9.5 ft)?
*(Perry Example 1: 9.5 > 8 = half of 16, so deduct half the cold-water
NPSH: 8 ft.)*

**Q8.** Air (k = 1.4, MW = 29) at 300 K is compressed from 101.3 kPa to
405 kPa. Compute the adiabatic discharge temperature.
*(Eq. 10-67: T2 = 300 x 4^(0.2857) ~ 446 K, a 146 K rise - intercooling
territory.)*

**Q9.** For the same duty at 1 kg/s, compute the adiabatic head and
power.
*(Eq. 10-64a: H_ad = 1.4 x 287 x 300/0.4 x (4^0.2857 - 1) ~ 146 kJ/kg;
power ~ 146 kW.)*

## Interpretation (I - Interpret level)

**Q10.** NPSH_A computed from the installation is 5.2 m and the vendor
NPSH_R curve shows 6.0 m at the design flow. What are the options?
*(Perry p. 10-23 and Table 10-11)* - Any of: lower the pump elevation /
raise suction level; enlarge suction piping (cut h_fs); reduce flow;
select a pump with lower NPSH_R (different impeller); cool the liquid to
lower vapor pressure. Running as-is will cavitate.

## Common mistakes to diagnose

- Using gauge instead of absolute pressure in the NPSH and compression
  equations.
- Confusing pump power output with brake power (efficiency, Eq. 10-53).
- Applying the full Fig. 10-25 NPSH reduction without the one-half cap
  (Perry Example 1 logic).
- Forgetting that compressor heads and powers are per stage when the
  pressure ratio requires intercooling (Eq. 10-67 temperature check).
