"""Consulta explícita de vagas externas, com resultados transitórios."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.api.dependencies import DbSession
from app.collectors.base import SourceOperation, SourceQuery
from app.collectors.http import SourceHttp
from app.collectors.remotive import RemotiveSource
from app.core.config import settings
from app.repositories.source_quotas import SourceQuotaRepository
from app.services.job_sources import (
    JobSourceService,
    RegisteredSource,
    SourceErrorResult,
    SourceResult,
)

router = APIRouter(tags=["fontes"])


class SourceSearch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sources: list[Annotated[str, StringConstraints(pattern=r"^[a-z0-9_-]{1,50}$")]] = (
        Field(min_length=1, max_length=10)
    )
    query: SourceQuery = Field(default_factory=SourceQuery)


class SourceAvailability(BaseModel):
    source: str
    label: str
    state: Literal["available", "disabled", "pending"]
    detail: str


@router.get("/sources", summary="Disponibilidade local das fontes de vagas")
def list_sources(response: Response) -> list[SourceAvailability]:
    response.headers["Cache-Control"] = "no-store"
    return [
        SourceAvailability(
            source="remotive",
            label="Remotive",
            state="available" if settings.remotive_enabled else "disabled",
            detail="Busca e exibição sem chave. Atraso de publicação de 24 h."
            if settings.remotive_enabled
            else "Para habilitar, defina REMOTIVE_ENABLED=true no .env e reinicie a API. Dispensa chave.",
        ),
        SourceAvailability(
            source="jooble",
            label="Jooble",
            state="pending",
            detail="Aguardando confirmação da Jooble para uso em instalação pessoal.",
        ),
        SourceAvailability(
            source="adzuna",
            label="Adzuna",
            state="pending",
            detail="Aguardando confirmação do plano, dos mercados e dos limites da conta.",
        ),
    ]


def get_source_service(db: DbSession) -> JobSourceService:
    registry: dict[str, RegisteredSource] = {}
    if settings.remotive_enabled:
        http = SourceHttp(
            SourceQuotaRepository(db.get_bind().engine),
            source="remotive",
            host="remotive.com",
            per_day=settings.remotive_daily_limit,
            per_minute=2,
            timeout=settings.remotive_timeout,
            retries=settings.remotive_retries,
        )
        registry["remotive"] = RegisteredSource(
            RemotiveSource(http),
            "Remotive",
            frozenset({SourceOperation.SEARCH, SourceOperation.DISPLAY}),
            publication_delay_hours=24,
        )
    return JobSourceService(registry)


@router.post(
    "/sources/search", summary="Consulta fontes habilitadas por ação do usuário"
)
def search_sources(
    request: SourceSearch,
    response: Response,
    service: Annotated[JobSourceService, Depends(get_source_service)],
) -> list[SourceResult | SourceErrorResult]:
    response.headers["Cache-Control"] = "no-store"
    return service.search_many(request.sources, request.query)
