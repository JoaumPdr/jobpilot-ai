"""Capacidades comprovadas por fornecedor e verificações do catálogo local."""

from sqlalchemy import and_, or_
from sqlalchemy.sql.elements import ColumnElement

from app.collectors.base import SourceOperation
from app.core.errors import DomainError
from app.models import ImportBatch, ImportKind, Job

DISPLAY = frozenset({SourceOperation.SEARCH, SourceOperation.DISPLAY})
OPERATIONS: dict[str, frozenset[SourceOperation]] = {
    "remotive": DISPLAY,
    "jooble": DISPLAY
    | {SourceOperation.CACHE, SourceOperation.SAVE, SourceOperation.DELETE},
    "adzuna": DISPLAY,
}


class SourceDenied(DomainError):
    status_code = 403
    error = "source_operation_denied"
    default_message = "Esta operação ainda não está autorizada para a origem da vaga."


def llm_operation(provider: str) -> SourceOperation:
    return (
        SourceOperation.LOCAL_LLM
        if provider in {"fake", "ollama"}
        else SourceOperation.EXTERNAL_LLM
    )


def require_job_operation(job: Job, operation: SourceOperation) -> None:
    batch = job.import_batch
    if (
        batch is not None
        and batch.kind == ImportKind.API
        and operation not in OPERATIONS.get(batch.source, frozenset())
    ):
        raise SourceDenied()


def jobs_allowing(operation: SourceOperation) -> ColumnElement[bool]:
    sources = [source for source, allowed in OPERATIONS.items() if operation in allowed]
    return or_(
        ~Job.import_batch.has(ImportBatch.kind == ImportKind.API),
        Job.import_batch.has(
            and_(ImportBatch.kind == ImportKind.API, ImportBatch.source.in_(sources))
        ),
    )
