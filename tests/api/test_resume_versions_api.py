"""Verifica rascunhos, decisões e histórico com o PostgreSQL migrado."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from typing import Any
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

_SOURCE = "## Experiência\r\n- Contexto de teste.\r\n\r\n- Mantive   rotinas em Python."


def _confirmed_profile(
    client: TestClient, *, confirm: bool = True
) -> tuple[str, dict[str, Any]]:
    created = client.post(
        "/candidates", json={"name": "Perfil sintético", "resume_text": _SOURCE}
    )
    assert created.status_code == 201, created.text
    path = f"/candidates/{created.json()['id']}"
    preview = client.get(f"{path}/resume-structure").json()
    if confirm:
        response = client.put(
            f"{path}/resume-structure/confirmation",
            json={"revision": preview["revision"]},
        )
        assert response.status_code == 200, response.text
        preview = response.json()
    return path, preview


def _draft(
    client: TestClient, path: str, revision: str, **fields: Any
) -> dict[str, Any]:
    response = client.post(
        f"{path}/resume-versions",
        json={"revision": revision, "suggestions": [], **fields},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_resume_version_keeps_content_diff_and_decision_in_history(
    api_client: TestClient,
) -> None:
    path, preview = _confirmed_profile(api_client)
    versions = f"{path}/resume-versions"
    evidence = preview["sections"][0]["excerpts"][1]
    selected = [
        {"type": kind, "proposal": proposal, "excerpt_id": evidence["id"]}
        for kind, proposal in [
            ("reordenar", "Mover o trecho para o início da seção."),
            ("reescrever", "- Mantive rotinas em Python."),
            ("destacar", "Destacar o trecho citado."),
        ]
    ]
    original = _draft(api_client, path, preview["revision"], suggestions=selected)
    original_url = f"{versions}/{original['id']}"

    assert original["status"] == "rascunho"
    assert original["decided_at"] is None
    assert original["content"] == (
        "## Experiência\r\n- **Mantive rotinas em Python.**\r\n\r\n- Contexto de teste."
    )
    assert original["diff"][0] == "--- curriculo-base"
    assert "+- **Mantive rotinas em Python.**" in original["diff"]
    assert all(item["evidence"] == evidence for item in original["suggestions"])
    assert api_client.get(original_url).json() == original

    approve = {"status": "aprovada"}
    approved = api_client.put(f"{original_url}/decision", json=approve)
    assert approved.status_code == 200, approved.text
    approved_body = approved.json()
    assert approved_body["status"] == "aprovada"
    assert approved_body["decided_at"]
    assert approved_body["content"] == original["content"]
    assert approved_body["diff"] == original["diff"]
    assert (
        api_client.put(f"{original_url}/decision", json=approve).json() == approved_body
    )
    conflict = api_client.put(f"{original_url}/decision", json={"status": "rejeitada"})
    assert conflict.status_code == 409

    child = _draft(
        api_client, path, preview["revision"], parent_version_id=original["id"]
    )
    child_url = f"{versions}/{child['id']}"
    assert child["parent_version_id"] == original["id"]
    assert child["content"] == _SOURCE
    assert child["diff"][0] == f"--- {original['id']}"
    rejected = api_client.put(f"{child_url}/decision", json={"status": "rejeitada"})
    assert rejected.status_code == 200, rejected.text
    assert rejected.json()["status"] == "rejeitada"

    edited = api_client.patch(path, json={"resume_text": "Texto base atualizado."})
    assert edited.status_code == 200, edited.text
    assert api_client.get(original_url).json() == approved_body
    assert api_client.get(child_url).json() == rejected.json()
    history = api_client.get(versions).json()
    assert [item["id"] for item in history] == [child["id"], original["id"]]
    assert all("content" not in item and "diff" not in item for item in history)

    assert api_client.delete(path).status_code == 204
    assert api_client.get(original_url).status_code == 404
    assert api_client.get(versions).status_code == 404


@pytest.mark.parametrize(
    "invalid",
    [
        "status",
        "content",
        "unconfirmed",
        "stale",
        "unsupported",
        "unknown_excerpt",
        "duplicate",
        "heading",
    ],
)
def test_resume_draft_rejects_invalid_state_or_suggestions(
    api_client: TestClient, invalid: str
) -> None:
    path, preview = _confirmed_profile(api_client, confirm=invalid != "unconfirmed")
    route = f"{path}/resume-versions"
    proposal = {
        "type": "destacar",
        "excerpt_id": preview["sections"][0]["excerpts"][0]["id"],
        "proposal": "Destacar o trecho citado.",
    }
    payload: dict[str, Any] = {"revision": preview["revision"], "suggestions": []}
    if invalid == "status":
        payload["status"] = "aprovada"
    elif invalid == "content":
        payload["content"] = "Texto que contorna a seleção."
    elif invalid == "stale":
        payload["revision"] = "a" * 64
    elif invalid == "unsupported":
        payload["suggestions"] = [
            {
                **proposal,
                "type": "reescrever",
                "proposal": "Trabalhei na Empresa Horizonte.",
            }
        ]
    elif invalid == "unknown_excerpt":
        payload["suggestions"] = [{**proposal, "excerpt_id": str(uuid4())}]
    elif invalid == "duplicate":
        payload["suggestions"] = [proposal, proposal]
    elif invalid == "heading":
        payload["suggestions"] = [
            {
                "type": "reordenar",
                "excerpt_id": preview["sections"][0]["heading"]["id"],
                "proposal": "Mover o trecho para o início da seção.",
            }
        ]

    response = api_client.post(route, json=payload)

    assert response.status_code == (409 if invalid in {"unconfirmed", "stale"} else 422)
    assert api_client.get(route).json() == []


def test_resume_version_scopes_parent_and_decision_to_candidate(
    api_client: TestClient,
) -> None:
    owner, original = _confirmed_profile(api_client)
    other, other_preview = _confirmed_profile(api_client)
    parent = _draft(api_client, owner, original["revision"])
    route = f"{other}/resume-versions"
    wrong_candidate = f"{route}/{parent['id']}"

    assert api_client.get(wrong_candidate).status_code == 404
    assert (
        api_client.put(
            f"{wrong_candidate}/decision", json={"status": "aprovada"}
        ).status_code
        == 404
    )
    response = api_client.post(
        route,
        json={
            "revision": other_preview["revision"],
            "suggestions": [],
            "parent_version_id": parent["id"],
        },
    )
    assert response.status_code == 404
    assert api_client.get(route).json() == []


def test_resume_version_links_existing_job(api_client: TestClient) -> None:
    path, preview = _confirmed_profile(api_client)
    route = f"{path}/resume-versions"
    payload = {
        "revision": preview["revision"],
        "suggestions": [],
        "job_id": str(uuid4()),
    }
    assert api_client.post(route, json=payload).status_code == 404
    job = api_client.post(
        "/jobs",
        json={
            "title": "Vaga sintética",
            "company": "Exemplo",
            "url": "https://example.com/f5-t04",
        },
    )
    assert job.status_code == 201, job.text
    job_id = job.json()["job"]["id"]
    version = _draft(api_client, path, preview["revision"], job_id=job_id)
    assert version["job_id"] == job_id
    assert version["content"] == _SOURCE
    assert version["diff"] == []


def test_resume_version_serializes_competing_decisions(api_client: TestClient) -> None:
    path, preview = _confirmed_profile(api_client)
    version = _draft(api_client, path, preview["revision"])
    route = f"{path}/resume-versions/{version['id']}"
    barrier = Barrier(2, timeout=10)

    def decide(status: str) -> tuple[int, str]:
        barrier.wait()
        response = api_client.put(f"{route}/decision", json={"status": status})
        return response.status_code, status

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(decide, ["aprovada", "rejeitada"]))

    assert sorted(code for code, _ in results) == [200, 409]
    winner = next(status for code, status in results if code == 200)
    final = api_client.get(route).json()
    assert final["status"] == winner
    assert final["decided_at"]


def test_export_downloads_exact_approved_markdown(api_client: TestClient) -> None:
    path, preview = _confirmed_profile(api_client)
    excerpt = preview["sections"][0]["excerpts"][0]
    version = _draft(
        api_client,
        path,
        preview["revision"],
        suggestions=[
            {
                "type": "destacar",
                "excerpt_id": excerpt["id"],
                "proposal": "Destacar o trecho citado.",
            }
        ],
    )
    version_id = version["id"]
    route = f"{path}/resume-versions/{version_id}"
    approved = api_client.put(f"{route}/decision", json={"status": "aprovada"})
    assert approved.status_code == 200, approved.text
    updated = api_client.patch(path, json={"resume_text": "Currículo base atualizado."})
    assert updated.status_code == 200, updated.text

    exported = api_client.get(f"{route}/export")

    assert exported.status_code == 200
    assert exported.content == approved.json()["content"].encode("utf-8")
    assert b"- **Contexto de teste.**\r\n" in exported.content
    assert exported.headers["Content-Type"] == "text/markdown; charset=utf-8"
    assert (
        exported.headers["Content-Disposition"]
        == f'attachment; filename="curriculo-{version_id}.md"'
    )
    assert exported.headers["Cache-Control"] == "no-store"
    assert exported.headers["X-Content-Type-Options"] == "nosniff"

    other, _ = _confirmed_profile(api_client)
    assert (
        api_client.get(f"{other}/resume-versions/{version_id}/export").status_code
        == 404
    )
    assert api_client.get(f"{path}/resume-versions/{uuid4()}/export").status_code == 404


@pytest.mark.parametrize("rejected", [False, True], ids=["rascunho", "rejeitada"])
def test_export_refuses_versions_without_approval(
    api_client: TestClient, rejected: bool
) -> None:
    path, preview = _confirmed_profile(api_client)
    version = _draft(api_client, path, preview["revision"])
    route = f"{path}/resume-versions/{version['id']}"
    if rejected:
        result = api_client.put(f"{route}/decision", json={"status": "rejeitada"})
        assert result.status_code == 200, result.text

    response = api_client.get(f"{route}/export")

    assert response.status_code == 409
    assert response.json()["error"] == "conflict"
    assert "Content-Disposition" not in response.headers
    assert _SOURCE.splitlines()[0] not in response.text
