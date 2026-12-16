"""Confere as páginas Streamlit contra o FastAPI e o PostgreSQL da suíte."""

import json
from datetime import UTC, date, datetime, time
from pathlib import Path
from unittest.mock import MagicMock
from uuid import UUID

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import Engine, func, select, update
from sqlalchemy.orm import Session
from streamlit.testing.v1 import AppTest

from app.collectors import http
from app.core.config import settings
from app.models import Application, ImportBatch, Job, JobSkill, Skill, SourceQuota

APP = Path(__file__).resolve().parents[2] / "streamlit_app.py"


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


def test_external_jobs_require_explicit_search_and_expire_on_rerun(
    dashboard_transport,
    test_engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    provider = MagicMock()
    monkeypatch.setattr(http, "HTTPSConnection", provider)
    monkeypatch.setattr(settings, "remotive_enabled", False)
    monkeypatch.setattr(settings, "remotive_daily_limit", 1)
    monkeypatch.setattr(settings, "jooble_enabled", False)
    monkeypatch.setattr(settings, "adzuna_enabled", False)
    page = _page("vagas")
    page.radio[0].set_value("Fontes externas").run()
    assert not page.exception
    assert any("REMOTIVE_ENABLED" in item.value for item in page.text)
    assert all(button.label != "Buscar nas fontes" for button in page.button)
    monkeypatch.setattr(settings, "remotive_enabled", True)
    page.run()
    assert page.multiselect[0].options == ["Remotive"]
    assert any("Jooble · Desativada" in item.value for item in page.text)
    assert any("Adzuna · Desativada" in item.value for item in page.text)
    page.multiselect[0].set_value([])
    page.button[0].click().run()
    assert any("Selecione uma fonte" in item.value for item in page.info)
    provider.assert_not_called()
    page.text_input(key="candidate_id").set_value("perfil-local-privado").run()
    page.multiselect[0].set_value(["remotive"])
    next(
        field for field in page.text_input if field.label == "Palavras-chave"
    ).set_value("dados")
    url = "https://remotive.com/remote-jobs/software-dev/analista-123"
    reply = provider.return_value.getresponse.return_value.__enter__.return_value
    reply.status = 200
    reply.read.return_value = json.dumps(
        {
            "jobs": [
                {
                    "title": "Vaga transitória",
                    "url": url,
                    "description": "<script>oculto</script><p>Descrição fictícia</p>",
                },
                {"title": "Sem URL"},
            ]
        }
    ).encode()
    page.button[0].click().run()
    assert not page.exception
    assert any(item.value == "Vaga transitória" for item in page.text), [
        item.value
        for item in (*page.text, *page.info, *page.error, *page.warning, *page.caption)
    ]
    assert any(item.value == "Descrição fictícia" for item in page.text)
    assert any(
        "Vagas exibidas: 1 · Anúncios descartados: 1" in c.value for c in page.caption
    )
    link = page.get("link_button")[0].proto
    assert link.url == url and "Remotive" in link.label
    _, target = provider.return_value.request.call_args.args
    assert "search=dados" in target and "perfil-local-privado" not in target
    page.run()
    assert all("Vaga transitória" not in item.value for item in page.text)
    page.button[0].click().run()
    assert any("Limite da fonte" in item.value for item in page.warning)
    assert provider.call_count == 1
    with Session(test_engine) as db:
        assert db.scalar(select(func.count()).select_from(Job)) == 0
        assert db.scalar(select(func.count()).select_from(ImportBatch)) == 0
        assert len(db.scalars(select(SourceQuota)).one().attempts) == 1


def test_external_search_reports_empty_page_alongside_unavailable_source(
    dashboard_transport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def request(method: str, url: httpx.URL, **kwargs: object) -> httpx.Response:
        result = dashboard_transport(method, url, **kwargs)
        if url.path == "/sources":
            # A disponibilidade pode mudar entre a abertura do formulário e o envio.
            sources = result.json() + [
                {
                    "source": "temporaria",
                    "label": "Temporária",
                    "state": "available",
                    "detail": "Fonte sintética de teste.",
                }
            ]
            return httpx.Response(200, json=sources)
        return result

    monkeypatch.setattr(settings, "remotive_enabled", True)
    monkeypatch.setattr(httpx, "request", request)
    provider = MagicMock()
    reply = provider.return_value.getresponse.return_value.__enter__.return_value
    reply.status = 200
    reply.read.return_value = b'{"jobs":[]}'
    monkeypatch.setattr(http, "HTTPSConnection", provider)
    page = _page("vagas").radio[0].set_value("Fontes externas").run()
    page.button[0].click().run()
    assert not page.exception
    assert any("Temporária" in item.value for item in page.warning)
    assert any("não encontrou vagas" in item.value for item in page.info)
    assert any(item.value == "Remotive" for item in page.subheader)
    provider.assert_called_once()


def test_jooble_selection_saves_through_fastapi_and_can_be_tracked(
    api_client: TestClient, dashboard_transport, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "remotive_enabled", False)
    monkeypatch.setattr(settings, "jooble_enabled", True)
    monkeypatch.setattr(settings, "jooble_api_key", SecretStr("ficticia-no-painel"))
    provider = MagicMock()
    monkeypatch.setattr(http, "HTTPSConnection", provider)
    reply = provider.return_value.getresponse.return_value.__enter__.return_value
    reply.status = 200
    url = "https://br.jooble.org/jdp/81?ref=A%2fb"
    reply.read.return_value = json.dumps(
        {
            "totalCount": 1,
            "jobs": [
                {"title": "Dados", "company": "Empresa fictícia", "link": url, "id": 81}
            ],
        }
    ).encode()
    candidate = _candidate(api_client)
    page = _page("vagas", candidate)
    page.radio[0].set_value("Fontes externas").run()
    next(
        field for field in page.text_input if field.label == "Palavras-chave"
    ).set_value("dados")
    next(
        field for field in page.text_input if field.label.startswith("Localidade")
    ).set_value("Recife")
    next(
        button for button in page.button if button.label == "Buscar nas fontes"
    ).click().run()
    assert url in [link.proto.url for link in page.get("link_button")]
    assert "https://br.jooble.org/" in [
        link.proto.url for link in page.get("link_button")
    ]
    assert api_client.get("/jobs").json()["items"] == []
    next(
        button for button in page.button if button.label == "Salvar esta vaga"
    ).click().run()
    assert any("Vaga salva" in item.value for item in page.success)
    (saved,) = api_client.get("/jobs").json()["items"]
    assert saved["url"] == url
    page.radio[0].set_value("Catálogo local").run()
    next(
        button for button in page.button if button.label == "Acompanhar candidatura"
    ).click().run()
    assert any("página Candidaturas" in item.value for item in page.success)
    assert len(api_client.get(f"/candidates/{candidate}/applications").json()) == 1
    provider.assert_called_once()


def test_adzuna_renders_required_credit_and_original_redirect(
    dashboard_transport, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "remotive_enabled", False)
    monkeypatch.setattr(settings, "jooble_enabled", False)
    monkeypatch.setattr(settings, "adzuna_enabled", True)
    monkeypatch.setattr(settings, "adzuna_country", "br")
    monkeypatch.setattr(settings, "adzuna_app_id", SecretStr("id-sintetico"))
    monkeypatch.setattr(settings, "adzuna_app_key", SecretStr("chave-sintetica"))
    monkeypatch.setattr(settings, "adzuna_minute_limit", 2)
    monkeypatch.setattr(settings, "adzuna_daily_limit", 10)
    provider = MagicMock()
    monkeypatch.setattr(http, "HTTPSConnection", provider)
    page = _page("vagas").radio[0].set_value("Fontes externas").run()
    assert any("Adzuna · Em espera" in item.value for item in page.text)
    provider.assert_not_called()
    monkeypatch.setattr(settings, "adzuna_access_confirmed", True)
    page.run()
    reply = provider.return_value.getresponse.return_value.__enter__.return_value
    reply.status = 200
    redirect = "https://www.adzuna.com.br/jobs/land/ad/7?param=A%2fb"
    reply.read.return_value = json.dumps(
        {
            "count": 1,
            "results": [
                {
                    "title": "Anúncio Adzuna",
                    "redirect_url": redirect,
                    "description": "<b>Trecho</b>",
                }
            ],
        }
    ).encode()
    next(
        button for button in page.button if button.label == "Buscar nas fontes"
    ).click().run()
    assert not page.exception
    assert redirect in [link.proto.url for link in page.get("link_button")]
    (credit,) = page.get("html")
    assert "https://www.adzuna.com.br/" in credit.proto.body
    assert "min-width:116px;min-height:23px" in credit.proto.body
    assert all(button.label != "Salvar esta vaga" for button in page.button)
    provider.assert_called_once()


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
    assert not any(button.label == "Atualizar status" for button in page.button)
    assert any("status terminal" in item.value for item in page.info)


def _create_analytics_job(
    db: Session, slug: str, title: str, source: str, collected_at: datetime
) -> Job:
    url = f"https://example.com/analytics/{slug}"
    job = Job(
        title=title,
        company="Empresa Teste",
        source=source,
        url=url,
        canonical_url=url,
        fingerprint="a" * 64,
        collected_at=collected_at,
    )
    db.add(job)
    db.flush()
    return job


def test_dashboard_registers_edits_and_removes_interview(
    api_client: TestClient, dashboard_transport
) -> None:
    candidate_id = _candidate(api_client)
    job_id = _job(api_client, "Analista de dados", "entrevista")
    candidate_path = f"/candidates/{candidate_id}/applications"
    saved = api_client.post(candidate_path, json={"job_id": job_id})
    assert saved.status_code == 201, saved.text
    application_id = saved.json()["id"]
    path = f"{candidate_path}/{application_id}/interviews"

    page = _page("candidaturas", candidate_id)
    page.selectbox[1].select(UUID(application_id)).run()
    assert not page.exception

    def submit(label: str) -> None:
        next(button for button in page.button if button.label == label).click().run()
        assert not page.exception

    key = f"interview_create_{application_id}_0"
    page.text_input(key=f"{key}_type").set_value("Técnica")
    page.date_input(key=f"{key}_date").set_value(date(2026, 12, 3))
    page.time_input(key=f"{key}_time").set_value(time(14, 30))
    page.text_area(key=f"{key}_notes").set_value("Revisar Python.")
    submit("Registrar entrevista")
    assert page.success[0].value == "Entrevista registrada."
    created = api_client.get(path).json()[0]
    assert datetime.fromisoformat(created["scheduled_at"]) == datetime(
        2026, 12, 3, 14, 30, tzinfo=UTC
    )
    assert created["notes"] == "Revisar Python."
    interview_id = created["id"]

    page.text_input(key=f"interview_edit_{interview_id}_outcome").set_value("Concluída")
    submit("Salvar alterações")
    assert page.success[0].value == "Entrevista atualizada."
    assert api_client.get(f"{path}/{interview_id}").json()["outcome"] == "Concluída"

    submit("Excluir entrevista")
    assert "Confirme a exclusão" in page.warning[0].value
    assert api_client.get(f"{path}/{interview_id}").status_code == 200
    page.checkbox[0].check()
    submit("Excluir entrevista")
    assert page.success[0].value == "Entrevista excluída."
    assert api_client.get(path).json() == []


def _create_analytics_application(
    api_client: TestClient, candidate_id: str, job_id: UUID, *statuses: str
) -> UUID:
    collection = f"/candidates/{candidate_id}/applications"
    response = api_client.post(collection, json={"job_id": str(job_id)})
    assert response.status_code == 201, response.text
    application_id = response.json()["id"]
    for status in statuses:
        transition = api_client.patch(
            f"{collection}/{application_id}", json={"status": status}
        )
        assert transition.status_code == 200, transition.text
    return UUID(application_id)


def test_analytics_dashboard_uses_postgres_cohorts_in_charts(
    api_client: TestClient, dashboard_transport, test_engine: Engine
) -> None:
    day = date(2026, 1, 10)
    start = datetime.combine(day, time.min, UTC)
    end = datetime.combine(day, time.max, UTC)
    outside = datetime(2026, 1, 11, tzinfo=UTC)
    candidate_id = _candidate(api_client)
    other_id = _candidate(api_client)

    with Session(test_engine) as db:
        first = _create_analytics_job(db, "first", "Analista", "portal", start)
        second = _create_analytics_job(db, "second", "Engenheira", "indicacao", end)
        third = _create_analytics_job(db, "third", "Cientista", "manual", outside)
        duplicate = _create_analytics_job(db, "duplicate", "Analista", "portal", start)
        duplicate.duplicate_of_job_id = first.id
        python, sql = Skill(canonical_name="Python"), Skill(canonical_name="SQL")
        db.add_all([python, sql])
        db.flush()
        for job, skill in [
            (first, python),
            (first, sql),
            (second, sql),
            (third, python),
            (duplicate, python),
        ]:
            db.add(
                JobSkill(
                    job_id=job.id,
                    skill_id=skill.id,
                    requirement_type="obrigatorio",
                    confidence=1.0,
                    evidence_snippet=skill.canonical_name,
                    extraction_method="teste",
                )
            )
        first_id, second_id, third_id = first.id, second.id, third.id
        db.commit()

    sent = ("planejada", "aplicada")
    first_app = _create_analytics_application(
        api_client, candidate_id, first_id, *sent, "entrevista", "oferta"
    )
    second_app = _create_analytics_application(
        api_client, candidate_id, second_id, *sent
    )
    outside_app = _create_analytics_application(
        api_client, candidate_id, third_id, *sent, "entrevista"
    )
    other_app = _create_analytics_application(
        api_client, other_id, second_id, *sent, "entrevista"
    )
    with Session(test_engine) as db:
        for application_id, timestamp in [
            (first_app, start),
            (second_app, end),
            (outside_app, outside),
            (other_app, start),
        ]:
            db.execute(
                update(Application)
                .where(Application.id == application_id)
                .values(created_at=timestamp)
            )
        db.commit()
    archived = api_client.post(f"/jobs/{first_id}/archive")
    assert archived.status_code == 200, archived.text

    response = api_client.get(
        "/analytics/dashboard",
        params={
            "candidate_id": candidate_id,
            "start_date": day.isoformat(),
            "end_date": day.isoformat(),
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["funnel"]["counts"] == {
        "saved": 2,
        "planned": 2,
        "applied": 2,
        "responded": 1,
        "interviewed": 1,
        "offered": 1,
    }
    assert data["skill_demand"] == [
        {"skill": "SQL", "jobs": 2},
        {"skill": "Python", "jobs": 1},
    ]
    assert {
        group["group"]: group["rates"]["offer"]
        for group in data["performance"]["by_source"]
    } == {"portal": 1.0, "indicacao": 0.0}
    assert {
        group["group"]: group["rates"]["interview"]
        for group in data["performance"]["by_role"]
    } == {"Analista": 1.0, "Engenheira": 0.0}
    assert {
        group["group"]: group["rates"]["response"]
        for group in data["performance"]["by_skill"]
    } == {"Python": 1.0, "SQL": 0.5}

    page = _page("analytics", candidate_id)
    page.date_input(key="analytics_start").set_value(day)
    page.date_input(key="analytics_end").set_value(day).run()
    assert not page.exception
    assert [metric.value for metric in page.metric] == ["50,0%", "50,0%", "50,0%"]
    assert [chart.proto.alt for chart in page.get("vega_lite_chart")] == [
        "Candidaturas por marco do funil",
        "Dez competências mais demandadas por número de vagas coletadas",
        "Taxas de resposta, entrevista e oferta por fonte",
    ]
    page.selectbox(key="analytics_dimension").select("Competência").run()
    assert not page.exception
    assert dict(
        zip(
            page.dataframe[0].value["Competência"],
            page.dataframe[0].value["Resposta (%)"],
            strict=True,
        )
    ) == {"Python": 100.0, "SQL": 50.0}

    page.date_input(key="analytics_end").set_value(date(2026, 1, 9)).run()
    assert not page.exception
    assert "data inicial" in page.error[0].value
