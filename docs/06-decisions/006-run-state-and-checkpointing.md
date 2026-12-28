# 006: Run state and checkpointing

- **Status:** accepted
- **Date:** 2026-12-24

## Decision
- **Typed run state** (Pydantic) with all target fields from v0 (plan, work items, patches, review, approvals, budgets, outcome); unused fields stay empty
- **Plan is data:** list of work items `{id, scope, kind, depends_on, checks}`; v0 uses one hand-written work item covering the whole repo
- **Checkpoint after every node** via LangGraph's checkpointer: local (SQLite/file) in v0 → Postgres in v4
- **Machine-readable run record** (JSON) per run: outcome, test counts before/after, attempts, tokens, cost, time, LLM mode (replayed vs live calls), prompt versions, recipe-only result, which limit stopped the run ([v0 task #24](../03-roadmap/versions/v0.md#tasks))

## Consequences
- v3 planner fills the same plan structure; v4 resume needs no redesign; v1 evals read run records directly
- Small upfront schema work in v0
