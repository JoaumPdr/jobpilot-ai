"""Verifica o funil pela API com resultados conhecidos no PostgreSQL."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient


def _candidate(client: TestClient, name: str) -> str:
    response = client.post("/candidates", json={"name": name, "resume_text": "Dados."})
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_dashboard_validates_date_order_and_returns_empty_period(
    api_client: TestClient,
) -> None:
    candidate_id = _candidate(api_client, "Ana")
    path = "/analytics/dashboard"
    invalid = api_client.get(
        path,
        params={
            "candidate_id": candidate_id,
            "start_date": "2025-02-02",
            "end_date": "2025-02-01",
        },
    )
    assert invalid.status_code == 422, invalid.text
    missing = api_client.get(path, params={"candidate_id": str(uuid4())})
    assert missing.status_code == 404, missing.text

    empty = api_client.get(
        path, params={"candidate_id": candidate_id, "end_date": "2025-02-02"}
    )
    assert empty.status_code == 200, empty.text
    assert empty.json()["funnel"]["rates"] == {
        "response": None,
        "interview": None,
        "offer": None,
    }
    assert empty.json()["skill_demand"] == []
    assert empty.json()["performance"] == {
        "by_source": [],
        "by_role": [],
        "by_skill": [],
    }


def _application(
    client: TestClient, candidate_id: str, slug: str, *statuses: str
) -> None:
    job = client.post(
        "/jobs",
        json={
            "title": f"Analista de dados {slug}",
            "company": "Empresa X",
            "url": f"https://example.com/jobs/{slug}",
        },
    )
    assert job.status_code == 201, job.text
    collection = f"/candidates/{candidate_id}/applications"
    application = client.post(collection, json={"job_id": job.json()["job"]["id"]})
    assert application.status_code == 201, application.text
    for status in statuses:
        updated = client.patch(
            f"{collection}/{application.json()['id']}", json={"status": status}
        )
        assert updated.status_code == 200, updated.text


def test_funnel_counts_distinct_milestones_for_one_candidate(
    api_client: TestClient,
) -> None:
    candidate_id = _candidate(api_client, "Ana")
    other_id = _candidate(api_client, "Beto")
    sent = ("planejada", "aplicada")
    _application(
        api_client, candidate_id, "oferta", *sent, "entrevista", "oferta", "encerrada"
    )
    _application(
        api_client, candidate_id, "entrevista", *sent, "entrevista", "rejeitada"
    )
    _application(api_client, candidate_id, "recusa", *sent, "rejeitada")
    _application(api_client, candidate_id, "encerrada", *sent, "encerrada")
    _application(api_client, candidate_id, "pendente", *sent)
    _application(api_client, candidate_id, "recusa-pre-envio", "planejada", "rejeitada")
    _application(api_client, candidate_id, "salva")
    _application(api_client, other_id, "outra-pessoa", *sent, "entrevista", "oferta")

    response = api_client.get(
        "/analytics/funnel", params={"candidate_id": candidate_id}
    )

    assert response.status_code == 200, response.text
    assert response.json() == {
        "counts": {
            "saved": 7,
            "planned": 6,
            "applied": 5,
            "responded": 3,
            "interviewed": 2,
            "offered": 1,
        },
        "rates": {"response": 0.6, "interview": 0.4, "offer": 0.2},
    }


@pytest.mark.parametrize("has_draft", [False, True])
def test_funnel_without_submissions_returns_undefined_rates(
    api_client: TestClient, has_draft: bool
) -> None:
    candidate_id = _candidate(api_client, "Ana")
    if has_draft:
        _application(api_client, candidate_id, "rascunho", "planejada")

    response = api_client.get(
        "/analytics/funnel", params={"candidate_id": candidate_id}
    )

    assert response.status_code == 200, response.text
    assert response.json() == {
        "counts": {
            "saved": int(has_draft),
            "planned": int(has_draft),
            "applied": 0,
            "responded": 0,
            "interviewed": 0,
            "offered": 0,
        },
        "rates": {"response": None, "interview": None, "offer": None},
    }


def test_funnel_pending_submission_returns_zero_rates(api_client: TestClient) -> None:
    candidate_id = _candidate(api_client, "Ana")
    _application(api_client, candidate_id, "pendente", "planejada", "aplicada")

    response = api_client.get(
        "/analytics/funnel", params={"candidate_id": candidate_id}
    )

    assert response.status_code == 200, response.text
    assert response.json()["rates"] == {"response": 0.0, "interview": 0.0, "offer": 0.0}


def test_funnel_missing_candidate_returns_not_found(api_client: TestClient) -> None:
    response = api_client.get(
        "/analytics/funnel", params={"candidate_id": str(uuid4())}
    )

    assert response.status_code == 404, response.text
    assert response.json()["error"] == "not_found"


@pytest.mark.parametrize("params", [{}, {"candidate_id": "invalido"}])
def test_funnel_requires_valid_candidate_id(
    api_client: TestClient, params: dict[str, str]
) -> None:
    response = api_client.get("/analytics/funnel", params=params)

    assert response.status_code == 422, response.text
