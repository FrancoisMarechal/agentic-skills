---
name: |
  master-research-practice
description: |
  Topic master skill for the Org journal topic 05 Research & Science Practice - load when the user works on state-of-the-art updates, scientific literature monitoring, research methodology or thesis evaluations. Shareable master defining the domain language of research practice and coordinating its leaf skills (update-in-my-field-of-research, phd-thesis-evaluation).
---

# Topic Master: Research & Science Practice (journal topic 05)

Tier 2 of the skill platform, shared with colleagues (workspace skill). It carries the domain language of research practice and coordinates its leaf skills.

## Domain language of the subject

- **State-of-the-art update**: novel scientific papers, technology innovation and expected impact in the field, source-backed.
- **Referee report (thesis evaluation)**: structured evaluation of a PhD thesis: originality, quality, presentation, results; Quarto report, EPFL and similar juries.
- **AGIR pipeline**: the journal maturity states (ANALYSE, GENERATE, INTERPRET, REPORT) structure how reasoning matures into validated outputs.
- **Sources discipline**: every factual claim in the field is traceable to a listed source (journal convention, bib files for agents/reports).
- **Journal**: topic `05 Research & Science Practice` is the reasoning anchor.

## Typical requests and routing

| Request | Leaf skill |
|---|---|
| Update me on my field of research (papers, innovation, impact) | update-in-my-field-of-research |
| Evaluate/referee a PhD thesis | phd-thesis-evaluation |
| Research methodology, maturation of a reasoning subject | org-journal + org-creativity (topic 04 leaves, invoked here) |
| Publish evaluation or research results | org-quarto / technical-report-publisher |

## Related skills

- [personal-assistant](../personal-assistant/SKILL.md) — tier 1 router and meta-evolution
- [update-in-my-field-of-research](../update-in-my-field-of-research/SKILL.md)
- [phd-thesis-evaluation](../phd-thesis-evaluation/SKILL.md)
- [org-creativity](../org-creativity/SKILL.md)
- [org-quarto](../org-quarto/SKILL.md)
