"""Configuration loading (decision 011).

Precedence, lowest to highest:
    defaults in code < config/default.yaml < config/config.local.yaml
    < CMA_* env vars < CLI overrides

Secrets (API keys) are never read from YAML; they come from env or .env via `Secrets`.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import Field, NonNegativeFloat, PositiveInt, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from code_migration_agent.base import StrictModel

DEFAULT_CONFIG_DIR = Path("config")
DEFAULT_FILE = "default.yaml"
LOCAL_FILE = "config.local.yaml"
ENV_PREFIX = "CMA_"
ENV_NESTING = "__"


class LLMSettings(StrictModel):
    provider: Literal["gemini", "groq", "deepseek", "anthropic"] = "gemini"
    model: str = "gemini-flash-latest"
    mode: Literal["replay", "record", "live"] = "replay"


class RunBudget(StrictModel):
    attempts: PositiveInt = 5
    minutes: PositiveInt = 15
    tokens: PositiveInt = 300_000
    cost_usd: NonNegativeFloat = 1.0


class NoProgressRule(StrictModel):
    same_error_repeats: PositiveInt = 2
    attempts_without_fewer_failures: PositiveInt = 2


class Budgets(StrictModel):
    per_run: RunBudget = Field(default_factory=RunBudget)
    no_progress: NoProgressRule = Field(default_factory=NoProgressRule)
    monthly_cap_usd: NonNegativeFloat = 10.0


class PathSettings(StrictModel):
    runs_dir: Path = Path("runs")
    recordings_dir: Path = Path("runs/recordings")


class Settings(StrictModel):
    llm: LLMSettings = Field(default_factory=LLMSettings)
    budgets: Budgets = Field(default_factory=Budgets)
    paths: PathSettings = Field(default_factory=PathSettings)


class Secrets(BaseSettings):
    """API keys from env or .env only. SecretStr hides values in logs and repr."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: SecretStr | None = None
    groq_api_key: SecretStr | None = None
    deepseek_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None


class ConfigError(Exception):
    """Invalid configuration; the message lists every problem found."""


def _read_yaml(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text())
    except yaml.YAMLError as exc:
        raise ConfigError(f"{path}: not valid YAML: {exc}") from exc
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ConfigError(f"{path}: top level must be a mapping, got {type(data).__name__}")
    return data


def _deep_merge(base: dict[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _env_overrides(environ: Mapping[str, str]) -> dict[str, Any]:
    """CMA_LLM__MODE=live -> {"llm": {"mode": "live"}}; values are parsed as YAML scalars."""
    result: dict[str, Any] = {}
    for name, raw in sorted(environ.items()):
        if not name.startswith(ENV_PREFIX):
            continue
        keys = name[len(ENV_PREFIX) :].lower().split(ENV_NESTING)
        node = result
        for depth, key in enumerate(keys[:-1]):
            child = node.setdefault(key, {})
            if not isinstance(child, dict):
                raise ConfigError(_env_conflict(name, keys[: depth + 1]))
            node = child
        if isinstance(node.get(keys[-1]), dict):
            raise ConfigError(_env_conflict(name, keys))
        node[keys[-1]] = yaml.safe_load(raw) if raw else raw
    return result


def _env_conflict(name: str, keys: list[str]) -> str:
    where = ".".join(keys)
    return (
        f"Conflicting env vars: {name} and another CMA_ variable both set '{where}', "
        "one as a value and one as a section"
    )


def _format_errors(exc: ValidationError) -> str:
    lines = [f"Invalid configuration ({exc.error_count()} problem(s)):"]
    for err in exc.errors():
        where = ".".join(str(part) for part in err["loc"]) or "<root>"
        lines.append(f"  - {where}: {err['msg']}")
    return "\n".join(lines)


def load_settings(
    config_dir: Path = DEFAULT_CONFIG_DIR,
    cli_overrides: Mapping[str, Any] | None = None,
    environ: Mapping[str, str] | None = None,
) -> Settings:
    """Load settings from all sources in precedence order.

    Raises ConfigError listing every problem, so a bad config fails before a run starts.
    """
    merged: dict[str, Any] = {}
    for filename in (DEFAULT_FILE, LOCAL_FILE):
        path = config_dir / filename
        if path.exists():
            merged = _deep_merge(merged, _read_yaml(path))
    merged = _deep_merge(merged, _env_overrides(os.environ if environ is None else environ))
    if cli_overrides:
        merged = _deep_merge(merged, cli_overrides)
    try:
        return Settings.model_validate(merged)
    except ValidationError as exc:
        raise ConfigError(_format_errors(exc)) from exc
