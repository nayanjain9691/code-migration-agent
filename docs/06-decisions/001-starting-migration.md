# 001: Starting migration

- **Status:** accepted
- **Date:** 2026-12-26
- **Backlog items:** — (this record is the decision itself)

## Context
v0's job is to prove the whole engine works end to end: detect → baseline → recipe → Fixer → verify → output. The migration chosen decides how hard v0 is and how clearly we can tell whether the engine worked. Later versions add more migrations (Java 8 → 17 in v1, Spring Boot 2 → 3 in v3), so this is about where to start, not what the project ultimately supports.

## Options

| Option | Pros | Cons |
|---|---|---|
| **A. JUnit 4 → 5** | Narrow, mostly mechanical changes; mature OpenRewrite recipe; strongest verification (same test count, all tests pass); small repos are easy to find; real traps still exist (custom rules, `ExpectedException`, old surefire running 0 tests), so the Fixer gets real work; one JDK is enough | Less impressive as a headline; on very simple repos the recipe may fix everything, leaving the Fixer idle (avoided by picking repos carefully) |
| **B. Java 8 → 17** | High real-world value; MigrationBench gives ready repos with known baselines; more runtime failures to exercise the Fixer | Two unknowns at once (engine and migration), so failures are hard to attribute; runtime failures (`InaccessibleObjectException`, missing JAXB, old Lombok/Mockito) are harder to diagnose; needs JDK 8 and 17 images; weaker verification; slower first win |
| **C. Spring Boot 2 → 3** | The headline migration everyone recognises | Depends on Java 17 first (two migrations in one); too broad for one Fixer (`javax` → `jakarta`, Security, properties, Hibernate 6) and needs the Planner (v3); silent behaviour changes make verification weakest |

## Trade-off
A clear, low-risk signal for proving the engine (A) vs more real-world impressiveness at higher risk (B, C). If v0 fails on B or C, it's hard to tell whether the engine or the migration is at fault. v0 should change only one unknown at a time: the engine.

## Recommendation
A, JUnit 4 → 5: the clearest pass or fail signal for v0's real goal, a working, verified engine. B and C aren't rejected, they're sequenced: B in v1 (with MigrationBench), C in v3 (with the Planner).

## Decision
**A: JUnit 4 → 5 for v0.** Then Java 8 → 21 (v1; see [Java upgrade target](#java-upgrade-target-backlog-v1-09)), Spring Boot 2 → 3 (v3).

## Consequences
- Pick v0 repos where the recipe likely leaves something broken (custom JUnit rules, `ExpectedException`, custom runners, old surefire versions), so the Fixer is exercised
- v0 needs one JDK image; Java 8 → 21 spec and JDK 21 image arrive in v1
- Spec: [junit4-to-junit5.md](../01-product/migration-specs/junit4-to-junit5.md)

## Java upgrade target (backlog-v1-09)

- **Status:** accepted · **Date:** 2026-12-26

### Context
v1 adds a Java version upgrade, run on MigrationBench's real Java 8 repos. The question is which LTS to target. MigrationBench covers Java 17 and 21, with its published results centred on 17. Java 21 is now the most used version in production; Java 25 is the newest LTS but too new for library and plugin support.

### Options

| Option | Pros | Cons |
|---|---|---|
| **A. 8 → 17** | Mature recipe; directly comparable with MigrationBench's published numbers | Not the current most-used LTS; less relevant result |
| **B. 8 → 17 and 8 → 21** | Comparability plus relevance | Two sets of runs to analyse |
| **C. 8 → 21 only** | Most relevant target; a superset of 8 → 17's breakages plus a smaller 17 → 21 layer; how real teams usually upgrade | No apples-to-apples comparison with the paper's headline numbers; slightly lower success rates expected; failures mix 17- and 21-level issues |

### Trade-off
Benchmark comparability (A) vs real-world relevance (C).

### Recommendation
C, with the target as a spec parameter (`target_jdk: 21`), so a 17 run for comparison later is a config change, not new work. Our own baselines (recipe-only, Fixer-only, hybrid) still give strong comparisons.

### Decision
**C: Java 8 → 21 only.** Spec parameter `target_jdk`, set to 21.

### Consequences
- v1: Java 8 → 21 spec, OpenRewrite Java 21 recipe, JDK 21 sandbox image
- v1 failure analysis tags whether a failure is a 17-level or 21-level issue
- Spring Boot 2 → 3 (v3) needs Java 17+, so 21 satisfies it
