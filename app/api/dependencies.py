"""Dependências FastAPI compartilhadas pelas rotas do perfil.

POR QUÊ: concentrar a montagem dos serviços evita duplicação entre os routers
de candidato, habilidades e experiências, e mantém as rotas finas.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.core.database import get_db
from app.llm.providers import build_llm_provider
from app.repositories.analytics import AnalyticsRepository
from app.repositories.applications import ApplicationRepository
from app.repositories.imports import ImportBatchRepository
from app.repositories.interviews import InterviewRepository
from app.repositories.jobs import JobRepository
from app.repositories.matching import MatchRepository
from app.repositories.profile import (
    CandidateRepository,
    CandidateSkillRepository,
    ExperienceRepository,
    PreferenceRepository,
    SkillRepository,
)
from app.repositories.resume_versions import ResumeVersionRepository
from app.services.analytics import AnalyticsService
from app.services.applications import ApplicationService
from app.services.experiences import ExperienceService
from app.services.interviews import InterviewService
from app.services.job_dedup import JobDedupService
from app.services.job_import import JobImportService
from app.services.jobs import JobService
from app.services.matching import MatchingService
from app.services.pipeline_runs import PipelineRunService
from app.services.profile import ProfileService
from app.services.resume_suggestions import ResumeSuggestionService
from app.services.resume_versions import ResumeVersionService
from app.services.scoring import load_score_calculator
from app.services.skills import SkillService

DbSession = Annotated[Session, Depends(get_db)]


def get_analytics_service(db: DbSession) -> AnalyticsService:
    """Monta o serviço do funil com os repositórios da requisição."""
    return AnalyticsService(AnalyticsRepository(db), CandidateRepository(db))


AnalyticsServiceDep = Annotated[AnalyticsService, Depends(get_analytics_service)]


def get_pipeline_run_service(db: DbSession) -> PipelineRunService:
    """Cria sessões por etapa e adia a montagem do provedor até o pedido de análise."""
    return PipelineRunService(
        sessionmaker(bind=db.get_bind()), lambda: build_llm_provider(settings)
    )


def get_profile_service(db: DbSession) -> ProfileService:
    """Monta o serviço de candidato/preferências com a sessão da requisição."""
    return ProfileService(CandidateRepository(db), PreferenceRepository(db))


def get_skill_service(db: DbSession) -> SkillService:
    """Monta o serviço de habilidades com a sessão da requisição."""
    return SkillService(
        CandidateRepository(db),
        SkillRepository(db),
        CandidateSkillRepository(db),
    )


def get_experience_service(db: DbSession) -> ExperienceService:
    """Monta o serviço de experiências com a sessão da requisição."""
    return ExperienceService(CandidateRepository(db), ExperienceRepository(db))


def get_job_service(db: DbSession) -> JobService:
    """Monta o serviço de vagas com a sessão da requisição."""
    return JobService(JobRepository(db))


def get_job_import_service(db: DbSession) -> JobImportService:
    """Monta o importador CSV compartilhando a mesma sessão para tudo."""
    jobs_repository = JobRepository(db)
    return JobImportService(
        JobService(jobs_repository), jobs_repository, ImportBatchRepository(db)
    )


def get_job_dedup_service(db: DbSession) -> JobDedupService:
    """Monta o serviço de revisão de duplicatas com a sessão da requisição."""
    return JobDedupService(JobRepository(db))


def get_interview_service(db: DbSession) -> InterviewService:
    """Monta os repositórios de entrevistas e candidaturas na mesma sessão."""
    return InterviewService(InterviewRepository(db), ApplicationRepository(db))


InterviewServiceDep = Annotated[InterviewService, Depends(get_interview_service)]


def get_application_service(db: DbSession) -> ApplicationService:
    """Monta os repositórios que participam da mesma transação."""
    return ApplicationService(
        ApplicationRepository(db), CandidateRepository(db), JobRepository(db)
    )


def get_matching_service(db: DbSession) -> MatchingService:
    """Monta os repositórios usados pelo matching na mesma sessão."""
    return MatchingService(
        MatchRepository(db),
        CandidateRepository(db),
        JobService(JobRepository(db)),
        load_score_calculator(),
    )


ApplicationServiceDep = Annotated[ApplicationService, Depends(get_application_service)]
ProfileServiceDep = Annotated[ProfileService, Depends(get_profile_service)]
SkillServiceDep = Annotated[SkillService, Depends(get_skill_service)]
ExperienceServiceDep = Annotated[ExperienceService, Depends(get_experience_service)]
JobServiceDep = Annotated[JobService, Depends(get_job_service)]
JobImportServiceDep = Annotated[JobImportService, Depends(get_job_import_service)]
JobDedupServiceDep = Annotated[JobDedupService, Depends(get_job_dedup_service)]
MatchingServiceDep = Annotated[MatchingService, Depends(get_matching_service)]


def get_resume_suggestion_service(
    profiles: ProfileServiceDep, jobs: JobServiceDep
) -> ResumeSuggestionService:
    return ResumeSuggestionService(profiles, jobs, lambda: build_llm_provider(settings))


ResumeSuggestionServiceDep = Annotated[
    ResumeSuggestionService, Depends(get_resume_suggestion_service)
]


def get_resume_version_service(db: DbSession) -> ResumeVersionService:
    return ResumeVersionService(
        ResumeVersionRepository(db), CandidateRepository(db), JobRepository(db)
    )


ResumeVersionServiceDep = Annotated[
    ResumeVersionService, Depends(get_resume_version_service)
]
