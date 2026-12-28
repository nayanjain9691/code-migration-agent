# Problem and solution

> Why migrations matter, why they're hard, how they're done today, and how this agent tackles it. Read this first.

## Part A: The problem

### 1. What a migration is
Upgrading a language version, framework, library or build tool in a **working** codebase, without changing what the software does. Examples: Java 8 → 17, Spring Boot 2 → 3, JUnit 4 → 5, AWS SDK v1 → v2.

### 2. Why migrations are unavoidable
- **End of support:** old versions stop getting fixes from vendors and the community
- **Security:** vulnerability fixes (CVEs) often ship only in newer versions
- **Dependency chains:** one upgrade forces another (e.g. Spring Boot 3 requires Java 17)
- **Ecosystem pull:** new libraries, tools and hiring expectations move to current versions

### 3. What happens if they're not done
- Security exposure and audit/compliance findings
- No vendor support when something breaks
- Tech debt compounds: each skipped version makes the next jump bigger and riskier
- New features blocked by old dependencies
- Harder hiring and onboarding on outdated stacks

### 4. Why they're hard
- **Scale:** large repos, and often hundreds of repos per company
- **Transitive dependencies:** libraries must be upgraded together, in the right order
- **Silent breakages:** code compiles, but behaviour or configuration changes quietly (e.g. a build that runs 0 tests and reports green)
- **Test gaps:** tests don't cover everything, so "it passes" isn't proof
- **Internal frameworks:** in-house libraries no public tool knows about
- **Low glamour:** important but rarely urgent, so it keeps getting deprioritised

### 5. How big it is
- Java 8 and 11 still run on about **16% of production Java services** ([Datadog, State of Java](https://www.datadoghq.com/state-of-java/))
- Google published its use of LLMs for large internal migrations (JUnit 3 → 4, Joda-Time → java.time, 32-bit → 64-bit IDs) ([paper](https://arxiv.org/abs/2501.06972))
- Amazon reported using its AI assistant to move internal applications from Java 8 to Java 17 ([The Register](https://www.theregister.com/2025/01/16/google_ai_code_migration/))
- Airbnb migrated ~3,500 test files (Enzyme → React Testing Library) in about 6 weeks with LLMs, against an estimated 18 months by hand ([AIM](https://analyticsindiamag.com/global-tech/airbnb-uses-llms-to-pull-off-an-18-month-enzyme-to-rtl-migration-in-just-6-weeks/))

## Part B: How it's done today

### 6. Today's approaches

| Approach | How it works | Limits |
|---|---|---|
| Manual | Engineers edit, build, fix, repeat | Slow, expensive, inconsistent across teams |
| Rule-based tools (OpenRewrite) | Hand-written recipes apply known patterns | Can't handle the long tail or read errors |
| Commercial AI tools (AWS Transform, Copilot app modernization) | Managed AI upgrades | Fixed catalogue; tied to a cloud; black box; code leaves premises |
| Generic coding agents (Claude Code, Codex) | An engineer prompts an agent per repo | One repo at a time; no consistent verification, audit or cost tracking |

### 7. The bottlenecks
1. **Engineer time:** every repo needs someone to drive and review it
2. **The long tail:** rules cover common patterns; unusual breakages need judgment
3. **Verification and review load:** reviewers must trust each diff
4. **False green results:** skipped or disabled tests look like success
5. **Inconsistency:** each team solves the same breakages differently
6. **Cost at scale:** running an LLM on every file of every repo is expensive
7. **Opacity:** no clear record of what changed, what's verified, what isn't

## Part C: Our approach

### 8. How the agent tackles each bottleneck

| Bottleneck | Our answer |
|---|---|
| Engineer time | Orchestrator runs the whole flow; humans approve, not drive |
| The long tail | Recipes first (OpenRewrite), Fixer agent repairs what's left |
| Verification and review load | Baseline before changes; build and tests after; Reviewer agent and PR confidence score (v3) |
| False green results | Anti-gaming checks: test count preserved, nothing disabled, no deleted assertions |
| Inconsistency | Pluggable migration specs; shared error → fix library (v3) |
| Cost at scale | Deterministic steps where possible; cheap model first, strong on retry; cost tracked per repo |
| Opacity | Honest PR report (what changed, verified, not verified, cost) and full trace |

See [mental model](../02-design/mental-model.md) and [target architecture](../02-design/target-architecture.md).

### Mechanical part vs long tail: who does what

The idea is to split every migration into two kinds of change and give each to the tool that's best at it.

#### The mechanical part (OpenRewrite)

These are changes that follow **a known, repeatable pattern**. Someone can write the rule once, and it works on every repo:

- `import org.junit.Test` → `import org.junit.jupiter.api.Test`
- `@Before` → `@BeforeEach`, `@After` → `@AfterEach`
- `@RunWith(MockitoJUnitRunner.class)` → `@ExtendWith(MockitoExtension.class)`
- Swap the JUnit 4 dependency for JUnit 5 in `pom.xml`

OpenRewrite applies these rules (recipes) instantly, for free, and the same way every time. No judgment is needed, so there's no point paying an LLM to do it.

#### The long tail (LLM, through the Fixer agent)

These are the **rare, repo-specific problems** no rule covers, because each one looks a little different:

- A custom base test class that does setup in an unusual way
- A home-made JUnit 4 `@Rule` the recipe doesn't recognise
- The old surefire plugin silently running 0 tests
- A third-party test library that needs a different version to work with JUnit 5
- A compile error caused by an interaction nobody anticipated

These need **judgment**: read the error, look at the code, work out the cause, write a fix. That's what the LLM is good at.

#### Why it's called "the long tail"

If you plotted all the problems in a migration by how often they occur, a few common patterns would make up most of the changes (the "head"). After them comes a long stretch of rare cases that each appear only now and then (the "tail"). Rules handle the head well. The tail is too varied to write rules for.

| | Share of changes (illustrative) | Best handled by |
|---|---|---|
| Common patterns (head) | Most of the edits | OpenRewrite: fast, free, predictable |
| Rare, repo-specific issues (tail) | Few edits, but most of the effort | LLM: flexible, judgment-based |

#### Why split them instead of letting the LLM do everything

- **Cost:** rules are free. LLM calls cost money per token, so they're spent only where needed.
- **Predictability:** rules always do the same thing. LLMs can vary between runs.
- **Reviewability:** a reviewer can trust the mechanical changes and focus on the few LLM-made ones.
- **Speed:** rules apply in seconds across the whole repo.

**Analogy:** a spell-checker fixes the obvious typos automatically (rules), and an editor handles the sentences that need rethinking (judgment). You wouldn't pay the editor to fix every typo.

**In our versions:** OpenRewrite runs first from v0, and the Fixer only repairs what it leaves broken. That's the split described here; the v1 evals show how much it saves compared with OpenRewrite alone.

### 9. What we still don't solve
- Behaviour the tests don't cover (stated in every PR)
- Cross-language migration (see [future extensions](../03-roadmap/future-extensions.md#cross-language-migration-considered-out-of-scope))
- Monorepos and changes spanning several repos (future)

Full boundaries: [scope-and-faq.md](scope-and-faq.md).

### 10. How we'll prove it
- Same repos, same checks, compared against OpenRewrite alone and other approaches: [evals and metrics](../04-quality/quality.md#evals-and-metrics)
- Worked example of a real run: [example-run.md](../02-design/example-run.md)
