# Components

One row per code package in `src/code_migration_agent/`. Split a package into its own file only when it grows real design detail (e.g. `retrieval` at v2).

| Package | Purpose | v0 | Target | Open questions | Code |
|---|---|---|---|---|---|
| `agent/` | The orchestrator graph (deterministic routing, budgets, checkpoints) and the agents it runs (Planner, Fixer, Reviewer). | Orchestrator graph + single Fixer agent (ReAct loop) over one work item; fixed plan; attempt cap. | Hosts the orchestrator graph and agents (Planner v3, Fixer v0, Reviewer v3). See [agents.md](agents.md), [005](../06-decisions/005-orchestration-and-agent-topology.md). | exact node boundaries; when to escalate to a strong model (backlog-v3-06). | [code](../../src/code_migration_agent/agent/) |
| `tools/` | Typed tools the agent calls: read_file, search_code, edit_file, run_build, run_tests, git ops. | File, search, edit, build, test tools with Pydantic schemas. | Tool registry with permission groups and per-agent allow-lists; MCP from v3. See [007](../06-decisions/007-tools-permissions-and-llm-wrapper.md). | which tools to expose/consume over MCP (backlog-v3-05). | [code](../../src/code_migration_agent/tools/) |
| `retrieval/` | Find relevant code, usages and migration docs without loading the whole repo. | None (grep only); full retrieval in v2. Worked example: [v2.md](../03-roadmap/versions/v2.md#how-retrieval-works-example). | Behind the `search_code` tool: ripgrep in v0, hybrid index in v2. See [007](../06-decisions/007-tools-permissions-and-llm-wrapper.md). | see backlog-v2-01 to backlog-v2-08 (chunking, embeddings, store, hybrid weights, conflict policy). | [code](../../src/code_migration_agent/retrieval/) |
| `memory/` | Short-term (current error, attempts), working (plan, progress), long-term (error → fix library across repos). | Short-term + working only. | v0: interface only (`get_hints`, `record_success`) returning nothing; v3: fix library, written only after verified success. See [target architecture](target-architecture.md#7-memory). | summarising build logs to avoid memory bloat; fix-library schema (backlog-v3-03, backlog-v3-04). | [code](../../src/code_migration_agent/memory/) |
| `migrations/` | Pluggable migration specs: target, preconditions, recipe, reference docs, extra checks. | One spec: JUnit 4 → 5. | specs as data (YAML) + small hooks; one spec per migration; adapters handle ecosystem specifics ([004](../06-decisions/004-core-vs-adapters.md)). | Decided: YAML + small Python hooks ([004](../06-decisions/004-core-vs-adapters.md#migration-spec-format-backlog-v0-02)). | [code](../../src/code_migration_agent/migrations/) |
| `sandbox/` | Runs builds/tests of untrusted repos in isolated containers with restricted network. | Local Docker with JDK images. | sandbox pool per toolchain image, isolated per run, network limited to dependency fetch (v4). See [why and how](#sandbox-sandbox-why-and-how), [target architecture](target-architecture.md#9-data-stores-and-deployment-v4v5). | Docker vs E2B vs microVMs (backlog-v4-02, decision 003). | [code](../../src/code_migration_agent/sandbox/) |
| `guardrails/` | Anti-gaming checks, prompt-injection defence, budgets, secret scrubbing, scoped tokens. | Anti-gaming checks + budgets. | Central budgets (run + agent) and pluggable verifier plugins. See [008](../06-decisions/008-verification-and-budgets.md). | detecting loosened assertions reliably (rule-based now, Reviewer agent in v3); guardrails stack (backlog-v4-05). | [code](../../src/code_migration_agent/guardrails/) |
| `llm/` | Model clients, routing (cheap vs strong), caching, provider fallback, streaming. | Provider from config (Gemini free by default); replay / record / live modes; no routing. | Single wrapper for every model call (trace, tokens, cost, latency); response cache (v1), routing (v3), prompt caching and fallback later. See [007](../06-decisions/007-tools-permissions-and-llm-wrapper.md). | routing rule by step type or failure count (backlog-v3-06); caching and fallback (backlog-v4-06, backlog-v4-07). | [code](../../src/code_migration_agent/llm/) |
| `adapters/` | Everything ecosystem-specific (language, build tool, recipe engine, verification rules, sandbox image) lives here, so the core engine stays language-agnostic. | interfaces defined; one implementation each for Java + Maven. | — | Gradle adapter in v1 (decided); contract test suite shape. | [code](../../src/code_migration_agent/adapters/) |

## Adapter interfaces

- **Interfaces (Python `Protocol` classes):**
  - `LanguageAdapter`: parsing (tree-sitter grammar), symbol search, import handling
  - `BuildAdapter`: detect, build, test, parse errors, count tests (via JUnit XML reports)
  - `RecipeAdapter`: deterministic engine (OpenRewrite, bump-pydantic/LibCST, jscodeshift) or none
  - `VerifierPlugin`: anti-gaming rules (`@Disabled` vs `pytest.mark.skip`), leftover-pattern checks
  - `SandboxImage`: toolchain container (JDK 8/17/21, Python, Node)

- **Rule:** core packages never import ecosystem code. Proof: the Python adapters (v2.5) need no core changes ([decision 004](../06-decisions/004-core-vs-adapters.md)).

## Sandbox (`sandbox/`): why and how

**Core idea:** every command that touches the target repo (baseline build, recipe, tests, the Fixer's edits being built) runs inside a throwaway Docker container, never on the host.

### Why

| Reason | Without a sandbox |
|---|---|
| **Untrusted code** | A repo's build runs its own code (Maven plugins, tests, scripts); a random repo could delete files or steal API keys. |
| **Prompt injection** | Repo text can tell the agent to run harmful commands; inside the box, the damage is contained. |
| **Reproducibility** | Same JDK, Maven and clean state every run, so "passed before / failed after" compares like with like. |
| **Clean and repeatable** | No leftover build output or caches on the host; later (v4) many runs side by side. |
| **Honest verification** | Results come from a controlled environment, not "works on my machine". |

### v0 shape

```
Orchestrator (host)
   │  sandbox.run("mvn -q test")
   ▼
┌──────────── Docker container ─────────────┐
│ pinned image: JDK + Maven                 │
│ /workspace = copy of the repo             │
│ no secrets · non-root · CPU/memory limits │
│ timeout · network restricted              │
└───────────────────────────────────────────┘
   │  returns: exit code, stdout/stderr, time, JUnit XML reports
   ▼
Verifier → pass / fail / next attempt
```

**Rules inside the box**

- **No secrets:** API keys stay with the orchestrator; the LLM is called from outside the box.
- **Network restricted:** dependencies are fetched first, then builds and tests run offline, so code under test can't reach out.
- **Limits:** CPU, memory and a timeout, so runaway builds get killed.
- **Disposable:** one container per run, deleted afterwards.

**Interface:** roughly `sandbox.run(cmd) → exit_code, stdout, stderr, duration`. Tools (`run_build`, `run_tests`, recipe) go through it; nothing runs a shell on the host. The toolchain image is the `SandboxImage` adapter (JDK 21 in v1, Gradle in v1, Python in v2.5).

**Java analogy:** like Testcontainers, but the container runs the whole build instead of a database next to the tests.

### Limits and later

- Docker shares the host (VM) kernel: good isolation, not a hard security boundary. Fine for v0 with public repos.
- v4: sandbox pool and stronger isolation (gVisor, Firecracker microVMs, or hosted E2B), decided in backlog-v4-02 ([003](../06-decisions/003-stack-choices.md)). See [v4](../03-roadmap/versions/v4.md).
- Built in [v0](../03-roadmap/versions/v0.md) task #8.

Orchestrator and agent details: [agents.md](agents.md).
