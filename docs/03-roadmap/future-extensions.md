# Future extensions

> Moved into the roadmap: PR review → **Reviewer agent (v3)**; second ecosystem → **v2.5 (Python)**; error → fix library and PR confidence score → **v3**.

- **Recipe-author agent:** learns rule-based recipes from examples or internal guides (extension in [target architecture](../02-design/target-architecture.md))
- **Test-writer agent:** writes tests for uncovered code before migrating (extension in target architecture)
- **Fine-tuning a small model** on successful repair trajectories
- **Self-hosting a small open model with vLLM** to cover inference topics in practice
- **GitHub App** so maintainers can trigger migrations on their repos (also part of v5)

## Parked ideas (revisit after v1 eval numbers)

**Differentiators**
- Add tests before migrating (→ Test-writer agent extension)
- Before/after behaviour comparison on the same inputs
- Recipe generation for internal frameworks (→ Recipe-author agent extension)
- Multi-repo campaigns: waves, progress dashboard, auto-retry
- Reviewer-friendly split PRs (confidence score and fix library now in v3)
- Bring-your-own-model, self-hosted

**Commercial angle (not the current goal)**
- Generic migration tool: hard (AWS Transform, Copilot, Moderne, engineers with coding agents)
- Possible wedges: platform teams with internal frameworks; regulated/self-hosted buyers (e.g. banks and insurers); IT services firms; "keep green" dependency-fix service
- Rough scale: pilot-ready 4–6 months with 1–2 engineers; sellable product 12–18 months with 4–6 engineers

## Cross-language migration (considered, out of scope)

Java → Python, C → Rust, COBOL → Java. Decision: **keep the current same-language scope.**

| | Same-language upgrades (current) | Cross-language migration |
|---|---|---|
| **Pros** | **Hard ground truth:** the repo's own build and tests prove each result. This is the project's core strength.<br><br>**Achievable:** v0 in weeks, the full system in months.<br><br>**Real demand:** every company has upgrade backlogs, and big players have published the same pattern.<br><br>**Clear story for interviews:** verified, measured, honest about what isn't covered. | **Eye-catching, and a hot research and industry topic:** C → Rust for memory safety, COBOL → Java for legacy systems.<br><br>**Fewer good tools exist,** so there's more room to stand out. |
| **Cons** | **Not novel as an idea:** AWS Transform and Copilot exist, so the differentiation has to come from rigour.<br><br>**Less eye-catching** than "translate a whole codebase." | **Verification gets weak:** tests have to be translated too, so success becomes "behaviour seems equivalent", not "proven by the build".<br><br>**Several times the work:** test translation, behaviour comparison, two toolchains, dependency mapping. It would delay v0 considerably.<br><br>**Lower success rates:** results would mostly be partial, which is harder to present honestly.<br><br>**A different problem:** much of what was planned (anti-gaming checks, recipes, baseline comparison) stops applying. |

### Verdict
Keep the current scope. The edge is that "it's proven, not just generated", and cross-language work gives that up for wow factor.

**Future project idea:** a separate project with its own objective (behaviour-equivalence verification, test translation, two-ecosystem adapters), reusing this core. Only after the current project is complete and established.
