"""Usa a mesma configuração PostgreSQL no Alembic e na API do pacote local."""

import os
import sys
from pathlib import Path

from alembic.command import upgrade
from alembic.config import Config
from sqlalchemy.engine import URL
from sqlalchemy.exc import OperationalError


def read_postgres_password() -> str:
    """Lê o segredo montado pelo Compose e usa diagnóstico sem conteúdo."""
    path = os.environ.get("POSTGRES_PASSWORD_FILE")
    if not path:
        raise SystemExit("Defina JOBPILOT_POSTGRES_PASSWORD no .env.")
    try:
        password = Path(path).read_bytes().decode("utf-8")
    except (OSError, UnicodeError):
        raise SystemExit("Confira JOBPILOT_POSTGRES_PASSWORD no .env.") from None
    if not password.strip() or any(char in password for char in "\r\n\0"):
        raise SystemExit("Defina JOBPILOT_POSTGRES_PASSWORD em uma linha no .env.")
    return password


def main() -> None:
    command = sys.argv[1:]
    if not command:
        raise SystemExit("Informe o comando da aplicação ou migrate.")

    url = URL.create(
        "postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=read_postgres_password(),
        host="postgres",
        database=os.environ["POSTGRES_DB"],
    )
    # O psycopg do health check exige espaços codificados na URL.
    database_url = url.render_as_string(hide_password=False).replace(" ", "%20")

    if command == ["migrate"]:
        config = Config("alembic.ini")
        # O ConfigParser do Alembic interpreta os percentuais do escape da URL.
        config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
        try:
            upgrade(config, "head")
        except OperationalError:
            raise SystemExit(
                "Falha de conexão com o PostgreSQL. Confira JOBPILOT_POSTGRES_PASSWORD no .env."
            ) from None
        return

    # A URL do Compose prevalece sobre a configuração de desenvolvimento no .env.
    os.environ["DATABASE_URL"] = database_url
    os.execvp(command[0], command)


if __name__ == "__main__":
    main()
