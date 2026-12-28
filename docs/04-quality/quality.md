# Quality

How we know it works and is safe.

**Contents**
- [Evals and metrics](#evals-and-metrics)
- [Safety and guardrails](#safety-and-guardrails)
- [Risks](#risks)

## Evals and metrics

- **Repo set:** MigrationBench subset (its Java 8 repos, migrated to Java 21) + hand-picked repos. See [`06-decisions/002`](../06-decisions/002-eval-repo-set.md).
- **Primary metrics:** success rate, self-repair rate, cost and time per repo, test count preserved
- **Retrieval metric:** context recall: did retrieval surface the files the final diff touched?
- **LLM-as-judge:** quality of diff and PR description
- **Approaches compared:** OpenRewrite alone (main baseline; its result is recorded on every run from v0); OpenRewrite + our agent (headline); optionally a generic agent, commercial tools on a small sample, and our agent with features switched off. Details: [example-run.md §6](../02-design/example-run.md#6-what-results-are-compared-against)
- **Per-agent value (v3):** success and cost with vs without Planner and Reviewer; each agent must earn its place
- **Per-agent cost:** tokens and dollars attributed to each agent via the LLM wrapper
- **Prompt regression:** every prompt change re-runs the eval set
- **Comparisons to show:** hybrid vs vector-only retrieval; single vs multi-agent; with vs without model routing; Java vs Python (v2.5)
- **Open decisions:** backlog-v1-01 to backlog-v1-07

## Safety and guardrails

- **Anti-gaming:** test count preserved; no disabled tests, deleted assertions or loosened checks
- **Sandbox:** Docker, no network except dependency fetch, no secrets inside, resource limits ([why and how](../02-design/components.md#sandbox-sandbox-why-and-how))
- **Least privilege:** GitHub token scoped to forks; never push to default branch; per-agent tool permissions (Planner and Reviewer read-only, Fixer edits, only the orchestrator creates PRs)
- **Prompt injection:** repo content treated as untrusted data
- **Hallucinated APIs:** caught by the compiler; still logged and measured
- **Budgets:** central caps per run and per agent on tokens, cost, time and attempts (v0: 5 attempts · 15 min · 300K tokens · $1 paid-only, plus no-progress stop); monthly cap on paid spend ($10 in v0); bounded loops (max 2 review rounds, max N re-plans) ([008](../06-decisions/008-verification-and-budgets.md))
- **Autonomy:** agent proposes PRs; pre-PR approval from v3; a human merges
- **Two-layer review:** rule-based verifier plugins always, LLM Reviewer from v3
- **Memory safety:** fix library written only after verified success
- **Secrets:** never in prompts, logs or repo; scrubbed from traces
- **Free-tier data use:** only public repos go to free tiers that train on prompts; private code needs a no-training paid provider ([007](../06-decisions/007-tools-permissions-and-llm-wrapper.md#llm-provider-backlog-v0-06))

## Risks

- Behaviour changes the tests don't cover (state clearly in PR)
- LLM cost per repo too high
- Flaky builds / dependency download failures confusing the repair loop
- Diverse build environments (JDK versions, private repos, custom plugins)
- Eval contamination: models may have seen public repos during training
- Scope creep across too many migrations before v0 works
- Over-planning instead of building (mitigation: planning frozen until v0 runs)
- Multi-agent overhead: Planner/Reviewer add cost and latency without gains (mitigation: evals decide)
- LLM Reviewer approving bad changes (mitigation: rule-based verifier layer always runs first)
- Parallel fixers causing merge conflicts (mitigation: only if evals justify; sequential fallback)
- Bad fixes polluting long-term memory (mitigation: write only after verified success)
- Free-tier limits or terms change (mitigation: provider is config; replay mode; cheap paid fallback)
- Free or cheap models repair less reliably (mitigation: evals measure it; routing to a stronger model in v3)
