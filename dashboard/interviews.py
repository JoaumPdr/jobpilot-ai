"""Formulários de registro, edição e remoção de entrevistas."""

from datetime import UTC, datetime
from uuid import UUID

import streamlit as st

from dashboard.api import ApiConnectionError, read_api, write_api
from dashboard.contracts import Interview


def _interview_form(
    key: str, interview: Interview | None = None
) -> dict[str, str | None] | None:
    initial = (
        interview.scheduled_at.astimezone(UTC)
        if interview
        else datetime.now(UTC).replace(second=0, microsecond=0)
    )
    with st.form(key):
        kind = st.text_input(
            "Tipo de entrevista",
            value=interview.type if interview else "",
            max_chars=100,
            key=f"{key}_type",
        )
        day, time = st.columns(2)
        scheduled_date = day.date_input(
            "Data (UTC)", value=initial.date(), format="DD/MM/YYYY", key=f"{key}_date"
        )
        scheduled_time = time.time_input(
            "Horário (UTC)", value=initial.time(), step=60, key=f"{key}_time"
        )
        notes = st.text_area(
            "Observações",
            value=(interview.notes or "") if interview else "",
            key=f"{key}_notes",
        )
        outcome = st.text_input(
            "Resultado",
            value=(interview.outcome or "") if interview else "",
            key=f"{key}_outcome",
        )
        submitted = st.form_submit_button(
            "Salvar alterações" if interview else "Registrar entrevista"
        )

    if not submitted:
        return None
    if not kind.strip():
        st.error("Informe o tipo de entrevista.")
        return None

    scheduled_at = datetime.combine(scheduled_date, scheduled_time, UTC)
    # Os controles trabalham em minutos. Uma edição de texto preserva os segundos originais.
    if interview and scheduled_at == initial.replace(second=0, microsecond=0):
        scheduled_at = initial
    return {
        "scheduled_at": scheduled_at.isoformat(),
        "type": kind.strip(),
        "notes": notes.strip() or None,
        "outcome": outcome.strip() or None,
    }


def _label(interview: Interview) -> str:
    schedule = interview.scheduled_at.astimezone(UTC).strftime("%d/%m/%Y %H:%M UTC")
    return f"{schedule} · {interview.type}"


def show_interviews(candidate_id: UUID, application_id: UUID) -> None:
    """Exibe os registros da candidatura e envia alterações pela API."""
    st.subheader("Entrevistas")
    path = f"/candidates/{candidate_id}/applications/{application_id}/interviews"
    try:
        interviews = read_api(path, list[Interview])
    except ApiConnectionError as exc:
        st.error(str(exc))
        return

    feedback_key = f"interview_feedback_{application_id}"
    feedback = st.session_state.pop(feedback_key, None)
    if feedback:
        st.success(feedback)

    create_key = f"interview_create_{application_id}"
    form_version = st.session_state.get(create_key, 0)
    with st.expander("Nova entrevista"):
        new = _interview_form(f"{create_key}_{form_version}")
    if new is not None:
        try:
            write_api("POST", path, new)
        except ApiConnectionError as exc:
            st.error(str(exc))
        else:
            st.session_state[feedback_key] = "Entrevista registrada."
            st.session_state[create_key] = form_version + 1
            st.rerun()

    if not interviews:
        st.info("Nenhuma entrevista registrada para esta candidatura.")
        return

    by_id = {interview.id: interview for interview in interviews}
    selected = st.selectbox(
        "Entrevista para consultar ou editar",
        options=list(by_id),
        format_func=lambda interview_id: _label(by_id[interview_id]),
        key=f"interview_selection_{application_id}",
    )
    if selected is None:
        return

    interview_path = f"{path}/{selected}"
    change = _interview_form(f"interview_edit_{selected}", by_id[selected])
    if change is not None:
        try:
            write_api("PATCH", interview_path, change)
        except ApiConnectionError as exc:
            st.error(str(exc))
        else:
            st.session_state[feedback_key] = "Entrevista atualizada."
            st.rerun()

    with st.form(f"interview_delete_{selected}"):
        confirmed = st.checkbox("Confirmo a exclusão desta entrevista.")
        remove = st.form_submit_button("Excluir entrevista")
    if remove and not confirmed:
        st.warning("Confirme a exclusão para remover a entrevista.")
    if remove and confirmed:
        try:
            write_api("DELETE", interview_path)
        except ApiConnectionError as exc:
            st.error(str(exc))
        else:
            st.session_state[feedback_key] = "Entrevista excluída."
            st.rerun()
