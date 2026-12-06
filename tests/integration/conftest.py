"""Transporte local para testar o Streamlit com a API da suíte."""

from collections.abc import Callable

import httpx
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def dashboard_transport(
    api_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> Callable[..., httpx.Response]:
    """Encaminha o HTTP do painel ao FastAPI sem abrir uma porta."""
    monkeypatch.setenv("JOBPILOT_API_URL", "http://testserver")

    def request(
        method: str,
        url: httpx.URL,
        *,
        params: httpx.QueryParams | dict[str, str | int | bool] | None = None,
        json: object = None,
        **kwargs: object,
    ) -> httpx.Response:
        result = api_client.request(method, str(url), params=params, json=json)
        return httpx.Response(
            result.status_code, content=result.content, headers=dict(result.headers)
        )

    monkeypatch.setattr(httpx, "request", request)
    return request
