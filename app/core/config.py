"""Configuração da aplicação usando Pydantic Settings.

Este módulo centraliza a leitura de variáveis de ambiente e validação de configuração.
Usa `pydantic-settings` para tipagem e validação automática.

POR QUÊ: Evita espalhar `os.getenv` pelo código; garante que variáveis obrigatórias
existam no startup; fornece defaults sensatos e documentação via type hints.
"""

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação carregadas do ambiente (.env)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Banco de dados
    database_url: str = Field(
        description="URL de conexão PostgreSQL (ex: postgresql+psycopg://user:pass@host:port/db)"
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


# Instância global de configuração (carregada uma vez no startup)
settings = Settings()  # type: ignore[call-arg]
