# 009: Version sequencing

- **Status:** accepted
- **Date:** 2026-12-26

## Context
The first sequence placed the OpenRewrite recipe in v3 and evals after retrieval, mainly to get a working version quickly. With no deadline pressure, the order should follow real dependencies and the design principles.

## Decision
- **v0: hybrid from day one.** OpenRewrite recipe runs first; the Fixer repairs only what it leaves broken (the long tail). Also record what the recipe alone left broken
- **v1: evals before retrieval.** Repo set, recipe-only vs recipe + Fixer, metrics, CI regression
- **v2: retrieval,** measured against v1's evals
- **v2.5: Python** (unchanged)
- **v3: Planner first,** then dispatch/integrate, then Reviewer; it builds on v2's impact report and is measured with v1's evals
- **v4, v5:** unchanged

## Why
- Follows "deterministic first" from the start instead of retrofitting it
- The Fixer's prompts, budgets and evals are designed around its real job (the long tail)
- "Measure, don't assume": retrieval and agents are proven with evals, not guessed
- The Planner arrives when it has real input (impact report) and a way to be measured

## Consequences
- v0 grows by ~1–2 days (recipe adapter, recipe node, recipe-only record)
- Better demo story from v0: "OpenRewrite left N things broken; the agent fixed them"
- Backlog: backlog-v2-01 to backlog-v2-08 move to v2, backlog-v1-01 to backlog-v1-07 move to v1, backlog-v0-01 decided
