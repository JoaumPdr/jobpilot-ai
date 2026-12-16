"""Busca transitória pelo FastAPI, iniciada pelo formulário da página Vagas."""

from html import escape
from time import monotonic

import streamlit as st

from dashboard.api import ApiConnectionError, read_api
from dashboard.contracts import (
    SearchError,
    SearchSuccess,
    SourceAvailability,
    SourceSaveResult,
)

SELECTION_KEY = "external_selection"


def clear_external_selection() -> None:
    st.session_state.pop(SELECTION_KEY, None)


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
        "missing_credentials": "Sem credenciais",
        "invalid_config": "Configuração incompleta",
    }
    for source in sources:
        st.text(f"{source.label} · {states[source.state]} — {source.detail}")
    available = [source.source for source in sources if source.state == "available"]
    if not available:
        clear_external_selection()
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
        location = (
            st.text_input("Localidade para Jooble e Adzuna", max_chars=200)
            if {"jooble", "adzuna"}.intersection(available)
            else ""
        )
        limit = st.number_input(
            "Máximo de vagas por fonte", min_value=1, max_value=100, value=10
        )
        page = (
            st.number_input(
                "Página para Jooble e Adzuna", min_value=1, max_value=5, value=1
            )
            if {"jooble", "adzuna"}.intersection(available)
            else 1
        )
        submitted = st.form_submit_button("Buscar nas fontes")
    if not submitted:
        selection = st.session_state.get(SELECTION_KEY)
        if selection and monotonic() < selection[0]:
            for result in selection[1]:
                _show_result(result)
        else:
            clear_external_selection()
        return
    clear_external_selection()
    if not selected:
        st.info("Selecione uma fonte para buscar.")
        return
    filters: dict[str, str | int] = {"limit": limit}
    if page != 1:
        filters["page"] = page
    if selected == ["remotive"]:
        filters.pop("page", None)
        location = ""
    elif selected == ["jooble"]:
        category = company = ""
    elif selected == ["adzuna"]:
        company = ""
    for name, value in (
        ("search", term),
        ("category", category),
        ("company_name", company),
        ("location", location),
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
    saveable = [
        result
        for result in results
        if isinstance(result, SearchSuccess) and result.save_tokens
    ]
    if saveable:
        st.session_state[SELECTION_KEY] = (monotonic() + 20 * 60, saveable)
    for result in results:
        if isinstance(result, SearchError):
            st.warning(f"{labels.get(result.source, result.source)} · {result.message}")
            continue
        _show_result(result)


def _show_result(result: SearchSuccess) -> None:
    st.subheader(result.attribution)
    st.caption(
        f"Vagas exibidas: {len(result.page.items)} · Anúncios descartados: {result.page.rejected}"
    )
    if result.publication_delay_hours:
        st.caption(f"A API publica com atraso de {result.publication_delay_hours} h.")
    if result.page.next_page is not None:
        st.caption(f"Próxima página disponível: {result.page.next_page}.")
    if not result.page.items and not result.page.rejected:
        st.info("A fonte não encontrou vagas para estes filtros.")
    for index, job in enumerate(result.page.items):
        with st.container(border=True):
            st.text(job.title)
            location = job.location
            if result.source == "remotive" and location:
                location = f"Elegibilidade geográfica: {location}"
            st.text(
                " · ".join(
                    part
                    for part in (
                        result.attribution,
                        job.company,
                        job.work_mode,
                        location,
                        job.salary_text,
                    )
                    if part
                )
            )
            if result.source == "adzuna" and job.salary_text:
                st.caption("Salário anunciado. Período não informado pela API.")
            elif result.source == "adzuna" and job.salary_is_predicted:
                st.caption("Estimativa salarial omitida.")
            if job.description:
                if job.description_partial:
                    st.caption("Trecho fornecido pela fonte.")
                st.text(job.description)
            if job.updated_at:
                st.caption(f"Atualização na fonte: {job.updated_at}")
            elif job.posted_at:
                st.caption(f"Publicação na fonte: {job.posted_at}")
            st.link_button(f"Abrir anúncio na {result.attribution}", job.url)
            if result.attribution_url:
                url = str(result.attribution_url)
                if result.source == "adzuna":
                    st.html(
                        f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener" '
                        'style="display:inline-flex;min-width:116px;min-height:23px;'
                        'align-items:center;font-size:24px">Adzuna</a>'
                    )
                else:
                    st.link_button(f"Fonte: {result.attribution}", url)
            token = result.save_tokens.get(index)
            if token and st.button(
                "Salvar esta vaga", key=f"{result.source}-{index}-{token}"
            ):
                try:
                    saved = read_api(
                        "/sources/save",
                        SourceSaveResult,
                        body={
                            "source": result.source,
                            "item": job.model_dump(mode="json"),
                            "token": token,
                        },
                    )
                except ApiConnectionError as exc:
                    st.error(str(exc))
                else:
                    if saved.inserted:
                        st.success("Vaga salva no catálogo local.")
                    elif saved.duplicates:
                        st.info("Esta vaga já está no catálogo local.")
                    else:
                        st.warning(
                            "A fonte retornou dados insuficientes para salvar a vaga."
                        )
