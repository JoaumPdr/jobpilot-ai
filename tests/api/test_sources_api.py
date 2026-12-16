"""HTTP do fornecedor simulado. Rota, permissões e quota usam o fluxo real."""

import json
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime
from unittest.mock import MagicMock
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.collectors import http
from app.core.config import settings
from app.models import ImportBatch, Job, JobMatch, JobSkill, SourceQuota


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
        (410, b"", "source_gone"),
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


JOOBLE_QUERY = {"search": "dados", "location": "Recife", "limit": 2}


@pytest.fixture
def regional_key(monkeypatch: pytest.MonkeyPatch) -> str:
    value = "credencial-ficticia-local"
    monkeypatch.setattr(settings, "jooble_enabled", True)
    monkeypatch.setattr(settings, "jooble_country", "BR")
    monkeypatch.setattr(settings, "jooble_api_key", SecretStr(value))
    return value


def test_jooble_regional_request_and_partial_page(
    api_client: TestClient,
    test_engine: Engine,
    connection: MagicMock,
    regional_key: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    link = "https://br.jooble.org/jdp/-321?ref=exemplo"
    job = {
        "id": 321,
        "title": "Vaga fictícia",
        "link": link,
        "source": "Publicador fictício",
        "snippet": "<b>Dados</b> e testes",
        "updated": "2026-12-01T10:30:00Z",
    }
    connection.return_value.getresponse.return_value = response(
        200,
        json.dumps(
            {
                "totalCount": 20,
                "jobs": [job, {**job, "link": "https://exemplo.org/jdp/321"}],
            }
        ).encode(),
    )

    def search(page: int):
        return api_client.post(
            "/sources/search",
            json={"sources": ["jooble"], "query": {**JOOBLE_QUERY, "page": page}},
        )

    result = search(2)
    assert result.status_code == 200 and result.headers["cache-control"] == "no-store"
    method, path = connection.return_value.request.call_args.args
    assert method == "POST" and path == f"/api/{regional_key}"
    assert json.loads(connection.return_value.request.call_args.kwargs["body"]) == {
        "keywords": "dados",
        "location": "Recife",
        "page": 2,
        "ResultOnPage": 2,
    }
    connection.assert_called_once_with("br.jooble.org", timeout=5)
    source = result.json()[0]
    assert source["source"] == "jooble" and source["attribution"] == "Jooble"
    page = source["page"]
    assert page["next_page"] == 3 and page["rejected"] == 1
    (item,) = page["items"]
    assert (
        item["url"],
        item["publisher"],
        item["description"],
        item["description_partial"],
    ) == (link, job["source"], "Dados e testes", True)
    assert item["posted_at"] is None and item["updated_at"] == job["updated"]
    assert search(5).json()[0]["page"]["next_page"] is None
    assert search(6).status_code == 422 and connection.call_count == 2
    assert regional_key not in result.text + caplog.text
    with Session(test_engine) as db:
        quota = db.scalars(select(SourceQuota)).one()
        assert (
            quota.source.startswith("jooble:BR:") and regional_key not in quota.source
        )
        assert (
            len(quota.attempts) == 2
            and db.scalar(select(func.count()).select_from(Job)) == 0
        )


@pytest.mark.parametrize(
    ("country", "key", "query", "code"),
    [
        ("XX", "ficticia", JOOBLE_QUERY, "source_config"),
        ("BR", None, JOOBLE_QUERY, "source_config"),
        ("BR", "ficticia", {"search": "dados"}, "source_filter"),
    ],
)
def test_jooble_invalid_input_stops_before_http(
    api_client: TestClient,
    connection: MagicMock,
    regional_key: str,
    monkeypatch: pytest.MonkeyPatch,
    country: str,
    key: str | None,
    query: dict,
    code: str,
) -> None:
    monkeypatch.setattr(settings, "jooble_country", country)
    monkeypatch.setattr(settings, "jooble_api_key", SecretStr(key) if key else None)
    result = api_client.post(
        "/sources/search", json={"sources": ["jooble"], "query": query}
    )
    assert result.json()[0]["error"] == code
    connection.assert_not_called()


def test_jooble_quota_rotation_and_private_errors(
    api_client: TestClient,
    test_engine: Engine,
    connection: MagicMock,
    regional_key: str,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    connection.return_value.getresponse.side_effect = [
        response(429),
        response(403, regional_key.encode()),
        OSError(f"/api/{regional_key}"),
    ]
    request = {"sources": ["jooble"], "query": JOOBLE_QUERY}

    def error_code() -> str:
        result = api_client.post("/sources/search", json=request)
        assert regional_key not in result.text and regional_key not in caplog.text
        return result.json()[0]["error"]

    assert error_code() == error_code() == "source_quota"
    assert connection.call_count == 1
    monkeypatch.setattr(settings, "jooble_api_key", SecretStr("segunda-chave-ficticia"))
    assert error_code() == "source_access_denied"
    assert error_code() == "source_unavailable"
    with Session(test_engine) as db:
        quotas = db.scalars(select(SourceQuota)).all()
        assert len(quotas) == 2 and sorted(len(q.attempts) for q in quotas) == [1, 2]
        (until,) = [q.retry_after for q in quotas if q.retry_after]
        assert until.astimezone(UTC).time().isoformat() == "00:00:00"


@pytest.fixture
def configured_adzuna(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "adzuna_enabled", True)
    monkeypatch.setattr(settings, "adzuna_country", "br")
    monkeypatch.setattr(settings, "adzuna_app_id", SecretStr("fake-app-id"))
    monkeypatch.setattr(settings, "adzuna_app_key", SecretStr("fake-key+123"))
    monkeypatch.setattr(settings, "adzuna_minute_limit", 2)
    monkeypatch.setattr(settings, "adzuna_daily_limit", 8)


@pytest.fixture
def simulated_adzuna(configured_adzuna: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "adzuna_access_confirmed", True)


def test_adzuna_policy_blocks_configured_account(
    configured_adzuna: None,
    api_client: TestClient,
    connection: MagicMock,
    test_engine: Engine,
) -> None:
    result = api_client.post("/sources/search", json={"sources": ["adzuna"]})
    assert result.json()[0]["error"] == "source_operation_denied"
    connection.assert_not_called()
    with Session(test_engine) as db:
        assert db.scalar(select(func.count()).select_from(SourceQuota)) == 0


def test_adzuna_regional_page_and_attribution(
    simulated_adzuna: None,
    api_client: TestClient,
    connection: MagicMock,
    test_engine: Engine,
    caplog: pytest.LogCaptureFixture,
) -> None:
    url = "https://www.adzuna.com.br/jobs/land/ad/123?v=tracking&utm_source=partner"
    job = {
        "title": "Analista",
        "redirect_url": url,
        "id": "123",
        "description": "<p>Trecho</p><script>privado</script>",
        "company": {"display_name": "Exemplo"},
        "location": {"display_name": "Recife"},
        "created": "2026-12-05T10:00:00Z",
        "salary_min": 5000,
        "salary_max": 7000,
        "salary_is_predicted": "0",
    }
    jobs = [
        job,
        {**job, "salary_is_predicted": 1},
        {"title": "Parcial", "redirect_url": url, "salary_min": 4000},
        {**job, "redirect_url": url.replace(".com.br", ".com.br.invalid")},
        {**job, "redirect_url": url + "&q=fake-key%2B123"},
        {**job, "title": "fake-app-id"},
    ]
    connection.return_value.getresponse.return_value = response(
        200, json.dumps({"count": 60, "results": jobs}).encode()
    )
    query = {
        "search": "ciência & dados",
        "location": "Recife",
        "category": "it-jobs",
        "page": 2,
        "limit": 6,
    }
    result = api_client.post(
        "/sources/search", json={"sources": ["adzuna"], "query": query}
    )
    entry = result.json()[0]
    assert (
        result.headers["cache-control"] == "no-store"
        and entry["attribution"] == "Adzuna"
    )
    assert entry["page"]["rejected"] == 3 and entry["page"]["next_page"] == 3
    actual, estimate, partial = entry["page"]["items"]
    assert (
        actual["url"] == url
        and actual["attribution_url"] == "https://www.adzuna.com.br/"
    )
    assert actual["description"] == "Trecho" and actual["description_partial"] is True
    assert (actual["company"], actual["location"], actual["external_id"]) == (
        "Exemplo",
        "Recife",
        "123",
    )
    assert (
        actual["salary_text"] == "de 5000 até 7000"
        and actual["salary_is_predicted"] is False
    )
    assert estimate["salary_text"] is None and estimate["salary_is_predicted"] is True
    assert partial["salary_text"] is None and partial["salary_is_predicted"] is None
    connection.assert_called_once_with("api.adzuna.com", timeout=5)
    method, target = connection.return_value.request.call_args.args
    assert method == "GET" and urlsplit(target).path == "/v1/api/jobs/br/search/2"
    assert parse_qs(urlsplit(target).query) == {
        "app_id": ["fake-app-id"],
        "app_key": ["fake-key+123"],
        "results_per_page": ["6"],
        "what": ["ciência & dados"],
        "where": ["Recife"],
        "category": ["it-jobs"],
    }
    with Session(test_engine) as db:
        quota = db.scalars(select(SourceQuota)).one()
        assert len(quota.attempts) == 1 and quota.source.startswith("adzuna:")
        for secret in ("fake-app-id", "fake-key+123"):
            assert secret not in result.text + caplog.text + quota.source
        assert db.scalar(select(func.count()).select_from(Job)) == 0
        assert db.scalar(select(func.count()).select_from(ImportBatch)) == 0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("adzuna_country", "xx"),
        ("adzuna_app_id", None),
        ("adzuna_app_key", None),
        ("adzuna_minute_limit", None),
        ("adzuna_daily_limit", None),
    ],
)
def test_adzuna_requires_complete_config(
    simulated_adzuna: None,
    api_client: TestClient,
    connection: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
    field: str,
    value: str | None,
) -> None:
    monkeypatch.setattr(settings, field, value)
    result = api_client.post("/sources/search", json={"sources": ["adzuna"]})
    assert result.json()[0]["error"] == "source_config"
    connection.assert_not_called()


