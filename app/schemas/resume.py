"""Contrato da conversão e da revisão humana do currículo base."""

from enum import StrEnum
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


class ResumeSuggestionRequest(ResumeConfirmation):
    """Seleciona a versão do currículo e, opcionalmente, uma vaga do catálogo."""

    job_id: UUID | None = None


class ResumeSuggestionType(StrEnum):
    REORDER = "reordenar"
    REWRITE = "reescrever"
    HIGHLIGHT = "destacar"
    UNPROVEN = "nao_comprovado"


class ResumeSuggestionValidation(StrEnum):
    """Resultado determinístico da comparação da proposta com a evidência."""

    PRESERVES_EVIDENCE = "preserva_evidencia"
    REQUIRES_REVIEW = "requer_revisao"


class ResumeSuggestionSelection(BaseModel):
    """Instrução apontada para uma linha da revisão atual."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    type: ResumeSuggestionType
    excerpt_id: UUID
    proposal: str = Field(min_length=1, max_length=1000)


class ResumeSuggestionDraft(ResumeSuggestionSelection):
    """A saída do provedor também precisa apresentar uma citação literal."""

    quote: str = Field(min_length=1, max_length=1000)


class ResumeSuggestionOutput(BaseModel):
    """Lista que o provedor deve devolver. Uma lista vazia é válida."""

    model_config = ConfigDict(extra="forbid")

    suggestions: list[ResumeSuggestionDraft] = Field(max_length=12)


class ResumeSuggestion(BaseModel):
    """O serviço preenche a evidência a partir do currículo original."""

    type: ResumeSuggestionType
    proposal: str
    evidence: ResumeExcerpt
    validation: ResumeSuggestionValidation


class ResumeSuggestions(BaseModel):
    """Sugestões vinculadas à revisão do currículo que as originou."""

    revision: str
    job_id: UUID | None
    prompt_version: str
    suggestions: list[ResumeSuggestion]
