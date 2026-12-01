"""Contratos de escrita e leitura de candidaturas."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, computed_field

from app.models.application import ApplicationStatus


def _validate_note(value: str) -> str:
    if "\x00" in value:
        raise ValueError("A observação não pode conter o caractere nulo.")
    return value


Note = Annotated[str, AfterValidator(_validate_note)]


class ApplicationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    job_id: uuid.UUID
    notes: Note | None = None


class ApplicationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: ApplicationStatus | None = None
    notes: Note | None = None
    transition_note: Note | None = None


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    status: ApplicationStatus
    notes: str | None
    applied_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ApplicationStatusHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    from_status: ApplicationStatus | None
    to_status: ApplicationStatus
    changed_at: datetime
    note: str | None


class ApplicationJobRead(BaseModel):
    """Identificação da vaga vinculada para a consulta de candidaturas."""

    model_config = ConfigDict(from_attributes=True)

    title: str
    company: str


class ApplicationListItem(ApplicationRead):
    """Candidatura consultada com identificação da vaga e próximo passo."""

    job: ApplicationJobRead

    @computed_field
    @property
    def allowed_next_statuses(self) -> tuple[ApplicationStatus, ...]:
        """Expõe as opções da mesma regra usada pela operação de escrita."""
        return self.status.next_statuses()


class ApplicationDetail(ApplicationListItem):
    status_history: list[ApplicationStatusHistoryRead]
