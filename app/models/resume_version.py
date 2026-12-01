"""Versões de currículo com conteúdo, evidências e decisão explícita."""

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ResumeVersionStatus(StrEnum):
    DRAFT = "rascunho"
    APPROVED = "aprovada"
    REJECTED = "rejeitada"


class ResumeVersion(Base):
    """Preserva o conteúdo e o diff que o usuário recebeu para revisão."""

    __tablename__ = "resume_versions"

    candidate_id: Mapped[UUID] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), nullable=False
    )
    job_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("jobs.id", ondelete="SET NULL")
    )
    parent_version_id: Mapped[UUID | None] = mapped_column()
    source_revision: Mapped[str] = mapped_column(String(64), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    suggestions: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False)
    diff: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default=ResumeVersionStatus.DRAFT.value
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        UniqueConstraint(
            "candidate_id", "id", name="uq_resume_versions_candidate_id_id"
        ),
        ForeignKeyConstraint(
            ("candidate_id", "parent_version_id"),
            ("resume_versions.candidate_id", "resume_versions.id"),
            name="fk_resume_versions_candidate_parent",
        ),
        CheckConstraint(
            "status IN ('rascunho', 'aprovada', 'rejeitada')",
            name="ck_resume_versions_status",
        ),
        CheckConstraint(
            "(status = 'rascunho') = (decided_at IS NULL)",
            name="ck_resume_versions_decision",
        ),
        Index(
            "ix_resume_versions_candidate_created", "candidate_id", "created_at", "id"
        ),
    )
