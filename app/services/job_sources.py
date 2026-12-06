"""Busca explícita e importação, com as permissões do registro local."""

from collections.abc import Mapping
from dataclasses import dataclass

from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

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
    publication_delay_hours: int | None = None


class SourceResult(BaseModel):
    source: str
    attribution: str
    publication_delay_hours: int | None = None
    page: SourcePage


class SourceErrorResult(BaseModel):
    source: str
    error: str
    message: str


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
            publication_delay_hours=registration.publication_delay_hours,
            page=registration.adapter.search(query),
        )

    def search_many(
        self, sources: list[str], query: SourceQuery
    ) -> list[SourceResult | SourceErrorResult]:
        results: list[SourceResult | SourceErrorResult] = []
        for source in dict.fromkeys(sources):
            try:
                results.append(self.search(source, query))
            except DomainError as exc:
                results.append(
                    SourceErrorResult(
                        source=source, error=exc.error, message=exc.message
                    )
                )
            except SQLAlchemyError:
                results.append(
                    SourceErrorResult(
                        source=source,
                        error="source_quota_unavailable",
                        message="Não foi possível acessar o controle de quota.",
                    )
                )
        return results

    def import_search(
        self, source: str, query: SourceQuery, importer: JobImportService
    ) -> ImportBatch:
        registration = self._authorized(source, SourceOperation.IMPORT)
        page = registration.adapter.search(query)
        return importer.import_page(source, page)
