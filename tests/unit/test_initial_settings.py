"""Valida a configuração de primeira execução com valores fictícios."""

import os
from pathlib import Path
from unittest.mock import Mock

import pytest
from sqlalchemy.engine import make_url
from sqlalchemy.exc import OperationalError

from app.core.config import Settings, load_settings
from scripts import compose_database

DATABASE = "postgresql+psycopg://usuario:senha-ficticia@localhost/jobpilot"
PRIVATE_INPUT = "entrada-ficticia-que-nao-deve-sair"


@pytest.fixture
def isolated_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    monkeypatch.chdir(tmp_path)
    for field in Settings.model_fields:
        monkeypatch.delenv(field.upper(), raising=False)
    return tmp_path / ".env"


def test_loads_dotenv_without_optional_credentials(isolated_env: Path) -> None:
    isolated_env.write_text(
        f"DATABASE_URL={DATABASE}\nLLM_PROVIDER=\nADZUNA_DAILY_LIMIT=\n",
        encoding="utf-8",
    )
    config = load_settings()
    assert config.database_url == DATABASE
    assert config.llm_selection() == ("", "")
    assert config.adzuna_daily_limit is None
    assert "senha-ficticia" not in repr(config)
    assert "senha-ficticia" not in config.model_dump_json()


@pytest.mark.parametrize(
    ("values", "variable"),
    [
        ({}, "DATABASE_URL"),
        ({"DATABASE_URL": PRIVATE_INPUT}, "DATABASE_URL"),
        ({"DATABASE_URL": f"sqlite:///{PRIVATE_INPUT}"}, "DATABASE_URL"),
        (
            {"DATABASE_URL": DATABASE, "LOG_LEVEL": PRIVATE_INPUT},
            "LOG_LEVEL",
        ),
        (
            {"DATABASE_URL": DATABASE, "LLM_PROVIDER": PRIVATE_INPUT},
            "LLM_PROVIDER",
        ),
        ({"DATABASE_URL": DATABASE, "LLM_PROVIDER": "ollama"}, "LLM_MODEL"),
        (
            {"DATABASE_URL": DATABASE, "ADZUNA_DAILY_LIMIT": PRIVATE_INPUT},
            "ADZUNA_DAILY_LIMIT",
        ),
    ],
)
def test_reports_only_configuration_names(
    isolated_env: Path, values: dict[str, str], variable: str
) -> None:
    isolated_env.write_text(
        "".join(f"{name}={value}\n" for name, value in values.items()), encoding="utf-8"
    )
    with pytest.raises(SystemExit, match=variable) as error:
        load_settings()
    assert PRIVATE_INPUT not in str(error.value)
    assert "senha-ficticia" not in str(error.value)


@pytest.mark.parametrize(
    "content", [None, b"", b" ", b"entrada-ficticia\nsegredo", b"\xff"]
)
def test_postgres_secret_must_be_readable_and_single_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: bytes | None
) -> None:
    secret = tmp_path / "postgres-secret"
    monkeypatch.setenv("POSTGRES_PASSWORD_FILE", str(secret))
    if content is not None:
        secret.write_bytes(content)
    with pytest.raises(SystemExit, match="JOBPILOT_POSTGRES_PASSWORD") as error:
        compose_database.read_postgres_password()
    assert "entrada-ficticia" not in str(error.value)
    assert str(secret) not in str(error.value)


def test_missing_postgres_secret_path(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("POSTGRES_PASSWORD_FILE", raising=False)
    with pytest.raises(SystemExit, match="JOBPILOT_POSTGRES_PASSWORD"):
        compose_database.read_postgres_password()


def test_shares_postgres_secret_between_migration_and_api(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    password = "senha-ficticia-@:/%# $"
    secret = tmp_path / "postgres-secret"
    secret.write_bytes(password.encode())
    monkeypatch.setenv("POSTGRES_PASSWORD_FILE", str(secret))
    monkeypatch.setenv("POSTGRES_USER", "local")
    monkeypatch.setenv("POSTGRES_DB", "jobpilot")
    monkeypatch.setenv("DATABASE_URL", DATABASE)
    upgrade = Mock()
    monkeypatch.setattr(compose_database, "upgrade", upgrade)
    monkeypatch.setattr(
        compose_database.sys, "argv", ["compose_database.py", "migrate"]
    )
    compose_database.main()
    config, revision = upgrade.call_args.args
    migration_url = make_url(config.get_main_option("sqlalchemy.url"))
    assert revision == "head"
    assert migration_url.password == password
    assert migration_url.host == "postgres"

    execute = Mock()
    monkeypatch.setattr(compose_database.os, "execvp", execute)
    monkeypatch.setattr(
        compose_database.sys, "argv", ["compose_database.py", "uvicorn"]
    )
    compose_database.main()

    assert make_url(os.environ["DATABASE_URL"]) == migration_url
    assert "%20" in os.environ["DATABASE_URL"]
    execute.assert_called_once_with("uvicorn", ["uvicorn"])

    upgrade.side_effect = OperationalError(None, None, RuntimeError(password))
    monkeypatch.setattr(
        compose_database.sys, "argv", ["compose_database.py", "migrate"]
    )
    with pytest.raises(SystemExit, match="JOBPILOT_POSTGRES_PASSWORD") as error:
        compose_database.main()
    assert password not in str(error.value)
