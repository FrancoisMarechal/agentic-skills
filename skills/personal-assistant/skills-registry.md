# Skills Registry

Single source of truth of the skill platform. Updated after every skill creation, update or deletion (kept by the personal-assistant master skill; the skill-wiki-publisher generates the Quarto navigation site from this file).

Conventions:
- Tier 1 = master personal assistant; Tier 2 = masters (topic masters for private/institutional perimeters, project masters and capability submasters for the shared tier); Tier 3 = leaf skills.
- Visibility: `private` (stays on the computer, not published) | `project` (personal skill published with the deliverable it is attached to) | `shared` (integrated in the platform, versioned in the workspace repo, documented on the wiki).
- Links: `[skill_name](../skill_name/SKILL.md)`; topic = Org reasoning journal topic.
- Status: active | to-review | proposed.

| Skill | Tier | Topic | Visibility | Status | Updated | Links to |
|---|---|---|---|---|---|---|
| personal-assistant | 1 | all (router) | shared | active | 2026-12-11 | skill-creator, org-journal, master-ai-llm |
| master-ai-llm | 2 | 04 AI & LLM | shared | active | 2026-12-11 | skill-creator, skill-evolution, org-journal, org-quarto, org-explorer, org-creativity, update-in-my-field-of-research, skill-wiki-publisher, personal-assistant |
| master-energy-climate | 2 | 01 Energy & Climate Transition | shared | active | 2026-11-26 | co-2-emission-factors, update-in-my-field-of-research, org-quarto, master-process-engineering |
| master-process-engineering | 2 | 02 Process System Engineering | shared | active | 2026-11-26 | org-coding, master-energy-climate, org-quarto |
| master-publishing-digital | 2 | 03 Publishing & Digital Tools | shared | active | 2026-11-26 | org-quarto, technical-report-publisher, skill-wiki-publisher, master-ai-llm |
| master-research-practice | 2 | 05 Research & Science Practice | shared | active | 2026-11-26 | update-in-my-field-of-research, phd-thesis-evaluation, org-creativity, org-quarto |
| master-cfc | 2 | 12 CFC | shared (institutional, public docs only) | active | 2026-11-26 | letter-writer, org-quarto, master-activities-lab |
| master-activities-lab | 2 | 14 Activities (lab side) | shared | active | 2026-11-26 | letter-writer, phd-thesis-evaluation, master-research-practice, master-cfc |
| master-health-medicine | 2 | 06 Health & Medicine | private | active | 2026-11-26 | org-journal |
| master-wine-food-gastronomy | 2 | 07 Wine, Food & Gastronomy | private | active | 2026-11-26 | org-journal |
| master-design-creative | 2 | 08 Design & Creative | private | active | 2026-11-26 | org-journal, master-publishing-digital |
| master-politics-society | 2 | 09 Politics, Society & Switzerland | private | active | 2026-11-26 | org-journal, master-cfc |
| master-language-translation | 2 | 10 Language & Translation | private | active | 2026-11-26 | org-journal, letter-writer |
| master-open-questions-curiosity | 2 | 11 Open Questions & Curiosity | private | active | 2026-11-26 | org-journal, org-creativity |
| master-pinchsmall | 2 | 02 Process System Engineering (project: PinchSmall) | shared | proposed | 2026-12-11 | pinchsmall-offer-writer, master-process-engineering |
| master-energyscope | 2 | 02 Process System Engineering (project: EnergyScope) | shared | proposed | 2026-12-11 | master-process-engineering, master-energy-climate |
| master-eco | 2 | 01 Energy & Climate Transition (project: energy communities, REHO platform, rehoe.readthedocs.io) | shared | proposed | 2026-12-11 | master-energy-climate, org-quarto |
| org-journal | 3 | 04 AI & LLM (journal across topics) | shared | active | 2026-11 | personal-assistant, master-ai-llm, org-quarto |
| skill-creator | 3 | 04 AI & LLM | shared | active | 2026-11 | personal-assistant, master-ai-llm |
| skill-evolution | 3 | 04 AI & LLM | shared | active | 2026-12-11 | skill-creator, skill-wiki-publisher, skill-example-validator, agent-dialogue-protocol, task-coordination, master-ai-llm |
| agent-dialogue-protocol | 3 | 04 AI & LLM | shared | active | 2026-12-02 | task-coordination, skill-evolution, master-ai-llm |
| task-coordination | 3 | 04 AI & LLM | shared | active | 2026-12-02 | agent-dialogue-protocol, skill-evolution, master-ai-llm |
| org-quarto | 3 | 03 Publishing & Digital Tools | shared | active | 2026-11 | org-journal, blog-publisher, technical-report-publisher, scientific-paper-publisher |
| org-explorer | 3 | 04/03 | shared | active | 2026-11 | org-journal, master-ai-llm |
| org-creativity | 3 | cross-topics | shared | active | 2026-11 | org-explorer, org-journal |
| update-in-my-field-of-research | 3 | 05 Research & Science Practice | shared | active | 2026-11 | master-ai-llm (04) |
| co-2-emission-factors | 3 | 01 Energy & Climate Transition | shared | active | 2026-11 | master-energy-climate |
| perry-heat-exchangers | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-24 | master-process-engineering |
| perry-distillation | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-24 | master-process-engineering, perry-heat-exchangers (condenser/reboiler duties) |
| perry-gas-absorption | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-24 | master-process-engineering, perry-distillation (solvent regeneration) |
| perry-drying | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-24 | master-process-engineering, perry-heat-exchangers (air heaters and duties) |
| perry-fluid-transport | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-24 | master-process-engineering, perry-heat-exchangers (circuit duties) |
| perry-reactors | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, chemical-compound-properties (kinetics data) |
| perry-liquid-extraction | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-distillation (solvent recovery) |
| perry-adsorption | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-gas-absorption (solvent vs sorbent routes) |
| perry-evaporators | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-heat-exchangers (heating surfaces) |
| perry-crystallization | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-evaporators (evaporative crystallizers) |
| perry-membranes | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-gas-absorption (alternative separation routes) |
| perry-leaching | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-liquid-extraction (liquid-liquid counterpart) |
| perry-agitation | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-reactors (agitated CSTRs) |
| perry-sedimentation | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-leaching (washer flowsheets) |
| perry-filtration | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-25 | master-process-engineering, perry-sedimentation (thickening before filtering) |
| perry-centrifuges | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-26 | master-process-engineering, perry-sedimentation (1-g counterpart) |
| perry-gas-solid-ops | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-26 | master-process-engineering, perry-fluid-transport (gas flow context), perry-centrifuges (dust collection chain) |
| perry-solid-solid-ops | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-26 | master-process-engineering, perry-size-reduction (size analysis before grinding), perry-sedimentation (slurry sampling) |
| perry-size-reduction | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-26 | master-process-engineering, perry-solid-solid-ops (screen analysis), perry-reactors (liberation before reaction) |
| perry-bulk-solids-handling | 3 | 02 Process System Engineering (collection: Perry chemical engineering) | shared | proposed | 2026-12-26 | master-process-engineering, perry-drying (dried-solids packaging), perry-size-reduction (ground-product conveying) |
| perry-thermodynamics | 3 | 02 Process System Engineering (collection: Perry chemical engineering; GENERIC foundation layer) | shared | proposed | 2026-12-26 | master-process-engineering, perry-distillation (VLE), perry-reactors (reaction equilibrium), perry-fluid-transport (residual properties), chemical-compound-properties (compound data and PC-SAFT parameters) |
| perry-heat-mass-transfer | 3 | 02 Process System Engineering (collection: Perry chemical engineering; GENERIC foundation layer) | shared | proposed | 2026-12-26 | master-process-engineering, perry-heat-exchangers (film coefficients), perry-gas-absorption (mass transfer), perry-drying (transport fundamentals) |
| perry-physical-data | 3 | 02 Process System Engineering (collection: Perry chemical engineering; GENERIC foundation layer) | shared | proposed | 2026-12-26 | master-process-engineering, perry-drying (water anchors), chemical-compound-properties (estimation routing) |
| letter-writer | 3 | 14 Activities A1 | shared | active | 2026-11 | master-activities-lab |
| technical-report-publisher | 3 | 03 Publishing | shared | active | 2026-11 | org-quarto, org-journal |
| phd-thesis-evaluation | 3 | 14 Activities A4 | shared | active | 2026-11 | master-activities-lab |
| pinchsmall-offer-writer | 3 | 02 Process System Engineering | shared | active | 2026-12-11 | master-process-engineering, master-pinchsmall (proposed) |
| skill-wiki-publisher | 3 | 04 AI & LLM | shared | active | 2026-12-08 | personal-assistant (registry reader), skill-creator, skill-example-validator, org-quarto, master-ai-llm |
| skill-example-validator | 3 | 04 AI & LLM | shared | active | 2026-12-08 | skill-evolution, skill-wiki-publisher, org-journal, skill-creator |
| execution-trace-publisher | 3 | 04 AI & LLM (skills management) | shared | active (pilot trace published 2026-12-11) | 2026-12-11 | skill-wiki-publisher, technical-report-publisher, org-journal, skill-evolution, master-ai-llm, personal-assistant |
| per-capita-perspective | 3 | 01 Energy & Climate Transition | private | active | 2026-12-08 | master-energy-climate |

