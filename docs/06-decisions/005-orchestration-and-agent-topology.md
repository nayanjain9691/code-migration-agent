# 005: Orchestration and agent topology

- **Status:** accepted
- **Date:** 2026-12-24

## Objective

**What:** decide how the system coordinates its work and its agents (who decides what runs next, how agents hand results to each other, how loops and failures are handled) across all versions, from one Fixer in v0 to Planner, Fixer and Reviewer in v3+.

**Why it matters:** the topology is the backbone every version plugs into. Choosing it late means rework; choosing it badly makes the system unpredictable, expensive or unsafe.

**What the topology must deliver:**
- **Predictable and debuggable:** the same input follows the same path; failures are easy to trace
- **Cheap and measurable:** the LLM is used only where judgment is needed; cost is tracked per repo
- **Safe:** agents can't skip the baseline, verification or approvals
- **Supports loops:** reviewer sends work back; blocked fixer triggers a re-plan; both bounded
- **Grows without rework:** v0 → v5 adds nodes and agents, never replaces the core
- **Testable:** routing logic can be unit-tested like normal code

## Options

| Option | How it works | Pros | Cons |
|---|---|---|---|
| A. Pipeline | Planner → Fixer → Reviewer, always in order | Simple, predictable | Can't loop back (reviewer rejects, fixer blocked) |
| B. LLM supervisor | An LLM decides which agent runs next | Flexible | Costly, hard to debug, can wander |
| **C. Deterministic orchestrator + specialists (chosen)** | LangGraph routes on signals (verify results, fixer status, reviewer verdict); agents act only inside their nodes | Predictable, cheap, testable; bounded explicit loops | Routing rules designed upfront |
| D. Hierarchical fan-out | Planner splits work; parallel fixers per module | Faster on large repos | Merge conflicts, more sandboxes. Extension of C, only if evals justify |

## Why C

| vs | Reason C wins |
|---|---|
| **A. Pipeline** | A fixed sequence can't loop back. Our flow needs two loops: Reviewer → Fixer when changes are requested, and Fixer → Planner when an item is blocked |
| **B. LLM supervisor** | Routing here is predictable from objective signals (test results, fixer status, reviewer verdict), so an LLM choosing the next step adds cost, latency and unpredictability for no benefit. It also breaks the principle "know when not to use an agent" and makes runs harder to test and reproduce |
| **D. Hierarchical fan-out** | Not a real alternative: it's an optimisation on top of C. Parallel fixers bring merge conflicts and extra sandboxes, so they're added only if v3 evals show the speed gain is worth it |

**Why C fits this project specifically:**
- The steps are known in advance (detect → baseline → plan → fix → verify → review → PR)
- Success signals are objective (build, tests, checks), so routing can be rules
- Cost must be measured per repo, which favours spending LLM calls only inside agent nodes
- Verification must be impossible to skip, which only holds if code, not an LLM, controls the flow

## Decision
- **C:** LangGraph orchestrator with routing in code; agents only inside nodes
- **Agents:** Planner (v3), Fixer (v0 → per work item in v3), Reviewer (v3); Recipe-author and Test-writer as extensions
- **Reviewer loop:** may send work back to fixers, max 2 rounds
- **Parallel fixers:** only if v3 evals show time savings matter
- **Approvals:** pre-PR always (from v3); plan approval only for large migrations
- **v0 constraints:** orchestrator graph from day one; fixer works on one work item and returns a structured report; agents share structured artifacts, not transcripts; approval exists as a graph node (auto-approve in v0)

## Consequences
- Adding agents = adding nodes and routing rules, not rewriting
- Each agent must earn its place in evals
- Routing rules need explicit design and tests
