"""Gráficos de funil, demanda e desempenho com filtros de período."""

import streamlit as st

from dashboard.api import ApiConnectionError, read_api
from dashboard.contracts import AnalyticsDashboard, Funnel, Performance, SkillDemand
from dashboard.widgets import selected_candidate


def _percent(rate: float | None) -> str:
    return "—" if rate is None else f"{rate:.1%}".replace(".", ",")


def _number_percent(rate: float | None) -> float | None:
    return None if rate is None else 100 * rate


def _show_funnel(funnel: Funnel) -> None:
    st.subheader("Funil de candidaturas")
    counts = funnel.counts
    rates = funnel.rates
    response, interview, offer = st.columns(3)
    response.metric("Taxa de resposta", _percent(rates.response))
    interview.metric("Taxa de entrevista", _percent(rates.interview))
    offer.metric("Taxa de oferta", _percent(rates.offer))
    if counts.saved == 0:
        st.info("Nenhuma candidatura cadastrada no período.")
        return
    if counts.applied == 0:
        st.caption("As taxas ficam indefinidas quando não há envios.")
    stages = {
        "Salvas": counts.saved,
        "Planejadas": counts.planned,
        "Enviadas": counts.applied,
        "Com resposta": counts.responded,
        "Com entrevista": counts.interviewed,
        "Com oferta": counts.offered,
    }
    st.bar_chart(
        [{"Marco": label, "Candidaturas": value} for label, value in stages.items()],
        x="Marco",
        y="Candidaturas",
        sort=False,
        color="#315BF4",
        alt="Candidaturas por marco do funil",
    )


def _show_demand(demand: list[SkillDemand]) -> None:
    st.subheader("Competências mais demandadas")
    st.caption("Vagas coletadas no período com a competência registrada.")
    if not demand:
        st.info("Nenhuma competência registrada nas vagas coletadas no período.")
        return
    st.bar_chart(
        [{"Competência": item.skill, "Vagas": item.jobs} for item in demand[:10]],
        x="Competência",
        y="Vagas",
        horizontal=True,
        sort=False,
        color="#087D68",
        alt="Dez competências mais demandadas por número de vagas coletadas",
    )


def _show_performance(performance: Performance) -> None:
    st.subheader("Desempenho das candidaturas")
    dimensions = {
        "Fonte": performance.by_source,
        "Cargo": performance.by_role,
        "Competência": performance.by_skill,
    }
    dimension = st.selectbox(
        "Agrupar por", options=list(dimensions), key="analytics_dimension"
    )
    if dimension is None:
        return
    groups = dimensions[dimension]
    if not groups:
        st.info("Nenhum grupo de desempenho disponível no período.")
        return
    rows = [
        {
            dimension: item.group,
            "Envios": item.counts.applied,
            "Resposta (%)": _number_percent(item.rates.response),
            "Entrevista (%)": _number_percent(item.rates.interview),
            "Oferta (%)": _number_percent(item.rates.offer),
        }
        for item in groups
    ]
    if any(item.counts.applied for item in groups):
        st.bar_chart(
            rows,
            x=dimension,
            y=["Resposta (%)", "Entrevista (%)", "Oferta (%)"],
            y_label="Taxa (%)",
            stack=False,
            horizontal=True,
            color=["#315BF4", "#087D68", "#A34B00"],
            alt=f"Taxas de resposta, entrevista e oferta por {dimension.lower()}",
        )
    st.dataframe(rows, hide_index=True)


st.title("Analytics")
candidate_id = selected_candidate()
if candidate_id is None:
    st.stop()

start_column, end_column = st.columns(2)
start = start_column.date_input(
    "Data inicial", value=None, format="DD/MM/YYYY", key="analytics_start"
)
end = end_column.date_input(
    "Data final", value=None, format="DD/MM/YYYY", key="analytics_end"
)
st.caption(
    "Datas em UTC. O funil acompanha candidaturas cadastradas no período, "
    "incluindo seus desfechos posteriores."
)
if start is not None and end is not None and start > end:
    st.error("A data inicial deve ser anterior ou igual à data final.")
    st.stop()

params = {"candidate_id": str(candidate_id)}
if start is not None:
    params["start_date"] = start.isoformat()
if end is not None:
    params["end_date"] = end.isoformat()

try:
    analytics = read_api("/analytics/dashboard", AnalyticsDashboard, params=params)
except ApiConnectionError as exc:
    st.error(str(exc))
    st.stop()

_show_funnel(analytics.funnel)
_show_demand(analytics.skill_demand)
_show_performance(analytics.performance)
