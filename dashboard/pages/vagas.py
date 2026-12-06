"""Catálogo de vagas com busca textual e paginação da API."""

import streamlit as st

from dashboard.api import ApiConnectionError, read_api
from dashboard.contracts import Job, Page
from dashboard.sources import show_external_search
from dashboard.widgets import pagination

OFFSET_KEY = "jobs_offset"


def _reset_offset() -> None:
    st.session_state[OFFSET_KEY] = 0


st.title("Vagas")
view = st.radio("Pesquisar em", ["Catálogo local", "Fontes externas"], horizontal=True)
if view == "Fontes externas":
    show_external_search()
    st.stop()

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
        st.link_button("Abrir vaga", str(job.url))

pagination(page, OFFSET_KEY)
