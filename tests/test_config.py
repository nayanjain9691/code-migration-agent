from pathlib import Path

import pytest

from code_migration_agent.config import ConfigError, Secrets, Settings, load_settings

REPO_CONFIG = Path(__file__).resolve().parents[1] / "config"


def write(path: Path, text: str) -> Path:
    path.write_text(text)
    return path


def test_repo_default_yaml_loads_and_matches_decisions() -> None:
    settings = load_settings(REPO_CONFIG, environ={})
    assert settings.llm.provider == "gemini"
    assert settings.llm.mode == "replay"
    assert settings.budgets.per_run.attempts == 5
    assert settings.budgets.per_run.tokens == 300_000
    assert settings.budgets.monthly_cap_usd == 10


def test_default_yaml_agrees_with_code_defaults() -> None:
    from_file = load_settings(REPO_CONFIG, environ={})
    assert from_file == Settings()


def test_no_files_gives_code_defaults(tmp_path: Path) -> None:
    assert load_settings(tmp_path, environ={}) == Settings()


def test_local_file_overrides_only_what_it_sets(tmp_path: Path) -> None:
    write(tmp_path / "default.yaml", "llm: {provider: gemini, model: m1, mode: replay}\n")
    write(tmp_path / "config.local.yaml", "llm: {mode: live}\n")
    settings = load_settings(tmp_path, environ={})
    assert settings.llm.mode == "live"
    assert settings.llm.model == "m1"


def test_env_overrides_files_and_is_typed(tmp_path: Path) -> None:
    write(tmp_path / "default.yaml", "budgets: {per_run: {attempts: 5}}\n")
    env = {"CMA_BUDGETS__PER_RUN__ATTEMPTS": "3", "CMA_LLM__MODE": "record", "HOME": "/x"}
    settings = load_settings(tmp_path, environ=env)
    assert settings.budgets.per_run.attempts == 3
    assert settings.llm.mode == "record"


def test_cli_overrides_win_over_env(tmp_path: Path) -> None:
    settings = load_settings(
        tmp_path, cli_overrides={"llm": {"mode": "live"}}, environ={"CMA_LLM__MODE": "record"}
    )
    assert settings.llm.mode == "live"


def test_typo_in_field_name_fails(tmp_path: Path) -> None:
    write(tmp_path / "default.yaml", "budgets: {per_run: {attemps: 3}}\n")
    with pytest.raises(ConfigError, match=r"budgets\.per_run\.attemps"):
        load_settings(tmp_path, environ={})


def test_every_problem_is_reported(tmp_path: Path) -> None:
    write(tmp_path / "default.yaml", "llm: {mode: sometimes}\nbudgets: {per_run: {attempts: 0}}\n")
    with pytest.raises(ConfigError) as info:
        load_settings(tmp_path, environ={})
    message = str(info.value)
    assert "2 problem(s)" in message
    assert "llm.mode" in message
    assert "budgets.per_run.attempts" in message


def test_unknown_env_setting_fails(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match=r"llm\.modle"):
        load_settings(tmp_path, environ={"CMA_LLM__MODLE": "live"})


def test_non_mapping_yaml_fails(tmp_path: Path) -> None:
    write(tmp_path / "default.yaml", "- just\n- a list\n")
    with pytest.raises(ConfigError, match="top level must be a mapping"):
        load_settings(tmp_path, environ={})


def test_secrets_come_from_env_and_stay_hidden(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "super-secret-value")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    secrets = Secrets(_env_file=None)
    assert secrets.gemini_api_key is not None
    assert secrets.gemini_api_key.get_secret_value() == "super-secret-value"
    assert "super-secret-value" not in repr(secrets)
    assert secrets.groq_api_key is None


def test_conflicting_env_vars_fail_clearly(tmp_path: Path) -> None:
    env = {"CMA_LLM": "x", "CMA_LLM__MODE": "live"}
    with pytest.raises(ConfigError, match="Conflicting env vars"):
        load_settings(tmp_path, environ=env)


def test_invalid_yaml_syntax_fails(tmp_path: Path) -> None:
    write(tmp_path / "default.yaml", "llm: {mode: live\n")
    with pytest.raises(ConfigError, match="not valid YAML"):
        load_settings(tmp_path, environ={})


def test_yaml_boolean_quirk_in_env_is_caught(tmp_path: Path) -> None:
    # YAML 1.1 reads "yes" as True; validation must still reject it for a string field.
    with pytest.raises(ConfigError, match=r"llm\.model"):
        load_settings(tmp_path, environ={"CMA_LLM__MODEL": "yes"})


def test_secrets_read_from_env_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    env_file = write(tmp_path / ".env", "GEMINI_API_KEY=from-file\n")
    secrets = Secrets(_env_file=env_file)
    assert secrets.gemini_api_key is not None
    assert secrets.gemini_api_key.get_secret_value() == "from-file"
