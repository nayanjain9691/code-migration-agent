# Overview

**What:** an AI agent that upgrades real code repositories (starting with Java: JUnit 4 → 5, Java 8 → 21, Spring Boot 2 → 3). It runs build and tests, repairs failures, and opens a PR. A deterministic orchestrator runs the workflow; specialist agents (Fixer from v0, Planner and Reviewer from v3) handle the steps that need judgment ([target architecture](../02-design/target-architecture.md)).

**One-liner:** Dependabot can bump a version but can't fix the code that breaks. This agent takes a repo from red CI to a green PR.

**Why it's credible:** success is measured by hard signals: compiles, tests pass, CI green, PR merged.

## Why this project (selection criteria, in priority order)

1. Real data with ground truth to evaluate against
2. Broadly relevant: every engineering org has migration backlogs (Google, Amazon, Airbnb have published LLM migration work)
3. A small v0 that proves the full loop end to end
4. Depth in design trade-offs and decisions
5. Real users are a bonus

Runners-up considered: PR review agent (now the Reviewer agent in v3), issue-triage agent.

The full problem story: [problem-and-solution.md](problem-and-solution.md). Scope boundaries and answers to hard questions: [scope-and-faq.md](scope-and-faq.md).

## Goals and non-goals

### Goals
- Working, measurable agent: success rate, self-repair rate, cost and time per repo
- Beat the rule-based baseline (OpenRewrite alone) on the long tail
- A deployed, demo-able project with evals

### Non-goals (for now)
- Broad multi-language support (engine is language-agnostic; one Python migration in v2.5 proves it, more only later)
- Guaranteeing behaviour the tests don't cover (stated in every PR)
- Monorepos / multi-repo changes, architectural rewrites, database migrations
- UI beyond CLI, API and a simple demo page
- Multi-agent for its own sake: Planner and Reviewer (v3) stay only if evals show they help
