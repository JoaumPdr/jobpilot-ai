"""Busca explícita e importação, com as permissões do registro local."""

import hashlib
import hmac
from collections.abc import Mapping
from dataclasses import dataclass, field
from time import time

from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError

from app.collectors.base import (
    JobSource,
    SourceOperation,
    SourcePage,
    SourceQuery,
    SourceVacancy,
)
from app.collectors.http import SourceFailure
from app.core.errors import DomainError, InvalidDataError, NotFoundError
from app.core.source_policy import SourceDenied
from app.models import ImportBatch
from app.services.job_import import JobImportService

SAVE_WINDOW_SECONDS = 20 * 60


@dataclass(frozen=True)
class RegisteredSource:
    adapter: JobSource
    attribution: str
    operations: frozenset[SourceOperation]
    publication_delay_hours: int | None = None
    attribution_url: str | None = None
    search_fields: frozenset[str] = frozenset()
    signing_key: bytes | None = field(default=None, repr=False)


class SourceResult(BaseModel):
    source: str
    attribution: str
    publication_delay_hours: int | None = None
    attribution_url: str | None = None
    page: SourcePage
    save_tokens: dict[int, str] = Field(default_factory=dict)


class SourceErrorResult(BaseModel):
    source: str
    error: str
    message: str


class JobSourceService:
    def __init__(
        self,
        registry: Mapping[str, RegisteredSource],
        unavailable: Mapping[str, tuple[str, str]] | None = None,
    ) -> None:
        self._sources = dict(registry)
        self._unavailable = unavailable or {}

    def _authorized(self, source: str, operation: SourceOperation) -> RegisteredSource:
        registration = self._sources.get(source)
        if registration is None:
            status = self._unavailable.get(source)
            if status is not None and status[0] != "disabled":
                if status[0] == "pending":
                    raise SourceDenied(status[1])
                raise SourceFailure("source_config", status[1])
            raise NotFoundError("Fonte indisponível.")
        if not {SourceOperation.SEARCH, operation} <= registration.operations:
            raise SourceDenied()
        return registration

    def search(
        self, source: str, query: SourceQuery, *, mixed: bool = False
    ) -> SourceResult:
        registration = self._authorized(source, SourceOperation.DISPLAY)
        if mixed and registration.search_fields:
            query = SourceQuery.model_validate(
                query.model_dump(include=set(registration.search_fields))
            )
        page = registration.adapter.search(query)
        save_tokens: dict[int, str] = {}
        if registration.signing_key and SourceOperation.SAVE in registration.operations:
            expires = int(time()) + SAVE_WINDOW_SECONDS
            save_tokens = {
                index: self._selection_token(
                    registration.signing_key, source, item, expires
                )
                for index, item in enumerate(page.items)
            }
        return SourceResult(
            source=source,
            attribution=registration.attribution,
            publication_delay_hours=registration.publication_delay_hours,
            attribution_url=registration.attribution_url,
            page=page,
            save_tokens=save_tokens,
        )

    @staticmethod
    def _selection_token(
        key: bytes, source: str, item: SourceVacancy, expires: int
    ) -> str:
        payload = f"jobpilot-save-v1\n{source}\n{expires}\n{item.model_dump_json()}"
        return (
            f"{expires}." + hmac.new(key, payload.encode(), hashlib.sha256).hexdigest()
        )

    def save_selected(
        self, source: str, item: SourceVacancy, token: str, importer: JobImportService
    ) -> ImportBatch:
        registration = self._authorized(source, SourceOperation.SAVE)
        if not registration.signing_key:
            raise SourceDenied()
        expires = int(token.split(".", 1)[0])
        if expires < int(time()) or not hmac.compare_digest(
            token,
            self._selection_token(registration.signing_key, source, item, expires),
        ):
            raise InvalidDataError(
                "A seleção expirou ou é inválida. Busque a vaga novamente."
            )
        return importer.import_selection(source, item)

    def search_many(
        self, sources: list[str], query: SourceQuery
    ) -> list[SourceResult | SourceErrorResult]:
        results: list[SourceResult | SourceErrorResult] = []
        selected = dict.fromkeys(sources)
        for source in selected:
            try:
                results.append(self.search(source, query, mixed=len(selected) > 1))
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
        registration = self._authorized(source, SourceOperation.BULK_PERSIST)
        page = registration.adapter.search(query)
        return importer.import_page(source, page)
