# Skills-UI: a web interface for the agentic-skills platform

Plan for a self-hosted web application that operates the [agentic-skills](../README.md) platform the way Vibe or Claude operate their own agent systems: a conversational chat, agent-generated suggested follow-up questions, a canvas/artifact panel, and an Org reasoning journal view where each chunk of the org file is edited as a canvas block.

## Objectives

1. **Chat with the skills system**: a web chat that routes requests through the tier-1 `personal-assistant` router and loads tier-2/3 skills on demand (progressive disclosure: frontmatter first, body on demand).
2. **Suggested follow-up questions**: the agent proposes a list of next-step questions at the end of each answer, mirroring the org-journal confirmation questions.
3. **Canvas-style artifacts**: any document the agent produces (report, qmd, offer, table) opens in an editable side panel, with version history, export and share.
4. **Org journaling in the UI**: the reasoning journal (`org/reasoning-v1.org`, local copy `~/Desktop/org/reasoning-v1.org`) is parsed into entries; each journal entry/chunk becomes an editable canvas block. Saving a block rewrites only that entry in the org file (never the whole file), through the same pending-file discipline as the `org-journal` skill.

## Chosen stack

- **[assistant-ui](https://www.assistant-ui.com/)** (open source, MIT-friendly, TypeScript/React): production-grade chat components with streaming, tool calls, persistence, and an open-source implementation of ChatGPT Canvas in its examples. This is the canvas reference we adapt.
- **Next.js (App Router)** + Tailwind CSS: host and style the components; deployable on the same infrastructure as the skills-wiki (GitHub Pages for the wiki, a small Node server for the UI, since chat needs a backend).
- **LLM backend**: provider-flexible (Mistral API first, Claude/OpenAI compatible). assistant-ui talks to any OpenAI-compatible endpoint; skills are injected as system prompts / tools.
- **Org parsing**: a JS org-mode parser (e.g. `org-mode-parser` or a small custom parser limited to the subset used by the journal: level-1/2/3 headings, `:PROPERTIES:` drawers, TODO/SCHEDULED lines, plain lists).
- **No database in V1**: the org file, the skills folder and the canvas artifacts are all plain files in git repositories. Git is the persistence layer and version history.

## Architecture

```
Browser (Next.js + assistant-ui)
├── Chat panel            # assistant-ui thread, streaming, suggested questions
├── Canvas panel          # artifact editor (document, table, org entry block)
└── Journal sidebar       # org topics → months → entries, click to open a block
        │
        ▼
API routes (Node)
├── /api/chat             # orchestrator: router skill → skill loading → LLM call
├── /api/skills           # reads skills.json + SKILL.md files (routing + bodies)
├── /api/org              # parse org/reasoning-v1.org → entries JSON; patch entry
├── /api/artifacts        # CRUD canvas artifacts (files in a git repo)
└── /api/pending          # org/journal-pending/ write + import (org-journal flow)
        │
        ▼
Filesystem / git
├── agentic-skills repo   # skills + registry (read-only from the UI)
├── workspace repo        # org/reasoning-v1.org + org/journal-pending/
└── artifacts folder      # canvas documents, one file per artifact
```

## The org file as canvas blocks (core principle)

The org journal is treated as a set of addressable chunks, one canvas block per chunk:

- **Chunk = journal entry**: a level-3 heading (`*** [YYYY-MM-DD] title`) with its `:PROPERTIES:` drawer, level bullets (`curiosity`, `construction`, ...) and `- sources:` list. The unit of display and of edit is the entry, never the topic or the file.
- **Addressing**: each block gets a stable ID derived from topic number, month heading and entry date+slug (`04-ai-llm/2026-12/2026-12-17-skills-ui-plan`). The parser produces JSON blocks: `{ id, topic, month, date, title, entryType, levels, content, sources }`.
- **Read path**: `GET /api/org` returns the parsed tree (topics → months → entries). The journal sidebar renders it; clicking an entry opens it as a canvas block.
- **Edit path**: the block is edited in the canvas panel (structured fields for level bullets and sources). `PATCH /api/org` rewrites only the text span of that entry in the file, re-serializing the entry body, and leaves the rest of the file byte-identical.
- **New entries**: created through the same pending-file discipline as the `org-journal` skill: write `org/journal-pending/YYYY-MM-DD-<slug>.org` with `# TOPIC:` / `# DATE:` headers, then a small import step appends it under the right heading. The UI can run the import; the pending file remains an audit trail and a safety net.
- **Safety**: the full org file is never rewritten from a parsed object. Edits are surgical string replacements anchored on the entry heading and its end boundary; the file is committed to git on every successful patch, so any mistake is revertible with `git diff`.

## Chat ↔ skills ↔ journal loop

1. User sends a request; the orchestrator injects the `personal-assistant` router plus the skills registry (one line per skill: name + activation trigger).
2. The matching `SKILL.md` bodies are loaded as context/tools; the agent answers in the chat.
3. At the end of an answer the agent emits a structured `suggested_questions` tool call; the UI renders them as tappable next-step chips.
4. Durable outcomes open as canvas blocks: reports/offers as document artifacts, journal entries as org blocks.
5. A `record_to_journal` tool lets the agent propose a journal entry (topic, entry type, levels, sources) that the user confirms and saves, exactly as the org-journal skill does in conversation.

## Development plan

| Phase | Scope | Effort |
| --- | --- | --- |
| 0 | Repo scaffold, Next.js + assistant-ui hello-chat against Mistral API | ~1 day |
| 1 | Skills integration: registry injection, skill loading on demand, suggested-questions tool | days |
| 2 | Canvas panel: document artifacts (markdown editor + preview + export), versioning via git | days |
| 3 | Org module: parser, entry addressing, sidebar tree, read-only block view | days |
| 4 | Org block editing + pending-file write path + git commit per patch | days |
| 5 | Journaling tools for the agent (propose entry, confirm, save) and the skills-wiki cross-links | days |

Phases 0-2 alone already deliver "Vibe-like" operation of the skills platform from a webapp; phases 3-4 deliver the org journaling principle as canvas blocks.

## Alternatives considered

- **LibreChat / Open WebUI / LobeChat**: fastest to a hosted chat with agents, but no canvas-as-editable-org-block concept and no native org-mode support; heavy to bend to the three-tier skills routing.
- **CopilotKit**: equivalent component library, more opinionated towards generative UI inside existing apps; assistant-ui wins on the ready Canvas example.
- **organice / org-web**: open-source org editors, useful reference for the parser and edit flows, but they are generic org editors, not agent interfaces.

## Status

Plan drafted 2026-12-17.

**Phase 0 scaffold done (2026-12-17)**: Next.js + assistant-ui app in this folder:

```
skills-ui/
├── app/
│   ├── api/chat/route.ts   # POST: registry-injected system prompt + Mistral streaming
│   ├── layout.tsx, page.tsx, globals.css
├── components/Chat.tsx     # assistant-ui Thread wired to the AI SDK useChat runtime
├── package.json, tsconfig.json, next.config.ts, postcss.config.mjs
└── .env.example            # copy to .env.local and set MISTRAL_API_KEY
```

Run it locally:

```bash
cd skills-ui
cp .env.example .env.local   # then set your Mistral API key
npm install
npm run dev                  # http://localhost:3000
```

Phase 0 behaviour: the skills registry from `../skills.json` is injected into the
system prompt (router mode) and the chat streams via `mistral-large-latest`.

**Phase 1 done (2026-12-18)**: real skill loading + structured suggested questions.

- `load_skill` tool: the model reads the registry in the system prompt, then
  loads the full body of the matching `skills/<name>/SKILL.md` (frontmatter
  stripped, capped at 24k chars) before answering. This is progressive
  disclosure level 2: registry first, bodies on demand.
- `suggested_questions` tool: the model finishes each answer with 2-4
  follow-up questions, rendered client-side as clickable chips
  (`ThreadPrimitive.Suggestion`), not as text in the answer.
- Multi-step tool loop via `stopWhen: stepCountIs(5)`.
- Markdown rendering of answers (react-markdown + remark-gfm), UI status bar
  (working/ready), send/stop buttons, error display in the thread.

Remaining for phase 3+: org journal sidebar and editable org blocks.

**Phase 2 done (2026-12-18)**: canvas artifacts panel.

- `create_artifact` tool: the model calls it for substantial deliverables
  (report, letter, offer, plan) with name + Markdown content; the content is
  saved server-side (lib/artifacts.ts) to `skills-ui/artifacts/<slug>.md`,
  with the previous version moved to `artifacts/.versions/` on overwrite.
- Canvas panel (components/Canvas.tsx): opens from the artifact card in the
  chat ("Open in Canvas"), edit (textarea) / preview (Markdown) toggle,
  Save → POST /api/artifacts, unsaved-changes indicator.
- `GET /api/artifacts` lists saved artifacts.
- `task_summary` tool: the model ends each task with a structured execution
  recap (what was asked / done / produced) plus the list of skills used,
  rendered as a non-editable summary card with links to each skill's wiki page
  (GitHub Pages, skills-wiki/skills/<name>.qmd).
