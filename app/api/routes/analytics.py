"""Rota de leitura dos indicadores de candidaturas."""

from uuid import UUID

from fastapi import APIRouter

from app.api.dependencies import AnalyticsServiceDep
from app.schemas.analytics import AnalyticsFunnel

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/funnel")
def get_funnel(candidate_id: UUID, service: AnalyticsServiceDep) -> AnalyticsFunnel:
    """Retorna as contagens e as taxas acumuladas do candidato informado."""
    return service.get_funnel(candidate_id)
