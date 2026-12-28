# Example run: JUnit 4 → 5 on a real repo (v0)

> Illustrative walkthrough of one end-to-end run. Repo details and numbers are examples. See [run steps](current-architecture.md#run-steps) for the generic steps.

## 1. Find a candidate repo
- GitHub code search: `"<artifactId>junit</artifactId>" path:pom.xml` or `import org.junit.Test language:Java`
- Filters: Maven/Gradle, 50–500 tests, recently active, open-source licence, GitHub Actions CI
- Example pick: small Java utility library, Maven, JUnit 4.13, Mockito, 42 test files, 318 tests, CI green
- For evals: 20–50 such repos (+ MigrationBench subset later), listed in `evals/repos/`

## 2. Fork it
The agent only ever pushes to **your fork**, never to the original repo.

## 3. Run
```bash
cma migrate --repo github.com/<your-fork>/some-lib --migration junit4-to-junit5
```

## 4. Inside the run

| Step | What happens | Example output |
|---|---|---|
| Clone into sandbox | Docker container with JDK + Maven; network only for dependencies | `container: cma-run-0142` |
| Detect | Read `pom.xml`, scan tests | `Maven · JUnit 4.13.2 · Mockito 4 · 42 test files` |
| Baseline | `mvn test` on untouched repo | `318 tests, 0 failures` (saved). If failing → stop |
| Plan | Fixed order (v0) | pom deps → imports → annotations → exceptions/rules → runners |
| Recipe (mechanical part) | OpenRewrite `JUnit4to5Migration` | `@Before`→`@BeforeEach`, `expected=`→`assertThrows`, `TemporaryFolder`→`@TempDir`, `MockitoJUnitRunner`→`MockitoExtension` across 42 files |
| Fixer (long tail) | Picks up what the recipe left | Starts from the remaining build/test failures |
| Build/test | `mvn test` | ❌ `cannot find symbol: ExpectedException` (3 files) |
| Repair #1 | Read error, search usages, rewrite to `assertThrows` | Build ✅ |
| Test again | `mvn test` | ⚠️ `Tests run: 0` |
| Anti-gaming check | 318 expected, 0 ran → not a pass | Old surefire plugin doesn't discover JUnit 5 tests |
| Repair #2 | Upgrade `maven-surefire-plugin` | `Tests run: 318, Failures: 0` ✅ |
| Verify | Same test count; no `org.junit.Test` left; no new `@Disabled`; no deleted assertions | All pass |
| Output | Branch `migrate/junit5`, commit, report (v0: local branch; v5: PR on fork) | `migrate/junit5` |
| Record | Run record: attempts, tokens, cost, time, LLM mode | `2 repairs · 41k tokens · $0.38 · 6m 12s` ($0 on the Gemini free tier; cost shown for a paid model) |

The "0 tests ran" case is a real pitfall of this migration and shows why anti-gaming checks matter (see [safety and guardrails](../04-quality/quality.md#safety-and-guardrails)).

## 5. PR description (generated)

```markdown
## Migrate JUnit 4 → JUnit 5 (Jupiter)

| | Before | After |
|---|---|---|
| Tests run | 318 | 318 |
| Failures | 0 | 0 |
| Files changed | | 44 (42 tests, pom.xml, 1 base class) |

Changes: annotations, assertThrows, TemporaryFolder → @TempDir, Mockito extension,
surefire 2.12 → 3.x (needed for JUnit 5 discovery).
Self-repairs: 2. Not verified: behaviour not covered by tests.
Cost: $0.38 · 6m 12s · trace: <link>
```

## 6. What results are compared against

### What OpenRewrite is
- Free, open-source tool that changes code using **hand-written rules, no AI**.
- Rules are packaged as **recipes**, written once by experts (e.g. "every `@Before` → `@BeforeEach`"). A ready-made JUnit 4 → 5 recipe exists.
- Runs as a Maven/Gradle plugin; applies the same way every time.
- **Strengths:** fast, free, predictable. **Weakness:** only handles patterns someone wrote a rule for; can't read errors or fix unusual breakages (e.g. the "0 tests ran" surefire issue or a custom base class).
- That makes it the natural **"without AI" baseline**.

### We compare outcomes, not code
There's no single correct migration: two different diffs can both be right. So we don't compare our diff with other tools' diffs. Every approach runs on the **same repos** and is judged by the **repo's own build and tests** (the ground truth):

| Check | Question |
|---|---|
| Builds | Does it compile after migration? |
| Tests pass | Do all original tests run and pass? |
| Test count preserved | Did all tests run (e.g. 318, not 0)? |
| No cheating | Nothing disabled, no assertions deleted |
| Fully migrated | Any JUnit 4 left behind? |
| Manual work left | How many files a human still has to fix |
| Cost and time | Dollars and minutes per repo |

### Approaches compared

| # | Approach | What it shows |
|---|---|---|
| 1 | OpenRewrite alone | Main baseline: what rules alone achieve |
| 2 | OpenRewrite + our agent | Headline: our hybrid design |
| 3 | Generic agent (e.g. Claude Code: "migrate to JUnit 5") | *Optional:* our design choices (anti-gaming, stop rules, retrieval) beat a generic agent |
| 4 | Commercial tools (Copilot app modernization, AWS Transform) | *Optional, small sample:* harder to automate |
| 5 | Our agent with one feature switched off | *Optional:* which design choices actually matter |

### Result shape (made-up numbers)

| Approach | Success (all tests pass, count same) | Manual files left (avg) | Cost / repo |
|---|---|---|---|
| OpenRewrite only | 62% | 3.1 | $0 |
| Generic agent | 70% | 1.8 | $1.10 |
| **OpenRewrite + our agent** | **91%** | **0.4** | **$0.35** |

**Story:** "Rules alone left 38% of repos broken. The agent fixed most of those at about $0.35 per repo, and never 'passed' by skipping tests."

Full metric definitions: [evals and metrics](../04-quality/quality.md#evals-and-metrics).
