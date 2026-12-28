# 008: Verification and budgets

- **Status:** accepted
- **Date:** 2026-12-24

## Decision
- **Pluggable verification:** rule-based verifier plugins per ecosystem (test count, disabled tests, deleted assertions, leftover old APIs) now; LLM reviewer layer added in v3
- **Central budgets** in the orchestrator, per run and per agent (tokens, cost, time, attempts); agents check before every attempt; stop rules on no progress

## Consequences
- Anti-gaming rules live in adapters (Java now, Python in v2.5); multi-agent runs share one budget; v4 per-tenant limits extend the same tracker

## Per-run budget (backlog-v0-07)

- **Status:** accepted · **Date:** 2026-12-27

### Context
A run is one migration of one repo. The budget decides when the agent stops trying and writes a partial-result report. It protects against runaway loops, wasted free-tier quota (daily token limits) and cost once paid models are used. One **attempt** = one edit → build/test cycle by the Fixer. Only the Fixer's LLM work counts; baseline, recipe and verify are free.

Four limits, whichever is hit first ends the run: **attempts**, **time** (wall clock incl. builds), **tokens** (input + output, matters even on free tiers), **cost** (paid models only). Plus a **no-progress stop rule**.

### Options

| Option | Attempts · time · tokens · cost | Pros | Cons |
|---|---|---|---|
| **A. Tight** | 3 · 10 min · 150K · $0.25 | Very cheap; many runs a day within free limits | More partial results, e.g. when a trap needs a 2nd or 3rd fix |
| **B. Moderate** | 5 · 15 min · 300K · $1 | Enough for small JUnit repos with a couple of repair rounds; several runs a day in free tiers | Occasionally cuts off a run that more tries would have saved |
| **C. Generous** | 10 · 30 min · 1M · $3 | Highest success per run | Burns free-tier quota fast; hides agent inefficiency (brute force); slow feedback |

### Trade-off
Success per run vs runs per day and cost. Too generous a budget lets the agent succeed by brute force, making evals look better than the design is.

### Recommendation
B, plus the no-progress rule: small JUnit repos rarely need more than 2–3 repair rounds.

### Decision
**B: 5 attempts · 15 minutes · 300K tokens · $1 (paid models only)**, plus:
- **No-progress stop:** stop if the same error returns twice in a row, or the failing-test count doesn't drop across 2 attempts
- **Config-driven** with per-spec overrides (e.g. Java 8 → 21 in v1 will likely need more)

```yaml
budgets:
  per_run: { attempts: 5, minutes: 15, tokens: 300000, cost_usd: 1.0 }
  no_progress: { same_error_repeats: 2, attempts_without_fewer_failures: 2 }
```

### Consequences
- Every partial-result report states which limit stopped the run
- Run records log attempts, tokens, time and cost used, so v1 evals can retune limits from real data ("attempts used by successful runs")
- Per-agent budgets (v3) are slices of the same per-run budget

## Monthly spend cap (backlog-v0-08)

- **Status:** accepted · **Date:** 2026-12-27

### Context
The per-run budget limits a single run; the monthly cap limits total spend across all runs. With Gemini free as the default ([007](007-tools-permissions-and-llm-wrapper.md#llm-provider-backlog-v0-06)), v0 should cost $0. The cap matters for paid use: DeepSeek V4 Flash for evals (from v1) and optional Claude runs. Free tiers enforce their own daily limits.

### Options

| Option | How it's enforced | Pros | Cons |
|---|---|---|---|
| **A. Prepaid credits only** | Small credits (e.g. $5–10) per paid provider; calls stop when they run out | Natural hard cap; nothing to build; no surprise bills | Per provider only; runs can fail mid-eval when credits hit zero |
| **B. Console spend limits** | Monthly limit in each provider's console where offered | Enforced by the provider | Not every provider offers it; per provider, no single total |
| **C. Project-wide monthly guard in the wrapper, plus A** | Wrapper sums cost from run records; above the cap it refuses paid calls (free and replay still work) with a clear message | One cap across providers; clean stop before a run starts; tiny to build since cost is already tracked | One more small piece of code |

### Trade-off
Zero effort (A, B) vs one clear total across providers with graceful stops (C). Cost tracking already exists in v0, so C costs almost nothing extra.

### Recommendation
C plus A.

### Decision
**C plus A:**
- **Wrapper guard:** project-wide monthly cap on paid providers; checked before each run and each paid call; free-tier and replay calls are never blocked
- **Prepaid credits** on each paid provider as the backstop; no auto-reload
- **Amounts:** **$10/month in v0** (expected spend $0); raise deliberately to **~$20/month in v1** for eval runs (~$5–15 expected); revisit per version

```yaml
budgets:
  monthly_cap_usd: 10   # paid providers only; raise deliberately per version
```

### Consequences
- A run that would exceed the cap doesn't start (or falls back to a free provider if configured) and says why
- Monthly spend is visible from run records; the cap change is a one-line config edit recorded in the changelog
