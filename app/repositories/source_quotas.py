"""Reserva de quota compartilhada pelos processos que usam o mesmo PostgreSQL."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import Engine, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import SourceQuota


class SourceQuotaRepository:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def reserve(
        self,
        source: str,
        *,
        per_minute: int | None,
        per_day: int,
        reset_at_midnight: bool = False,
    ) -> bool:
        """Confirma uma tentativa antes do HTTP, em transação própria e curta."""
        with Session(self._engine) as db, db.begin():
            db.execute(
                insert(SourceQuota)
                .values(source=source, attempts=[])
                .on_conflict_do_nothing(index_elements=[SourceQuota.source])
            )
            quota = db.scalars(
                select(SourceQuota)
                .where(SourceQuota.source == source)
                .with_for_update()
            ).one()
            # A hora do banco depois de obter o lock inclui a espera de concorrentes.
            now: datetime = db.execute(select(func.clock_timestamp())).scalar_one()
            if reset_at_midnight:
                midnight = now.astimezone(UTC).replace(
                    hour=0, minute=0, second=0, microsecond=0
                )
                recent = [t for t in quota.attempts if t >= midnight]
            else:
                recent = [t for t in quota.attempts if t > now - timedelta(days=1)]
            if quota.retry_after and quota.retry_after > now:
                return False
            if len(recent) >= per_day or (
                per_minute is not None
                and sum(t > now - timedelta(minutes=1) for t in recent) >= per_minute
            ):
                return False
            quota.attempts = [*recent, now]
            quota.retry_after = None
            return True

    def defer(self, source: str, until: datetime) -> None:
        """Uma resposta atrasada de outra requisição só pode prolongar a espera."""
        with Session(self._engine) as db, db.begin():
            quota = db.scalars(
                select(SourceQuota)
                .where(SourceQuota.source == source)
                .with_for_update()
            ).one()
            if quota.retry_after is None or quota.retry_after < until:
                quota.retry_after = until
