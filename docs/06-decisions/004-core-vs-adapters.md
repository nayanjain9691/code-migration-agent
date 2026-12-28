# 004: Core engine vs ecosystem adapters

- **Status:** accepted
- **Date:** 2026-12-24

## Context
Migration specs alone handle new migrations within Java, but build, test-counting, error parsing and anti-gaming rules are ecosystem-specific and would leak into the core loop, making a second language a rework.

## Decision
Split into a language-agnostic **core** (planner, repair loop, budgets, guardrails, LLM routing, memory, retrieval engine, evals, output, tracing) and per-ecosystem **adapters** (language, build, recipe, verifier, sandbox image). Define interfaces in v0 with a single Java/Maven implementation.

## Consequences
- New migration in a supported ecosystem: spec only (hours–days)
- New build tool: one adapter (days)
- New language: ~5 adapters + image (1–2 weeks), no core change
- Non-test verification (Terraform, K8s manifests): needs pluggable verifier (small change)
- Monorepos / multi-repo changes: orchestration layer, moderate rework (future)
- Standard formats at boundaries: JUnit XML test reports, common error and result formats
- Contract tests per adapter; import-boundary rule keeps ecosystem code out of core

## Migration spec format (backlog-v0-02)

- **Status:** accepted · **Date:** 2026-12-26

### Context
Each migration (JUnit 4 → 5 now, Java 8 → 21 and Pydantic later) is described by a spec: target versions, preconditions, recipe, reference docs and extra checks. The engine reads the spec and never hard-codes a migration. The format decides how easy specs are to write, read and extend.

### Options

| Option | Pros | Cons |
|---|---|---|
| **A. YAML + small Python hooks** | Specs are data: easy to read and review; no code for simple cases; hooks only where logic is needed; validated by Pydantic on load | Two places to look when hooks are used; YAML alone can't express complex logic |
| **B. Python classes** | Full flexibility; one language; IDE type-checking | Every spec is code, so migrations are harder to review and easier to tangle with engine logic; boilerplate for simple cases |
| **C. Pure YAML/JSON, no hooks** | Simplest, fully declarative | Can't express custom checks or preconditions; limits hit quickly |

### Trade-off
Readability and separation from engine code (A, C) vs flexibility (B). C is too limited; B blurs "what a migration is" with "how the engine works".

### Recommendation
A: most of a spec is plain data; rare custom logic goes in a small hook file next to the YAML.

### Decision
**A: YAML + small Python hooks**, validated with Pydantic on load.

```yaml
# migrations/junit4_to_junit5/spec.yaml
id: junit4-to-junit5
target: { from: "junit:4.x", to: "junit-jupiter:5.x" }
preconditions: [java>=8, build: [maven], baseline_green]
recipe: org.openrewrite.java.testing.junit5.JUnit4to5Migration
docs: [https://junit.org/junit5/docs/current/user-guide/#migrating-from-junit4]
checks: [test_count_unchanged, no_new_disabled, no_leftover_imports: "org.junit.Test"]
hooks: hooks.py   # optional custom checks
```

### Consequences
- v0 task: JUnit 4 → 5 spec written as `spec.yaml` (+ `hooks.py` only if needed)
- A Pydantic model defines the spec schema; invalid specs fail fast
- Java 8 → 21 spec (v1) carries `target_jdk` as a spec parameter
