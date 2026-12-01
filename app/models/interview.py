"""Entrevistas registradas no acompanhamento de uma candidatura."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, declared_attr, mapped_column

from app.models.base import Base


class Interview(Base):
    """Horário e informações de uma entrevista vinculada à candidatura."""

    @declared_attr.directive
    def __tablename__(cls) -> str:
        return "interviews"

    application_id: Mapped[UUID] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"), nullable=False
    )
    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    type: Mapped[str] = mapped_column(String(100), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    outcome: Mapped[str | None] = mapped_column(Text)

    __table_args__ = (
        CheckConstraint("btrim(type) <> ''", name="ck_interviews_type"),
        Index(
            "ix_interviews_application_schedule", "application_id", "scheduled_at", "id"
        ),
    )
