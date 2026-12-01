"""Ranking persistido e evidências da pontuação de cada vaga."""

from decimal import Decimal

import streamlit as st

from dashboard.api import ApiConnectionError, read_api
from dashboard.contracts import Match, MatchDetail, Page, Requirement
from dashboard.widgets import RANKING_OFFSET_KEY, pagination, selected_candidate


def _score_label(score: Decimal | None) -> str:
    return "Sem pontuação" if score is None else f"{score:.1%}".replace(".", ",")


def _requirement_group(title: str, requirements: list[Requirement]) -> None:
    st.subheader(title)
    if not requirements:
        st.caption("Nenhum requisito neste grupo.")
    for item in requirements:
        st.text(f"{item.skill_name} · {item.requirement_type}")
        if item.evidence_snippet:
            st.text(item.evidence_snippet)
        if item.candidate_skill:
            st.text(f"Habilidade no perfil: {item.candidate_skill}")


st.title("Ranking")
candidate_id = selected_candidate()
if candidate_id is None:
    st.stop()

path = f"/candidates/{candidate_id}/matches"
try:
    page = read_api(
        path,
        Page[Match],
        params={
            "limit": 20,
            "offset": st.session_state.get(RANKING_OFFSET_KEY, 0),
            "include_unscored": True,
        },
    )
except ApiConnectionError as exc:
    st.error(str(exc))
    st.stop()

if not page.items:
    st.info("Nenhuma avaliação de compatibilidade nesta página.")
else:
    st.dataframe(
        [
            {
                "Vaga": item.job.title,
                "Empresa": item.job.company,
                "Pontuação": _score_label(item.match_score),
            }
            for item in page.items
        ],
        hide_index=True,
    )
pagination(page, RANKING_OFFSET_KEY)
if not page.items:
    st.stop()

matches_by_job = {item.job.id: item for item in page.items}
selection = st.selectbox(
    "Vaga para explicar",
    options=list(matches_by_job),
    format_func=lambda job_id: (
        f"{matches_by_job[job_id].job.title} · {matches_by_job[job_id].job.company}"
    ),
    index=None,
    placeholder="Selecione uma vaga",
    key=f"match_{candidate_id}_{page.offset}",
)
if selection is None:
    st.stop()

match = matches_by_job[selection]
try:
    detail = read_api(
        f"{path}/{match.job.id}",
        MatchDetail,
        params={"scoring_version": match.scoring_version},
    )
except ApiConnectionError as exc:
    st.error(str(exc))
    st.stop()

st.metric("Pontuação", _score_label(detail.match_score))
st.text(f"Versão do cálculo: {detail.scoring_version}")
if detail.knockout_flags:
    st.warning("Uma regra eliminatória impediu o cálculo da pontuação.")
    for flag in detail.knockout_flags:
        st.text(f"{flag.code.replace('_', ' ').capitalize()}: {flag.actual}")
elif detail.match_score is None:
    st.info("Os requisitos avaliados não produziram uma média de compatibilidade.")
else:
    st.text(
        f"Soma ponderada ÷ peso total: {detail.analysis.weighted_sum} ÷ {detail.analysis.total_weight}"
    )

_requirement_group("Atendidos", detail.analysis.met)
_requirement_group("Ausentes", detail.analysis.absent)
_requirement_group("Não confirmados", detail.analysis.unconfirmed)
