"""Smoke test: the package imports, so the environment and layout are wired correctly."""

import code_migration_agent


def test_package_imports() -> None:
    assert code_migration_agent.__name__ == "code_migration_agent"
