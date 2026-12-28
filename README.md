# Code Migration Agent

An AI agent that upgrades real code repositories and proves each migration with the repo's own build and tests.

Dependabot can bump a version but can't fix the code that breaks. This agent takes a repo from red CI to a green, verified change.

## How it works

- **Recipes first:** OpenRewrite applies the mechanical, rule-based changes, quickly and for free.
- **Agent for the long tail:** a Fixer agent repairs what the recipe leaves broken: it reads build errors, searches the code, edits and retries, within budgets.
- **Verified, not assumed:** a baseline build before any change; after it, all tests must pass with the same test count and nothing disabled or deleted.
- **Honest output:** a report of what changed, what's verified, what isn't, and what it cost.

A deterministic orchestrator (LangGraph) runs the workflow; LLM agents act only where judgment is needed. Builds of untrusted repos run in a Docker sandbox.

## Status

Planning complete; **v0 in progress**: JUnit 4 → 5 on Maven repos, end to end, locally. Next: evals against an OpenRewrite-only baseline (v1), then Java 8 → 21.

## Docs

- [Docs overview and reading order](docs/README.md)
- [Problem and solution](docs/00-overview/problem-and-solution.md)
- [Architecture: current](docs/02-design/current-architecture.md) · [target](docs/02-design/target-architecture.md)
- [Build plan](docs/03-roadmap/build-plan.md) · [v0 tasks](docs/03-roadmap/versions/v0.md)
- [Decisions](docs/06-decisions/)

## Development

Requires [uv](https://docs.astral.sh/uv/) (it installs the right Python, 3.12, by itself).

```bash
# Set up: build .venv exactly from uv.lock (fails if uv.lock and pyproject.toml disagree)
uv sync --locked

# API keys (optional until the LLM wrapper lands): copy the template and fill in what you use
cp .env.example .env

# Checks: lint, formatting, types, tests
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest -v
```

### Configuration

Settings live in [`config/default.yaml`](config/default.yaml). Override them, from lowest to highest priority, with a git-ignored `config/config.local.yaml`, `CMA_*` env vars (`__` for nesting), or CLI flags ([decision 011](docs/06-decisions/011-configuration.md)). API keys come only from env or `.env`.

```bash
# Print the effective settings
uv run python -c "from code_migration_agent.config import load_settings; print(load_settings().model_dump_json(indent=2))"

# One-off override via an env var
CMA_LLM__MODE=live uv run python -c "from code_migration_agent.config import load_settings; print(load_settings().llm)"
```

## Tech

Python 3.12 · uv · LangGraph · Pydantic · OpenRewrite · Docker · Maven

## License

[MIT](LICENSE)
