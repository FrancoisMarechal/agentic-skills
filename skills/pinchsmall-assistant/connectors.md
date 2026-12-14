# Connectors of pinchsmall-assistant

Per the platform spec (skills/master-ai-llm/platform-spec-subskills-and-connectors.md).

| Connector | Family | Access | Generated? | Fallback when unavailable |
|---|---|---|---|---|
| PinchSmall application | App connector | PinchSmall MCP tools (list_pinchsmall_docs, search_pinchsmall_docs, read_pinchsmall_doc, project tools, run tools), as on the ipeseai bot-studio platform | No (external application, pinchsmall.epfl.ch) | Guide via the official documentation https://pinchsmall.epfl.ch/docs with exact screen/button names; user performs GUI actions |
| PinchSmall Problem-Definition Knowledge Base | Library (documented knowledge asset) | Support file `problem-definition-knowledge-base.md` of the sub-skill pinchsmall-problem-definition | Imported from ipeseai (posts/PinchSmall/ProblemDefinition/instruction.qmd), 2026-12-11 | None needed (embedded) |

Provenance: import_ipeseai workstream (journal topic 04, 2026-12-11).
