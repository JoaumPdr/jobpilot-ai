"""Contrato da conversão e da revisão humana do currículo base."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ResumeExcerpt(BaseModel):
    """Identifica uma linha do texto original, incluindo sua posição."""

    id: UUID
    line_number: int = Field(ge=1)
    text: str


class ResumeSection(BaseModel):
    """Reúne os trechos sob um cabeçalho do texto original, quando houver."""

    id: UUID
    title: str
    heading: ResumeExcerpt | None
    excerpts: list[ResumeExcerpt] = Field(default_factory=list)


class ResumeStructure(BaseModel):
    """Prévia rastreável e estado de confirmação da revisão exibida."""

    revision: str
    confirmed: bool
    sections: list[ResumeSection]


class ResumeConfirmation(BaseModel):
    """Vincula a confirmação ao conteúdo que o usuário revisou."""

    model_config = ConfigDict(extra="forbid")

    revision: str = Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$")
