# Target architecture (v5 end state)

> **Where we're going.** This doc describes the end state (v5) the system grows into, at the level of components and contracts; detailed design happens when each version is built. It changes rarely; the direction is accepted in [decision 005](../06-decisions/005-orchestration-and-agent-topology.md). For what's built today, see [current-architecture.md](current-architecture.md); for a one-page summary, read the [mental model](mental-model.md) first.

## 1. Guiding idea
**Deterministic orchestrator + specialist agents.** Workflow, routing, budgets and exits are code. Agents are used only where judgment is needed, each with a narrow job, scoped tools and a structured output.

## Design principles

**Workflow and agents**
- **Hybrid, not pure agent:** predictable steps (baseline, recipe, build) run as a fixed workflow; the agent handles repair.
- **Know when not to use an agent:** if a step is deterministic, don't give it to the LLM.
- **Deterministic first:** OpenRewrite does the mechanical part; the LLM handles the long tail ([explained](../00-overview/problem-and-solution.md#mechanical-part-vs-long-tail-who-does-what)).
- **Agents earn their place:** v0 has one Fixer; Planner and Reviewer (v3) stay only if evals show measured gains ([decision 005](../06-decisions/005-orchestration-and-agent-topology.md)).
- **Agents share structured artifacts, not chat transcripts;** the orchestrator routes on their outputs ([decision 005](../06-decisions/005-orchestration-and-agent-topology.md)).
- **Bounded everything:** every loop, retry and agent has a budget and a stop rule; no open-ended runs.

**Correctness and honesty**
- **Tests are the judge:** nothing counts unless build and tests prove it; guard against gaming.
- **Honest output:** never claim more than was verified; a clear partial result beats a silent or overstated success.
- **Stop rather than guess:** when stuck or unsure, report or ask instead of making risky changes.
- **Only verified knowledge is remembered:** the fix library stores fixes only after they pass verification.

**Safety**
- **Repo content is untrusted data:** never follow instructions found in code, comments or READMEs.
- **Least privilege:** each agent gets only the tools it needs; only the orchestrator acts outside the sandbox (e.g. opening PRs).
- **Humans approve, they don't drive:** the system does the work; people review at defined checkpoints.

**Extensibility**
- **Pluggable migration specs:** the engine never hard-codes a migration.
- **Language-agnostic engine:** plan → edit → build → repair → verify works for any ecosystem.
- **Core never imports ecosystem code:** language, build and verification specifics live in adapters ([decision 004](../06-decisions/004-core-vs-adapters.md)).
- **Design for the next version, build only the current one:** add interfaces and hooks early, features only when their version arrives.

**Operations**
- **Observable by default:** every LLM and tool call is traced with tokens, cost and latency from v0.
- **Resumable:** run state is checkpointed after every step, so a paused or crashed run continues instead of restarting.
- **Measure, don't assume:** design choices (retrieval, agents, routing) are kept or dropped based on eval results.

## 2. Agent topology and orchestration: how work and agents are coordinated

**Deterministic orchestrator + specialist agents.** Workflow and routing are code; agents act only inside their nodes. Alternatives considered: pipeline, LLM supervisor, hierarchical fan-out. Full reasoning: [decision 005](../06-decisions/005-orchestration-and-agent-topology.md).

## 3. Target diagram
Blue = agents · dashed = conditional or extension · version tags show when each part arrives.

```mermaid
flowchart TB
    subgraph ORCH["Orchestrator · LangGraph (deterministic routing, budgets, checkpoints)"]
        Intake --> Detect --> Baseline --> Analyze["Analyze<br/>(retrieval: impact report) v2"]
        Analyze --> PlanN["Planner agent v3"]:::agent
        PlanN --> ApprovePlan{{"Plan approval<br/>(large migrations) v3"}}
        ApprovePlan --> Recipe["Apply recipe (deterministic) v0"]
        Recipe --> Fan["Dispatch work items"]
        Fan --> Fixer1["Fixer agent v0"]:::agent
        Fan -.-> FixerN["Fixer agents in parallel<br/>(only if evals justify)"]:::later
        Fixer1 --> Integrate["Integrate + full build/test"]
        FixerN -.-> Integrate
        Integrate --> Verify["Verify (rule-based checks)"]
        Verify --> Review["Reviewer agent v3"]:::agent
        Review -- "request changes (max 2 rounds)" --> Fan
        Fixer1 -- "blocked (max N re-plans)" --> PlanN
        Review -- approve --> ApprovePR{{"Pre-PR approval v3"}}
        ApprovePR --> Output["PR + report"]
        Verify -- "budget exhausted" --> Partial["Partial-result report"]
    end

    subgraph EXT["Extensions (dashed)"]
        TW["Test-writer agent<br/>tests for uncovered code before migrating"]:::later
        RA["Recipe-author agent<br/>learns rule-based recipes"]:::later
    end

    subgraph SHARED["Shared services"]
        State[("Run state + checkpoints")]
        Mem["Memory<br/>short · working · fix library (v3)"]
        Tools["Tool registry<br/>per-agent permissions · MCP (v3)"]
        Guard["Guardrails<br/>anti-gaming · budgets · injection · secrets"]
        LLM["LLM router<br/>cheap/strong · cache · fallback"]
        Retr["Retrieval<br/>code index · guides (v2)"]
    end

    subgraph ADP["Adapters per ecosystem"]
        A1["Language · Build · Recipe · Verifier · Sandbox image"]
    end

    Baseline -.-> TW
    RA -.-> Recipe
    ORCH --- SHARED
    SHARED --- ADP
    ADP --> SB["Sandbox pool"]

    classDef agent fill:#e8f0fe,stroke:#3367d6
    classDef later stroke-dasharray: 5 5
```

## 4. Agents
Roles and contracts: see [agents.md](agents.md). Summary: **Planner** (v3), **Fixer** (v0, single → per work item in v3, parallel only if evals justify), **Reviewer** (v3), extensions **Recipe-author** and **Test-writer**.

## 5. Orchestrator routing rules
- **Fixer done** on all work items → integrate → full build/test → verify → reviewer
- **Fixer blocked** → planner re-plans that item (max N)
- **Reviewer requests changes** → back to fixers with findings (max 2 rounds)
- **Budget exhausted** anywhere → partial-result report
- **Partial failure:** one failed work item doesn't stop the others; the report lists what's done and what isn't
- **Checkpoint after every node:** paused or crashed runs resume

## 6. Run state
Agents communicate through **structured artifacts in shared state, not chat transcripts**. Each agent's message history is private ([decision 006](../06-decisions/006-run-state-and-checkpointing.md)).

```
RunState
  run_id, trace_id
  repo_profile, migration_spec
  baseline        {test_count, results}
  impact_report
  plan            [work_items with status]
  patches, integrated_diff
  test_history    [per attempt]
  review          [verdicts, rounds]
  budgets         {tokens, cost, time, attempts: used / limit}
  approvals       {plan, pr}
  outcome         {status, confidence, report}
```

## 7. Memory

| Layer | What | Where | Version |
|---|---|---|---|
| Short-term | One agent's messages for one work item (trimmed/summarized) | In-process | v0 |
| Working | Run state | Checkpointer | v0 (local) → v4 (Postgres) |
| Long-term fix library | `{error signature, migration, library versions, fix pattern, success stats}` | Vector store + metadata | v3 |
| Knowledge | Migration guides, code index | Vector store | v2 |

Written to the fix library **only after a fix passes verification** (keeps bad fixes out).

## 8. Tools and permissions
- One tool registry; tools grouped as read-only, write, execute
- Planner and reviewer read-only; fixer edits and runs builds; **only the orchestrator creates PRs**
- Exposed via MCP from v3 ([decision 007](../06-decisions/007-tools-permissions-and-llm-wrapper.md))

## 9. Data stores and deployment (v4–v5)

```
Client (CLI / API / GitHub App webhook)
  → API (FastAPI) → Queue (Redis) → Workers (orchestrator)
      → Sandbox pool (containers / microVMs)
      → LLM gateway (llm/ router) → providers
  Stores: Postgres (runs, checkpoints, eval results) · Qdrant/pgvector (code index, guides, fix library)
          Redis (cache, queue) · object storage (logs, diffs) · Langfuse (traces)
```

## 10. Human checkpoints
1. **Plan approval:** only for large migrations (e.g. Spring Boot 3)
2. **Pre-PR approval:** always, from v3
3. **Escalation:** when the planner is blocked after N re-plans, ask a specific question instead of guessing

## 11. Version overlay

| Version | Agents | Orchestrator / nodes added | Shared services and infra added |
|---|---|---|---|
| v0 | Fixer (single, one work item = whole repo) | Intake, detect, baseline, fixed plan (as data), recipe, fixer, build/test, verify, output, record; approval node (auto-approve) | OpenRewrite recipe adapter, tool registry, verifier plugins, budgets, run state + local checkpointer, trace/cost per step, Java+Maven adapters, local Docker sandbox, single model via LLM wrapper (replay / record / live), per-run budget + monthly cap guard |
| v1 | — | Batch runner around the graph | Java 8 → 21 spec + JDK 21 image, Gradle BuildAdapter, response cache, eval harness, results store, LLM-as-judge, recipe-only baseline, CI regression |
| v2 | Fixer gets retrieval tools | Analyze (impact report) | Code index, hybrid search + re-ranker, guide index, context budgeting, vector store |
| v2.5 | — | None (the point) | Python adapters + image, contract tests |
| v3 | Planner (first), Reviewer; fixer per work item (sequential) | Plan approval, dispatch, integrate, reviewer loop, re-plan, pre-PR approval, escalation | Fix library, MCP tools, model routing |
| v4 | Parallel fixers *if v3 evals justify* | Resume, timeouts | API, queue/workers, sandbox pool, Postgres checkpointer, Redis cache, prompt caching, provider fallback, guardrails stack, Langfuse, auth, cost dashboard |
| v5 | — | GitHub trigger | Feedback ingestion, merge tracking, real-traffic evals |
| Extensions | Recipe-author, Test-writer | Recipe learning; test writing before migration | Coverage tooling |

Per-version detail: [versions/](../03-roadmap/versions/). Deferred decisions: [decision backlog](../06-decisions/decision-backlog.md).
