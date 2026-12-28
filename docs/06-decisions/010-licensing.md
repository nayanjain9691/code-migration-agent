# 010: Licensing

- **Status:** accepted
- **Date:** 2026-12-26

## Context
Two separate questions: the licence for our own repo, and the licences of the repos we migrate, evaluate on and publish results about.

## 1. Our repo

- **No licence** means "all rights reserved" by default, even on public GitHub: others can view the code but legally can't reuse it.
- **MIT:** anyone can use it with attribution; no warranty. The simplest and most common choice for portfolio projects.
- **Apache 2.0:** like MIT, plus an explicit patent grant; common for company-backed projects.

**Decision:** MIT, added as a `LICENSE` file at project setup.

## 2. Repos we migrate and evaluate on

| Action | What to check |
|---|---|
| **Forking and changing code** | Fine for essentially any open-source licence (MIT, Apache, BSD, GPL) |
| **Publishing a migrated fork** | Keep the original `LICENSE` file and copyright notices. For GPL repos, changes stay GPL too, which is fine for a public fork |
| **Repos with no licence** | **Avoid.** All rights reserved: technically can't modify or republish them |
| **Upstream PRs (v5)** | Some projects require a CLA (contributor licence agreement) or a DCO sign-off (`git commit -s`). Check `CONTRIBUTING.md` first |
| **MigrationBench** | Check its own licence and the licences of the repos it lists before publishing results that use them |
| **Publishing eval results** | Generally fine to report numbers (e.g. "succeeded on 18 of 20 repos"). Name the repos and link to them rather than copying their code |

**Decision:** only select repos with an OSI-approved licence (MIT, Apache, BSD, GPL); skip unlicensed repos.

## Consequences
- v0 setup adds a `LICENSE` file
- Repo selection in v0 and v1 includes a licence filter
- v5 upstream PR policy checks CLA and DCO requirements
