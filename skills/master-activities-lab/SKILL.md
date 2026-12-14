---
name: |
  master-activities-lab
description: |
  Topic master skill for the Org journal topic 14 Activities (lab management, committees, evaluations) - load when the user works on lab operations and management, scientific committee duties, thesis evaluation committees or professional correspondence (support, recommendation, administrative, invitation letters). Shareable master covering the lab-side activities; the federal consumer commission (CFC/12) has its own institutional master.
---

# Topic Master: Activities - Lab & Committees (journal topic 14)

Tier 2 of the skill platform, shared on the lab part: lab management and operations, scientific committee duties, evaluations and correspondence. The CFC (journal topic 12) is covered by master-cfc.

## Domain language of the subject

- **Letter types**: support, recommendation, administrative, invitation, committee letters; EPFL/IPESE corporate letterhead; recipient's language.
- **Committee cycle**: session -> notes (questions, decisions, actions) -> session report -> registered TODO deadlines (Org agenda).
- **Thesis evaluation committee**: referee and jury work (report conventions of the phd-thesis-evaluation skill).
- **Lab operations**: recurring TODOs and deadlines registered in the agenda; collaboration and staffing correspondence.
- **Journal**: topics `14 Activities` (A1-A4) and the lab-side entries are the reasoning anchor.

## Typical requests and routing

| Request | Leaf skill |
|---|---|
| Draft a professional letter (support, recommendation, invitation) | letter-writer |
| Referee report for a PhD thesis | phd-thesis-evaluation (with master-research-practice) |
| Committee note-taking and session report template | domain conventions via this master; record TODOs in the journal |
| CFC memo or commission-facing document | master-cfc |

## Related skills

- [personal-assistant](../personal-assistant/SKILL.md) — tier 1 router and meta-evolution
- [letter-writer](../letter-writer/SKILL.md)
- [phd-thesis-evaluation](../phd-thesis-evaluation/SKILL.md)
- [master-research-practice](../master-research-practice/SKILL.md)
- [master-cfc](../master-cfc/SKILL.md)
