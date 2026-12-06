"""Percorre o fluxo da importação ao funil com um perfil e uma vaga sintéticos."""

import json
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

from app.api import dependencies
from app.llm.providers import FakeLLMProvider, LLMResponse

pytestmark = pytest.mark.usefixtures("dashboard_transport")


def test_product_flow_from_import_to_application_funnel(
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
    candidate_id = candidate.json()["id"]
    path = f"/candidates/{candidate_id}"
    skill = api_client.post(f"{path}/skills", json={"canonical_name": "Python"})
    assert skill.status_code == 201, skill.text

    analysis_calls: list[str] = []

    class AnalysisProvider:
        name = "fake"
        model = "teste-fluxo-final"

        def complete(self, *, system_prompt: str, user_prompt: str) -> LLMResponse:
            job_id = json.loads(user_prompt)["job_id"]
            analysis_calls.append(job_id)
            return LLMResponse(
                text=json.dumps(
                    {
                        "job_id": job_id,
                        "matched_skills": [],
                        "missing_skills": [],
                        "unknown_requirements": [],
                        "evidence": [],
                        "recommendation": "Revisar.",
                        "explanation": "Resposta sintética.",
                    }
                )
            )

    monkeypatch.setattr(
        dependencies, "build_llm_provider", lambda _: AnalysisProvider()
    )
    run_id = str(uuid4())
    csv = (
        "title,company,description,url,work_mode\n"
        "Analista de dados,Empresa Exemplo,Requisitos: Python.,https://example.com/vagas/f7-t04,remoto\n"
    )
    imported = api_client.post(
        "/pipeline/runs",
        params={"work_mode": "remoto"},
        data={
            "run_id": run_id,
            "candidate_id": candidate_id,
            "source": "teste",
            "llm_enabled": "true",
        },
        files={"file": ("vagas.csv", csv.encode(), "text/csv")},
    )
    assert imported.status_code == 200, imported.text
    run = imported.json()
    assert run["status"] == "completed" and run["errors"] == []
    assert run["counters"]["imported"] == run["counters"]["analyzed"] == 1
    (recommendation,) = run["recommendations_for_review"]
    job_id = recommendation["job_id"]
    assert analysis_calls == run["state_snapshot"]["analyzed_ids"] == [job_id]
    assert api_client.get(f"/pipeline/runs/{run_id}").json() == run
    catalog = api_client.get("/jobs", params={"work_mode": "remoto", "source": "teste"})
    assert catalog.status_code == 200, catalog.text
    assert [item["id"] for item in catalog.json()["items"]] == [job_id]
    assert api_client.get(f"{path}/applications").json() == []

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

    context = {"revision": revision, "job_id": job_id}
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
    assert api_client.get(f"{path}/applications").json() == []

    # A candidatura só entra no funil depois das ações explícitas do usuário.
    saved = api_client.post(f"{path}/jobs/{job_id}/save")
    assert saved.status_code == 201, saved.text
    application_path = f"{path}/applications/{saved.json()['id']}"
    for status in ("planejada", "aplicada", "entrevista"):
        updated = api_client.patch(application_path, json={"status": status})
        assert updated.status_code == 200, updated.text
    detail = api_client.get(application_path)
    assert detail.status_code == 200, detail.text
    assert detail.json()["job_id"] == job_id
    assert [entry["to_status"] for entry in detail.json()["status_history"]] == [
        "salva",
        "planejada",
        "aplicada",
        "entrevista",
    ]
    interview = api_client.post(
        f"{application_path}/interviews",
        json={"scheduled_at": "2027-01-10T15:00:00Z", "type": "Técnica"},
    )
    assert interview.status_code == 201, interview.text
    assert api_client.get(f"{application_path}/interviews").json() == [interview.json()]

    dashboard = api_client.get(
        "/analytics/dashboard", params={"candidate_id": candidate_id}
    )
    assert dashboard.status_code == 200, dashboard.text
    assert dashboard.json()["funnel"]["counts"] == {
        "saved": 1,
        "planned": 1,
        "applied": 1,
        "responded": 1,
        "interviewed": 1,
        "offered": 0,
    }
    app = Path(__file__).resolve().parents[2] / "streamlit_app.py"
    page = (
        AppTest.from_file(str(app), default_timeout=15)
        .switch_page("dashboard/pages/analytics.py")
        .run()
    )
    page.text_input(key="candidate_id").set_value(candidate_id).run()
    assert not page.exception and not page.error
    assert [metric.value for metric in page.metric] == ["100,0%", "100,0%", "0,0%"]
