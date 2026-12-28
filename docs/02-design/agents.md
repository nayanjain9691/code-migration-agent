# Agents: roles and contracts

> Topology: deterministic orchestrator + specialists ([decision 005](../06-decisions/005-orchestration-and-agent-topology.md)). Detailed prompts and schemas are decided when each agent's version is built.

## Agents

| Agent | Version | Input | Tools (permissions) | Output | Model |
|---|---|---|---|---|---|
| **Planner** | v3 | Repo profile, impact report, migration spec, memory hints | Read-only: search, read, retrieval | **Plan:** work items `{id, scope (files/module), kind, depends_on, recipe?, acceptance checks}` | Strong |
| **Fixer** | v0 single → v3 per work item (parallel only if evals justify) | One work item + context | Read, search, **edit**, build, test | **Patch** + report `{status: done/blocked/failed, attempts, remaining errors, notes}` | v0: one model from config (Gemini Flash free tier); v3: cheap first, strong after repeated failures |
| **Reviewer** | v3 | Full diff, test results before/after, spec | Read-only | **Verdict** `{approve/request_changes, findings, risk score}` → PR confidence score | Strong |
| Recipe-author *(extension)* | after v5 or if picked | Before/after examples or internal migration guide | Read, sandbox runs | Rule-based recipe validated on sample repos | Strong |
| Test-writer *(extension)* | after v5 or if picked | Coverage gaps | Read, **write tests only**, test | Tests capturing current behaviour; must pass **before** migrating | Mid |

## Nodes: where agents run

A **node** is one step in the orchestrator's workflow graph (LangGraph). **Edges** are the arrows that decide which step comes next. Each node:

1. **reads** the shared run state,
2. **does one job,**
3. **writes** its result back into the run state.

The orchestrator then follows the edges using code rules (e.g. "build passed → Verify, else → Repair").

| Kind | Examples | What happens inside |
|---|---|---|
| **Deterministic node** | Detect, Baseline, Recipe, Verify, Output | Plain code: run Maven, parse `pom.xml`, apply OpenRewrite, count tests. No LLM |
| **Agent node** | **Fixer** (v0), Planner, Reviewer (v3) | An agent loop runs **inside** the node: the LLM thinks, calls tools, sees results, repeats until done or out of budget, then returns one structured result |

**Key rules**
- The orchestrator calls an agent node and hands it one task (e.g. one work item).
- The agent may loop many times inside its node; those inner steps are not separate nodes.
- When done, it returns **one report** (e.g. `done` / `blocked` / `failed` + patch) and control goes back to the orchestrator.
- The orchestrator, not the agent, decides the next node. So an agent **can't skip** Baseline, Verify or approvals: it only controls what happens inside its own node.

**Analogy:** the orchestrator is a project manager with a fixed checklist (the nodes). Most items are mechanical tasks a script handles; a few are handed to a specialist (an agent), who works however they need to inside that task and hands back a report.

## Deterministic nodes (not agents)
Intake, detect, baseline, recipe apply, build/test, verify checks, integrate, PR creation, record.

## Reviewer: two layers
1. **Rule-based verifier plugins** (always): disabled tests, deleted assertions, dropped test count, leftover old APIs
2. **LLM reviewer** (v3): weakened assertions, behaviour changes, unnecessary edits

## Interaction rules
- Agents never call each other directly; the orchestrator routes on their structured outputs
- Each agent keeps its own message history; only its output goes into shared run state
- Every agent has its own budget slice; the orchestrator holds the total
- An agent's place is earned: planner and reviewer stay only if v3 evals show they help

## Package: agent/

- **Purpose:** The orchestrator graph (deterministic routing, budgets, checkpoints) and the agents it runs (Planner, Fixer, Reviewer).
- **v0 scope:** Orchestrator graph + single Fixer agent (ReAct loop) over one work item; fixed plan; attempt cap.
- **Open questions:** exact node boundaries; when to escalate to a strong model (backlog-v3-06).
- **Target:** Hosts the orchestrator graph and agents (Planner v3, Fixer v0, Reviewer v3). See [005](../06-decisions/005-orchestration-and-agent-topology.md).

Code: [`src/code_migration_agent/agent/`](../../src/code_migration_agent/agent/)
