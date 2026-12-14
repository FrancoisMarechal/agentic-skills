# The Open Skills Commons — community specification (draft v0.1)

Vision: a Wikipedia-style community where the shared unit is not a knowledge
page but an executable skill (a how-to) that progressively compiles into
verified code. Status: proposal, 2026-12-08. Owner: personal-assistant /
skill-evolution, topic 04.

## 1. Problem

Wikipedia captures declarative knowledge with open contribution and review.
Procedural knowledge (how to compute a budget, evaluate a thesis, price an
offer, build a report) still lives in private prompts and single-vendor agent
platforms. Skills are the natural unit: small, linked, versioned how-tos that
an LLM agent can load. The commons makes them public, neutral and progressively
executable (layers 0-3, see skill-contract-v2.md).

## 2. Principles

1. **Skill as a document**: plain Markdown + YAML frontmatter + literate code
   blocks. No binary artifacts, no vendor formats. Editable in any editor,
   reviewable in any PR.
2. **Progressive compilation**: contribution at layer 0 costs an afternoon of
   prose. Executability is earned, never required (examples → assertions →
   tangled code), mirroring proposed → expert-validated.
3. **Tests are the review culture**: `skill test` green is the counterpart of
   Wikipedia's patrol. Expert validation promotes examples; CI replay keeps
   them honest.
4. **Trust perimeter**: frontmatter `tools:` and `permissions:` are enforced
   by the runner. A skill that exceeds its declared perimeter fails closed.
5. **LLM vendors are swapable**: the runner is the neutral execution contract
   (like MCP for tools); any agent (Vibe, Claude Code, Codex, Cursor) may host.

## 3. Artifacts

| Artifact | Role | Wikipedia analogue |
|---|---|---|
| `SKILL.md` (+ support files) | the skill | article |
| `examples/*.md` with assertions | validation record | citation + review |
| `skills-registry` (fork-per-topic) | index | categories |
| `skill` CLI (build/test/validate/install) | execution contract | MediaWiki software |
| PR + CI replay | contribution flow | edit + patrol |

## 4. Roadmap from the private platform

- M1 (done 2026-12-08): genome contract v2; pilot skill at layer 2
  (per-capita-perspective), `skill build/test` semantics demonstrated with a
  real bug caught by tests.
- M2: standalone `skill` CLI (Rust, single binary): tangle, run tests,
  validate frontmatter, install from a git URL. Registry gains `layer` column.
- M3: neutralize shared leaf skills: strip personal context, add LICENSE
  (code MIT, prose CC-BY), CONTRIBUTING with the example-assertion workflow.
- M4: public registry (a plain git repo + static index is enough to start);
  reference skill published; agent-side adapter for one external agent.
- M5: governance: three maintainers, RFC process on the registry repo,
  deprecation protocol for skills rotting against model/tool drift.

## 5. Known risks

- **Prompt injection**: a skill instructs an LLM; the runner must sandbox
  execution (permissions, no network by default) and CI must diff behavior.
- **Model drift**: assertions pin behavior, not prompts; skills whose layer-0
  prose silently depends on a model quirk must promote to layer 2 or deprecate.
- **Cold start**: quality over quantity; start from the existing validated
  leaf skills, not from a scrape.

## Related skills

- [skill-contract-v2.md](./skill-contract-v2.md) — the format being standardized
- [skill-creator](../../skill-creator/SKILL.md), [skill-example-validator](../../skill-example-validator/SKILL.md)
- [personal-assistant](../../personal-assistant/SKILL.md) — private platform pilot
