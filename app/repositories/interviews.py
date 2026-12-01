"""Persistência de entrevistas no escopo de uma candidatura."""

from uuid import UUID

from sqlalchemy import select

from app.models.interview import Interview
from app.repositories.base import BaseRepository


class InterviewRepository(BaseRepository):
    """Consultas e alterações das entrevistas."""

    def list_by_application(self, application_id: UUID) -> list[Interview]:
        """Lista por horário crescente e usa o identificador para desempate."""
        stmt = (
            select(Interview)
            .where(Interview.application_id == application_id)
            .order_by(Interview.scheduled_at, Interview.id)
        )
        return list(self._db.scalars(stmt))

    def get(self, application_id: UUID, interview_id: UUID) -> Interview | None:
        """Busca pelo par candidatura e entrevista."""
        return self._db.scalar(
            select(Interview).where(
                Interview.application_id == application_id, Interview.id == interview_id
            )
        )

    def add(self, interview: Interview) -> None:
        """Inclui uma entrevista na transação."""
        self._db.add(interview)

    def delete(self, interview: Interview) -> None:
        """Remove uma entrevista na transação."""
        self._db.delete(interview)
