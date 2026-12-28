# Mental model: the whole system on one page

> Read this first, then the [target architecture](target-architecture.md) for details.

## The system in one sentence

A **deterministic orchestrator** takes a repo through fixed steps, calls **specialist agents** only where judgment is needed, **proves** the result with the repo's own build and tests, and **records** everything so it can be measured.

## Five layers (bottom to top)

1. **Adapters:** everything specific to a language or build tool. Java and Maven now, Python later.
2. **Shared services:** tools, retrieval, memory, LLM router, guardrails, run state.
3. **Agents:** Planner, Fixer, Reviewer. Each has a narrow job, limited tools and a structured output.
4. **Orchestrator:** the LangGraph workflow that routes, enforces budgets, saves checkpoints and handles every exit.
5. **Interfaces and infra:** CLI or API, queue and workers, sandboxes, stores, evals.

## One full run at v5, with the version each part arrives in

| # | Step | Who | Arrives |
|---|---|---|---|
| 1 | Request comes in (CLI, API or GitHub trigger) | Interface | v0 CLI · v4 API · v5 GitHub |
| 2 | Clone the fork into a sandbox | Orchestrator + sandbox | v0 |
| 3 | Detect build tool, versions, tests; reject if out of scope | Orchestrator + adapters | v0 |
| 4 | **Baseline:** build and test untouched; stop if already broken | Orchestrator | v0 |
| 5 | **Analyze:** retrieval builds an impact report | Retrieval | v2 |
| 6 | **Plan:** split into work items (+ human approval if large) | **Planner agent** | v0 fixed plan · v3 Planner |
| 7 | Apply the OpenRewrite recipe (mechanical part) | Orchestrator + recipe adapter | v0 |
| 8 | **Fix:** per work item, edit → build → read error → repair, within budget; looks up past fixes | **Fixer agent** + tools + memory | v0 single · v3 per item · v4 parallel if justified |
| 9 | Blocked item → back to the Planner to re-plan | Orchestrator | v3 |
| 10 | Integrate everything, full build and test | Orchestrator | v3 |
| 11 | **Verify:** rule-based checks (test count, nothing disabled, no leftovers) | Verifier plugins | v0 |
| 12 | **Review:** LLM checks for weakened tests and risky edits, can send back (max 2) | **Reviewer agent** | v3 |
| 13 | Pre-PR approval by a human | Orchestrator | v0 auto · v3 human |
| 14 | PR on fork plus honest report (or a partial-result report) | Orchestrator | v0 local branch · v5 real PRs |
| 15 | Record trace, cost, metrics; successful fixes go to the fix library | Run store + memory | v0 JSON · v3 fix library · v4 Langfuse |
| 16 | Results feed evals, which compare against baselines | Eval harness | v1 |

## What each version adds to that same flow

- **v0:** steps 1–4, 7, 8, 11, 13–15 at their simplest. The hybrid skeleton (recipe first, Fixer on what's left) works end to end.
- **v1:** step 16. Now you can measure everything.
- **v2:** step 5, plus retrieval inside step 8, measured with v1's evals.
- **v2.5:** the same flow on Python, with no changes to the core.
- **v3:** steps 6, 9, 10 and 12 become real, Planner first. That's the multi-agent depth.
- **v4:** the same flow, now hosted, resumable, observable and protected.
- **v5:** real triggers and real PRs, with feedback fed back into evals.

**Tip while reading:** for any doc, ask "which step and which layer is this about?" If you can place it in the table above, you've understood how it fits.
