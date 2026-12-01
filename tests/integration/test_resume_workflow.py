"""Verifica a adaptação de currículo até o download com provedor simulado."""

import json

import pytest
from fastapi.testclient import TestClient

from app.api import dependencies
from app.llm.providers import FakeLLMProvider, LLMResponse


def test_exports_only_approved_resume_with_verified_evidence(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    candidate = api_client.post(
        "/candidates",
        json={
            "name": "Perfil sintético",
            "resume_text": "## Experiência\n- Automatizei rotinas com Python.",
        },
    )
    assert candidate.status_code == 201, candidate.text
    path = f"/candidates/{candidate.json()['id']}"
    structure_path = f"{path}/resume-structure"
    preview = api_client.get(structure_path)
    assert preview.status_code == 200, preview.text
    structure = preview.json()
    revision = structure["revision"]
    excerpt = structure["sections"][0]["excerpts"][0]
    confirmation = api_client.put(
        f"{structure_path}/confirmation", json={"revision": revision}
    )
    assert confirmation.status_code == 200, confirmation.text
    assert confirmation.json()["confirmed"] is True

    job = api_client.post(
        "/jobs",
        json={
            "title": "Vaga sintética de dados",
            "company": "Empresa Exemplo",
            "description": "Requisitos: Python e Kubernetes.",
            "url": "https://example.com/vagas/f5-t06",
        },
    )
    assert job.status_code == 201, job.text
    context = {"revision": revision, "job_id": job.json()["job"]["id"]}
    response = {
        "suggestions": [
            {
                "type": "destacar",
                "excerpt_id": excerpt["id"],
                "quote": "rotinas com Python",
                "proposal": "Destacar o trecho citado.",
            },
            {
                "type": "reescrever",
                "excerpt_id": excerpt["id"],
                "quote": "rotinas com Python",
                "proposal": "- Automatizei rotinas com Python e Kubernetes.",
            },
        ]
    }
    provider = FakeLLMProvider(response=LLMResponse(text=json.dumps(response)))
    monkeypatch.setattr(dependencies, "build_llm_provider", lambda _: provider)

    generated = api_client.post(f"{structure_path}/suggestions", json=context)
    assert generated.status_code == 200, generated.text
    verified, invented = generated.json()["suggestions"]
    assert verified["validation"] == "preserva_evidencia"
    assert invented["validation"] == "requer_revisao"
    assert verified["evidence"] == invented["evidence"] == excerpt

    selected, unsupported = [
        {
            "type": suggestion["type"],
            "excerpt_id": suggestion["evidence"]["id"],
            "proposal": suggestion["proposal"],
        }
        for suggestion in (verified, invented)
    ]
    versions_path = f"{path}/resume-versions"
    refused = api_client.post(
        versions_path, json={**context, "suggestions": [selected, unsupported]}
    )
    assert refused.status_code == 422, refused.text
    assert api_client.get(versions_path).json() == []

    draft = api_client.post(versions_path, json={**context, "suggestions": [selected]})
    assert draft.status_code == 201, draft.text
    version = draft.json()
    assert version["status"] == "rascunho"
    assert version["source_revision"] == revision
    assert version["job_id"] == context["job_id"]
    assert version["suggestions"] == [verified]
    assert "+- **Automatizei rotinas com Python.**" in version["diff"]

    version_path = f"{versions_path}/{version['id']}"
    export_path = f"{version_path}/export"
    blocked = api_client.get(export_path)
    assert blocked.status_code == 409, blocked.text
    approved = api_client.put(f"{version_path}/decision", json={"status": "aprovada"})
    assert approved.status_code == 200, approved.text
    assert approved.json()["status"] == "aprovada"
    assert approved.json()["decided_at"]

    exported = api_client.get(export_path)
    assert exported.status_code == 200, exported.text
    assert exported.headers["Content-Type"] == "text/markdown; charset=utf-8"
    assert (
        exported.content
        == "## Experiência\n- **Automatizei rotinas com Python.**".encode()
    )
