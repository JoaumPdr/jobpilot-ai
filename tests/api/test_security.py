"""Exercita os controles HTTP com dados fictícios e verifica os eventos de log."""

import logging
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from psycopg import OperationalError
from structlog.testing import capture_logs

from app.api.upload_limits import MAX_MULTIPART_BYTES
from app.main import app


def test_origin_is_checked_before_processing_form() -> None:
    client = TestClient(app)
    for method in ("POST", "OPTIONS"):
        response = client.request(
            method, "/jobs/import", headers={"Origin": "https://fora.example"}
        )
        assert response.status_code == 403
        assert "access-control-allow-origin" not in response.headers
    assert client.get("/health", headers={"Origin": "http://testserver"}).is_success


@pytest.mark.parametrize("path", ["/jobs/import", "/pipeline/runs"])
def test_upload_limit_without_content_length(path: str) -> None:
    client = TestClient(app)
    chunks = iter([bytes(MAX_MULTIPART_BYTES), b"x"])
    response = client.post(path, content=chunks)
    assert "content-length" not in response.request.headers
    assert response.status_code == 422
    assert response.json()["details"][0]["field"] == "file"
    assert response.json()["request_id"] == response.headers["x-request-id"]


@pytest.mark.parametrize("unexpected", [False, True])
def test_database_errors_hide_private_values(unexpected: bool) -> None:
    marker = "dado-privado@example.invalid"
    target = "app.api.routes.health."
    target += "_check_database" if unexpected else "connect"
    failure = RuntimeError(marker) if unexpected else OperationalError(marker)
    with patch(target, side_effect=failure), capture_logs() as events:
        response = TestClient(app).get("/health", params={"q": marker})
    assert response.status_code == (500 if unexpected else 200)
    assert events[-1]["event"] == (
        "unhandled_exception" if unexpected else "database_unavailable"
    )
    assert marker not in str(events)
    assert marker not in response.text
    assert logging.getLogger("uvicorn.access").disabled
