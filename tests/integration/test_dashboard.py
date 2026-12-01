"""Exercita a navegação e a verificação de saúde no painel Streamlit."""

from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.api import ApiConnectionError, DashboardSettings, check_api_health

APP = Path(__file__).resolve().parents[2] / "streamlit_app.py"
CONNECTION_PAGE = "dashboard/pages/conexao.py"


def test_dashboard_reads_api_url_from_env_file_or_process(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("JOBPILOT_API_URL", raising=False)
    assert DashboardSettings().jobpilot_api_url == "http://127.0.0.1:8000"

    (tmp_path / ".env").write_text(
        "JOBPILOT_API_URL=http://api:9000\nDATABASE_URL=ignored\n", encoding="utf-8"
    )
    assert DashboardSettings().jobpilot_api_url == "http://api:9000"

    monkeypatch.setenv("JOBPILOT_API_URL", "https://example.test")
    assert DashboardSettings().jobpilot_api_url == "https://example.test"


def test_dashboard_navigates_and_retries_after_connection_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("JOBPILOT_API_URL", "https://example.test/jobpilot/")
    available = False
    requests: list[httpx.URL] = []

    def request(method: str, url: httpx.URL, **kwargs: object) -> httpx.Response:
        requests.append(url)
        api_request = httpx.Request(method, url)
        if not available:
            raise httpx.ConnectError("conexão recusada", request=api_request)
        return httpx.Response(
            200, json={"app": "jobpilot-ai", "status": "healthy"}, request=api_request
        )

    monkeypatch.setattr(httpx, "request", request)
    app = AppTest.from_file(str(APP)).run()
    assert not app.exception
    assert app.title[0].value == "JobPilot AI"
    assert requests == []

    app.switch_page(CONNECTION_PAGE).run()
    assert not app.exception
    assert app.title[0].value == "Conexão com a API"
    assert "Não foi possível conectar" in app.error[0].value

    available = True
    app.button[0].click().run()
    assert not app.exception
    assert not app.error
    assert app.success[0].value == "API conectada e operacional."
    assert requests == [httpx.URL("https://example.test/jobpilot/health")] * 2


def test_dashboard_shows_degraded_api(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JOBPILOT_API_URL", "http://api:8000")

    def request(method: str, url: httpx.URL, **kwargs: object) -> httpx.Response:
        return httpx.Response(
            200,
            json={"app": "jobpilot-ai", "status": "degraded"},
            request=httpx.Request(method, url),
        )

    monkeypatch.setattr(httpx, "request", request)
    app = AppTest.from_file(str(APP)).switch_page(CONNECTION_PAGE).run()

    assert not app.exception
    assert "serviço degradado" in app.warning[0].value


@pytest.mark.parametrize(
    "url", ["api:8000", "http://api:invalida", "https://user:senha@api.test"]
)
def test_dashboard_rejects_invalid_api_url(url: str) -> None:
    with pytest.raises(ApiConnectionError, match="JOBPILOT_API_URL"):
        check_api_health(url)


@pytest.mark.parametrize(
    ("status", "text", "message"),
    [
        (503, "indisponível", "HTTP 503"),
        (200, "html", "resposta de /health é inválida"),
        (
            200,
            '{"app":"outro-app","status":"healthy"}',
            "resposta de /health é inválida",
        ),
    ],
)
def test_dashboard_reports_unexpected_api_response(
    monkeypatch: pytest.MonkeyPatch, status: int, text: str, message: str
) -> None:
    def request(method: str, url: httpx.URL, **kwargs: object) -> httpx.Response:
        return httpx.Response(status, text=text, request=httpx.Request(method, url))

    monkeypatch.setattr(httpx, "request", request)
    with pytest.raises(ApiConnectionError, match=message):
        check_api_health("http://api:8000")


def test_dashboard_reports_api_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    def request(method: str, url: httpx.URL, **kwargs: object) -> httpx.Response:
        raise httpx.ReadTimeout("timeout", request=httpx.Request(method, url))

    monkeypatch.setattr(httpx, "request", request)
    with pytest.raises(ApiConnectionError, match="demorou para responder"):
        check_api_health("http://api:8000")
