# Connectors of energyscope-agent

Per the platform spec (skills/master-ai-llm/platform-spec-subskills-and-connectors.md).

| Connector | Family | Access | Generated? | Fallback when unavailable |
|---|---|---|---|---|
| EnergyScope model (ES-core) | Calculation engine (MILP: design + hourly operation) | AMPL core files from https://gitlab.com/energyscope/energyscope (docs/assets/ES-core.zip) | No (external open-source model) | Cannot run; document the limitation and point to the official repo |
| energyscope Python library | Library (code) | `pip install energyscope` (includes AMPL); license UUID from portal.ampl.com | No (external library) | Option A: amplpy + AMPL files directly; or GLPK command line (glpsol) |
| Instruction manual | Library (documented knowledge asset) | Support file `instruction-manual.md` of this skill | Imported from ipeseai (posts/EnergyScope/index.qmd), 2026-01-16 author Shubhangi Misra, IPESE | None needed (embedded) |

Provenance: import_ipeseai workstream (journal topic 04, 2026-12-11).
