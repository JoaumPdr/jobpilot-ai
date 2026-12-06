"""Busca regional por ação explícita, com atribuição e credenciais da instalação."""

import hashlib
import math
import re
from typing import Any
from urllib.parse import unquote_plus, urlsplit

from app.collectors.base import SourceOperation, SourcePage, SourceQuery, SourceVacancy
from app.collectors.http import SourceFailure, SourceHttp
from app.collectors.text import description_text
from app.core.config import Settings
from app.repositories.source_quotas import SourceQuotaRepository

# A autorização do plano e a apresentação da marca no cliente continuam pendentes.
LOCAL_OPERATIONS: frozenset[SourceOperation] = frozenset()
REGIONAL_DOMAINS = {"br": "adzuna.com.br", "gb": "adzuna.co.uk"}


def _salary(item: dict[str, Any]) -> tuple[bool | None, str | None]:
    flag = item.get("salary_is_predicted")
    if flag in (1, "1"):
        return True, None
    if flag not in (0, "0"):
        return None, None
    amounts = []
    for field, prefix in (("salary_min", "de"), ("salary_max", "até")):
        value = item.get(field)
        if (
            type(value) is int or (type(value) is float and math.isfinite(value))
        ) and value >= 0:
            amounts.append(f"{prefix} {value}")
    return False, " ".join(amounts) or None


def _display_name(value: object) -> str | None:
    if isinstance(value, dict) and isinstance(name := value.get("display_name"), str):
        return name
    return None


def _vacancy(raw: object, domain: str, credentials: tuple[str, str]) -> SourceVacancy:
    if not isinstance(raw, dict):
        raise TypeError("Anúncio inválido.")
    url, title = raw.get("redirect_url"), raw.get("title")
    if not isinstance(url, str) or not isinstance(title, str):
        raise TypeError("Anúncio sem título ou redirecionamento.")
    parts = urlsplit(url)
    if (
        parts.scheme not in {"https", "http"}
        or parts.netloc.lower() not in {domain, f"www.{domain}"}
        or not re.fullmatch(r"/jobs/land/ad/[0-9]+/?", parts.path)
        or any(ord(c) <= 32 or c == "\\" for c in url)
    ):
        raise ValueError("Destino inválido.")
    identifier = raw.get("id")
    if identifier is not None and type(identifier) not in {int, str}:
        raise ValueError("Identificador inválido.")
    snippet = description_text(raw.get("description"))
    predicted, salary = _salary(raw)
    vacancy = SourceVacancy(
        title=title,
        url=url,
        external_id=str(identifier) if identifier is not None else None,
        company=_display_name(raw.get("company")),
        location=_display_name(raw.get("location")),
        description=snippet,
        description_partial=True if snippet else None,
        employment_type=raw.get("contract_type"),
        posted_at=raw.get("created"),
        salary_text=salary,
        salary_is_predicted=predicted,
        attribution_url=f"https://www.{domain}/",
    )
    # Um fornecedor pode ecoar parâmetros, inclusive em links rastreados.
    if any(
        secret in unquote_plus(value) or secret in value
        for value in vacancy.model_dump().values()
        if isinstance(value, str)
        for secret in credentials
    ):
        raise ValueError("Anúncio com credencial.")
    return vacancy


class AdzunaSource:
    def __init__(self, quota: SourceQuotaRepository, settings: Settings) -> None:
        self.quota = quota
        self.settings = settings

    def search(self, query: SourceQuery) -> SourcePage:
        config = self.settings
        country = config.adzuna_country.strip().lower()
        domain = REGIONAL_DOMAINS.get(country)
        app_id = (
            config.adzuna_app_id.get_secret_value().strip()
            if config.adzuna_app_id
            else ""
        )
        app_key = (
            config.adzuna_app_key.get_secret_value().strip()
            if config.adzuna_app_key
            else ""
        )
        if (
            not domain
            or not app_id
            or not app_key
            or not config.adzuna_minute_limit
            or not config.adzuna_daily_limit
        ):
            raise SourceFailure(
                "source_config",
                "Confira o mercado, as credenciais e os limites do plano Adzuna.",
            )
        if query.company_name or query.limit > 50:
            raise SourceFailure(
                "source_filter",
                "A Adzuna aceita até 50 itens por página e filtros de termo, local e categoria.",
            )
        params: dict[str, str | int] = {
            "app_id": app_id,
            "app_key": app_key,
            "results_per_page": query.limit,
        }
        for name, value in (
            ("what", query.search),
            ("where", query.location),
            ("category", query.category),
        ):
            if value:
                params[name] = value
        # A mesma aplicação conserva a quota entre mercados e após a troca de chave.
        fingerprint = hashlib.sha256(app_id.encode()).hexdigest()
        http = SourceHttp(
            self.quota,
            source=f"adzuna:{fingerprint}",
            host="api.adzuna.com",
            per_minute=config.adzuna_minute_limit,
            per_day=config.adzuna_daily_limit,
            timeout=5,
            retries=0,
        )
        data = http.get_json(f"/v1/api/jobs/{country}/search/{query.page}", params)
        if not isinstance(data, dict) or not isinstance(
            jobs := data.get("results"), list
        ):
            raise SourceFailure(
                "source_response", "A Adzuna não retornou uma lista de vagas."
            )
        count = data.get("count")
        if count is not None and (type(count) is not int or count < 0):
            raise SourceFailure(
                "source_response", "A Adzuna retornou uma contagem inválida."
            )
        items: list[SourceVacancy] = []
        rejected = 0
        for job in jobs[: query.limit]:
            try:
                items.append(_vacancy(job, domain, (app_id, app_key)))
            except (TypeError, ValueError, AssertionError):
                rejected += 1
        more = (
            query.page * query.limit < count
            if count is not None
            else len(jobs) >= query.limit
        )
        next_page = query.page + 1 if jobs and more and query.page < 5 else None
        return SourcePage(items=items, rejected=rejected, next_page=next_page)
