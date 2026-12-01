"""Calcula as taxas do funil com a mesma base de candidaturas enviadas."""

from uuid import UUID

from app.core.errors import NotFoundError
from app.repositories.analytics import AnalyticsRepository
from app.repositories.profile import CandidateRepository
from app.schemas.analytics import AnalyticsFunnel, FunnelRates


class AnalyticsService:
    """Consulta os indicadores do candidato e aplica as fórmulas do funil."""

    def __init__(self, analytics: AnalyticsRepository, candidates: CandidateRepository):
        self._analytics = analytics
        self._candidates = candidates

    def get_funnel(self, candidate_id: UUID) -> AnalyticsFunnel:
        """Retorna o funil acumulado ou levanta NotFoundError para perfil ausente."""
        if not self._candidates.exists(candidate_id):
            raise NotFoundError("Candidato não encontrado.")

        counts = self._analytics.count_funnel(candidate_id)
        applied = counts.applied
        return AnalyticsFunnel(
            counts=counts,
            rates=FunnelRates(
                response=counts.responded / applied if applied else None,
                interview=counts.interviewed / applied if applied else None,
                offer=counts.offered / applied if applied else None,
            ),
        )