def test_adzuna_bounds_and_shared_quota(
    simulated_adzuna: None,
    api_client: TestClient,
    connection: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def search(query: dict):
        return api_client.post(
            "/sources/search", json={"sources": ["adzuna"], "query": query}
        )

    for query in ({"company_name": "X"}, {"limit": 51}):
        assert search(query).json()[0]["error"] == "source_filter"
    assert search({"page": 6}).status_code == 422
    connection.assert_not_called()
    job = {
        "title": "Local",
        "redirect_url": "http://adzuna.co.uk/jobs/land/ad/23?v=partner",
    }
    connection.return_value.getresponse.side_effect = [
        response(401, b"fake-key+123"),
        response(200, json.dumps({"results": [job], "count": 999}).encode()),
    ]
    assert search({}).json()[0]["error"] == "source_access_denied"
    monkeypatch.setattr(settings, "adzuna_country", "GB")
    monkeypatch.setattr(settings, "adzuna_app_key", SecretStr("rotated-key"))
    page = search({"page": 5, "limit": 1}).json()[0]["page"]
    assert page["next_page"] is None and page["items"][0]["url"] == job["redirect_url"]
    assert page["items"][0]["attribution_url"] == "https://www.adzuna.co.uk/"
    assert search({}).json()[0]["error"] == "source_quota"
    assert connection.call_count == 2


def test_jooble_saves_only_signed_selection_and_preserves_personal_history(
    api_client: TestClient,
    test_engine: Engine,
    connection: MagicMock,
    regional_key: str,
) -> None:
    original = "https://br.jooble.org/jdp/51?ref=A%2fb&x=1"
    result = {
        "id": 51,
        "title": "Vaga selecionada",
        "company": "Fictícia",
        "snippet": "Requisitos: PostgreSQL e Docker.",
        "link": original,
    }
    connection.return_value.getresponse.return_value = response(
        200,
        json.dumps(
            {
                "totalCount": 2,
                "jobs": [
                    result,
                    {**result, "id": 52, "link": "https://br.jooble.org/jdp/52"},
                ],
            }
        ).encode(),
    )
    payload = {"sources": ["jooble"], "query": JOOBLE_QUERY}
    entry = api_client.post("/sources/search", json=payload).json()[0]
    assert entry["attribution_url"] == "https://br.jooble.org/"
    assert api_client.get("/jobs").json()["items"] == []
    selected = {
        "source": "jooble",
        "item": entry["page"]["items"][0],
        "token": entry["save_tokens"]["0"],
    }
    forged = {**selected, "item": entry["page"]["items"][1]}
    assert api_client.post("/sources/save", json=forged).status_code == 422
    saved = api_client.post("/sources/save", json=selected)
    assert saved.json() == {"inserted": 1, "duplicates": 0, "rejected": 0}
    assert api_client.post("/sources/save", json=selected).json()["duplicates"] == 1
    (job,) = api_client.get("/jobs").json()["items"]
    assert (job["source"], job["url"], job["posted_at"], job["is_external"]) == (
        "jooble",
        original,
        None,
        True,
    )
    job_id = job["id"]
    candidate = api_client.post(
        "/candidates", json={"name": "Ana", "resume_text": "Dados."}
    ).json()["id"]
    assert (
        api_client.post(
            f"/candidates/{candidate}/matches/{job_id}", json={}
        ).status_code
        == 403
    )
    created = api_client.post(f"/candidates/{candidate}/jobs/{job_id}/save")
    assert created.status_code == 201
    with Session(test_engine) as db:
        assert db.scalar(select(func.count()).select_from(JobSkill)) == 0
        assert db.scalar(select(func.count()).select_from(JobMatch)) == 0
    assert api_client.delete(f"/jobs/{job_id}/external-content").status_code == 204
    assert api_client.get("/jobs").json()["items"] == []
    path = f"/candidates/{candidate}/applications/{created.json()['id']}"
    history = api_client.get(path)
    assert history.status_code == 200
    assert history.json()["job"]["title"] == "Vaga externa excluída"
    assert original not in history.text and "PostgreSQL" not in history.text
    connection.assert_called_once()
