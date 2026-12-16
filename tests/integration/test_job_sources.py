"""Primeira verificação da F7-T03-a com uma fonte fictícia e PostgreSQL."""

from collections.abc import Callable

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import get_job_dedup_service, get_job_import_service
from app.collectors.base import SourceOperation, SourcePage, SourceQuery, SourceVacancy
from app.models import ImportBatch, Job
from app.services.analytics import AnalyticsService
from app.services.job_analysis import JobAnalysisService
from app.services.job_sources import JobSourceService, RegisteredSource, SourceDenied
from app.services.llm_cache import LLMCacheService
from app.services.matching import MatchingService


class SyntheticSource:
    def __init__(self) -> None:
        self.queries: list[SourceQuery] = []

    def search(self, query: SourceQuery) -> SourcePage:
        self.queries.append(query)
        return SourcePage(
            items=[
                SourceVacancy(
                    title="Vaga de teste",
                    company="Empresa fictícia",
                    url="https://example.org/vagas/1",
                    external_id="1",
                )
            ]
        )


def test_transient_search_has_no_downstream_effects(
    db_session: Session,
    select_count: Callable[[], int],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden(*args: object, **kwargs: object) -> None:
        pytest.fail("A consulta transitória acionou um consumidor de dados.")

    for consumer, method in (
        (MatchingService, "calculate"),
        (JobAnalysisService, "analyze"),
        (LLMCacheService, "get_or_generate"),
        (AnalyticsService, "get_funnel"),
    ):
        monkeypatch.setattr(consumer, method, forbidden)

    adapter = SyntheticSource()
    registration = RegisteredSource(
        adapter,
        "Fonte fictícia",
        frozenset({SourceOperation.SEARCH, SourceOperation.DISPLAY}),
    )
    service = JobSourceService({"teste": registration})
    query = SourceQuery(search="Dados")
    before = select_count()
    result = service.search("teste", query)
    assert result.attribution == "Fonte fictícia"
    assert result.source == "teste"
    assert result.page.items[0].url == "https://example.org/vagas/1"
    with pytest.raises(SourceDenied):
        service.import_search("teste", query, get_job_import_service(db_session))
    assert adapter.queries == [query]
    assert select_count() == before
    assert db_session.scalar(select(func.count()).select_from(Job)) == 0
    assert db_session.scalar(select(func.count()).select_from(ImportBatch)) == 0


def test_explicit_import_is_idempotent(db_session: Session) -> None:
    adapter = SyntheticSource()
    registration = RegisteredSource(
        adapter,
        "Fonte fictícia",
        frozenset({SourceOperation.SEARCH, SourceOperation.BULK_PERSIST}),
    )
    service = JobSourceService({"teste": registration})
    importer = get_job_import_service(db_session)
    query = SourceQuery()
    with pytest.raises(SourceDenied):
        service.search("teste", query)
    first = service.import_search("teste", query, importer)
    second = service.import_search("teste", query, importer)
    assert (first.kind, first.inserted, first.duplicates) == ("api", 1, 0)
    assert (second.kind, second.inserted, second.duplicates) == ("api", 0, 1)
    assert first.rejected == second.rejected == 0
    assert adapter.queries == [query, query]
    job = db_session.scalars(select(Job)).one()
    assert job.source == "teste"
    assert job.import_batch_id == first.id


def test_same_url_from_two_sources_creates_one_job(db_session: Session) -> None:
    permissions = frozenset({SourceOperation.SEARCH, SourceOperation.BULK_PERSIST})
    service = JobSourceService(
        {
            name: RegisteredSource(SyntheticSource(), name, permissions)
            for name in ("fonte-a", "fonte-b")
        }
    )
    importer = get_job_import_service(db_session)
    first = service.import_search("fonte-a", SourceQuery(), importer)
    second = service.import_search("fonte-b", SourceQuery(), importer)
    assert first.inserted == second.duplicates == 1
    assert second.inserted == 0
    assert second.source == "fonte-b"
    job = db_session.scalars(select(Job)).one()
    assert (job.source, job.import_batch_id) == ("fonte-a", first.id)


def test_partial_import_preserves_jobs_and_flags_probable_duplicates(
    db_session: Session,
) -> None:
    importer = get_job_import_service(db_session)
    original = SyntheticSource().search(SourceQuery()).items[0]
    similar = original.model_copy(
        update={"url": "https://example.org/vagas/2", "external_id": "2"}
    )
    incomplete = SourceVacancy(title="Sem empresa", url="https://example.org/vagas/3")
    batch = importer.import_page(
        "teste", SourcePage(items=[original, similar, incomplete])
    )
    assert (batch.total_rows, batch.inserted, batch.duplicates, batch.rejected) == (
        3,
        2,
        0,
        1,
    )
    assert batch.errors[0]["field"] == "company"
    repeated = importer.import_page("teste", SourcePage(items=[similar]))
    assert repeated.duplicates == 1
    jobs = db_session.scalars(select(Job)).all()
    assert len(jobs) == 2 and all(not job.is_archived for job in jobs)
    groups = get_job_dedup_service(db_session).list_groups().groups
    assert any(
        {job.id for job in group.jobs} == {job.id for job in jobs} for group in groups
    )