Migration status: shared skills are versioned in the workspace repo under `skills/` (git history: commits/main/skills/<name>), with `contributors:` frontmatter. Blog announcement posts live in `skills-wiki/posts/`.

Pending migrations (meta-evolution TODOs):
- Scope review 2026-11-26: all 12 subject masters created (6 shared, 6 private); private masters (06, 07, 08, 09, 10, 11) not published, no public wiki pages.
- Visibility consolidation 2026-12-11: three visibility levels (private / project / shared) introduced; two-axis shared master structure (project masters + capability submasters) defined in personal-assistant. Proposed project masters: master-pinchsmall, master-energyscope, master-eco (REHO energy communities). No master-mole. Capability submasters (candidates: generate-report, collect-information, generate-values): list to be refined. First shared master of the consolidation: skills management, associated with the skill wiki (master-ai-llm + skill-wiki-publisher).
- Wiki page spec consolidation 2026-12-11: each skill page now carries seven fixed human-readable sections (what it does, why it exists, domain-specific language, tasks and executions, execution planning and data exchange, data sources, in the storyline).
- execution-trace-publisher created 2026-12-11: per-conversation execution-trace mini-websites (actions, data exchange, skill links, reasoning summary), stored in skills-wiki/traces/, cited by reporting tools as supplementary information next to the data references.
- No skill carries visibility `project` yet: the level becomes real the first time a personal skill is published together with a realized deliverable (e.g. a report).
