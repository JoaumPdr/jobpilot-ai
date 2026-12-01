"""Contratos de registro e consulta das entrevistas."""

from datetime import UTC, datetime
from typing import Annotated, Self
from uuid import UUID

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    StringConstraints,
    model_validator,
)

from app.schemas.applications import Note


def _trim_type(value: object) -> object:
    return value.strip() if isinstance(value, str) else value


def _as_utc(value: datetime) -> datetime:
    return value.astimezone(UTC)


InterviewType = Annotated[
    Note, StringConstraints(min_length=1, max_length=100), BeforeValidator(_trim_type)
]
InterviewTime = Annotated[AwareDatetime, AfterValidator(_as_utc)]


class InterviewCreate(BaseModel):
    """Dados para registrar uma entrevista com horário e fuso."""

    model_config = ConfigDict(extra="forbid")

    scheduled_at: InterviewTime
    type: InterviewType
    notes: Note | None = None
    outcome: Note | None = None


class InterviewUpdate(BaseModel):
    """Campos opcionais de uma atualização parcial de entrevista."""

    model_config = ConfigDict(extra="forbid")

    scheduled_at: InterviewTime | None = None
    type: InterviewType | None = None
    notes: Note | None = None
    outcome: Note | None = None

    @model_validator(mode="after")
    def validate_required_fields(self) -> Self:
        """Permite omitir os campos obrigatórios e recusa nulos explícitos."""
        for field in ("scheduled_at", "type"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} não pode ser nulo.")
        return self


class InterviewRead(InterviewCreate):
    """Entrevista persistida, com identificação da candidatura."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_id: UUID
