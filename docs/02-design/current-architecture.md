# Current architecture

> **Where we are.** This doc describes what is actually being built now (the current build slice, starting with v0). It changes as each version lands: dashed boxes become solid. For the end state, see [target-architecture.md](target-architecture.md).
>
> Diagrams are Mermaid (render on GitHub). Update them whenever a decision lands, and log it in the decisions table below.

**Legend:** solid boxes = in v0 · dashed boxes = planned for later versions.

## 1. System context
Who and what the agent talks to. Why and how the sandbox works: [components](components.md#sandbox-sandbox-why-and-how).

```mermaid
flowchart LR
    Dev["👤 Developer<br/>(CLI / API)"] --> CMA["Code-Migration Agent"]
    Eval["Eval harness"] --> CMA
    Eval --> Bench[("Eval repo set<br/>MigrationBench + hand-picked")]
    CMA --> GH["GitHub<br/>clone fork · branch · PR"]
    CMA --> LLM["LLM APIs (via wrapper)<br/>Gemini · Groq · DeepSeek · Claude"]
    CMA --> SB["Sandbox<br/>Docker + JDK + Maven"]
    SB --> Deps["Maven Central<br/>(dependency fetch only)"]
    CMA --> OR["OpenRewrite<br/>recipes"]
    CMA --> Obs["Langfuse<br/>traces · cost"]

    classDef later stroke-dasharray: 5 5
    class Obs later
```

## 2. Components
How the code is organised: interfaces → orchestration → core services → adapters → infrastructure. Each box maps to a package in `src/code_migration_agent/` and a row in [components.md](components.md).

```mermaid
flowchart TB
    subgraph IF["Interfaces"]
        CLI["CLI (Typer)"]
        API["API (FastAPI)"]:::later
    end

    subgraph ORCH["Orchestration · LangGraph workflow"]
        direction LR
        Intake --> Detect --> Baseline --> Plan --> Recipe["Recipe"] --> Repair["Edit + repair loop"] --> Verify --> Approve["Human approval"]:::later --> Output["Output: PR / report"]
    end

    subgraph CORE["Core services · language-agnostic"]
        Tools["tools/<br/>read · search · edit · build · test · git"]
        Retr["retrieval/<br/>chunking · hybrid search · rerank"]:::later
        Mem["memory/<br/>short-term · working<br/>(fix library v3)"]
        LLMR["llm/<br/>wrapper · replay/record/live · cost guard<br/>(routing, cache, fallback later)"]
        Guard["guardrails/<br/>anti-gaming · budgets · injection · secrets"]
        Specs["migrations/<br/>pluggable migration specs"]
    end

    subgraph ADP["Adapters · one set per ecosystem"]
        LangA["LanguageAdapter<br/>Java (v0) · Python (v2.5)"]
        BuildA["BuildAdapter<br/>Maven (v0) · Gradle (v1) · pytest (v2.5)"]
        RecA["RecipeAdapter<br/>OpenRewrite (v0) · bump-pydantic (v2.5)"]
        VerA["VerifierPlugin<br/>@Disabled · skip rules"]
        Img["SandboxImage<br/>JDK 8/17/21 · Python"]
    end

    subgraph INFRA["Infrastructure and stores"]
        Sandbox["Sandbox (Docker)"]
        RunStore[("Run store<br/>files (v0) → DB")]
        Vec[("Qdrant / pgvector")]:::later
        Redis[("Redis<br/>cache · queue")]:::later
        Trace["Langfuse"]:::later
    end

    EXT["LLM APIs · GitHub"]

    CLI --> ORCH
    API --> ORCH
    ORCH --> CORE
    CORE --> ADP
    Tools --> Sandbox
    ADP --> Sandbox
    Retr --> Vec
    LLMR --> EXT
    Tools --> EXT
    LLMR --> Redis
    ORCH --> RunStore
    ORCH --> Trace

    classDef later stroke-dasharray: 5 5
```

## 3. Run flow
One migration run end to end, including the repair loop and every exit path. Worked example: [example-run.md](example-run.md).

```mermaid
flowchart TD
    A["Intake<br/>repo URL + branch + migration"] --> B["Clone fork into sandbox"]
    B --> C["Detect<br/>build tool · versions · test framework"]
    C --> D{"In scope?"}
    D -- no --> X["Reject with reason"]
    D -- yes --> E["Baseline<br/>build + test untouched repo"]
    E --> F{"Baseline green?"}
    F -- no --> Y["Stop: repo already broken"]
    F -- yes --> G["Plan<br/>fixed order (v0) · generated (v3)"]
    G --> H["Apply recipe<br/>OpenRewrite"]
    H --> I["Fixer edits what the recipe left<br/>(long tail)"]
    I --> J["Build + test in sandbox"]
    J --> K{"Build and tests pass?"}
    K -- yes --> N["Verify<br/>test count · anti-gaming · spec checks"]
    N --> N2{"All checks pass?"}
    K -- no --> L{"Budget left and<br/>making progress?"}
    N2 -- no --> L
    L -- yes --> M["Repair<br/>parse error → retrieve context → fix"]
    M --> J
    L -- no --> P["Partial-result report"]
    N2 -- yes --> O{"Human approval (v3)"}
    O -- approved --> Q["Commit to local branch (v0)<br/>PR on fork (v5)"]
    O -- rejected --> P
    Q --> R["Record<br/>trace · attempts · tokens · cost"]
    P --> R
    X --> R
    Y --> R

    classDef stop fill:#fde2e2,stroke:#c0392b
    classDef ok fill:#e2f5e9,stroke:#27ae60
    class X,Y,P stop
    class Q ok
```

## 4. Repair loop (sequence)
What happens inside one repair iteration.

```mermaid
sequenceDiagram
    participant A as Agent (LangGraph)
    participant G as Guardrails
    participant L as LLM wrapper
    participant T as Tools
    participant S as Sandbox
    A->>T: run_tests()
    T->>S: mvn test
    S-->>T: JUnit XML + build log
    T-->>A: parsed result (errors, test count)
    A->>G: check budgets + anti-gaming
    G-->>A: ok / stop
    A->>L: diagnose(error, context)
    L-->>A: proposed fix (structured)
    A->>T: search_code / read_file
    A->>T: edit_file(patch)
    A->>T: run_tests()
    Note over A,S: loop until checks pass, budget runs out, or no progress
```

## 5. Core vs adapters

```
Core (same for every language)
  planner · repair loop · budgets/stop rules · guardrails · LLM routing
  memory · retrieval engine · eval harness · PR/report output · tracing

Adapters (one set per ecosystem)
  LanguageAdapter · BuildAdapter · RecipeAdapter · VerifierPlugin · SandboxImage

Migration spec (one per migration)
  target · preconditions · recipe · reference docs · extra checks
```

See [components: adapter interfaces](components.md#adapter-interfaces) and [decision 004](../06-decisions/004-core-vs-adapters.md).

## 6. Decisions reflected in the diagrams

| Decision | Status | Where it shows |
|---|---|---|
| [001 Starting migration](../06-decisions/001-starting-migration.md): JUnit 4 → 5 | accepted | Adapters (Java, Maven in v0) |
| [002 Eval repo set](../06-decisions/002-eval-repo-set.md): MigrationBench subset | proposed | Context (eval repo set) |
| [003 Stack choices](../06-decisions/003-stack-choices.md): vector store, tracing, sandbox | open | Infrastructure (dashed) |
| [004 Core vs adapters](../06-decisions/004-core-vs-adapters.md) | accepted | Components, section 5 |
| [005 Orchestration and agent topology](../06-decisions/005-orchestration-and-agent-topology.md) | accepted | Orchestration layer; [target architecture](target-architecture.md) |
| [006 Run state and checkpointing](../06-decisions/006-run-state-and-checkpointing.md) | accepted | Run store, flow (Record) |
| [007 Tools, permissions and LLM wrapper](../06-decisions/007-tools-permissions-and-llm-wrapper.md) | accepted | Core services (tools/, llm/) |
| [008 Verification and budgets](../06-decisions/008-verification-and-budgets.md) | accepted | Verify step, guardrails/ |
| [009 Version sequencing](../06-decisions/009-version-sequencing.md) | accepted | Recipe in v0 (solid), evals before retrieval |
| [010 Licensing](../06-decisions/010-licensing.md) | accepted | Repo selection (licence filter), our repo's LICENSE |
| [011 Configuration](../06-decisions/011-configuration.md) | accepted | Settings for every component; secrets only from env |

## 7. Still open
- To decide while building v0: prompt versioning (backlog-v0-03, task #21), testing the agent's code (backlog-v0-05, task #26); provider client library (task #14)
- LangGraph node boundaries and exact state fields (schema direction set by [006](../06-decisions/006-run-state-and-checkpointing.md))
- Sync CLI run vs queue + workers (v4, backlog-v4-03)
- All other deferred items: [decision backlog](../06-decisions/decision-backlog.md)

## Run steps

Steps marked with a version arrive later; unmarked steps are in v0. Full target flow: [target architecture](target-architecture.md#3-target-diagram).

1. **Intake:** repo URL + branch + migration target
2. **Detect:** build tool, versions, test framework; reject if out of scope
3. **Baseline:** build + test untouched repo; stop if already failing
4. **Analyze (v2):** retrieval builds an impact report
5. **Plan:** work items (fixed in v0; generated by the Planner agent in v3; plan approval for large migrations)
6. **Recipe:** apply the deterministic recipe (OpenRewrite) before the Fixer
7. **Fixer agent:** per work item, edit + repair loop (build/test → parse errors → retrieve context → fix → retry) within budgets; blocked items go back to the Planner (v3)
8. **Integrate (v3):** combine work items, full build/test
9. **Verify:** rule-based checks (tests pass, test count preserved, anti-gaming, spec checks)
10. **Review (v3):** Reviewer agent approves or requests changes (max 2 rounds)
11. **Approve:** pre-PR approval (auto in v0, human from v3)
12. **Output:** PR (or local branch in v0) with description; or partial-result report
13. **Record:** trace, cost, metrics stored for evals

Worked example: [example-run.md](example-run.md).
