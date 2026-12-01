"""Consulta e altera o pipeline de candidaturas por meio da API."""

import streamlit as st

from dashboard.api import ApiConnectionError, read_api, update_application_status
from dashboard.contracts import Application, ApplicationDetail
from dashboard.interviews import show_interviews
from dashboard.widgets import selected_candidate

st.title("Candidaturas")
candidate_id = selected_candidate()
if candidate_id is None:
    st.stop()

path = f"/candidates/{candidate_id}/applications"
try:
    applications = read_api(path, list[Application])
except ApiConnectionError as exc:
    st.error(str(exc))
    st.stop()

if not applications:
    st.info("Nenhuma candidatura encontrada para este candidato.")
    st.stop()

if st.session_state.pop(f"application_updated_{candidate_id}", False):
    st.success("Status atualizado.")

status_filter = st.selectbox(
    "Filtrar por status",
    options=sorted({application.status for application in applications}),
    index=None,
    placeholder="Todos os status",
    format_func=str.capitalize,
    key=f"application_status_filter_{candidate_id}",
)
visible = [
    application
    for application in applications
    if status_filter is None or application.status == status_filter
]
st.dataframe(
    [
        {
            "Vaga": item.job.title,
            "Empresa": item.job.company,
            "Status": item.status.capitalize(),
        }
        for item in visible
    ],
    hide_index=True,
)
visible_by_id = {item.id: item for item in visible}
selection = st.selectbox(
    "Candidatura para acompanhar",
    options=list(visible_by_id),
    format_func=lambda application_id: (
        f"{visible_by_id[application_id].job.title} · {visible_by_id[application_id].job.company}"
    ),
    index=None,
    placeholder="Selecione uma candidatura",
    key=f"application_{candidate_id}_{status_filter}",
)
if selection is None:
    st.stop()

try:
    detail = read_api(f"{path}/{selection}", ApplicationDetail)
except ApiConnectionError as exc:
    st.error(str(exc))
    st.stop()

st.text(f"Status atual: {detail.status.capitalize()}")
if detail.allowed_next_statuses:
    with st.form(f"status_form_{detail.id}_{detail.status}"):
        target = st.selectbox(
            "Próximo status",
            options=detail.allowed_next_statuses,
            index=None,
            placeholder="Selecione o próximo status",
            format_func=str.capitalize,
        )
        submit = st.form_submit_button("Atualizar status")
    if submit and target is None:
        st.warning("Selecione o próximo status.")
    if submit and target is not None:
        try:
            update_application_status(candidate_id, detail.id, target)
        except ApiConnectionError as exc:
            st.error(str(exc))
        else:
            st.session_state[f"application_updated_{candidate_id}"] = True
            st.rerun()
else:
    st.info("A candidatura chegou a um status terminal.")

st.subheader("Histórico")
for event in detail.status_history:
    st.text(
        f"{event.changed_at.strftime('%d/%m/%Y %H:%M %Z')} · {event.to_status.capitalize()}"
    )
    if event.note:
        st.text(event.note)

show_interviews(candidate_id, detail.id)
