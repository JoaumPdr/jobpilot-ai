"""Configuração da aplicação usando Pydantic Settings.

Este módulo centraliza a leitura de variáveis de ambiente e validação de configuração.
Usa `pydantic-settings` para tipagem e validação automática.

POR QUÊ: Evita espalhar `os.getenv` pelo código; garante que variáveis obrigatórias
existam no startup; fornece defaults sensatos e documentação via type hints.
"""

import logging

from pydantic import Field, SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    """Configurações da aplicação carregadas do ambiente (.env)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        env_ignore_empty=True,
        hide_input_in_errors=True,
    )

    # Banco de dados
    database_url: str = Field(
        description="URL de conexão PostgreSQL", repr=False, exclude=True
    )

    # Ambiente da aplicação
    app_env: str = Field(
        default="development", description="Ambiente: development, staging, production"
    )
    log_level: str = Field(
        default="INFO", description="Nível de log: DEBUG, INFO, WARNING, ERROR"
    )

    remotive_enabled: bool = False
    remotive_timeout: float = Field(default=5, gt=0, le=30, allow_inf_nan=False)
    remotive_retries: int = Field(default=0, ge=0, le=1)
    remotive_daily_limit: int = Field(default=4, ge=1, le=4)
    jooble_enabled: bool = False
    jooble_api_key: SecretStr | None = None
    jooble_country: str = "BR"
    adzuna_enabled: bool = False
    adzuna_app_id: SecretStr | None = None
    adzuna_app_key: SecretStr | None = None
    adzuna_country: str = "br"
    adzuna_access_confirmed: bool = False
    adzuna_minute_limit: int | None = Field(default=None, gt=0)
    adzuna_daily_limit: int | None = Field(default=None, gt=0)

    # LLM
    llm_provider: str | None = Field(
        default=None,
        description="Provedor LLM: fake ou ollama. Ausente desativa o LLM.",
    )
    llm_model: str | None = Field(default=None, description="Modelo LLM a usar")
    llm_api_key: SecretStr | None = Field(
        default=None, description="Chave da API do provedor LLM"
    )
    llm_timeout: int = Field(
        default=30, gt=0, description="Timeout de rede por tentativa em segundos"
    )
    llm_retries: int = Field(
        default=2,
        ge=0,
        le=5,
        description="Tentativas adicionais para falhas transitórias",
    )
    llm_max_tokens: int = Field(
        default=4096, gt=0, description="Máximo de tokens por resposta LLM"
    )
    llm_budget_usd: float = Field(
        default=10.0,
        ge=0,
        allow_inf_nan=False,
        description="Orçamento em USD por execução",
    )
    llm_ollama_port: int = Field(
        default=11434, ge=1, le=65535, description="Porta do servidor Ollama local"
    )

    # Embeddings (Fase 2+)
    embedding_provider: str | None = Field(
        default=None, description="Provedor de embeddings"
    )
    embedding_model: str | None = Field(
        default=None, description="Modelo de embeddings"
    )
    embedding_api_key: str | None = Field(
        default=None, description="Chave da API de embeddings"
    )

    @field_validator("database_url")
    @classmethod
    def check_database_url(cls, value: str) -> str:
        try:
            parsed = make_url(value)
        except (ArgumentError, ValueError):
            raise ValueError(
                "Use uma URL PostgreSQL válida com o nome do banco."
            ) from None
        if parsed.get_backend_name() != "postgresql" or not parsed.database:
            raise ValueError("Use uma URL PostgreSQL válida com o nome do banco.")
        return value

    @field_validator("log_level")
    @classmethod
    def check_log_level(cls, value: str) -> str:
        level = value.strip().upper()
        if level not in logging.getLevelNamesMapping():
            raise ValueError("Informe um nível de log válido.")
        return level

    def llm_selection(self) -> tuple[str, str]:
        """Resolve a configuração do LLM antes de criar um cliente."""
        provider = (self.llm_provider or "").strip().lower()
        model = (self.llm_model or "").strip()
        if provider not in {"", "fake", "ollama"}:
            raise ValueError("LLM_PROVIDER deve ser fake ou ollama.")
        if provider == "ollama" and not model:
            raise ValueError("LLM_MODEL é obrigatório quando LLM_PROVIDER=ollama.")
        return provider, model


def load_settings() -> Settings:
    try:
        config = Settings()  # type: ignore[call-arg]
    except ValidationError as error:
        names = sorted(
            {
                str(entry["loc"][0]).upper()
                for entry in error.errors(include_input=False)
            }
        )
        raise SystemExit(f"Confira a configuração de {', '.join(names)}.") from None
    try:
        config.llm_selection()
    except ValueError as error:
        raise SystemExit(str(error)) from None
    return config


# Instância global de configuração (carregada uma vez no startup)
settings = load_settings()
