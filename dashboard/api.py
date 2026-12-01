"""Verifica a conexão do painel com o endpoint de saúde do JobPilot."""

from typing import Literal

import httpx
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


def check_api_health(api_url: str) -> Literal["healthy", "degraded"]:
    """Consulta a saúde da API e traduz falhas para mensagens da interface.

    A URL é a base HTTP da API. Ela pode incluir um prefixo de caminho.
    Levanta ApiConnectionError quando a URL ou a resposta não é utilizável.
    """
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
        response = httpx.get(
            url.copy_with(path=f"{url.path.rstrip('/')}/health"),
            timeout=3.0,
            trust_env=False,
        )
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise ApiConnectionError(
            "A API demorou para responder. Tente novamente."
        ) from exc
    except httpx.RequestError as exc:
        raise ApiConnectionError(
            "Não foi possível conectar à API. Confira se ela está em execução "
            "e verifique JOBPILOT_API_URL."
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise ApiConnectionError(
            f"A API respondeu com HTTP {exc.response.status_code}. Confira JOBPILOT_API_URL."
        ) from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise ApiConnectionError("A resposta de /health é inválida.") from exc
    if isinstance(payload, dict) and payload.get("app") == "jobpilot-ai":
        status = payload.get("status")
        if status == "healthy" or status == "degraded":
            return status

    raise ApiConnectionError("A resposta de /health é inválida.")
