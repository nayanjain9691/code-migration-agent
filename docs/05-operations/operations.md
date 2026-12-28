# Operations

Running the system: deployment and observability. Tools: [tech-stack.md](tech-stack.md).

**Contents**
- [Deployment](#deployment)
- [Observability](#observability)

## Deployment

1. **Goals:** CLI for local use; API + simple web page for demos; GitHub App for maintainers (v5)
2. **Runtime components:** FastAPI service, workers running the orchestrator, job queue (Redis), Postgres (runs, checkpoints, eval results), vector store, object storage, traces. See [target architecture](../02-design/target-architecture.md#9-data-stores-and-deployment-v4v5)
3. **Sandbox execution:** v0–v3 local Docker ([why and how](../02-design/components.md#sandbox-sandbox-why-and-how)); hosted: Docker on own VM vs hosted sandbox (E2B) vs Kubernetes jobs. **Open decision** (backlog-v4-02)
4. **Hosting and cost:** single cheap VM vs serverless containers (Fly.io, Cloud Run) vs Kubernetes. **Open decision**
5. **CI/CD:** GitHub Actions for lint, tests, eval regression; app deploys
6. **Config and secrets:** settings in `config/default.yaml` (+ git-ignored `config/config.local.yaml`); secrets only from env vars (local `.env`, git-ignored; `.env.example` lists names only): scoped GitHub tokens, LLM keys; nothing in repo ([011](../06-decisions/011-configuration.md))
7. **Observability:** see [below](#observability)
8. **Scaling and limits:** concurrent jobs, LLM rate limits, per-user budgets, job timeouts
9. **Security:** API auth, per-run isolation, abuse protection on public demo
10. **Fallbacks:** retry + switch provider/model on LLM outages; stream progress to the client
11. **Rollout:** v0–v3 local; v4 hosted demo + API; v5 GitHub App
12. **Open decisions:** backlog-v4-01 to backlog-v4-11

## Observability

- **Tracing:** every LLM and tool call (Langfuse or LangSmith, see [`06-decisions/003`](../06-decisions/003-stack-choices.md))
- **From v0:** every LLM and tool call goes through one wrapper that records trace ID, tokens, cost and latency ([007](../06-decisions/007-tools-permissions-and-llm-wrapper.md)); JSON locally until the tracing tool lands (v4)
- **Per-run metrics:** tokens, cost, latency, attempts, outcome
- **Per-agent attribution:** cost and time per agent (Planner, Fixer, Reviewer) and per work item
- **Logs:** structured, secrets scrubbed
- **Dashboards:** cost per repo, success rate over time
- **Alerts:** runaway runs (budget exceeded, loops)
