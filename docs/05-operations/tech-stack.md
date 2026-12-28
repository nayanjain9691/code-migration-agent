# Tech stack

| Tool | Category | Why we use it |
|---|---|---|
| Python 3.12 + uv | Language / packaging | Most agent tooling targets Python first; uv gives fast, reproducible environments. |
| LangGraph | Orchestration | Runs the deterministic orchestrator graph and agent nodes, with state, checkpoints and human-approval pauses. |
| LangGraph Studio | Debugging | Visualises the graph and lets you step through runs. |
| LLM providers via the wrapper: Gemini (free tier, default for building), Groq (free backup), DeepSeek V4 Flash (evals), Claude (optional) | LLMs | Free-first tiers keep cost near zero; switching is config ([007](../06-decisions/007-tools-permissions-and-llm-wrapper.md#llm-provider-backlog-v0-06)). Provider client library (e.g. LiteLLM or LangChain chat models) chosen when building. |
| Pydantic | Structured outputs | Typed tool inputs/outputs, run state, plans and migration specs; rejects malformed data. |
| PyYAML | Spec and config files | Loads migration specs and config with `yaml.safe_load` (never plain `yaml.load` on untrusted input). |
| pydantic-settings | Secrets | Reads API keys from env or `.env` as `SecretStr`, so they never show in logs ([011](../06-decisions/011-configuration.md)). |
| tree-sitter (+ Java grammar) | Code parsing | Chunks code by class/method for retrieval; finds symbols without regex hacks. |
| ripgrep | Code search | Fast exact-match search; often beats embeddings for code. |
| Qdrant (or pgvector) | Vector store | Semantic search over code chunks and migration guides. Choice open, see [`06-decisions/003`](../06-decisions/003-stack-choices.md). |
| SQLite → Postgres | Run state / checkpoints | Local checkpointer in v0; Postgres for runs, checkpoints and eval results from v4. |
| Redis | Cache / queue | Caches LLM responses and embeddings; job queue for workers (v4). |
| Docker (e.g. OrbStack or Docker Desktop) | Sandbox | Builds and tests untrusted repos in isolation with no network beyond fetching dependencies. E2B (hosted sandbox) is an alternative. |
| SDKMAN (JDK 8/17/21, Maven, Gradle) | Java toolchain (local, optional) | For manual local checks; the agent's own builds use JDK images inside the sandbox. |
| OpenRewrite | Baseline / recipes | Rule-based migrations; does the mechanical part and is the baseline we compare against. |
| GitPython / PyGithub | Git & PRs | Clone, branch, commit, open PRs on forks. |
| FastAPI + Typer | Interfaces | API for runs; CLI for local use. |
| Langfuse (or LangSmith) | Observability | Traces every LLM/tool call with cost and latency. Choice open. |
| MCP Python SDK | Tool protocol | Exposes tools (build runner, repo access) as MCP servers so any agent/client can use them. |
| pytest | Tests & evals | Unit tests plus the eval harness over the repo set. |
| MigrationBench | Eval data | Real Java 8 repos with known baselines, so results are comparable. |
| ruff + mypy | Code quality | Lint, format and type-check. |
