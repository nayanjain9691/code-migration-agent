# Spec: JUnit 4 → JUnit 5

- **Target:** JUnit 4.x → JUnit 5 (Jupiter)
- **Preconditions:** Java 8+; Maven (v0) or Gradle (v1); baseline builds and tests pass
- **Recipe:** OpenRewrite `JUnit4to5Migration` (verify exact recipe name when implementing)
- **Main changes:** `org.junit` → `org.junit.jupiter.api`; `@Before` → `@BeforeEach`; `@RunWith` → `@ExtendWith`; `@Test(expected=…)` → `assertThrows`; Rules → Extensions; assertion message argument order; build dependencies
- **Extra checks:** test count unchanged; all tests pass; no leftover `org.junit.Test` imports (unless vintage engine is intentionally kept); no new `@Disabled`
- **Reference docs:** [JUnit 5 user guide: migrating from JUnit 4](https://junit.org/junit5/docs/current/user-guide/#migrating-from-junit4)
- **Spec file:** `src/code_migration_agent/migrations/junit4_to_junit5/spec.yaml` (+ `hooks.py` only if needed), validated by Pydantic ([format](../../06-decisions/004-core-vs-adapters.md#migration-spec-format-backlog-v0-02))
- **Budget:** v0 default, 5 attempts · 15 min · 300K tokens · $1 paid-only ([008](../../06-decisions/008-verification-and-budgets.md#per-run-budget-backlog-v0-07))
- **Known trap:** old `maven-surefire-plugin` silently runs 0 JUnit 5 tests (see [example run](../../02-design/example-run.md))
