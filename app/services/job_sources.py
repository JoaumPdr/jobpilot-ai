"""Busca explícita e importação, com as permissões do registro local."""

from collections.abc import Mapping
from dataclasses import dataclass

from pydantic import BaseModel

from app.collectors.base import JobSource, SourceOperation, SourcePage, SourceQuery
from app.core.errors import DomainError, NotFoundError
from app.models import ImportBatch
from app.services.job_import import JobImportService


class SourceDenied(DomainError):
    status_code = 403
    error = "source_operation_denied"
    default_message = "A fonte não permite esta operação."


@dataclass(frozen=True)
class RegisteredSource:
    adapter: JobSource
    attribution: str
    operations: frozenset[SourceOperation]


class SourceResult(BaseModel):
    source: str
    attribution: str
    page: SourcePage


class JobSourceService:
    def __init__(self, registry: Mapping[str, RegisteredSource]) -> None:
        self._sources = dict(registry)

    def _authorized(self, source: str, operation: SourceOperation) -> RegisteredSource:
        registration = self._sources.get(source)
        if registration is None:
            raise NotFoundError("Fonte indisponível.")
        if not {SourceOperation.SEARCH, operation} <= registration.operations:
            raise SourceDenied()
        return registration

    def search(self, source: str, query: SourceQuery) -> SourceResult:
        registration = self._authorized(source, SourceOperation.DISPLAY)
        return SourceResult(
            source=source,
            attribution=registration.attribution,
            page=registration.adapter.search(query),
        )

    def import_search(
        self, source: str, query: SourceQuery, importer: JobImportService
    ) -> ImportBatch:
        registration = self._authorized(source, SourceOperation.IMPORT)
        page = registration.adapter.search(query)
        return importer.import_page(source, page)
