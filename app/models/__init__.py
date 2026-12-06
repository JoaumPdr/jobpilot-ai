"""Modelos SQLAlchemy do JobPilot AI.

POR QUÊ: importar todos os modelos aqui garante que o `metadata` da `Base`
conheça todas as tabelas e relacionamentos. O Alembic (via `migrations/env.py`)
e os testes dependem desse registro completo; esquecer um import faz o
autogenerate "não ver" a tabela e quebra o mapeamento das relações.
"""

from app.models.application import (
    Application,
    ApplicationStatus,
    ApplicationStatusHistory,
)
from app.models.base import Base
from app.models.candidate import Candidate
from app.models.experience import CandidateExperience
from app.models.import_batch import ImportBatch, ImportKind
from app.models.interview import Interview
from app.models.job import Job, Seniority, WorkMode
from app.models.job_match import JobMatch
from app.models.job_skill import JobSkill
from app.models.llm_cache import LLMCache
from app.models.pipeline_run import PipelineRun
from app.models.preferences import CandidatePreference
from app.models.resume_version import ResumeVersion, ResumeVersionStatus
from app.models.skill import CandidateSkill, Skill
from app.models.source_quota import SourceQuota

__all__ = [
    "Application",
    "ApplicationStatus",
    "ApplicationStatusHistory",
    "Base",
    "Candidate",
    "CandidateExperience",
    "CandidatePreference",
    "CandidateSkill",
    "ImportBatch",
    "ImportKind",
    "Interview",
    "Job",
    "JobMatch",
    "JobSkill",
    "LLMCache",
    "PipelineRun",
    "ResumeVersion",
    "ResumeVersionStatus",
    "Seniority",
    "Skill",
    "SourceQuota",
    "WorkMode",
]
