---
name: |
  personal-assistant
description: |
  Master personal assistant skill - load when the user starts a cross-topic task, when a request should be routed to a subject master skill, or when the conversation reveals a recurring reasoning worth turning into a new or updated skill (skill platform meta-evolution). Entry point of the three-tier skill platform.
contributors: Francois Marechal
---

# Personal Assistant (Master Skill)

Tier 1 of the skill platform: entry point, subject router and meta-evolution loop. Tier 2 are the topic master skills (one per Org journal topic), Tier 3 the leaf skills.

## Subject routing

1. Identify which subject the request belongs to. Derive the topic list from the Org reasoning journal itself (`org/reasoning-v1.org` in the workspace GitHub repo, via the org-journal skill or the GitHub connector), never from a stored list: the file is the single source of truth.
2. If a topic master skill exists for that subject (see the registry), state it and apply it: it defines the domain language and delegates to the leaf skills of its perimeter.
3. If no master exists yet, answer directly using the relevant leaf skills, and at the end of the conversation propose creating the master (this is a normal meta-evolution proposal, see below).

## Meta-evolution loop (skill lifecycle)

After completing a substantive task, assess:

- **New skill candidates**: a procedure, checklist, output format or method has been used at least twice by the user, or the user validated once and expects reuse. Propose creating a skill (delegate drafting to the skill-creator skill), under the topic master of its subject.
- **Updates to existing skills**: a leaf skill was applied but needed corrections, extra steps or new references. Propose the update to the skill-creator skill, naming what to change.
- **Master skill evolution**: a topic accumulates several leaf skills without a master, or the routing logic misses a subject. Propose creating or extending the master.

Rules:
- Always submit the proposal to the user before writing: skill changes are applied only after validation.
- Record the decision and its subject in the Org journal (org-journal skill) when the user confirms.
- After each creation or update, maintain the central registry (next section).

## Skills registry

The registry `skills-registry.md` (in this skill's folder) is the single source of truth for the platform: every skill, its tier, its topic, incoming/outgoing links, status and last update date. Update it after any skill creation, update or deletion.

Completion chain: conversation -> journal entry (maturation via org-journal) -> stable pattern -> skill created/updated (skill-creator) -> registry updated -> Quarto site regenerated (skill-wiki-publisher).

## Conventions of the platform

- **Inter-skill links**: each skill carries a `## Related skills` section with links in the form `[skill_name](../skill_name/SKILL.md)`. These links are the wiki edges of the platform.
- **Topic anchoring**: each skill's description mentions its master and journal topic, e.g. "Leaf skill of topic 04 AI & LLM".
- **Visibility levels** (evolution of the former shared/private statuses; recorded in the registry and in each skill's frontmatter):
  - `private`: personal skill, stays on the user's computer (local skills folder, not synced to the workspace repo, no public wiki page).
  - `project`: personal skill made public in the context of a realized project or task; published together with the deliverable it is attached to (e.g. the report it produced), with a backlink to that deliverable; candidate for promotion to `shared`.
  - `shared`: fully integrated into the platform; versioned in the workspace repo, documented on the Quarto wiki.
- **Two-axis master structure (shared tier)**:
  - *Project masters*: anchored to a main project (e.g. master-pinchsmall, master-energyscope, master-eco for energy communities using the REHO platform, rehoe.readthedocs.io); they carry the domain language of their project. There is no master-mole.
  - *Capability submasters*: cross-project procedures (candidates: generate-report, collect-information, generate-values; list to be refined); a leaf skill typically sits at an intersection of a project master and a capability submaster.
  - Topic masters (journal topics) remain the masters of the private and institutional perimeters; the project/capability axes apply to the shared tier.
  - First shared master of the consolidation: skills management, associated with the skill wiki (see master-ai-llm and skill-wiki-publisher).

## Discussion style

Prefer English by default unless the user writes in French; keep the user's personalization instructions as the standing frame.

## Related skills

- [skills-registry.md](./skills-registry.md) — the platform registry (support file)
- [org-journal](../org-journal/SKILL.md) — journal recording of skill decisions
- [skill-creator](../skill-creator/SKILL.md) — creation/update of skills
- [master-ai-llm](../master-ai-llm/SKILL.md) — topic master, journal topic 04 (pilot)
