"""Catálogo de vagas com busca textual e paginação da API."""

import streamlit as st

from dashboard.api import ApiConnectionError, read_api, write_api
from dashboard.contracts import Job, Page
from dashboard.sources import clear_external_selection, show_external_search
from dashboard.widgets import pagination, selected_candidate

OFFSET_KEY = "jobs_offset"


def _reset_offset() -> None:
    st.session_state[OFFSET_KEY] = 0


st.title("Vagas")
view = st.radio("Pesquisar em", ["Catálogo local", "Fontes externas"], horizontal=True)
if view == "Fontes externas":
    show_external_search()
    st.stop()
clear_external_selection()

query = st.text_input(
    "Buscar vagas", key="jobs_query", max_chars=300, on_change=_reset_offset
).strip()
params: dict[str, str | int] = {
    "limit": 20,
    "offset": st.session_state.get(OFFSET_KEY, 0),
}
if query:
    params["q"] = query

try:
    page = read_api("/jobs", Page[Job], params=params)
except ApiConnectionError as exc:
    st.error(str(exc))
    st.stop()

if not page.items:
    st.info("Nenhuma vaga encontrada.")

candidate_id = (
    selected_candidate() if any(job.is_external for job in page.items) else None
)
for job in page.items:
    with st.container(border=True):
        st.text(f"{job.title} · {job.company}")
        st.text(
            " · ".join(
                part for part in (job.work_mode, job.seniority, job.location) if part
            )
        )
        if job.description:
            with st.expander("Descrição"):
                st.text(job.description)
        if job.is_external and job.source == "jooble":
            st.link_button("Fonte: Jooble", f"https://{job.url.host}/")
            st.caption(
                "Vaga salva da Jooble. Operações de análise aguardam autorização da fonte."
            )
            if (
                candidate_id
                and job.id
                and st.button("Acompanhar candidatura", key=f"apply-{job.id}")
            ):
                try:
                    write_api("POST", f"/candidates/{candidate_id}/jobs/{job.id}/save")
                except ApiConnectionError as exc:
                    st.error(str(exc))
                else:
                    st.success("Vaga disponível na página Candidaturas.")
            if job.id and st.button("Excluir dados da vaga", key=f"exclude-{job.id}"):
                try:
                    write_api("DELETE", f"/jobs/{job.id}/external-content")
                except ApiConnectionError as exc:
                    st.error(str(exc))
                else:
                    st.rerun()
        st.link_button("Abrir vaga", str(job.url))

pagination(page, OFFSET_KEY)
