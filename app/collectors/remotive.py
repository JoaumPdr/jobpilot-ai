"""Busca transitória de vagas remotas com o link e o crédito da Remotive."""

import re
from urllib.parse import urlsplit

from app.collectors.base import SourcePage, SourceQuery, SourceVacancy
from app.collectors.http import SourceFailure, SourceHttp
from app.collectors.text import description_text


def _vacancy(item: object) -> SourceVacancy:
    if not isinstance(item, dict) or not isinstance(url := item.get("url"), str):
        raise TypeError("Anúncio sem link de texto.")
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.netloc.lower() != "remotive.com"
        or not re.fullmatch(r"/remote-jobs/(?:[\w-]+/)+[\w-]+/?", parts.path)
        or any(ord(c) <= 32 or c == "\\" for c in url)
    ):
        raise ValueError("Destino fora dos anúncios da Remotive.")
    description = description_text(item.get("description"))
    external_id = item.get("id")
    title = item.get("title")
    if not isinstance(title, str):
        raise TypeError("Título ausente ou inválido.")
    if external_id is not None and type(external_id) not in {int, str}:
        raise TypeError("Identificador inválido.")
    return SourceVacancy(
        title=title,
        company=item.get("company_name"),
        url=url,
        external_id=str(external_id) if external_id is not None else None,
        description=description,
        description_partial=False if description else None,
        location=item.get("candidate_required_location"),
        work_mode="remoto",
        employment_type=item.get("job_type"),
        posted_at=item.get("publication_date"),
        salary_text=item.get("salary"),
    )


class RemotiveSource:
    def __init__(self, http: SourceHttp) -> None:
        self._http = http

    def search(self, query: SourceQuery) -> SourcePage:
        if query.location is not None or query.page != 1:
            raise SourceFailure(
                "source_filter", "A Remotive não aceita região ou paginação."
            )
        data = self._http.get_json(
            "/api/remote-jobs",
            query.model_dump(exclude={"location", "page"}, exclude_none=True),
        )
        if not isinstance(data, dict) or not isinstance(jobs := data.get("jobs"), list):
            raise SourceFailure(
                "source_response", "A fonte não retornou uma lista de vagas."
            )
        items: list[SourceVacancy] = []
        rejected = 0
        for item in jobs[: query.limit]:
            try:
                items.append(_vacancy(item))
            except (TypeError, ValueError, AssertionError):
                # HTMLParser também pode recusar uma declaração HTML malformada.
                rejected += 1
        return SourcePage(items=items, rejected=rejected)
