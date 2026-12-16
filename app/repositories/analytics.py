"""Agregações do histórico de candidaturas e dos requisitos das vagas."""

from datetime import UTC, datetime, time
from typing import Literal
from uuid import UUID

from sqlalchemy import ColumnElement, Select, distinct, func, select
from sqlalchemy.orm import InstrumentedAttribute

from app.collectors.base import SourceOperation
from app.core.source_policy import jobs_allowing
from app.models.application import (
    Application,
    ApplicationStatus,
    ApplicationStatusHistory,
)
from app.models.job import Job
from app.models.job_skill import JobSkill
from app.models.skill import Skill
from app.repositories.base import BaseRepository
from app.schemas.analytics import AnalyticsPeriod, FunnelCounts, SkillDemand

PerformanceDimension = Literal["source", "role", "skill"]


def _period_filters(
    timestamp: InstrumentedAttribute[datetime], period: AnalyticsPeriod | None
) -> list[ColumnElement[bool]]:
    filters: list[ColumnElement[bool]] = []
    if period is None:
        return filters
    if period.start_date is not None:
        filters.append(timestamp >= datetime.combine(period.start_date, time.min, UTC))
    if period.end_date is not None:
        filters.append(timestamp <= datetime.combine(period.end_date, time.max, UTC))
    return filters


def _funnel_query(candidate_id: UUID, period: AnalyticsPeriod | None) -> Select:
    # Uma candidatura pode ter vários eventos que qualificam como resposta.
    milestone = ApplicationStatusHistory.to_status
    sent = Application.applied_at.is_not(None)
    count = func.count(distinct(Application.id))
    return (
        select(
            count.label("saved"),
            count.filter(milestone == ApplicationStatus.PLANEJADA).label("planned"),
            count.filter(sent).label("applied"),
            count.filter(
                sent,
                milestone.in_(
                    (
                        ApplicationStatus.ENTREVISTA,
                        ApplicationStatus.OFERTA,
                        ApplicationStatus.REJEITADA,
                    )
                ),
            ).label("responded"),
            count.filter(sent, milestone == ApplicationStatus.ENTREVISTA).label(
                "interviewed"
            ),
            count.filter(sent, milestone == ApplicationStatus.OFERTA).label("offered"),
        )
        .select_from(Application)
        .outerjoin(ApplicationStatusHistory)
        .where(
            Application.candidate_id == candidate_id,
            *_period_filters(Application.created_at, period),
        )
    )


class AnalyticsRepository(BaseRepository):
    """Consultas de leitura para os indicadores de candidaturas."""

    def count_funnel(
        self, candidate_id: UUID, period: AnalyticsPeriod | None = None
    ) -> FunnelCounts:
        """Conta marcos de cada candidatura registrada no período."""
        stmt = _funnel_query(candidate_id, period)
        return FunnelCounts.model_validate(self._db.execute(stmt).mappings().one())

    def count_skill_demand(self, period: AnalyticsPeriod) -> list[SkillDemand]:
        """Conta vagas coletadas com cada competência no catálogo."""
        jobs = func.count(distinct(Job.id)).label("jobs")
        stmt = (
            select(Skill.canonical_name.label("skill"), jobs)
            .select_from(Job)
            .join(JobSkill, JobSkill.job_id == Job.id)
            .join(Skill, Skill.id == JobSkill.skill_id)
            .where(
                Job.duplicate_of_job_id.is_(None),
                jobs_allowing(SourceOperation.ANALYTICS),
                *_period_filters(Job.collected_at, period),
            )
            .group_by(Skill.canonical_name)
            .order_by(jobs.desc(), Skill.canonical_name)
        )
        return [
            SkillDemand.model_validate(row) for row in self._db.execute(stmt).mappings()
        ]

    def count_performance(
        self,
        candidate_id: UUID,
        period: AnalyticsPeriod,
        dimension: PerformanceDimension,
    ) -> list[tuple[str, FunnelCounts]]:
        """Conta os marcos por fonte, cargo ou competência da vaga."""
        group = {
            "source": Job.source,
            "role": Job.title,
            "skill": Skill.canonical_name,
        }[dimension]
        stmt = _funnel_query(candidate_id, period).join(
            Job, Job.id == Application.job_id
        )
        if dimension == "skill":
            stmt = stmt.join(JobSkill, JobSkill.job_id == Job.id).join(
                Skill, Skill.id == JobSkill.skill_id
            )
        stmt = (
            stmt.where(jobs_allowing(SourceOperation.ANALYTICS))
            .add_columns(group.label("group"))
            .group_by(group)
            .order_by(group)
        )
        return [
            (row["group"], FunnelCounts.model_validate(row))
            for row in self._db.execute(stmt).mappings()
        ]
