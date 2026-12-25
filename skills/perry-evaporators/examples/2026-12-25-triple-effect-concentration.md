# Worked example: three-effect forward-feed concentration

**Date:** 2026-12-25
**Skill:** perry-evaporators
**Status:** expert-validated (reproduces `test_multiple_effect_economy_band`
and `test_multiple_effect_temperature_distribution`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 11, multiple-effect
calculation procedure, p. 11-116; economy concept pp. 11-107/11-113.

## Problem statement

Concentrate 1 kg/s of a liquor from 10% to 50% solids. Feed enters at its
first-effect boiling temperature. Heating steam at 120 °C (saturated);
last-effect vapor head at 60 °C. Effect heat-transfer coefficients (from
experience with this liquor): 2500, 2000, 1500 W/m²·K. Compare 3 and 5
effects.

## AGIR trace

### A - Analyse

Solids balance: V_total = 1 × (1 − 0.10/0.50) = **0.8 kg/s** of water to
evaporate. Forward feed, no condensate flash or feed heaters, BPE small
(taken as zero here; the solver accepts per-effect values). Available
ΔT = 120 − 60 = 60 °C. U values are assumptions from experience, stated
as such (Perry p. 11-116, step 6).

### G - Generate (`multiple_effect.forward_feed_effects`)

**Three effects** (ΔT distributed inversely to U, equal areas):
- Vapor temperatures: 104.7 / 85.5 / 60.0 °C
- Vapor flows: 0.296 / 0.265 / 0.239 kg/s (Σ = 0.80 ✓)
- Concentrations after each effect: 14.2% / 22.8% / 50.0% ✓
- Steam: **0.301 kg/s**, economy = **2.66** (between 2 and 3, below N = 3)
- Areas: 17.4 / 17.4 / 15.9 m² (near-equal by construction)

**Five equal-U effects**: steam 0.195 kg/s, economy = **4.10**, areas
14.4 down to 11.2 m² (total surface slightly lower than 3 × 17.4).

### I - Interpret

- Economy 2.66 vs 4.10: the 5-effect system cuts steam 35% but adds two
  vessels and splits the ΔT into 12 °C per effect - Perry's economic
  balance (p. 11-116) decides; at this small scale 3 effects is the
  usual answer, at large scale with costly steam the count moves up.
- The last-effect area is smallest because its U × ΔT product is the
  most favorable once the vapor ladder is set; in practice revise U with
  the computed concentrations (Perry steps 5-6) and repeat.
- Latent heats from the module's flagged steam-table fit (~1%); a
  detailed design uses steam-table values and Dühring corrections for
  heat of solution (p. 11-115).

### R - Report

Recommendation: triple-effect forward-feed, 0.30 kg/s steam at 120 °C,
~17 m² per effect, economy ≈ 2.7 (about 2.7 kg water/kg steam), product
at 50% solids. Verified consistency: total evaporation = 0.80 kg/s,
concentrations monotonic, economy < N.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import multiple_effect as me
res = me.forward_feed_effects(F=1.0, x_f=0.10, x_p=0.50, T_steam=120.0,
                              T_last_vapor=60.0,
                              U=[2500.0, 2000.0, 1500.0], T_feed=100.0)
# economy 2.66, steam 0.301 kg/s, areas ~17 m2
```
