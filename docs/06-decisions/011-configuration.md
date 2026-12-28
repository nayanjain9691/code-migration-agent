# 011: Configuration

- **Status:** accepted
- **Date:** 2026-12-28
- **Backlog items:** backlog-v0-04

## Context
The agent needs settings for:

- the LLM provider, model and mode (replay / record / live)
- budgets (5 attempts · 15 min · …, plus per-spec overrides)
- the monthly cap
- paths (`runs/`, recordings)
- API keys

Decision 008 already sketches budgets as YAML. The question is where settings live, how overrides work, and how secrets stay separate.

## Options

| Option | How it works | Pros | Cons |
|---|---|---|---|
| **A. Env vars only** | Every setting is an env var (e.g. `CMA_LLM_MODEL`), read with pydantic-settings | Simplest; standard for hosted services | Awkward for nested settings (budgets, per-spec overrides); hard to read and review |
| **B. YAML file + env for secrets** | A committed `config/default.yaml` holds all settings. An optional `config.local.yaml` (git-ignored) holds your overrides. Secrets come only from env or `.env`. CLI flags override for one run (e.g. `--llm-mode live`). Loaded into strict Pydantic models | Readable and reviewable; nested settings are natural; matches decision 008's YAML; secrets never in files you commit; one clear order of precedence | One more small loader; two places to look (file and env) |
| **C. TOML in `pyproject.toml`** | Settings under `[tool.cma]` | No extra file | Mixes packaging with runtime config; awkward when the agent later runs as a service |

## Trade-off
Simplicity (A) vs readable, nested config with clean secret handling (B).

## Recommendation
B.

- **Precedence:** defaults in code < `config/default.yaml` < `config.local.yaml` < env vars < CLI flags.
- **Secrets:** only via env or `.env`, loaded with **pydantic-settings** as `SecretStr`, so keys never show in logs or `repr`.
- **Validation:** all settings validated by the same strict base model as the specs (`extra="forbid"`), so a typo in config also fails fast.

## Decision
**B: YAML file + env for secrets.**

## Consequences
- `config/default.yaml` is committed; `config/config.local.yaml` is git-ignored
- Env overrides use the `CMA_` prefix with `__` for nesting (e.g. `CMA_LLM__MODE=live`)
- Secrets come only from env or `.env` via pydantic-settings, as `SecretStr`
- Settings share the strict base model with migration specs; every validation error is shown before a run starts
- The config loader is built in v0 task #2
