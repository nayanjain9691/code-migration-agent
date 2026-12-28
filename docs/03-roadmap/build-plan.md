# Build plan: v0 to v5

Each version ships and works on its own. The mechanical/long-tail split exists from v0, and evals (v1) come before retrieval (v2), so every later step is measured ([decision 009](../06-decisions/009-version-sequencing.md)).

| Version | What it adds |
|---|---|
| v0: Hybrid skeleton | Orchestrator graph; OpenRewrite recipe first; single Fixer agent (ReAct loop) on what's left; read/search/edit/build/test tools; structured outputs; baseline + anti-gaming checks |
| v1: Evals | Java 8 → 21 spec (on MigrationBench repos); Gradle BuildAdapter; fixed repo set; recipe-only vs recipe + Fixer; success/cost/time; response cache; optional model comparison; LLM-as-judge; regression in CI |
| v2: Retrieval | tree-sitter chunking, hybrid search, re-ranking, context fitting, measured against v1 evals |
| v2.5: Second ecosystem | Python adapters (e.g. Pydantic v1 → v2) with **no core changes** |
| v3: Agentic depth | **Planner** (first) + **Reviewer** agents, fixer per work item, reviewer loop, re-planning, error → fix memory, pre-PR approval, MCP, model routing |
| v4: Production hardening | Parallel fixers if evals justify; sandbox pool and lockdown, guardrails, rate limits, caching, fallbacks, tracing; hosted demo |
| v5: Real-world use | Real PRs on open-source repos; GitHub App; feedback into evals |

Per-version detail, including a task table with why each task is there, lives in [`versions/`](versions/). How versions build up the end state: [target architecture](../02-design/target-architecture.md#11-version-overlay). Deferred decisions: [decision backlog](../06-decisions/decision-backlog.md).

## Timeline

- **No fixed dates.** Each version starts when the previous one meets its exit criteria.
- Reconsider direction only after v0 ships; commercial questions only after v1 eval numbers.

**Process ideas to revisit later:** turn task tables into GitHub Issues and milestones; build in public (a short post per milestone).
