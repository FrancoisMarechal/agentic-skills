---
name: |
  master-cfc
description: |
  Topic master skill for the Org journal topic 12 CFC (Commission federale de la consommation) - load when the user works on documents of the Swiss federal consumer commission: public memos, position notes, published opinions, analyses of ordinances for consumers. Institutional master restricted to the public documents of the commission; pre-publication drafts and internal deliberations stay personal (not under this master).
---

# Topic Master: CFC - Federal Consumer Commission (journal topic 12)

Tier 2 of the skill platform, **institutional**: shared scope limited to public documents of the commission (published memos, position notes, opinions, consumer-impact analyses of ordinances and motions).

SCOPE RULE: confidential drafts and internal deliberations are NOT handled under this master; they stay in the personal perimeter (no workspace sharing, no wiki detail beyond existence).

## Domain language of the subject

- **CFC**: Commission federale de la consommation, Swiss federal consumer commission; member work: memos, position notes, reports with deadlines.
- **Consumer-impact analysis**: summary and critical analysis of an ordinance/motion in the perspective of consumers and the final consumer.
- **Position note / memo**: commission-facing document types: summary, critical analysis, recommendations to the commission.
- **Transparency**: only documents destined for publication are shared under this master.

## Typical requests and routing

| Request | Leaf skill / anchor |
|---|---|
| Memo or position note template with the commission conventions | technical-report conventions (via org-quarto); job topic A3 of the journal |
| Analyse an ordinance in the consumer perspective | domain reasoning anchored in journal topic 12 |
| Draft a public letter/opinion of the commission | letter-writer |
| Publish a commissioned analysis | org-quarto -> technical-report-publisher |

## Related skills

- [personal-assistant](../personal-assistant/SKILL.md) — tier 1 router and meta-evolution
- [letter-writer](../letter-writer/SKILL.md)
- [org-quarto](../org-quarto/SKILL.md)
- [master-activities-lab](../master-activities-lab/SKILL.md) — neighbour subject (committees and deadlines)
