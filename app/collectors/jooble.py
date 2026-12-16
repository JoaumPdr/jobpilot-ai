"""Contrato regional brasileiro da Jooble, com credencial da instalação."""

import hashlib
import re
from urllib.parse import quote, unquote, urlsplit

from pydantic import SecretStr

from app.collectors.base import SourcePage, SourceQuery, SourceVacancy
from app.collectors.http import SourceFailure, SourceHttp
from app.collectors.text import description_text
from app.repositories.source_quotas import SourceQuotaRepository

REGIONAL_HOSTS = {"BR": "br.jooble.org", "US": "jooble.org", "GB": "uk.jooble.org"}


def _vacancy(item: object, key: str, host: str) -> SourceVacancy:
    if not isinstance(item, dict):
        raise TypeError("Anúncio inválido.")
    link, title = item.get("link"), item.get("title")
    if not isinstance(link, str) or not isinstance(title, str):
        raise TypeError("Anúncio sem título ou link.")
    parts = urlsplit(link)
    if (
        parts.scheme != "https"
        or parts.netloc.lower() not in {host, f"www.{host}"}
        or not re.fullmatch(r"/jdp/-?\d+/?", parts.path)
        or any(ord(c) <= 32 or c == "\\" for c in link)
        or key in unquote(link)
    ):
        raise ValueError("Link inválido.")
    external_id = item.get("id")
    if external_id is not None and type(external_id) not in {int, str}:
        raise TypeError("Identificador inválido.")
    snippet = description_text(item.get("snippet"))
    vacancy = SourceVacancy(
        title=title,
        company=item.get("company"),
        publisher=item.get("source"),
        url=link,
        external_id=str(external_id) if external_id is not None else None,
        description=snippet,
        description_partial=True if snippet else None,
        updated_at=item.get("updated"),
        location=item.get("location"),
        salary_text=item.get("salary"),
        employment_type=item.get("type"),
    )
    if any(
        key in unquote(value)
        for value in vacancy.model_dump().values()
        if isinstance(value, str)
    ):
        raise ValueError("Anúncio com credencial.")
    return vacancy


class JoobleSource:
    def __init__(
        self, quota: SourceQuotaRepository, *, key: SecretStr | None, country: str
    ) -> None:
        self.quota = quota
        self.key = key
        self.country = country.strip().upper()

    def search(self, query: SourceQuery) -> SourcePage:
        host = REGIONAL_HOSTS.get(self.country)
        if not host:
            raise SourceFailure(
                "source_config", "Mercado regional da Jooble não suportado."
            )
        key = self.key.get_secret_value().strip() if self.key else ""
        if not key or key in {".", ".."}:
            raise SourceFailure(
                "source_config", "Configure a chave regional da Jooble."
            )
        if (
            not query.search
            or not query.location
            or query.category
            or query.company_name
        ):
            raise SourceFailure(
                "source_filter",
                "Na Jooble, informe busca e localização. Os filtros de categoria e empresa não estão disponíveis.",
            )
        # A chave identifica o orçamento mesmo depois de reiniciar a API ou restaurar
        # a configuração anterior. Somente seu resumo entra no registro de quota.
        fingerprint = hashlib.sha256(key.encode()).hexdigest()
        http = SourceHttp(
            self.quota,
            source=f"jooble:{self.country}:{fingerprint}",
            host=host,
            per_day=100,
            per_minute=None,
            timeout=5,
            retries=0,
            reset_at_midnight=True,
        )
        data = http.post_json(
            "/api/" + quote(key, safe=""),
            {
                "keywords": query.search,
                "location": query.location,
                "page": query.page,
                "ResultOnPage": query.limit,
            },
        )
        if not isinstance(data, dict) or not isinstance(jobs := data.get("jobs"), list):
            raise SourceFailure(
                "source_response", "A Jooble não retornou uma lista de vagas."
            )
        total = data.get("totalCount")
        if type(total) is not int or total < 0:
            raise SourceFailure(
                "source_response", "A Jooble retornou uma contagem inválida."
            )
        items: list[SourceVacancy] = []
        rejected = 0
        for item in jobs[: query.limit]:
            try:
                items.append(_vacancy(item, key, host))
            except (TypeError, ValueError, AssertionError):
                rejected += 1
        next_page = (
            query.page + 1
            if jobs and query.page < 5 and query.page * query.limit < total
            else None
        )
        return SourcePage(items=items, rejected=rejected, next_page=next_page)
