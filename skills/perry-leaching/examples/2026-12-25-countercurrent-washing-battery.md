# Worked example: countercurrent leaching battery rating and stage count

**Date:** 2026-12-25
**Skill:** perry-leaching
**Status:** expert-validated (reproduces `test_equation_18_42_matches_recursion`
and `test_stage_search_roundtrip`)
**Source:** Perry's Chemical Engineers' Handbook, 7th ed., Sec. 18, leaching
subsection: algebraic computation and Eq. (18-42), pp. 18-55/18-59.

## Problem statement

A countercurrent washing battery leaches 100 kg/h of inert solids that
carry 50 kg/h of solution at 10 wt% solute. Fresh solvent: 100 kg/h.
Constant underflow retention: 0.5 kg solution per kg inert
(a = 50 kg/h). (a) Rate a 5-ideal-stage battery. (b) How many ideal
stages reach a raffinate at 1.7% of the feed solute fraction
(x = 0.0017)?

## AGIR trace

### A - Analyse

Ternary leaching system with the practical equilibrium y = x (Perry
p. 18-55). Retention from experimental solution-holdup data (stated
assumption). Constant underflow valid after the first stage; Perry's
first-stage caveat applies if the feed is not premixed (p. 18-59).

### G - Generate (`stages.py`)

Overall balance: underflow solution a = 50 kg/h, overflow
O = 50 + 100 − 50 = **100 kg/h**.

(a) Five ideal stages (marching recursion, unit-slope equilibrium):
- Stage profile x₁…x₅: **0.00159 → 0.0492** (solvent end to feed end)
- Raffinate underflow leaving stage 1: **x₁ = 0.0016**
- Extract (overflow leaving stage 5): **y = 0.049**
- Solute recovery: **98.4%**
- Cross-check with Eq. (18-42) on the same duty: N = 5.0 ✓

(b) Stage search for x_raffinate = 0.0017: **5 ideal stages** (4 stages
leave 0.0033 > target).

### I - Interpret

- Recovery rises and the raffinate falls steeply with stages (the
  E = 2 washing factor is healthy: O/a = 2). Halving the solvent would
  double the stage requirement for the same purity.
- The E = 1 case (a = O) is the degenerate limit of the log-form Eq.
  (18-42) - handled by the recursion; each stage then halves the
  profile, x_N = x_feed/(N+1).
- Stage efficiency from small-scale tests will inflate the real count
  (Perry p. 18-55); first-stage premixing should be checked (p. 18-59).

### R - Report

Rating: 5 ideal stages give a 98.4% recovery with raffinate at 0.16 wt%
and extract at 4.9 wt% solute; the same count is required for the
1.7%-of-feed target after efficiency allowances. All equations cited to
Perry pp. 18-55/18-59.

## Reproduction

```python
import sys; sys.path.insert(0, "scripts")
import stages as st
res = st.stage_by_stage(100.0, 50.0, 0.10, 100.0, 0.5, 5)
N = st.stages_for_raffinate(100.0, 50.0, 0.10, 100.0, 0.5, 0.0017)
# raffinate 0.0016, extract 0.049, recovery 98.4%, N = 5
```
