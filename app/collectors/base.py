"""Contrato de consulta transitória das fontes e operações sujeitas a permissão."""

from datetime import datetime
from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field


class SourceOperation(StrEnum):
    SEARCH = "search"
    DISPLAY = "display"
    CACHE = "cache"
    SAVE = "save"
    BULK_PERSIST = "bulk_persist"
    MATCHING = "matching"
    RANKING = "ranking"
    LOCAL_LLM = "local_llm"
    EXTERNAL_LLM = "external_llm"
    ANALYTICS = "analytics"
    EXPORT = "export"
    DELETE = "delete"


class SourceQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    search: str | None = Field(default=None, min_length=1, max_length=300)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    company_name: str | None = Field(default=None, min_length=1, max_length=200)
    location: str | None = Field(default=None, min_length=1, max_length=200)
    limit: int = Field(default=50, ge=1, le=100)
    page: int = Field(default=1, ge=1, le=5)


class SourceVacancy(BaseModel):
    """Campos oferecidos pela fonte. Um resultado parcial pode ser exibido."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1)
    company: str | None = None
    publisher: str | None = None
    url: str
    external_id: str | None = None
    description: str | None = None
    description_partial: bool | None = None
    location: str | None = None
    work_mode: str | None = None
    employment_type: str | None = None
    posted_at: datetime | None = None
    updated_at: datetime | None = None
    salary_text: str | None = None
    salary_is_predicted: bool | None = None
    attribution_url: str | None = None


class SourcePage(BaseModel):
    items: list[SourceVacancy]
    rejected: int = Field(default=0, ge=0)
    next_page: int | None = Field(default=None, ge=1)


class JobSource(Protocol):
    def search(self, query: SourceQuery) -> SourcePage: ...
