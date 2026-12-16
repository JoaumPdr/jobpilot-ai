"""Consulta explícita de vagas externas, com resultados transitórios."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.api.dependencies import DbSession, JobImportServiceDep
from app.collectors import adzuna, jooble
from app.collectors.base import SourceQuery, SourceVacancy
from app.collectors.http import SourceHttp
from app.collectors.remotive import RemotiveSource
from app.core.config import settings
from app.core.source_policy import OPERATIONS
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
    state: Literal[
        "available", "disabled", "pending", "missing_credentials", "invalid_config"
    ]
    detail: str


def _jooble_status() -> SourceAvailability:
    country = settings.jooble_country.strip().upper()
    key = (
        settings.jooble_api_key.get_secret_value().strip()
        if settings.jooble_api_key
        else ""
    )
    if not settings.jooble_enabled:
        state, detail = (
            "disabled",
            "Habilite JOOBLE_ENABLED para usar sua chave regional.",
        )
    elif not key:
        state, detail = "missing_credentials", "Configure sua JOOBLE_API_KEY."
    elif country not in jooble.REGIONAL_HOSTS or key in {".", ".."}:
        state, detail = (
            "invalid_config",
            "Confira a chave e o mercado regional da Jooble.",
        )
    else:
        state, detail = "available", f"Mercado {country}. Busca e salvamento seletivo."
    return SourceAvailability(
        source="jooble", label="Jooble", state=state, detail=detail
    )


def _adzuna_status() -> SourceAvailability:
    if not settings.adzuna_enabled:
        state, detail = "disabled", "Habilite ADZUNA_ENABLED para configurar sua conta."
    elif not all(
        value and value.get_secret_value().strip()
        for value in (settings.adzuna_app_id, settings.adzuna_app_key)
    ):
        state, detail = (
            "missing_credentials",
            "Configure ADZUNA_APP_ID e ADZUNA_APP_KEY.",
        )
    elif (
        settings.adzuna_country.strip().lower() not in adzuna.REGIONAL_DOMAINS
        or settings.adzuna_minute_limit is None
        or settings.adzuna_daily_limit is None
    ):
        state, detail = "invalid_config", "Confira o mercado e os limites da sua conta."
    elif not settings.adzuna_access_confirmed:
        state, detail = (
            "pending",
            "Confirme que o plano permite busca e exibição neste mercado.",
        )
    else:
        state, detail = (
            "available",
            "Busca e exibição transitórias no mercado configurado.",
        )
    return SourceAvailability(
        source="adzuna", label="Adzuna", state=state, detail=detail
    )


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
        _jooble_status(),
        _adzuna_status(),
    ]


def get_source_service(db: DbSession) -> JobSourceService:
    registry: dict[str, RegisteredSource] = {}
    quota = SourceQuotaRepository(db.get_bind().engine)
    if settings.remotive_enabled:
        http = SourceHttp(
            quota,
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
            OPERATIONS["remotive"],
            publication_delay_hours=24,
            attribution_url="https://remotive.com/",
            search_fields=frozenset({"search", "category", "company_name", "limit"}),
        )
    jooble_status = _jooble_status()
    if jooble_status.state == "available" and settings.jooble_api_key is not None:
        country = settings.jooble_country.strip().upper()
        registry["jooble"] = RegisteredSource(
            jooble.JoobleSource(quota, key=settings.jooble_api_key, country=country),
            "Jooble",
            OPERATIONS["jooble"],
            attribution_url=f"https://{jooble.REGIONAL_HOSTS[country]}/",
            search_fields=frozenset({"search", "location", "limit", "page"}),
            signing_key=settings.jooble_api_key.get_secret_value().strip().encode(),
        )
    adzuna_status = _adzuna_status()
    if adzuna_status.state == "available":
        domain = adzuna.REGIONAL_DOMAINS[settings.adzuna_country.strip().lower()]
        registry["adzuna"] = RegisteredSource(
            adzuna.AdzunaSource(quota, settings),
            "Adzuna",
            OPERATIONS["adzuna"],
            attribution_url=f"https://www.{domain}/",
            search_fields=frozenset(
                {"search", "location", "category", "limit", "page"}
            ),
        )
    return JobSourceService(
        registry,
        {
            source.source: (source.state, source.detail)
            for source in (jooble_status, adzuna_status)
        },
    )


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


class SourceSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_-]{1,50}$")]
    item: SourceVacancy
    token: Annotated[str, StringConstraints(pattern=r"^[0-9]{1,12}\.[0-9a-f]{64}$")]


class SourceSaveResult(BaseModel):
    inserted: int
    duplicates: int
    rejected: int


@router.post("/sources/save", summary="Salva uma vaga escolhida nos resultados")
def save_source_job(
    request: SourceSelection,
    response: Response,
    importer: JobImportServiceDep,
    service: Annotated[JobSourceService, Depends(get_source_service)],
) -> SourceSaveResult:
    response.headers["Cache-Control"] = "no-store"
    batch = service.save_selected(request.source, request.item, request.token, importer)
    return SourceSaveResult(
        inserted=batch.inserted, duplicates=batch.duplicates, rejected=batch.rejected
    )
