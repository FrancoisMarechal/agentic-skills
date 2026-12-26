# Teaching questions - perry-thermodynamics

Socratic questions for Perry Sec. 4 (Thermodynamics, Van Ness & Abbott).
Use them in the REPORT phase of the AGIR workflow.

## Foundations
1. Why does Perry formulate thermodynamics from five postulates rather than the three classical laws? What do Postulates 1 and 3 assert about internal energy and entropy?
2. Why are heat Q and work W "not properties of the system", and what does that imply about path dependence?
3. What is a PVT system, and what idealization does Postulate 5 impose?

## Property evaluation
4. What exactly is a residual property, and why does d(G/RT) = (V/RT)dP - (H/RT^2)dT make G/RT the natural generating function?
5. Why is the Pitzer second-virial correlation "applicable to most chemical-processing conditions" yet "least accurate for polar and associating molecules"?
6. A cubic EOS has three volume roots. Which are physical, and why is the middle root meaningless? What happens to root-finding exactly at the critical point?
7. SRK and PR were "designed specifically to yield reasonable vapor pressures". Why does that give no assurance about molar volumes?

## Phase equilibrium
8. Derive the gamma/phi equation y_i P Phi_i = x_i gamma_i P_i^sat from the equality of fugacities. What physics does each correction factor carry?
9. When is the Poynting factor negligible, and when must it be kept?
10. What does the Gibbs/Duhem equation say about experimental activity-coefficient data, and why is it a consistency test rather than a relation?
11. What is the phase rule counting, and why can't an azeotrope be imposed as an extra specification on top of T and P (Perry Example 1)?

## Reaction equilibrium
12. Why is the equilibrium constant K a function of temperature only, and how does the standard state fix its value?
13. How does the sign of the standard heat of reaction shift equilibrium with temperature (Eq. 4-349)?

## Process analysis
14. Ideal work is "hypothetical, devised solely" for comparison - why is it nevertheless the right yardstick for a Linde separation plant?
15. In Perry Example 4 the rectifier destroys 48 percent of the work. What does a lost-work table tell you that an energy balance cannot?

## Open-source engines and complex mixtures (CoolProp, PC-SAFT)
16. Why does a multiparameter Helmholtz EOS (CoolProp HEOS) beat a cubic EOS for design work on pure fluids, and what does it cost in transparency and parameter availability?
17. When does a complex mixture (polar, associating, high pressure) require PC-SAFT rather than any Helmholtz-form or cubic model, and what does the chain-like reference fluid buy physically?
18. Why does PC-SAFT's segment diameter d(T) = sigma(1 - 0.12 exp(-3 epsilon/kT)) never exceed sigma, and how does that build soft repulsion into the reference?
19. The k_ij binary parameter: what does k_ij = 0 actually assume, and why does the skill refuse to treat it as a default rather than an assumption?
20. Why does the skill ship the PC-SAFT machinery validated but NOT the dispersion coefficient tables and fitted parameters, and what two verification routes does it offer (published tables; CoolProp cross-validation)?
21. The Gibbs partial-molar identity sum_i x_i ln phi_i = a_res + Z - 1 - ln Z is used to validate the fugacity machinery. Why is this identity independent of which coefficient set the model uses?
22. When CoolProp and the Perry-route cubic EOS disagree on a mixture Z, what does the disagreement tell you - and which engine is "right"?
23. Which compound properties must come from outside the skill (critical constants, acentric factors, PC-SAFT parameters), and what is the retrieval chain and its citation discipline?
