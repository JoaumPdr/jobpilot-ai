"""Busca transitória pelo FastAPI, iniciada pelo formulário da página Vagas."""

import streamlit as st

from dashboard.api import ApiConnectionError, read_api
from dashboard.contracts import SearchError, SearchSuccess, SourceAvailability


def show_external_search() -> None:
    try:
        sources = read_api("/sources", list[SourceAvailability])
    except ApiConnectionError as exc:
        st.error(str(exc))
        return
    labels = {source.source: source.label for source in sources}
    states = {
        "available": "Disponível",
        "disabled": "Desativada",
        "pending": "Em espera",
    }
    for source in sources:
        st.text(f"{source.label} · {states[source.state]} — {source.detail}")
    available = [source.source for source in sources if source.state == "available"]
    if not available:
        return
    with st.form("source_search"):
        selected = st.multiselect(
            "Fontes para consulta",
            available,
            default=available,
            format_func=labels.__getitem__,
        )
        term = st.text_input("Palavras-chave", max_chars=300)
        category = st.text_input("Categoria", max_chars=100)
        company = st.text_input("Empresa", max_chars=200)
        limit = st.number_input(
            "Máximo de vagas por fonte", min_value=1, max_value=100, value=10
        )
        submitted = st.form_submit_button("Buscar nas fontes")
    if not submitted:
        return
    if not selected:
        st.info("Selecione uma fonte para buscar.")
        return
    filters: dict[str, str | int] = {"limit": limit}
    for name, value in (
        ("search", term),
        ("category", category),
        ("company_name", company),
    ):
        if value.strip():
            filters[name] = value.strip()
    try:
        results = read_api(
            "/sources/search",
            list[SearchSuccess | SearchError],
            body={"sources": selected, "query": filters},
        )
    except ApiConnectionError as exc:
        st.error(str(exc))
        return
    for result in results:
        if isinstance(result, SearchError):
            st.warning(f"{labels.get(result.source, result.source)} · {result.message}")
            continue
        st.subheader(result.attribution)
        st.caption(
            f"Vagas exibidas: {len(result.page.items)} · Anúncios descartados: {result.page.rejected}"
        )
        if not result.page.items and not result.page.rejected:
            st.info("A fonte não encontrou vagas para estes filtros.")
        for job in result.page.items:
            with st.container(border=True):
                st.text(job.title)
                st.text(
                    " · ".join(
                        part
                        for part in (
                            result.attribution,
                            job.company,
                            job.location,
                            job.salary_text,
                        )
                        if part
                    )
                )
                if job.description:
                    st.text(job.description)
                st.link_button(f"Abrir anúncio na {result.attribution}", str(job.url))
