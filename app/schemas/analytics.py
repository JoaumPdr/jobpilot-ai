"""Contrato de leitura do funil agregado para os clientes da API."""

from pydantic import BaseModel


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
