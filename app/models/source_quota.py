"""Estado mínimo dos limites de acesso por fornecedor na instalação."""

from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, declared_attr, mapped_column

from app.models.base import Base


class SourceQuota(Base):
    @declared_attr.directive
    def __tablename__(cls) -> str:
        return "source_quotas"

    source: Mapped[str] = mapped_column(String(100), unique=True)
    attempts: Mapped[list[datetime]] = mapped_column(ARRAY(DateTime(timezone=True)))
    retry_after: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
