"""Rota de leitura dos indicadores de candidaturas."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.api.dependencies import AnalyticsServiceDep
from app.schemas.analytics import (
    AnalyticsDashboard,
    AnalyticsDashboardQuery,
    AnalyticsFunnel,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/funnel")
def get_funnel(candidate_id: UUID, service: AnalyticsServiceDep) -> AnalyticsFunnel:
    """Retorna as contagens e as taxas acumuladas do candidato informado."""
    return service.get_funnel(candidate_id)


@router.get("/dashboard")
def get_dashboard(
    query: Annotated[AnalyticsDashboardQuery, Query()], service: AnalyticsServiceDep
) -> AnalyticsDashboard:
    """Retorna o funil, a demanda e o desempenho no período informado."""
    return service.get_dashboard(query.candidate_id, query)
