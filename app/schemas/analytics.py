"""Contrato de leitura do funil agregado para os clientes da API."""

from datetime import date
from typing import Self
from uuid import UUID

from pydantic import BaseModel, model_validator


class AnalyticsPeriod(BaseModel):
    """Limites opcionais em dias UTC, ambos inclusivos."""

    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_order(self) -> Self:
        """Recusa períodos cujo início é posterior ao fim."""
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("A data inicial deve ser anterior ou igual à data final.")
        return self


class AnalyticsDashboardQuery(AnalyticsPeriod):
    """Seleciona o candidato analisado e o período do painel."""

    candidate_id: UUID


class FunnelCounts(BaseModel):
    """Contagens de candidaturas distintas que atingiram cada marco."""

    saved: int
    planned: int
    applied: int
    responded: int
    interviewed: int
    offered: int


class FunnelRates(BaseModel):
    """Proporções entre zero e um, com nulo quando não há envios."""

    response: float | None
    interview: float | None
    offer: float | None


class AnalyticsFunnel(BaseModel):
    """Resumo acumulado do funil de candidaturas de um candidato."""

    counts: FunnelCounts
    rates: FunnelRates


class SkillDemand(BaseModel):
    """Quantidade de vagas distintas que pedem uma competência."""

    skill: str
    jobs: int


class PerformanceGroup(AnalyticsFunnel):
    """Contagens e taxas de candidaturas em um grupo de desempenho."""

    group: str


class AnalyticsPerformance(BaseModel):
    """Desempenho das candidaturas pelas três dimensões do painel."""

    by_source: list[PerformanceGroup]
    by_role: list[PerformanceGroup]
    by_skill: list[PerformanceGroup]


class AnalyticsDashboard(BaseModel):
    """Funil, demanda e desempenho calculados para um mesmo período."""

    funnel: AnalyticsFunnel
    skill_demand: list[SkillDemand]
    performance: AnalyticsPerformance
