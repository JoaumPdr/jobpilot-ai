"""Contratos do histórico e da decisão sobre versões de currículo."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.resume_version import ResumeVersionStatus
from app.schemas.resume import (
    ResumeSuggestion,
    ResumeSuggestionRequest,
    ResumeSuggestionSelection,
)


class ResumeVersionCreate(ResumeSuggestionRequest):
    """Seleciona as operações que compõem o novo rascunho."""

    parent_version_id: UUID | None = None
    suggestions: list[ResumeSuggestionSelection] = Field(max_length=12)


class ResumeVersionDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal[ResumeVersionStatus.APPROVED, ResumeVersionStatus.REJECTED]


class ResumeVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    job_id: UUID | None
    parent_version_id: UUID | None
    source_revision: str
    status: ResumeVersionStatus
    created_at: datetime
    decided_at: datetime | None


class ResumeVersionDetail(ResumeVersionRead):
    content: str
    suggestions: list[ResumeSuggestion]
    diff: list[str]
