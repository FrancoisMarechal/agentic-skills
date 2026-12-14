---
name: skill-wiki-publisher
contributors: Francois Marechal
description: Leaf skill of topic 04 AI & LLM - load when the user asks to generate, regenerate or update the skills wiki (the Quarto navigation website of the skill platform), after any skill creation, update or deletion recorded in the skills registry.
---

# skill-wiki-publisher

Generates the wiki of the skill platform: a Quarto website (published on GitHub Pages by .github/workflows/skills-wiki-pages.yml) with an English homepage explaining the system, one page per skill with wiki links, a registry table, a platform graph, and a blog of skill announcements.

## Source of truth

1. Read the registry skills-registry.md in the personal-assistant skill folder; it lists every skill with tier, topic, status, last update and links.
2. For richer pages, read each skill's SKILL.md (name, description, contributors).
3. Skills are versioned in the workspace repo under skills/<name>/; the wiki links each page to the skill's git history.

## Site structure (Quarto)

skills-wiki/
  _quarto.yml       # navbar: Home / Registry / Blog; deployed automatically
  index.qmd         # English homepage: how the system works, registry table, platform graph
  blog.qmd          # blog listing
  posts/            # announcement posts, one per new or significantly updated skill
  skills/<name>.qmd # one page per skill: description, metadata (tier, topic, status, contributors), Related skills links, git history link

## Each skill page: human-readable summary first, raw definition last

The goal of the site is **readability by humans**, not fidelity to the files. A visitor should be able to follow the wiki links like a storyline and understand, for each skill: what it does, why it exists, how it does it, and in which sequence it acts with the other skills. Therefore each skill page is built in this order:

1. **Metadata table** (compact): tier, topic, status, contributors, git history link (`commits/main/skills/<name>`).
2. **Human-readable summary** (the main content, written by the wiki generator, NOT copied from SKILL.md), with seven fixed sections, in this order:
   - **What it does**: 1-3 sentences in plain language, no internal jargon, no YAML.
   - **Why it exists**: the user need or recurring pattern that justifies the skill (from the description, the related skills, and the announcement post).
   - **Domain-specific language**: the 3-8 key terms of the skill, each defined in one plain line (extracted from the skill's master domain language or its own vocabulary), so a human reader can follow the rest of the page without prior context.
   - **Tasks and executions**: the tasks the skill performs, each with what a typical execution looks like (inputs -> steps -> outputs, one line per task; executions of record can cite validated examples).
   - **Execution planning and data exchange**: how the skill plans and sequences its work, and what it exchanges: the data it consumes, the data it produces, the format and handoff of each exchange, and with which skills (e.g. "reads the registry table from personal-assistant; hands the rendered site to the GitHub Pages workflow"). Explain this to a human in prose + a compact list, not as code.
   - **Data sources**: the sources the skill reads or writes (files, registry, journal, connectors, repos, external sites), each with one line on its role.
   - **In the storyline**: where the skill sits in the platform flow, as prose + links: which skills typically trigger it, which skills it calls next, and when in a conversation it activates (e.g. "typically invoked after org-journal has recorded an entry, before skill-wiki-publisher regenerates the site"). Add explicit **Previous / Next** navigation links so the reader walks the sequence, not just jumps.
3. **Examples** section: the validated examples of the skill (see the examples convention below), each shown as a short summary card (title, date, status, one-line what it demonstrates, link to the full example). Unvalidated (`proposed`) examples are listed but visibly marked.
4. **Related skills** as wiki links, annotated with one line each: what the link means in the storyline (calls, is called by, coordinates with).
5. **Full definition** (appendix): the complete SKILL.md body inlined in a Quarto `::: {.callout-note collapse="true"}` (or `<details>`) block titled "Full definition (SKILL.md)", frontmatter stripped. Readers who want the exact instructions expand it; the casual reader never sees raw instructions first.

Skills not yet migrated to the repo are marked migration pending.

## The storyline (site-level navigation)

The site is organised as a navigable narrative, not a pile of independent pages:

- **Homepage**: keep the system explanation and the registry table, and add a **"How the platform flows"** section: for each topic, an ordered reading path through its skills (e.g. personal-assistant -> topic master -> leaf skills in typical trigger order), rendered as a sequence of wiki links with one-line annotations and a mermaid graph of the trigger/call relations.
- **Per-topic reading paths**: a short intro paragraph per topic stating the storyline of that topic (what the topic's skills collectively achieve, in which sequence).
- **Every skill page must contain at least one "In the storyline" link forward and one backward** (except true endpoints such as terminal publishers, which state they are endpoints).

## Examples convention (shared with skill-evolution and skill-example-validator)

- Examples live in `skills/<name>/examples/YYYY-MM-DD-<short-slug>.md`.
- Example file format: YAML frontmatter (`title`, `date`, `status: proposed | expert-validated`, `validated-by`, `source-conversation`), then: **Situation** (the user request, verbatim or paraphrased), **Steps** (what the skill actually did, in order), **Outcome** (the result produced), **Why this is a good example** (what it demonstrates about the skill's efficiency).
- A conversation that exercised a skill well is the **ultimate realization of an example**: when closing such a conversation, the assistant proposes recording a summary as a skill example (see org-journal and skill-evolution). The example is created with `status: proposed`; it becomes citable as a demonstrated capability only once validated by skill-example-validator.
- Wiki pages list examples with their status; only `expert-validated` examples count toward a skill's maturity in skill-evolution.

## Blog posts (announcements)

Every new skill creation (and every significant update) gets an announcement post:
- Location: skills-wiki/posts/YYYY-MM-DD-<skill-name>.qmd (frontmatter: title, date, author, categories).
- Content, in English: why the skill is added (recurring pattern, user need), how it is implemented (tier, topic, key instructions, links), and the link to the skill page in the wiki.

## Deployment

On every push to main touching skills-wiki/ (or skills/), GitHub Actions runs quarto render skills-wiki and deploys _site/ to GitHub Pages. Manual re-run: Actions > Render and deploy skills-wiki > Run workflow.

## Regeneration rules

- Regenerate after every skill creation, update or deletion (personal-assistant triggers this), and after every example creation or validation change.
- Never edit generated pages by hand; edit the registry, SKILL.md files or example files and regenerate.
- Keep the metadata part compact. The **human-readable summary is the page**; the full SKILL.md body is only a collapsed appendix ("Full definition"), never the primary content.
- Write the summaries for humans: no YAML, no internal file paths beyond the git history link, plain sentences, steps in execution order.
- Mark proposed skills and migration-pending skills distinctly.

## Related skills

- [personal-assistant](../personal-assistant/SKILL.md)
- [skill-creator](../skill-creator/SKILL.md)
- [skill-example-validator](../skill-example-validator/SKILL.md) — provides the examples and their validation status shown on each page
- [org-quarto](../org-quarto/SKILL.md)
