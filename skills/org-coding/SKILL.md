---
name: |
  org-coding
description: |
  Load when the user wants to set up or develop the code of a programming project from the Org journal Projects section (e.g. OSMOSE ET, xymap): define the domain specific language, choose the programming language favoring computing efficiency, plan development steps (coding, documentation, validation, usage examples). Coding starts in the Org file specification and is developed in the GitHub workspace repo.
---

# org-coding

Sets up and develops programming projects identified in the Org reasoning journal (section "12 Projects", projects of TYPE calculation-framework or programming). The coding starts in the Org file (specification, DSL, plan) and is later developed in the GitHub workspace (repo files, commits).

## When to load
The user asks to set up, start, plan or develop the code of a journal project: OSMOSE ET, xymap, or a new programming project ("set up the code for ...", "start coding the ... project", "define the DSL of ...").

## Sources
- Journal: GitHub "FrancoisMarechal/workspace" path "org/reasoning-v1.org" (section * 12 Projects), or local Mac copy "/Users/marech/Desktop/org/reasoning-v1.org".
- Target repo: the project's :REPO: property (e.g. FrancoisMarechal/workspace or xymap).

## Process (mirrors the journal TODO list of the project subtree)

### Step 1: Specification in Org (Analyse phase, org first)
Work on the project subtree in the journal:
1. **Domain specific language**: define the problem-definition DSL: grammar (entities, attributes, relations), an example problem statement, and the execution semantics. Keep it minimal: a configuration/problem language, not a general programming language. Record the DSL spec as a sub-entry of the project subtree (confirm before writing).
2. **Language choice**: evaluate 2-3 candidate languages for the compute engine with explicit criteria: computing efficiency first (JIT, native numerics, parallelism), then ecosystem for the domain, team fit, maintainability. Default orientation: Julia for numerical engines, Python for glue/plotting; Rust if raw throughput dominates and the ecosystem suffices. Present the comparison and recommendation, let the user decide; record the decision + rationale in the subtree.
3. **Development plan**: steps in the project TODO list: (a) DSL definition, (b) language choice, (c) code skeleton, (d) core coding, (e) documentation, (f) validation, (g) usage examples. Each step is a TODO with an expected result.

### Step 2: Code skeleton in the GitHub workspace (Generate phase)
- Only after the user confirms the plan: create the repo structure with github_app (create_or_update_file; confirm the repo/folder from the :REPO: property first):
```
<project>/
  README.md            # purpose, install, quickstart, link to the journal subtree
  docs/                # DSL spec, design decisions (mirrored from Org)
  src/                 # engine code, docstring-documented files (technical-report-publisher convention)
  test/                # validation cases with known solutions
  examples/            # usage examples, one per DSL feature
```
- Docstring convention on every code file: purpose, inputs, outputs, usage, source (« Org journal, project <name>, entry <date>»).
- The DSL spec goes to docs/ and its Org entry gets a "-> Code: <repo path>" back-reference.

### Step 3: Coding, documentation, validation
- Code incrementally against the plan's TODOs; after each increment mark the corresponding TODO DONE in the journal (with user confirmation).
- Documentation is written with the code (docstrings), plus README quickstart and DSL reference (docs/).
- Validation: test/ holds cases with known solutions; every example in examples/ must run end-to-end and be the acceptance test of a DSL feature. Report validation results with receipts (test output).
- Never push to a default branch of a shared repo without explicit instruction; land work in clear commits ("project: <step> <description>").

### Step 4: Journal write-back
After each session, propose updating the project subtree: progress state, decisions taken, next TODO, results receipts (medium: test outputs, key numbers). Confirm before writing (org-journal conventions).

## Handoff criteria ( Emacs/gptel )
If an extended design reasoning session on one step is needed, recommend the emacsclient handoff (see org-explorer conventions): the reasoning belongs in the project subtree via gptel, coding in the workspace via Vibe CLI.

## Rules
- The journal stays the specification source of truth; the repo is the implementation. On divergence, ask which is right, then align both.
- Favor computing efficiency in language choice; justify any deviation explicitly in the subtree.
- Do not start coding before DSL and plan are confirmed in Org.
- All TODO movements in the journal require user confirmation.