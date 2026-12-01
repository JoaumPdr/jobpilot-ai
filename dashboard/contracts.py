"""Campos das respostas HTTP usados nas páginas do painel."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import AnyHttpUrl, BaseModel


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
    description: str | None
    location: str | None
    work_mode: str
    seniority: str
    url: AnyHttpUrl


class RankedJob(JobLabel):
    id: UUID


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
