"""HTTP do fornecedor simulado. Rota, permissões e quota usam o fluxo real."""

import json
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from unittest.mock import MagicMock
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.collectors import http
from app.core.config import settings
from app.models import ImportBatch, Job, SourceQuota


def response(
    status: int, body: bytes = b"", retry_after: str | None = None
) -> MagicMock:
    obj = MagicMock()
    obj.__enter__.return_value = obj
    obj.status = status
    obj.read.return_value = body
    obj.getheader.return_value = retry_after
    return obj


@pytest.fixture
def connection(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    mock = MagicMock()
    monkeypatch.setattr(http, "HTTPSConnection", mock)
    monkeypatch.setattr(settings, "remotive_enabled", True)
    monkeypatch.setattr(settings, "remotive_retries", 0)
    return mock


def test_search_is_explicit_and_transient(
    api_client: TestClient,
    test_engine: Engine,
    connection: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = {
        "sources": ["indisponivel", "remotive", "remotive"],
        "query": {"search": "dados", "limit": 6},
    }
    monkeypatch.setattr(settings, "remotive_enabled", False)
    assert (
        api_client.post("/sources/search", json=request).json()[1]["error"]
        == "not_found"
    )
    connection.assert_not_called()
    monkeypatch.setattr(settings, "remotive_enabled", True)
    url = "https://remotive.com/remote-jobs/software-dev/teste-123"
    job = {
        "title": "Vaga fictícia",
        "url": url,
        "candidate_required_location": "Brasil",
        "salary": "valor não especificado",
        "description": "<p>Olá</p><style>oculto</style><script>oculto</script><b>mundo</b>",
    }
    jobs = [
        job,
        {"title": "Parcial", "url": url},
        {"title": "Ausente"},
        {"title": None, "url": url},
        {**job, "url": "https://remotive.com.example.org/remote-jobs/a/b"},
        {**job, "url": "javascript:alert(1)"},
    ]
    connection.return_value.getresponse.return_value = response(
        200, json.dumps({"jobs": jobs}).encode()
    )
    result = api_client.post("/sources/search", json=request)
    assert result.status_code == 200
    assert result.headers["cache-control"] == "no-store"
    failed, success = result.json()
    assert failed["source"] == "indisponivel" and failed["error"] == "not_found"
    assert (
        success["attribution"] == "Remotive"
        and success["publication_delay_hours"] == 24
    )
    page = success["page"]
    assert page["rejected"] == 4 and page["next_page"] is None
    item, partial = page["items"]
    assert (item["description"], item["url"], item["work_mode"], item["location"]) == (
        "Olá mundo",
        url,
        "remoto",
        "Brasil",
    )
    assert partial["location"] is None and partial["company"] is None
    assert item["salary_text"] == job["salary"]
    connection.assert_called_once_with(
        "remotive.com", timeout=settings.remotive_timeout
    )
    method, target = connection.return_value.request.call_args.args
    assert method == "GET" and urlsplit(target).path == "/api/remote-jobs"
    assert parse_qs(urlsplit(target).query) == {"search": ["dados"], "limit": ["6"]}
    with Session(test_engine) as db:
        assert db.scalar(select(func.count()).select_from(Job)) == 0
        assert db.scalar(select(func.count()).select_from(ImportBatch)) == 0
        assert len(db.scalars(select(SourceQuota)).one().attempts) == 1


def test_unknown_filter_never_sends_request(
    api_client: TestClient, connection: MagicMock
) -> None:
    result = api_client.post(
        "/sources/search",
        json={"sources": ["remotive"], "query": {"profile": "privado"}},
    )
    assert result.status_code == 422
    connection.assert_not_called()


@pytest.mark.parametrize(
    ("status", "body", "code"),
    [
        (401, b"", "source_access_denied"),
        (403, b"", "source_access_denied"),
        (302, b"", "source_response"),
        (500, b"", "source_unavailable"),
        (200, b"invalid", "source_response"),
        (200, b"{}", "source_response"),
    ],
)
def test_failure_is_per_source_and_private(
    api_client: TestClient, connection: MagicMock, status: int, body: bytes, code: str
) -> None:
    connection.return_value.getresponse.return_value = response(status, body)
    result = api_client.post(
        "/sources/search",
        json={"sources": ["remotive"], "query": {"search": "filtro-privado"}},
    )
    assert result.json()[0]["error"] == code
    assert "filtro-privado" not in result.text
    assert connection.call_count == 1


@pytest.mark.parametrize("use_date", [True, False])
def test_retry_after_blocks_next_request(
    api_client: TestClient, connection: MagicMock, use_date: bool
) -> None:
    header = (
        format_datetime(datetime.now(UTC) + timedelta(hours=1), usegmt=True)
        if use_date
        else "3600"
    )
    connection.return_value.getresponse.return_value = response(429, retry_after=header)
    for _ in range(2):
        result = api_client.post("/sources/search", json={"sources": ["remotive"]})
        assert result.json()[0]["error"] == "source_quota"
    assert connection.call_count == 1


def test_timeout_retry_consumes_separate_reservation(
    api_client: TestClient, connection: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "remotive_retries", 1)
    connection.return_value.getresponse.side_effect = [
        TimeoutError("detalhe privado"),
        response(200, b'{"jobs":[]}'),
    ]
    result = api_client.post("/sources/search", json={"sources": ["remotive"]})
    assert result.json()[0]["page"]["items"] == []
    assert (
        api_client.post("/sources/search", json={"sources": ["remotive"]}).json()[0][
            "error"
        ]
        == "source_quota"
    )
    assert connection.call_count == 2
