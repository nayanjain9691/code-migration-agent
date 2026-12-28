# Project structure

Code folder tree. Docs are mapped in [docs/README.md](README.md). `[planned]` = created by the v0 task named; exact locations of prompts, recordings and run records are confirmed while building those tasks.

```
code-migration-agent/
├── .github/workflows/        # CI: lint, type-check, unit tests (v0 task #3)          [planned]
├── docs/                     # all planning and design docs (see docs/README.md)
├── docs-personal/            # private notes, git-ignored, never pushed
├── config/
│   ├── default.yaml          # all settings, committed (decision 011)
│   └── config.local.yaml     # personal overrides, git-ignored
├── src/code_migration_agent/ # the agent's Python package
│   ├── base.py               # StrictModel: shared base that rejects unknown fields
│   ├── config.py             # settings loader and secrets (decision 011)
│   ├── agent/                # orchestrator graph and agents (Planner, Fixer, Reviewer)
│   ├── tools/                # tools the agent calls: read/search/edit files, build, test, git
│   ├── retrieval/            # code understanding: tree-sitter chunking, symbol + vector search, re-ranking (v2)
│   ├── memory/               # short-term (current attempt), working (plan/progress), long-term (error → fix library, v3)
│   ├── migrations/           # pluggable migration specs, one folder each
│   │   └── junit4_to_junit5/ # spec.yaml (+ hooks.py only if needed) (v0 task #12)     [planned]
│   ├── prompts/              # versioned prompt files, e.g. fixer.v1.md (v0 task #21)   [planned]
│   ├── sandbox/              # runs builds/tests of untrusted repos in Docker, network-restricted
│   ├── guardrails/           # anti-gaming checks, prompt-injection defence, budgets, secret scrubbing
│   ├── llm/                  # LLM wrapper: provider clients, replay/record/live, cost guard; routing, caching, fallbacks later
│   └── adapters/             # ecosystem-specific: language, build, recipe engine, verifier rules, sandbox image
├── evals/
│   ├── repos/                # eval repo lists (v0 picks, then MigrationBench subset + hand-picked)
│   ├── harness/              # batch runner and metric computation (v1)
│   └── results/              # stored eval run outputs for comparison over time (v1)
├── tests/                    # unit/integration tests for the agent code
│   └── fixtures/recordings/  # recorded LLM responses used by unit tests (v0 task #26)  [planned]
├── runs/                     # local run records, recordings, checkpoints (git-ignored)  [planned]
├── scripts/                  # one-off helpers (setup, data download, reports)
├── .env.example              # names of required env vars, no values
├── .env                      # local secrets, git-ignored, never committed
├── .gitignore                # .env, .venv/, .idea/, runs/ …
├── .python-version           # Python 3.12 (uv)
├── pyproject.toml            # dependencies and project config (uv)
├── uv.lock                   # locked dependency versions (commit it)
├── LICENSE                   # MIT (decision 010)
└── README.md                 # public-facing project intro (v0 task #28)
```

## Docs for each package

- `agent/` → [agents.md](02-design/agents.md#package-agent)
- `tools/`, `retrieval/`, `memory/`, `migrations/`, `sandbox/`, `guardrails/`, `llm/`, `adapters/` → [components.md](02-design/components.md) (one row each; sandbox also has a [why and how](02-design/components.md#sandbox-sandbox-why-and-how) section)
- `migrations/` spec format → [004](06-decisions/004-core-vs-adapters.md#migration-spec-format-backlog-v0-02) · `prompts/` → [007](06-decisions/007-tools-permissions-and-llm-wrapper.md) · `runs/`, recordings → [006](06-decisions/006-run-state-and-checkpointing.md), [007](06-decisions/007-tools-permissions-and-llm-wrapper.md#llm-call-modes-replay-record-live-backlog-v0-09)

**Not part of the project:** local editor settings (`.idea/`, `.vscode/`) and local draft files; keep them out of git.
