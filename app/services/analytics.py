"""Calcula as taxas de candidaturas nos indicadores do painel."""

from uuid import UUID

from app.core.errors import NotFoundError
from app.repositories.analytics import AnalyticsRepository, PerformanceDimension
from app.repositories.profile import CandidateRepository
from app.schemas.analytics import (
    AnalyticsDashboard,
    AnalyticsFunnel,
    AnalyticsPerformance,
    AnalyticsPeriod,
    FunnelCounts,
    FunnelRates,
    PerformanceGroup,
)


def _rates(counts: FunnelCounts) -> FunnelRates:
    applied = counts.applied
    return FunnelRates(
        response=counts.responded / applied if applied else None,
        interview=counts.interviewed / applied if applied else None,
        offer=counts.offered / applied if applied else None,
    )


class AnalyticsService:
    """Consulta os indicadores do candidato e aplica as fórmulas do funil."""

    def __init__(self, analytics: AnalyticsRepository, candidates: CandidateRepository):
        self._analytics = analytics
        self._candidates = candidates

    def _require_candidate(self, candidate_id: UUID) -> None:
        if not self._candidates.exists(candidate_id):
            raise NotFoundError("Candidato não encontrado.")

    def get_funnel(self, candidate_id: UUID) -> AnalyticsFunnel:
        """Retorna o funil acumulado ou levanta NotFoundError para perfil ausente."""
        self._require_candidate(candidate_id)
        counts = self._analytics.count_funnel(candidate_id)
        return AnalyticsFunnel(counts=counts, rates=_rates(counts))

    def _performance(
        self,
        candidate_id: UUID,
        period: AnalyticsPeriod,
        dimension: PerformanceDimension,
    ) -> list[PerformanceGroup]:
        return [
            PerformanceGroup(group=group, counts=counts, rates=_rates(counts))
            for group, counts in self._analytics.count_performance(
                candidate_id, period, dimension
            )
        ]

    def get_dashboard(
        self, candidate_id: UUID, period: AnalyticsPeriod
    ) -> AnalyticsDashboard:
        """Retorna as métricas do período ou levanta NotFoundError para perfil ausente."""
        self._require_candidate(candidate_id)
        counts = self._analytics.count_funnel(candidate_id, period)
        return AnalyticsDashboard(
            funnel=AnalyticsFunnel(counts=counts, rates=_rates(counts)),
            skill_demand=self._analytics.count_skill_demand(period),
            performance=AnalyticsPerformance(
                by_source=self._performance(candidate_id, period, "source"),
                by_role=self._performance(candidate_id, period, "role"),
                by_skill=self._performance(candidate_id, period, "skill"),
            ),
        )
