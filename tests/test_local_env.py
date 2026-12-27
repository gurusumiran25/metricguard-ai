"""Tests for secure local environment bootstrap."""
from scripts.init_local_env import generate_env_content, main


def _template() -> str:
    return (
        "POSTGRES_PASSWORD=placeholder\n"
        "METRICGUARD_DATABASE_URL=postgresql://placeholder\n"
        "METRICGUARD_DB_PASSWORD=placeholder\n"
        "METRICGUARD_API_TOKEN=placeholder\n"
        "METRICGUARD_ADMIN_TOKEN=placeholder\n"
    )


def test_generated_environment_uses_independent_secrets_and_consistent_database_url():
    content = generate_env_content(_template())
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


def test_cli_refuses_to_overwrite_existing_environment(tmp_path, monkeypatch):
    import pytest

    output = tmp_path / ".env"
    output.write_text("KEEP_THIS_SECRET=unchanged\n", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["init_local_env", "--output", str(output)])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert output.read_text(encoding="utf-8") == "KEEP_THIS_SECRET=unchanged\n"


def test_cli_force_rotates_existing_environment_without_printing_secrets(tmp_path, monkeypatch, capsys):
    output = tmp_path / ".env"
    output.write_text("OLD_SECRET=old-value\n", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["init_local_env", "--output", str(output), "--force"])
    assert main() == 0
    captured = capsys.readouterr()
    content = output.read_text(encoding="utf-8")
    assert "Created" in captured.out
    assert "old-value" not in content
    assert "OLD_SECRET" not in content
    assert "POSTGRES_PASSWORD=" in content
    assert "METRICGUARD_API_TOKEN=" in content
    assert "METRICGUARD_ADMIN_TOKEN=" in content
    assert output.stat().st_size > 100

def test_repository_gitignore_excludes_local_environment_secrets():
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[1]
    ignored_entries = {
        line.strip()
        for line in (repo_root / ".gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    assert ".env" in ignored_entries

