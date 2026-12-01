"""Controles de candidato e paginação compartilhados entre páginas."""

from uuid import UUID

import streamlit as st

from dashboard.contracts import Page

CANDIDATE_KEY = "candidate_id"
RANKING_OFFSET_KEY = "ranking_offset"


def selected_candidate() -> UUID | None:
    """Valida o candidato da barra lateral e orienta o preenchimento."""
    candidate_id = st.session_state[CANDIDATE_KEY].strip()
    if not candidate_id:
        st.info("Informe o UUID do candidato na barra lateral.")
        return None
    try:
        return UUID(candidate_id)
    except ValueError:
        st.error("Informe um UUID de candidato válido.")
        return None


def reset_ranking_offset() -> None:
    """Volta à primeira página do ranking ao mudar de candidato."""
    st.session_state[RANKING_OFFSET_KEY] = 0


def _set_offset(key: str, offset: int) -> None:
    st.session_state[key] = offset


def pagination[T](page: Page[T], key: str) -> None:
    """Navega pelos deslocamentos de página informados pela API."""
    if page.offset == 0 and not page.has_more:
        return
    previous, following = st.columns(2)
    previous.button(
        "Anterior",
        key=f"{key}_previous",
        disabled=page.offset == 0,
        on_click=_set_offset,
        args=(key, max(0, page.offset - page.limit)),
    )
    following.button(
        "Próxima",
        key=f"{key}_next",
        disabled=not page.has_more,
        on_click=_set_offset,
        args=(key, page.offset + page.limit),
    )
