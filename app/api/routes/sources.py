"""Consulta explícita de vagas externas, com resultados transitórios."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.api.dependencies import DbSession
from app.collectors import jooble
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


def get_source_service(db: DbSession) -> JobSourceService:
    registry: dict[str, RegisteredSource] = {}
    if settings.jooble_enabled:
        registry["jooble"] = RegisteredSource(
            jooble.JoobleSource(
                SourceQuotaRepository(db.get_bind().engine),
                key=settings.jooble_api_key,
                country=settings.jooble_country,
            ),
            "Jooble",
            jooble.LOCAL_OPERATIONS,
        )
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
