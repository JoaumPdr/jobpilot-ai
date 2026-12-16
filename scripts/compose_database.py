"""Usa a mesma configuração PostgreSQL no Alembic e na API do pacote local."""

import os
import sys

from alembic.command import upgrade
from alembic.config import Config
from sqlalchemy.engine import URL


def main() -> None:
    command = sys.argv[1:]
    if not command:
        raise SystemExit("Informe o comando da aplicação ou migrate.")

    database_url = URL.create(
        "postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host="postgres",
        database=os.environ["POSTGRES_DB"],
    ).render_as_string(hide_password=False)

    if command == ["migrate"]:
        config = Config("alembic.ini")
        # O ConfigParser do Alembic interpreta os percentuais do escape da URL.
        config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
        upgrade(config, "head")
        return

    # A URL do Compose prevalece sobre a configuração de desenvolvimento no .env.
    os.environ["DATABASE_URL"] = database_url
    os.execvp(command[0], command)


if __name__ == "__main__":
    main()
