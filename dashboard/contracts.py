"""Campos das respostas HTTP usados nas páginas do painel."""

from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import AnyHttpUrl, AwareDatetime, BaseModel, ConfigDict, Field


class Page[T](BaseModel):
    """Uma página de resultados na ordenação definida pela API."""

    items: list[T]
    limit: int
    offset: int
    has_more: bool


class JobLabel(BaseModel):
    """Identificação legível de uma vaga."""

    title: str
    company: str


class Job(JobLabel):
    id: UUID | None = None
    source: str = ""
    is_external: bool = False
    description: str | None
    location: str | None
    work_mode: str
    seniority: str
    url: AnyHttpUrl


class RankedJob(JobLabel):
    id: UUID


class SourceAvailability(BaseModel):
    source: str
    label: str
    state: Literal[
        "available", "disabled", "pending", "missing_credentials", "invalid_config"
    ]
    detail: str


class ExternalJob(BaseModel):
    model_config = ConfigDict(extra="allow")

    title: str
    company: str | None
    location: str | None
    description: str | None
    salary_text: str | None
    salary_is_predicted: bool | None = None
    url: str
    description_partial: bool | None = None
    work_mode: str | None = None
    posted_at: str | None = None
    updated_at: str | None = None


class ExternalPage(BaseModel):
    items: list[ExternalJob]
    rejected: int
    next_page: int | None = None


class SearchSuccess(BaseModel):
    source: str
    attribution: str
    attribution_url: AnyHttpUrl | None = None
    publication_delay_hours: int | None = None
    page: ExternalPage
    save_tokens: dict[int, str] = Field(default_factory=dict)


class SourceSaveResult(BaseModel):
    inserted: int
    duplicates: int
    rejected: int


class SearchError(BaseModel):
    source: str
    error: str
    message: str


class Match(BaseModel):
    job: RankedJob
    scoring_version: str
    match_score: Decimal | None


class Requirement(BaseModel):
    skill_name: str
    requirement_type: str
    evidence_snippet: str
    candidate_skill: str | None


class MatchAnalysis(BaseModel):
    weighted_sum: Decimal
    total_weight: Decimal
    met: list[Requirement]
    absent: list[Requirement]
    unconfirmed: list[Requirement]


class KnockoutFlag(BaseModel):
    code: str
    actual: str


class MatchDetail(Match):
    knockout_flags: list[KnockoutFlag]
    analysis: MatchAnalysis


class Application(BaseModel):
    id: UUID
    job: JobLabel
    status: str


class StatusEvent(BaseModel):
    to_status: str
    changed_at: datetime
    note: str | None


class ApplicationDetail(Application):
    allowed_next_statuses: list[str]
    status_history: list[StatusEvent]


class Interview(BaseModel):
    """Entrevista devolvida pela API para a candidatura selecionada."""

    id: UUID
    scheduled_at: AwareDatetime
    type: str
    notes: str | None
    outcome: str | None


class FunnelCounts(BaseModel):
    saved: int
    planned: int
    applied: int
    responded: int
    interviewed: int
    offered: int


class FunnelRates(BaseModel):
    response: float | None
    interview: float | None
    offer: float | None


class Funnel(BaseModel):
    counts: FunnelCounts
    rates: FunnelRates


class SkillDemand(BaseModel):
    skill: str
    jobs: int


class PerformanceGroup(Funnel):
    group: str


class Performance(BaseModel):
    by_source: list[PerformanceGroup]
    by_role: list[PerformanceGroup]
    by_skill: list[PerformanceGroup]


class AnalyticsDashboard(BaseModel):
    funnel: Funnel
    skill_demand: list[SkillDemand]
    performance: Performance
