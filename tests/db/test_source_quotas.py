"""A reserva é confirmada entre conexões antes de sair para a rede."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from threading import Barrier

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect, select
from sqlalchemy.orm import Session

from app.models import SourceQuota
from app.repositories.source_quotas import SourceQuotaRepository


def test_concurrent_reservations_share_the_minute_and_day(test_engine: Engine) -> None:
    source = "concorrencia-ficticia"
    barrier = Barrier(6)

    def reserve(_: int) -> bool:
        repository = SourceQuotaRepository(test_engine)
        barrier.wait(timeout=10)
        return repository.reserve(source, per_minute=2, per_day=4)

    with ThreadPoolExecutor(max_workers=6) as executor:
        assert sum(executor.map(reserve, range(6))) == 2
    repository = SourceQuotaRepository(test_engine)
    with Session(test_engine) as db, db.begin():
        row = db.scalars(select(SourceQuota).where(SourceQuota.source == source)).one()
        assert len(row.attempts) == 2
        row.attempts = [t - timedelta(minutes=2) for t in row.attempts]
    assert repository.reserve(source, per_minute=2, per_day=4)
    assert repository.reserve(source, per_minute=2, per_day=4)
    with Session(test_engine) as db, db.begin():
        row = db.scalars(select(SourceQuota).where(SourceQuota.source == source)).one()
        row.attempts = [t - timedelta(minutes=2) for t in row.attempts]
    assert not repository.reserve(source, per_minute=2, per_day=4)
    with Session(test_engine) as db, db.begin():
        row = db.scalars(select(SourceQuota).where(SourceQuota.source == source)).one()
        row.attempts = [t - timedelta(days=1) for t in row.attempts]
    assert repository.reserve(source, per_minute=2, per_day=4)


def test_retry_after_survives_new_repository_and_shorter_response(
    test_engine: Engine,
) -> None:
    source = "espera-ficticia"
    repository = SourceQuotaRepository(test_engine)
    assert repository.reserve(source, per_minute=2, per_day=4)
    until = datetime.now(UTC) + timedelta(hours=1)
    repository.defer(source, until)
    repository.defer(source, until - timedelta(minutes=50))
    assert not SourceQuotaRepository(test_engine).reserve(
        source, per_minute=2, per_day=4
    )
    with Session(test_engine) as db:
        row = db.scalars(select(SourceQuota).where(SourceQuota.source == source)).one()
        assert row.retry_after == until
        assert len(row.attempts) == 1


def test_quota_migration_round_trip(test_engine: Engine) -> None:
    config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    config.set_main_option(
        "sqlalchemy.url",
        test_engine.url.render_as_string(hide_password=False).replace("%", "%%"),
    )
    try:
        command.downgrade(config, "000000000011")
        assert not inspect(test_engine).has_table("source_quotas")
        assert inspect(test_engine).has_table("jobs")
    finally:
        command.upgrade(config, "head")
    assert {
        column["name"] for column in inspect(test_engine).get_columns("source_quotas")
    } == {"id", "source", "attempts", "retry_after"}


def test_calendar_day_quota_resets_at_utc_midnight(test_engine: Engine) -> None:
    source = "janela-utc-ficticia"
    repository = SourceQuotaRepository(test_engine)

    def reserve() -> bool:
        return repository.reserve(
            source, per_day=100, per_minute=None, reset_at_midnight=True
        )

    assert reserve()
    with Session(test_engine) as db, db.begin():
        row = db.scalars(select(SourceQuota).where(SourceQuota.source == source)).one()
        midnight = (
            row.attempts[0]
            .astimezone(UTC)
            .replace(hour=0, minute=0, second=0, microsecond=0)
        )
        row.attempts = [midnight - timedelta(microseconds=1)] + [midnight] * 99
    assert reserve()
    assert not reserve()
