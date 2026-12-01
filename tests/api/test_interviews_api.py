"""Verifica o CRUD de entrevistas e seu vínculo no PostgreSQL."""

from pathlib import Path
from uuid import UUID

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, inspect
from sqlalchemy.orm import Session

from app.models import Interview


def _application(client: TestClient, candidate_id: str, slug: str) -> str:
    job = client.post(
        "/jobs",
        json={
            "title": f"Analista {slug}",
            "company": "Empresa Teste",
            "url": f"https://example.com/{slug}",
        },
    )
    assert job.status_code == 201, job.text
    saved = client.post(
        f"/candidates/{candidate_id}/applications",
        json={"job_id": job.json()["job"]["id"]},
    )
    assert saved.status_code == 201, saved.text
    return str(saved.json()["id"])


def _candidate(client: TestClient, name: str) -> str:
    created = client.post("/candidates", json={"name": name, "resume_text": "Dados."})
    assert created.status_code == 201, created.text
    return str(created.json()["id"])


@pytest.fixture
def collection(api_client: TestClient) -> str:
    """Cria somente a candidatura usada como base dos testes de entrevista."""
    candidate = _candidate(api_client, "Ana")
    application = _application(api_client, candidate, "primeira")
    return f"/candidates/{candidate}/applications/{application}/interviews"


def test_interview_crud_keeps_application_status(
    api_client: TestClient, collection: str
) -> None:
    first = api_client.post(
        collection,
        json={
            "scheduled_at": "2026-12-03T09:30:00-03:00",
            "type": "  Técnica  ",
            "notes": "Revisar Python.",
        },
    )
    assert first.status_code == 201, first.text
    data = first.json()
    assert data["type"] == "Técnica"
    assert data["scheduled_at"] == "2026-12-03T12:30:00Z"
    item = f"{collection}/{data['id']}"
    assert api_client.get(item).json() == data
    assert data["application_id"] == collection.split("/")[-2]

    earlier = api_client.post(
        collection, json={"scheduled_at": "2026-12-02T11:00:00Z", "type": "Triagem"}
    )
    assert earlier.status_code == 201, earlier.text
    assert [entry["id"] for entry in api_client.get(collection).json()] == [
        earlier.json()["id"],
        data["id"],
    ]

    changed = api_client.patch(
        item, json={"notes": None, "outcome": "Retorno pendente"}
    )
    assert changed.status_code == 200, changed.text
    assert changed.json() == {**data, "notes": None, "outcome": "Retorno pendente"}

    rescheduled = api_client.patch(
        item, json={"scheduled_at": "2026-12-04T09:30:00-03:00"}
    )
    assert rescheduled.status_code == 200, rescheduled.text
    assert rescheduled.json()["scheduled_at"] == "2026-12-04T12:30:00Z"
    assert api_client.get(item).json() == rescheduled.json()
    assert api_client.delete(item).status_code == 204
    assert api_client.get(item).status_code == 404
    assert (
        api_client.get(collection.removesuffix("/interviews")).json()["status"]
        == "salva"
    )


def test_interviews_are_scoped_and_cascade_on_candidate_delete(
    api_client: TestClient, collection: str, test_engine: Engine
) -> None:
    candidate = collection.split("/")[2]
    other = _candidate(api_client, "Beatriz")
    second_application = _application(api_client, candidate, "segunda")
    origin = api_client.post(
        collection, json={"scheduled_at": "2026-12-02T11:00:00Z", "type": "Triagem"}
    )
    assert origin.status_code == 201, origin.text
    interview_id = origin.json()["id"]

    assert api_client.get(collection.replace(candidate, other)).status_code == 404
    other_application_path = f"/candidates/{candidate}/applications/{second_application}/interviews/{interview_id}"
    assert api_client.get(other_application_path).status_code == 404
    assert (
        api_client.patch(other_application_path, json={"outcome": "X"}).status_code
        == 404
    )
    assert api_client.delete(other_application_path).status_code == 404

    assert api_client.delete(f"/candidates/{candidate}").status_code == 204
    with Session(test_engine) as db:
        assert db.get(Interview, UUID(interview_id)) is None


@pytest.mark.parametrize(
    "payload",
    [
        {"scheduled_at": "2026-12-02T11:00:00", "type": "Triagem"},
        {"scheduled_at": "2026-12-02T11:00:00Z", "type": "   "},
        {"scheduled_at": "2026-12-02T11:00:00Z", "type": "T\x00écnica"},
    ],
)
def test_interview_requires_timezone_and_valid_type(
    api_client: TestClient, collection: str, payload: dict[str, str]
) -> None:
    assert api_client.post(collection, json=payload).status_code == 422
    assert api_client.get(collection).json() == []


@pytest.mark.parametrize("field", ["scheduled_at", "type"])
def test_interview_patch_rejects_explicit_null_for_required_fields(
    api_client: TestClient, collection: str, field: str
) -> None:
    created = api_client.post(
        collection, json={"scheduled_at": "2026-12-02T11:00:00Z", "type": "Triagem"}
    )
    assert created.status_code == 201, created.text
    item = f"{collection}/{created.json()['id']}"
    assert api_client.patch(item, json={field: None}).status_code == 422
    assert api_client.get(item).json() == created.json()


def test_interviews_migration_round_trip(test_engine: Engine) -> None:
    config = Config(str(Path(__file__).resolve().parents[2] / "alembic.ini"))
    config.set_main_option(
        "sqlalchemy.url",
        test_engine.url.render_as_string(hide_password=False).replace("%", "%%"),
    )
    try:
        command.downgrade(config, "000000000010")
        assert not inspect(test_engine).has_table("interviews")
        assert inspect(test_engine).has_table("applications")
    finally:
        command.upgrade(config, "head")
    assert inspect(test_engine).has_table("interviews")
