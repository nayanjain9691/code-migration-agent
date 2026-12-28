# 007: Tools, permissions and LLM wrapper

- **Status:** accepted
- **Date:** 2026-12-24

## Decision
- **Tool registry** with typed schemas and permission groups (read, write, execute); per-agent allow-lists. Only the orchestrator creates PRs
- **Retrieval behind a tool interface** (`search_code`): ripgrep in v0, hybrid index in v2, without touching the fixer
- **Single LLM wrapper** (`llm/`) for every model call: records trace ID, tokens, cost, latency; later adds routing, caching, fallback
- **Prompts as versioned files** (e.g. `prompts/fixer.v1.md`); version recorded in the run record
- **MCP exposure** of registry tools from v3

## Consequences
- Least privilege per agent; v1 evals and v4 observability need no retrofitting; prompt regression testing possible

## LLM provider (backlog-v0-06)

- **Status:** accepted · **Date:** 2026-12-26

### Context
In v0 the LLM is used only inside the Fixer agent (reading errors, calling tools, writing fixes); from v3 the Planner and Reviewer add calls, and v1 evals run many repos. What matters: reliable multi-step tool calling and code understanding, a **smooth build focused on architecture (not on tuning models)**, and **near-zero cost** while building and experimenting. All calls go through the LLM wrapper, so the provider is a config setting.

**How paid APIs bill:** separate from any chat subscription; prepaid credits; charged per input and output token (output costs more); spend limits and usage dashboards in the provider console. Reference prices on 26 Dec 2026 (USD per million tokens): Claude Haiku 5.5 $0.10 in / $0.50 out; Sonnet 5.6 $2 / $10; Opus 5.6 $4 / $20; cached input about 5–10% of the input price ([Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing)). Rough v0 estimate: a Fixer run is ~20 calls; Sonnet ≈ $0.30–0.60 per run with caching, Haiku a few cents. Only LLM steps cost money; clone, baseline, recipe, verify and output are free.

### Options

| Option | Cost (Dec 2026) | Pros | Cons |
|---|---|---|---|
| **A. Google Gemini API free tier** (AI Studio, Flash models) | $0, no card; limits shown per project | Good tool calling, large context | Free-tier prompts are used to improve Google's products (fine for public repos only); limits change |
| **B. Groq free plan** (e.g. gpt-oss-120b, Qwen 27B) | $0; ~1,000 requests and ~200K tokens a day per model | Very fast; OpenAI-compatible | Daily token cap allows only a handful of full runs a day |
| **C. OpenRouter free models** | $0; 50 requests a day (1,000 after a one-time $10 credit) | Many models, one key | Free line-up changes often |
| **D. Cheap paid open model** (e.g. DeepSeek V4 Flash) | ~$0.14 in / $0.28 out per million tokens | Strong at coding; well under a cent to a few cents per run | Small cost; quality below frontier models |
| **E. Claude** (Haiku / Sonnet) | Cents (Haiku) to ~$0.30–0.60 (Sonnet) per run | Most reliable tool use and repair | Highest cost, grows with Planner, Reviewer and evals |
| **F. Local model** (Ollama on a laptop) | $0 | Private, offline | Good open coding models need far more memory than a typical laptop; small ones are weak at multi-step tool use, so time goes into debugging the model instead of the engine |

