"""Tests for secure local environment bootstrap."""
from scripts.init_local_env import generate_env_content


def test_generated_environment_uses_independent_secrets_and_consistent_database_url():
    content = generate_env_content(
        "POSTGRES_PASSWORD=placeholder\n"
        "METRICGUARD_DATABASE_URL=postgresql://placeholder\n"
        "METRICGUARD_DB_PASSWORD=placeholder\n"
        "METRICGUARD_API_TOKEN=placeholder\n"
        "METRICGUARD_ADMIN_TOKEN=placeholder\n"
    )
    values = dict(line.split("=", 1) for line in content.splitlines())
    password = values["POSTGRES_PASSWORD"]
    assert len(password) == 64
    assert values["METRICGUARD_DB_PASSWORD"] == password
    assert values["METRICGUARD_DATABASE_URL"] == (
        f"postgresql://metricguard:{password}@localhost:5432/metricguard"
    )
    assert values["METRICGUARD_API_TOKEN"] != values["METRICGUARD_ADMIN_TOKEN"]
    assert password not in (values["METRICGUARD_API_TOKEN"], values["METRICGUARD_ADMIN_TOKEN"])
    assert len(values["METRICGUARD_API_TOKEN"]) >= 60
    assert len(values["METRICGUARD_ADMIN_TOKEN"]) >= 60


def test_environment_generation_rejects_incomplete_template():
    import pytest

    with pytest.raises(ValueError, match="missing required keys"):
        generate_env_content("POSTGRES_PASSWORD=placeholder\n")
