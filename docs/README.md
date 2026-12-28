# Docs

> **Status (2026-12-27):** planning done, all v0 inputs decided; v0 build starting. Docs evolve with the code. **Folder structure locked on 2026-12-26**: add content to existing files; create a new file only for a new migration spec, version, decision, or a package that has outgrown [components.md](02-design/components.md).

## Reading order

1. [Problem and solution](00-overview/problem-and-solution.md): why migrations matter and how the agent tackles them
2. [Mental model](02-design/mental-model.md): the whole system on one page
3. [Scope and FAQ](00-overview/scope-and-faq.md): what we build and don't, hard questions
4. [Target architecture](02-design/target-architecture.md) → [agents](02-design/agents.md)
5. [v0](03-roadmap/versions/v0.md): what gets built first

## Docs map

- [`00-overview/`](00-overview/): what and why
  - [`problem-and-solution.md`](00-overview/problem-and-solution.md): why migrations matter, why they're hard, how they're done today, how the agent tackles it
  - [`overview.md`](00-overview/overview.md): one-liner, selection criteria, goals and non-goals
  - [`scope-and-faq.md`](00-overview/scope-and-faq.md): what we build and don't, answers to hard "why" questions
  - [`glossary.md`](00-overview/glossary.md): project terms
- [`01-product/`](01-product/): what the agent does
  - [`product.md`](01-product/product.md): functional capabilities (tagged by version), supported migrations
  - [`migration-specs/`](01-product/migration-specs/): one spec per migration (e.g. [`junit4-to-junit5.md`](01-product/migration-specs/junit4-to-junit5.md))
- [`02-design/`](02-design/): how it's built
  - [`mental-model.md`](02-design/mental-model.md): whole system on one page (start here)
  - [`current-architecture.md`](02-design/current-architecture.md): current v0 slice: diagrams, decisions, run steps
  - [`target-architecture.md`](02-design/target-architecture.md): v5 end state, design principles, agent topology, version overlay
  - [`agents.md`](02-design/agents.md): agent roles and contracts, agent package
  - [`components.md`](02-design/components.md): one row per code package, adapter interfaces
  - [`example-run.md`](02-design/example-run.md): worked JUnit 4 → 5 run and what results are compared against
- [`03-roadmap/`](03-roadmap/): when things get built
  - [`build-plan.md`](03-roadmap/build-plan.md): v0–v5 summary, timeline
  - [`versions/`](03-roadmap/versions/): per version: goal, task table, decisions, exit criteria (v0, v1, v2, v2.5, v3, v4, v5)
  - [`future-extensions.md`](03-roadmap/future-extensions.md): extensions, parked ideas, cross-language migration
- [`04-quality/quality.md`](04-quality/quality.md): evals and metrics, safety and guardrails, risks
- [`05-operations/`](05-operations/): running it
  - [`tech-stack.md`](05-operations/tech-stack.md): tools and why each is used
  - [`operations.md`](05-operations/operations.md): deployment, observability
- [`06-decisions/`](06-decisions/): one record per decision (from [`000-template.md`](06-decisions/000-template.md)); deferred ones in [`decision-backlog.md`](06-decisions/decision-backlog.md)
- [`project-structure.md`](project-structure.md): code folder tree, package → doc links
- [`changelog.md`](changelog.md): how the plan changed over time
