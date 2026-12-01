"""Confere as páginas Streamlit contra o FastAPI e o PostgreSQL da suíte."""

from pathlib import Path
from uuid import UUID

import httpx
import pytest
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[2] / "streamlit_app.py"


@pytest.fixture
def dashboard_transport(api_client: TestClient, monkeypatch: pytest.MonkeyPatch):
    """Encaminha o HTTP do painel ao mesmo FastAPI usado pelos testes de API."""
    monkeypatch.setenv("JOBPILOT_API_URL", "http://testserver")

    def request(
        method: str, url: httpx.URL, *, params=None, json=None, **kwargs: object
    ) -> httpx.Response:
        return api_client.request(method, str(url), params=params, json=json)

    monkeypatch.setattr(httpx, "request", request)
    return request


def _candidate(client: TestClient) -> str:
    created = client.post("/candidates", json={"name": "Ana", "resume_text": "Dados."})
    assert created.status_code == 201, created.text
    return created.json()["id"]


def _job(client: TestClient, title: str, slug: str, description: str = "") -> str:
    created = client.post(
        "/jobs",
        json={
            "title": title,
            "company": "Empresa Teste",
            "url": f"https://example.com/{slug}",
            "description": description,
        },
    )
    assert created.status_code == 201, created.text
    return created.json()["job"]["id"]


def _page(name: str, candidate_id: str | None = None) -> AppTest:
    page = (
        AppTest.from_file(str(APP), default_timeout=15)
        .switch_page(f"dashboard/pages/{name}.py")
        .run()
    )
    if candidate_id is not None:
        page.text_input(key="candidate_id").set_value(candidate_id).run()
    assert not page.exception
    return page


def test_jobs_page_search_resets_pagination(
    api_client: TestClient, dashboard_transport
) -> None:
    _job(api_client, "Vaga de segurança", "seguranca")
    for number in range(20):
        _job(api_client, f"Analista de dados {number}", f"dados-{number}")

    page = _page("vagas")
    assert all("segurança" not in item.value for item in page.text)
    page.button(key="jobs_offset_next").click().run()
    assert not page.exception
    assert any("Vaga de segurança" in item.value for item in page.text)

    page.text_input(key="jobs_query").set_value("Analista de dados 19").run()
    assert not page.exception
    assert any("Analista de dados 19" in item.value for item in page.text)
    assert not any("segurança" in item.value for item in page.text)


def test_ranking_explains_match_and_groups_evidence(
    api_client: TestClient, dashboard_transport
) -> None:
    candidate_id = _candidate(api_client)
    prefix = f"/candidates/{candidate_id}"
    assert (
        api_client.post(
            f"{prefix}/skills", json={"canonical_name": "Postgres"}
        ).status_code
        == 201
    )
    job_id = _job(
        api_client,
        "Analista de dados",
        "ranking",
        "Requisitos: PostgreSQL e Docker. Diferenciais: Kubernetes.",
    )
    assert (
        api_client.post(
            f"{prefix}/matches/{job_id}", json={"confirmed_absent": ["Docker"]}
        ).status_code
        == 200
    )

    page = _page("ranking", candidate_id)
    assert page.dataframe[0].value.iloc[0]["Pontuação"] == "35,0%"
    page.selectbox[0].select(UUID(job_id)).run()
    assert not page.exception
    assert page.metric[0].value == "35,0%"
    assert [item.value for item in page.subheader] == [
        "Atendidos",
        "Ausentes",
        "Não confirmados",
    ]
    evidence = [item.value for item in page.text]
    assert any("PostgreSQL" in text for text in evidence)
    assert any("Docker" in text for text in evidence)
    assert any("Kubernetes" in text for text in evidence)
    assert "Habilidade no perfil: Postgres" in evidence


def test_applications_page_persists_only_allowed_transitions(
    api_client: TestClient, dashboard_transport, monkeypatch: pytest.MonkeyPatch
) -> None:
    candidate_id = _candidate(api_client)
    job_id = _job(api_client, "Analista de dados", "candidatura")
    collection = f"/candidates/{candidate_id}/applications"
    created = api_client.post(collection, json={"job_id": job_id})
    assert created.status_code == 201, created.text
    application_id = created.json()["id"]
    path = f"{collection}/{application_id}"

    def select_application(page: AppTest) -> AppTest:
        return page.selectbox[1].select(UUID(application_id)).run()

    page = select_application(_page("candidaturas", candidate_id))
    assert not page.exception
    assert page.selectbox[2].options == ["Planejada", "Rejeitada", "Encerrada"]
    page.selectbox[2].select("planejada")
    page.button[0].click().run()
    assert not page.exception
    assert page.success[0].value == "Status atualizado."
    detail = api_client.get(path).json()
    assert detail["status"] == "planejada"
    assert detail["status_history"][-1]["to_status"] == "planejada"

    def close_before_patch(
        method: str, url: httpx.URL, **kwargs: object
    ) -> httpx.Response:
        if method == "PATCH":
            assert (
                api_client.patch(path, json={"status": "encerrada"}).status_code == 200
            )
        return dashboard_transport(method, url, **kwargs)

    monkeypatch.setattr(httpx, "request", close_before_patch)
    page = select_application(page)
    page.selectbox[2].select("aplicada")
    page.button[0].click().run()
    assert not page.exception
    assert "recusou a alteração" in page.error[0].value
    assert api_client.get(path).json()["status"] == "encerrada"

    page.run()
    assert not page.exception
    assert not page.button
    assert "status terminal" in page.info[0].value
