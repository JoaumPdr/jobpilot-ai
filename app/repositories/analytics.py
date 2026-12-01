"""Agregação do histórico de candidaturas no PostgreSQL para o funil."""

from uuid import UUID

from sqlalchemy import distinct, func, select

from app.models.application import (
    Application,
    ApplicationStatus,
    ApplicationStatusHistory,
)
from app.repositories.base import BaseRepository
from app.schemas.analytics import FunnelCounts


class AnalyticsRepository(BaseRepository):
    """Consultas de leitura para os indicadores de candidaturas."""

    def count_funnel(self, candidate_id: UUID) -> FunnelCounts:
        """Conta candidaturas distintas de um candidato em cada marco.

        O histórico preserva marcos após mudanças de status. Uma candidatura
        que chegou a entrevista e oferta soma apenas uma resposta.
        """
        milestone = ApplicationStatusHistory.to_status
        sent = Application.applied_at.is_not(None)
        count = func.count(distinct(Application.id))
        stmt = (
            select(
                count.label("saved"),
                count.filter(milestone == ApplicationStatus.PLANEJADA).label("planned"),
                count.filter(sent).label("applied"),
                count.filter(
                    sent,
                    milestone.in_(
                        (
                            ApplicationStatus.ENTREVISTA,
                            ApplicationStatus.OFERTA,
                            ApplicationStatus.REJEITADA,
                        )
                    ),
                ).label("responded"),
                count.filter(sent, milestone == ApplicationStatus.ENTREVISTA).label(
                    "interviewed"
                ),
                count.filter(sent, milestone == ApplicationStatus.OFERTA).label(
                    "offered"
                ),
            )
            .select_from(Application)
            .outerjoin(ApplicationStatusHistory)
            .where(Application.candidate_id == candidate_id)
        )
        return FunnelCounts.model_validate(self._db.execute(stmt).mappings().one())
