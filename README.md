# Agentic Skills V0

A portable library of **LLLM agent skills**: self-contained instruction packages that give any AI assistant a repeatable method, a domain-specific language and, when useful, executable scripts. Skills are written once in the open `SKILL.md` format and imported into Vibe (Mistral), Claude (Anthropic), ChatGPT (OpenAI) and other AI systems.

V0 is the first shared release of the platform: **34 skills** organized in three tiers, a machine-readable manifest, an installer, and a wiki-style website that explains every skill for humans.

## What is a skill here?

Each skill lives in its own folder and follows one contract (the "genome"):

```
skills/<name>/
├── SKILL.md        # YAML frontmatter (name, description as activation trigger, max 1024 chars) + durable instructions
├── examples/       # optional: dated, validated examples of real executions
└── <support files> # optional: templates, schemas, scripts, reference material
```

- The `description` says **when to load** the skill (activation trigger), not what it is. The agent reads only frontmatter for routing; the body is loaded on demand (progressive disclosure).
- Each skill defines a small **domain-specific language** (its 3-8 key terms), documented on its wiki page.
- Skills link to each other (`Related skills`), forming a navigable platform, not a pile of prompts.

## Platform architecture (three tiers)

1. **Tier 1, master router**: [personal-assistant](skills/personal-assistant/SKILL.md) routes any request to the right subject and drives the skill lifecycle.
2. **Tier 2, topic masters**: one per domain (AI & LLM, energy & climate, process engineering, publishing, research practice, lab activities, CFC). They define the domain language and delegate to leaf skills.
3. **Tier 3, leaf skills**: the executable methods (create skills, publish reports, write letters, evaluate PhD theses, structure CO2 emission factors, ...).

The single source of truth is the [skills registry](skills/personal-assistant/skills-registry.md) (tier, topic, visibility, status, links). A machine-readable [skills.json](skills.json) manifest is generated from it.

## Repository layout

```
├── README.md                 # this file
├── LICENSE                   # MIT
├── AGENTS.md                 # entry point for coding agents (Codex, Cursor, Copilot...)
├── skills.json               # machine-readable manifest of all skills
├── skills/                   # the 33 skills (SKILL.md + support files)
├── skills-wiki/              # Quarto wiki website: human explanations of every skill
├── scripts/
│   ├── install.sh            # install skills into Claude Code / Codex / Copilot / Cursor
│   ├── build-manifest.py     # regenerate skills.json from skills/ frontmatter
│   └── export-static.sh      # generate AGENTS.md, .cursor rules, copilot-instructions
└── .github/workflows/skills-wiki-pages.yml   # deploys the wiki to GitHub Pages
```

## How to import the skills

The `SKILL.md` format (YAML frontmatter + Markdown body) is natively understood by Claude and ChatGPT; for the other systems the installer and export scripts do the adaptation. In all cases, start by cloning the repository:

```bash
git clone https://github.com/FrancoisMarechal/agentic-skills.git
cd agentic-skills
```

### Vibe (Mistral AI)

1. Open Vibe, go to **Context > Skills > New skill**.
2. Give the skill the name from the `SKILL.md` frontmatter and paste the file content (frontmatter removed, body kept).
3. Repeat for each skill you want; invoke with `/` or `@` followed by the skill name.
4. Tip: you can also just ask Vibe "create a skill from this file" and attach the `SKILL.md`.
5. In self-hosted or workspace setups that load skills from a folder, clone the repository into your skills directory directly.

### Claude Code (Anthropic)

Claude Code reads the native `SKILL.md` format from the filesystem:

```bash
# personal skills (all projects)
./scripts/install.sh --target claude --scope personal

# or, project skills for this repository only
cp -r skills/* .claude/skills/
```

This copies every skill folder into `~/.claude/skills/` (personal) or `.claude/skills/` (project). Claude Code discovers them automatically; no upload needed.

### claude.ai (web)

1. Zip one or more skill folders (`zip my-skills.zip skills/<name>` for each skill you want).
2. In claude.ai open **Settings > Capabilities (or Skills) > Upload skill** and select the ZIP.
3. Available on Pro, Max, Team and Enterprise plans; mention the skill by name in a conversation to activate it.

### ChatGPT (OpenAI)

ChatGPT reads the same `SKILL.md` format as Claude:

1. Open **Settings > Connectors / Skills** (availability depends on plan).
2. Create a new skill and upload or paste the `SKILL.md` content of the skill folder (with its support files when asked).

For **OpenAI Codex** and other coding agents that use `AGENTS.md`:

```bash
./scripts/install.sh --target codex
```

This installs the repository-level [AGENTS.md](AGENTS.md) and makes the skill descriptions available to the agent; Codex then loads the relevant `skills/<name>/SKILL.md` when a task matches.

### GitHub Copilot

```bash
./scripts/install.sh --target copilot
```

Generates `.github/copilot-instructions.md` from the registry (one line per skill: name + activation trigger). Copilot then references the skill bodies as workspace files.

### Cursor

```bash
./scripts/install.sh --target cursor
```

Generates `.cursor/rules/agentic-skills.mdc` with the skill list and routing instructions; the `skills/` folder stays available in the workspace for full bodies.

### Gemini CLI and any other assistant

- **Gemini CLI**: `./scripts/install.sh --target gemini` creates a `GEMINI.md` section from the registry.
- **Any LLM (system prompt)**: paste the `SKILL.md` body of the relevant skill into the system prompt or custom instructions; paste the personal-assistant skill first if you want the routing behaviour.

## The wiki (human documentation)

`skills-wiki/` is a Quarto website with one page per skill: what it does, why it exists, its domain-specific language, tasks and executions, data exchanges, data sources and where it sits in the storyline, plus a blog of announcements and per-conversation execution traces. Render it locally with `quarto render skills-wiki` or read it online at the GitHub Pages URL of this repository (deployed automatically by the included workflow).

## Scripts

- `scripts/install.sh` — one-command installation for Claude Code, Codex, Copilot, Cursor, Gemini or a custom directory; `--skills` selects a subset.
- `scripts/build-manifest.py` — regenerates `skills.json` (name, description, tier, topic, files) from `skills/`; run after adding or editing skills.
- `scripts/export-static.sh` — regenerates the static adapter files (AGENTS.md sections, cursor rules, copilot instructions) from the registry.

## Contributing

Skills evolve through a loop defined by the platform itself: create, update, merge, deprecate, each with an activation-trigger description, at least one validated example and a registry entry. See the [skill-creator](skills/skill-creator/SKILL.md) and [skill-evolution](skills/skill-evolution/SKILL.md) skills, and open an issue or pull request.

## License

[MIT](LICENSE), Francois Marechal (EPFL-IPESE). Each skill carries its contributors in its frontmatter.
