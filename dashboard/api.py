"""Cliente HTTP do painel, com erros da API traduzidos para a interface."""

from collections.abc import Mapping
from typing import Any, Literal
from uuid import UUID

import httpx
from pydantic import TypeAdapter, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class DashboardSettings(BaseSettings):
    """Lê a URL base da API, com prioridade para o ambiente do processo."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    jobpilot_api_url: str = "http://127.0.0.1:8000"


class ApiConnectionError(Exception):
    """Falha de configuração, conexão ou resposta com texto seguro para a tela."""

    def __init__(self, message: str, *, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def _request(
    api_url: str,
    method: Literal["GET", "POST", "PATCH", "DELETE"],
    path: str,
    *,
    params: Mapping[str, str | int | bool] | None = None,
    body: Mapping[str, object] | None = None,
) -> httpx.Response:
    try:
        url = httpx.URL(api_url.strip())
    except httpx.InvalidURL as exc:
        raise ApiConnectionError(
            "Configure uma URL HTTP ou HTTPS válida em JOBPILOT_API_URL."
        ) from exc

    if (
        url.scheme not in {"http", "https"}
        or not url.host
        or url.userinfo
        or url.query
        or url.fragment
    ):
        raise ApiConnectionError(
            "Configure uma URL HTTP ou HTTPS válida em JOBPILOT_API_URL."
        )

    try:
        response = httpx.request(
            method,
            url.copy_with(path=f"{url.path.rstrip('/')}{path}"),
            params=params,
            json=body,
            timeout=70.0 if path == "/sources/search" else 3.0,
            trust_env=False,
        )
    except httpx.TimeoutException as exc:
        raise ApiConnectionError(
            "A API demorou para responder. Tente novamente."
        ) from exc
    except httpx.RequestError as exc:
        raise ApiConnectionError(
            "Não foi possível conectar à API. Confira se ela está em execução "
            "e verifique JOBPILOT_API_URL."
        ) from exc
    if response.is_success:
        return response

    code = response.status_code
    if code == 404:
        raise ApiConnectionError(
            "Registro não encontrado na API (HTTP 404).", status_code=code
        )
    if code == 422 and body is not None:
        raise ApiConnectionError(
            "A API recusou os dados. Confira os campos enviados.", status_code=code
        )
    raise ApiConnectionError(f"A API respondeu com HTTP {code}.", status_code=code)


def _read_json(response: httpx.Response, path: str) -> Any:
    try:
        return response.json()
    except ValueError as exc:
        raise ApiConnectionError(f"A resposta de {path} é inválida.") from exc


def check_api_health(api_url: str) -> Literal["healthy", "degraded"]:
    """Consulta /health na URL base e informa se a API está operacional.

    Levanta ApiConnectionError quando a URL ou a resposta não é utilizável.
    """
    payload = _read_json(_request(api_url, "GET", "/health"), "/health")
    if isinstance(payload, dict) and payload.get("app") == "jobpilot-ai":
        status = payload.get("status")
        if status == "healthy" or status == "degraded":
            return status

    raise ApiConnectionError("A resposta de /health é inválida.")


def read_api[T](
    path: str,
    result_type: type[T],
    *,
    params: Mapping[str, str | int | bool] | None = None,
    body: Mapping[str, object] | None = None,
) -> T:
    """Lê e valida os dados usados pelo painel ou levanta ApiConnectionError."""
    response = _request(
        DashboardSettings().jobpilot_api_url,
        "POST" if body is not None else "GET",
        path,
        params=params,
        body=body,
    )
    try:
        return TypeAdapter(result_type).validate_python(_read_json(response, path))
    except ValidationError as exc:
        raise ApiConnectionError(
            "A API retornou dados em um formato inesperado."
        ) from exc


def write_api(
    method: Literal["POST", "PATCH", "DELETE"],
    path: str,
    body: Mapping[str, str | None] | None = None,
) -> None:
    """Efetua uma alteração e levanta ApiConnectionError se a API recusar."""
    _request(DashboardSettings().jobpilot_api_url, method, path, body=body)


def update_application_status(
    candidate_id: UUID, application_id: UUID, status: str
) -> None:
    """Persiste o status escolhido ou levanta ApiConnectionError se a API o recusar."""
    try:
        write_api(
            "PATCH",
            f"/candidates/{candidate_id}/applications/{application_id}",
            {"status": status},
        )
    except ApiConnectionError as exc:
        if exc.status_code in {409, 422}:
            raise ApiConnectionError(
                "A API recusou a alteração. Consulte o estado atual e tente novamente.",
                status_code=exc.status_code,
            ) from exc
        raise