Sources: [OpenRouter free LLM API comparison](https://openrouter.ai/blog/tutorials/free-llm-apis-compared/), [Metarix free tiers](https://metarix.io/free-llm-api), [open-model scorecard](https://automater.ai/intel/open-weight-scorecard-2026/). Free tiers and limits change often: verify when signing up.

### Trade-off
Smoothness and quality (E) vs cost (A–C, F) as LLM use grows from v0 to v3. Local models are free but make the project about the model rather than the architecture.

### Recommendation
A free-first, tiered setup behind the provider-agnostic wrapper: free tier for building, a cheap capable model for evals, a frontier model only where it adds value. Model comparison becomes an eval result rather than an upfront bet.

### Decision
| Stage | Model | Cost |
|---|---|---|
| Building and experimenting (v0) | **Gemini Flash free tier** (default), **Groq free** as backup; replay mode for most iterations | $0 |
| Real quality checks | DeepSeek V4 Flash, or Gemini free tier | Cents |
| v1 evals (~180 runs) | DeepSeek V4 Flash (or free tiers spread over days) | ~$5–15 total |
| v3 multi-agent | Same cheap model by default; routing escalates to a stronger model only on repeated failure | Single-digit dollars a month |
| Showcase or comparison runs | Claude Sonnet, optional | A few dollars, if wanted |

### Consequences
- **Public repos only on free tiers** that use prompts for training; private code needs a no-training paid provider
- Provider, model and API key live in config; switching is a config change
- Free-tier rate limits make replay mode and budgets necessary from v0 (see below)
- v1 evals can compare models (e.g. free Gemini vs DeepSeek vs Claude) as a result worth showing
- Per-run budget and monthly cap decided in [008](008-verification-and-budgets.md#per-run-budget-backlog-v0-07) (backlog-v0-07, backlog-v0-08)

## LLM call modes: replay, record, live (backlog-v0-09)

- **Status:** accepted · **Date:** 2026-12-26

### Context
Building means many repeated runs. Most changes (orchestrator, tools, verifier, output) don't need new model answers, and free tiers have daily limits. Unit tests also need deterministic model responses.

### Options

| Option | Pros | Cons |
|---|---|---|
| **A. Always live calls** | Simplest | Burns rate limits and money; runs not repeatable |
| **B. Mocks in tests only** | Free tests | Full end-to-end runs still always call the model |
| **C. Wrapper modes: replay / record / live** | Free repeatable runs; same fixtures for tests; switch by config | Small extra code; recordings go stale when prompts or tools change |

### Decision
**C.** The LLM wrapper runs in one of three modes, set in config or by a CLI flag:

| Mode | Behaviour | Cost | Use for |
|---|---|---|---|
| **replay** | Returns stored responses for the same request; fails clearly if none exists | $0 | Iterating on non-LLM code; unit tests |
| **record** | Calls the model and stores each request and response | Model's price | Creating or refreshing recordings |
| **live** | Calls the model, stores nothing | Model's price | Real quality checks, demos, evals |

- **Matching:** a request hash over model, prompt version, messages, tool definitions and key parameters, so a changed prompt or tool forces a fresh recording instead of silently reusing a stale one
- **Storage:** one recordings folder per repo and run label (JSON), with secrets scrubbed before writing
- **Run record:** notes the mode and how many calls were replayed vs live, so replayed runs are never mistaken for real eval results
- **Evals (v1+)** always run live (or through the response cache), never replay

### Consequences
- Most development iterations cost nothing and stay within free-tier limits
- Unit tests use recordings as fixtures (v0 task: unit tests)
- The v1 response cache builds on the same request hash

## Cost and call optimisation: when each technique lands

Built early even on free models: free tiers have rate limits, and the optimisations are already in place when paid models are adopted.

| Technique | When | Why |
|---|---|---|
| **Replay / record mode** | v0 | Avoids free-tier limits while iterating; repeatable runs; fixtures for unit tests |
| **Token and cost tracking per call** | v0 | Even at $0, token usage predicts paid costs before switching |
| **Budgets and stop rules** | v0 | Stops runaway loops; protects spend later ([008](008-verification-and-budgets.md)) |
| **Provider-agnostic wrapper** | v0 | Switching provider is a config change |
| **Response cache** across runs | v1 | Eval re-runs repeat identical requests |
| **Context budgeting** | v2 | Smaller prompts are faster and cheaper on any model |
| **Model routing** (cheap first, strong on failure) | v3 | Pays off once a stronger model exists to escalate to |
| **Provider prompt caching** | When a paid model is adopted, or v4 | Provider-specific; the wrapper has a per-provider switch for it |
