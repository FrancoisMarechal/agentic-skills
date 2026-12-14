---
name: |
  master-publishing-digital
description: |
  Topic master skill for the Org journal topic 03 Publishing & Digital Tools - load when the user works on Quarto documents, websites, blogs, technical reports, letters, translations or the my-website infrastructure. Shareable master defining the domain language of the publishing chain (qmd, Typst, EPFL conventions) and coordinating the publishing leaf skills (org-quarto, technical-report-publisher, blog-publisher).
---

# Topic Master: Publishing & Digital Tools (journal topic 03)

Tier 2 of the skill platform, shared with colleagues (workspace skill). It carries the domain language of the publishing chain and coordinates its leaf skills.

## Domain language of the subject

- **qmd**: Quarto markdown source document; renders to HTML, PDF (Typst) and other formats.
- **Publishing chain**: journal entry -> org identification -> routing to the publisher (blog post, technical report, scientific paper) -> validation -> publication.
- **EPFL conventions**: the my-website PDF format (executive summary, context and problem statement, method with code chunks from documented scripts, results, references BibTeX, appendix).
- **Typst**: PDF rendering engine used by the report and letter templates.
- **skill platform wiki**: this Quarto pipeline also renders the skill platform wiki (skills-wiki/, GitHub Pages, automatic quarto render on push).
- **Journal**: topic `03 Publishing & Digital Tools` is the reasoning anchor; the my-website project (P3) and web-opinion (P4) live in topic 13 but are developed here.

## Typical requests and routing

| Request | Leaf skill |
|---|---|
| Generate a blog post, technical report or scientific paper from journal material | org-quarto (routes to the publisher skills) |
| Publish a technical report with EPFL conventions | technical-report-publisher |
| Publish a blog post on my-website | blog-publisher (via org-quarto) |
| Render/update the skill platform wiki | skill-wiki-publisher (topic 04 leaf, invoked here) |
| Website infrastructure, Quarto setup, translations | domain reasoning; my-website project (P3) |

## Related skills

- [personal-assistant](../personal-assistant/SKILL.md) — tier 1 router and meta-evolution
- [org-quarto](../org-quarto/SKILL.md)
- [technical-report-publisher](../technical-report-publisher/SKILL.md)
- [skill-wiki-publisher](../skill-wiki-publisher/SKILL.md)
- [master-ai-llm](../master-ai-llm/SKILL.md) — the wiki lives at the crossing of 03 and 04
