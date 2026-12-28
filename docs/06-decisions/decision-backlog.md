# Decision backlog

Every deferred decision, with the version where it gets decided in depth.

**How items are resolved:** rows are never removed. When an item is decided, its **Status** becomes ✅ Resolved, **Leaning** shows the final choice, and **Record** links to a section in the most relevant existing decision record (`NNN-*.md`), holding the context, options, pros and cons, trade-off, recommendation and decision. A new record is created only when no existing one fits, named after its topic.

**Effect on v0:** whether v0 must leave room for it (see [v0 day-one constraints](../03-roadmap/versions/v0.md#day-one-constraints)).

| ID | Version | Decision | Options | Leaning | Decide by | Effect on v0 | Status | Record |
|---|---|---|---|---|---|---|---|---|
| backlog-v0-01 | v0 | Recipe step placement | Before agent · agent-chosen | **Decided:** recipe runs before the Fixer ([009](009-version-sequencing.md)) | v0 | Yes | ✅ Resolved | [009](009-version-sequencing.md#decision) |
| backlog-v0-02 | v0 | Migration spec format | YAML · Python class · pure YAML | YAML + small Python hooks | v0 | Yes | ✅ Resolved | [004](004-core-vs-adapters.md#migration-spec-format-backlog-v0-02) |
| backlog-v0-03 | v0 | Prompt versioning | Files with versions | Files ([007](007-tools-permissions-and-llm-wrapper.md)) | v0 task #21 | Yes | Open | — |
| backlog-v0-04 | v0 | Config management | Env only · YAML + env for secrets · TOML in pyproject | YAML file + env for secrets | v0 task #2 | Yes | ✅ Resolved | [011](011-configuration.md) |
| backlog-v0-05 | v0 | Testing the agent's own code | Unit + recorded LLM responses | Unit tests with replay recordings as fixtures ([007](007-tools-permissions-and-llm-wrapper.md#llm-call-modes-replay-record-live-backlog-v0-09)) | v0 task #26 | Yes | Open | — |
| backlog-v0-06 | v0 | LLM provider | Gemini free · Groq free · OpenRouter free · cheap open (DeepSeek) · Claude · local | Free-first tiers: Gemini free (dev), DeepSeek V4 Flash (evals), Claude optional | v0 | Yes | ✅ Resolved | [007](007-tools-permissions-and-llm-wrapper.md#llm-provider-backlog-v0-06) |
| backlog-v0-07 | v0 | Per-run budget | Tight · moderate · generous | 5 attempts · 15 min · 300K tokens · $1 (paid only) + no-progress stop | v0 | Yes | ✅ Resolved | [008](008-verification-and-budgets.md#per-run-budget-backlog-v0-07) |
| backlog-v0-08 | v0 | Monthly LLM spend cap | Prepaid credits · console limits · wrapper guard + prepaid | Wrapper guard + prepaid credits; $10/month in v0, ~$20 in v1 | v0 | Yes | ✅ Resolved | [008](008-verification-and-budgets.md#monthly-spend-cap-backlog-v0-08) |
| backlog-v0-09 | v0 | LLM call modes | Always live · mocks in tests · replay/record/live | Replay / record / live in the wrapper | v0 | Yes | ✅ Resolved | [007](007-tools-permissions-and-llm-wrapper.md#llm-call-modes-replay-record-live-backlog-v0-09) |
| backlog-v1-01 | v1 | Eval repo set | MigrationBench subset + hand-picked ([002](002-eval-repo-set.md)) | Proposed | Start of v1 | Run record format | Open | — |
| backlog-v1-02 | v1 | Metric definitions | — | Per [evals-and-metrics](../04-quality/quality.md#evals-and-metrics) | v1 | Run record format | Open | — |
| backlog-v1-03 | v1 | LLM-as-judge rubric and model | — | — | v1 | None | Open | — |
| backlog-v1-04 | v1 | Baselines to run | OpenRewrite · generic agent · commercial | OpenRewrite + generic agent | v1 | None | Open | — |
| backlog-v1-05 | v1 | Runs per repo (variance) | 1 · 3 · 5 | 3 | v1 | None | Open | — |
| backlog-v1-06 | v1 | CI regression cadence and eval budget | — | — | v1 | None | Open | — |
| backlog-v1-07 | v1 | Results storage and display | Files · DB · dashboard | Files → table in README | v1 | Run record format | Open | — |
| backlog-v1-08 | v1 | Gradle support timing | v0 · v1 · later | **Decided:** v1, with the eval repo set | v1 | Adapter interfaces | ✅ Resolved | [v1 task #3](../03-roadmap/versions/v1.md#tasks) |
| backlog-v1-09 | v1 | Java upgrade target | 8 → 17 · both · 8 → 21 | 8 → 21 (`target_jdk` parameter) | v1 | None | ✅ Resolved | [001](001-starting-migration.md#java-upgrade-target-backlog-v1-09) |
| backlog-v2-01 | v2 | Code chunking | Fixed size · method/class via tree-sitter | tree-sitter method/class | Start of v2 | None | Open | — |
| backlog-v2-02 | v2 | Embedding model | Code-specific · general | Compare on retrieval recall | v2 | None | Open | — |
| backlog-v2-03 | v2 | Vector store | Qdrant · pgvector ([003](003-stack-choices.md)) | Open | v2 | None | Open | — |
| backlog-v2-04 | v2 | Hybrid weighting and re-ranker | BM25+vector weights · cross-encoder | Measure | v2 | None | Open | — |
| backlog-v2-05 | v2 | Index lifecycle | Per run · cached per repo · incremental | Cached per repo | v2 | None | Open | — |
| backlog-v2-06 | v2 | Context budget split | Fixed · adaptive | Adaptive | v2 | LLM wrapper counts tokens | Open | — |
| backlog-v2-07 | v2 | Knowledge-conflict policy | Guide beats model · surface conflicts | Guide beats model | v2 | None | Open | — |
| backlog-v2-08 | v2 | Call graph (graph RAG) | Yes · no | Only if recall needs it | v2 | None | Open | — |
| backlog-v2.5-01 | v2.5 | Second ecosystem migration | Pydantic v1 → v2 · other | Pydantic | v2.5 | Adapters ([004](004-core-vs-adapters.md)) | Open | — |
| backlog-v2.5-02 | v2.5 | Python test-report format | JUnit XML via pytest | JUnit XML | v2.5 | BuildAdapter contract | Open | — |
| backlog-v3-01 | v3 | Plan format | Ordered list · dependency graph | Work items with depends_on | v3 | Plan is data ([006](006-run-state-and-checkpointing.md)) | Open | — |
| backlog-v3-02 | v3 | Reviewer criteria and risk score | — | Two layers | v3 | Verifier plugins ([008](008-verification-and-budgets.md)) | Open | — |
| backlog-v3-03 | v3 | Fix-library schema and retrieval | — | Error signature keyed | v3 | Memory interface | Open | — |
| backlog-v3-04 | v3 | Memory write policy | After verified success only | Verified only | v3 | None | Open | — |
| backlog-v3-05 | v3 | MCP tool set | Which tools exposed/consumed | Build runner, repo tools | v3 | Tool registry ([007](007-tools-permissions-and-llm-wrapper.md)) | Open | — |
| backlog-v3-06 | v3 | Model routing policy | By step type · by failure count | Both | v3 | LLM wrapper | Open | — |
| backlog-v3-07 | v3 | Approval interface | CLI prompt · PR comment | CLI first | v3 | Approval node | Open | — |
| backlog-v3-08 | v3 | Re-plan limit, reviewer rounds | — | N TBD · 2 rounds | v3 | Budgets | Open | — |
| backlog-v4-01 | v4 | Hosting | VM · serverless containers · Kubernetes ([deployment](../05-operations/operations.md#deployment)) | Cheapest that runs Docker | v4 | None | Open | — |
| backlog-v4-02 | v4 | Sandbox technology | Docker · E2B · microVMs ([003](003-stack-choices.md)) | Open | v4 | Sandbox adapter | Open | — |
| backlog-v4-03 | v4 | Queue and workers | Redis queue · other | Redis | v4 | None | Open | — |
| backlog-v4-04 | v4 | Durable checkpointer | Postgres · Redis | Postgres | v4 | Checkpointer interface | Open | — |
| backlog-v4-05 | v4 | Guardrails stack | Injection detection, secret scanning tools | — | v4 | Guardrail hooks | Open | — |
| backlog-v4-06 | v4 | Caching layers | Prompt cache · response cache · embeddings | All three | v4 | LLM wrapper | Open | — |
| backlog-v4-07 | v4 | Provider fallback | Same-tier alternative provider | — | v4 | LLM wrapper | Open | — |
| backlog-v4-08 | v4 | Tracing tool | Langfuse · LangSmith ([003](003-stack-choices.md)) | Open | v4 | Trace IDs | Open | — |
| backlog-v4-09 | v4 | API auth, multi-tenancy | — | — | v4 | None | Open | — |
| backlog-v4-10 | v4 | Parallel fixers ([example and trade-offs](../03-roadmap/versions/v4.md#parallel-fixers-example-and-trade-offs)) | Yes · no | Only if v3 evals justify | v4 | Fixer per work item | Open | — |
| backlog-v4-11 | v4 | Data retention (logs, diffs, traces) | — | — | v4 | None | Open | — |
| backlog-v5-01 | v5 | GitHub integration | GitHub App · bot account | App | v5 | None | Open | — |
| backlog-v5-02 | v5 | Upstream PR policy | Issue first · CONTRIBUTING check | Both | v5 | None | Open | — |
| backlog-v5-03 | v5 | Feedback ingestion | PR comments → eval set | — | v5 | Run record | Open | — |
| backlog-v5-04 | v5 | Outreach repo selection | Broken Dependabot PRs · other | Dependabot breakages | v5 | None | Open | — |
| backlog-ext-01 | ext | Recipe-author / Test-writer agents | Build · skip | Revisit after v5 | after v5 | None | Open | — |
