# Scope and FAQ

## One-line definition
**A verified code-migration agent.** It upgrades real repos (starting with Java), proves each migration with the repo's own build and tests, repairs what breaks, refuses to "pass" by cheating, and reports the cost of every run against a rule-based baseline.

## What we are building
1. **Hybrid migration engine:** rule-based recipes (OpenRewrite) for the mechanical part; a deterministic orchestrator with specialist agents (Fixer from v0; Planner and Reviewer from v3) handles what needs judgment.
2. **Verification as the core feature:** baseline check before any change, build and test after, test count preserved, no disabled tests or deleted assertions.
3. **Honest output:** a PR (or partial-result report) stating what changed, what's verified, what isn't, and the cost.
4. **Pluggable migration specs,** so the engine is language-agnostic: JUnit 4 → 5 first, then Java 8 → 21 and Spring Boot 2 → 3, then a Python migration to prove it generalises.
5. **Eval harness:** same repo set, same checks for every approach, compared against OpenRewrite alone (optionally a generic agent and commercial tools).
6. **Production-grade concerns at small scale:** sandboxing, scoped permissions, budgets and stop rules, tracing, model routing, caching.

## What we are not building

| Not building | Why |
|---|---|
| A commercial product competing with AWS Transform or Copilot | Not the goal: a measured engineering system |
| A "migrate anything" tool | Narrow scope with hard verification beats broad scope with weak verification |
| A guarantee of behaviour beyond the tests | Impossible to prove; stated explicitly in every PR |
| A pure LLM rewrite | Rules are cheaper and more predictable for mechanical changes; the LLM handles the long tail |
| Cross-language rewrites, architecture changes, database migrations | No reliable ground truth |
| Our own model or fine-tuning | Not needed; model APIs plus good design is the realistic industry setup |
| A UI-heavy app | CLI, API and a simple demo; the depth is in the engine and evals |
| Automatic PRs to strangers' repos | Forks by default; upstream PRs only where maintainers welcome them |

## Hard questions and short answers

### Why this project

**Q1. Why build this when AWS Transform and Copilot exist?**
> Companies build in-house agents all the time because of internal code, custom frameworks, cost and control. The goal is a system that is built and *measured*, and compared against those tools rather than ignoring them.

**Q2. What's actually novel?**
> Not the idea, the rigour: verified outcomes, anti-gaming checks, honest partial results, cost per repo, and comparison with baselines. Most demos skip all of that.

**Q3. Who is the user?**
> Teams with migration backlogs, especially platform teams with internal frameworks commercial tools don't know, and open-source maintainers.

### Alternatives

**Q4. Why not just use OpenRewrite?**
> Rules only cover known patterns. In the evals, OpenRewrite alone leaves X% of repos broken (e.g. a build that silently runs 0 tests). The agent fixes that long tail for ~$Y per repo. _(X and Y filled in after v1 evals.)_

**Q5. Why not just ask Claude Code to do it?**
> A generic agent has no baseline check, no anti-gaming guard, no stop rules and reports no cost. It's measured as a comparison; the gap shows the design choices matter.

**Q6. Why an agent and not a script?**
> Repair needs judgment: reading compiler errors, finding usages, choosing a fix. The predictable steps *are* a fixed workflow; only repair is agentic. Knowing when not to use an agent is part of the design.

### Correctness

**Q7. How do you know a migration is correct?**
> The repo's own build and tests against a pre-change baseline, plus checks that the test count is unchanged and nothing was disabled or deleted. Behaviour the tests don't cover is reported as unverified, not claimed.

**Q8. What if the LLM hallucinates?**
> The compiler and tests catch hallucinated APIs; they become failed attempts that the repair loop handles or reports. Nothing counts unless it builds and passes.

**Q9. Isn't JUnit 4 → 5 trivial?**
> Mostly, which is why it's v0: it proves the loop. It still has real traps (e.g. an old surefire plugin silently running 0 tests). Java 21 and Spring Boot 3 bring runtime and silent failures, where the agent earns its keep.

### Design choices

**Q10. Why Java?**
> The author knows the ecosystem well enough to judge correctness, there's a public benchmark (MigrationBench), and most published LLM-migration case studies are Java. The agent itself is Python, and the engine is language-agnostic: adding Python is one new spec, not a new engine.

**Q11. Single-agent or multi-agent?**
> Both, in stages. The target has a deterministic orchestrator with Planner, Fixer and Reviewer agents. v0 starts with one Fixer; Planner and Reviewer arrive in v3 and stay only if evals show they help. Routing is code, not an LLM supervisor, so it stays predictable and cheap.

**Q12. Why not fine-tune a model?**
> The problem is reliable orchestration and verification, not missing knowledge. Fine-tuning on successful repair runs is a possible later extension if evals justify it.

### Safety, cost and scale

**Q13. Is it safe to run on someone's code?**
> Builds run in a sandbox with no network beyond dependencies; the GitHub token is scoped to forks; never a push to the default branch; repo content is treated as untrusted input (prompt-injection defence).

**Q14. What if the agent loops forever or costs too much?**
> Budgets on attempts, tokens and time; stop rules on no progress; a cheap model for easy steps and a strong one for hard repairs. Cost per repo is a tracked metric.

**Q15. How would this scale to 1,000 repos?**
> Queue and workers, sandbox per run, caching, rate-limit handling, recipes applied cheaply first with LLM repair only where needed. Cost per repo is already measured.

