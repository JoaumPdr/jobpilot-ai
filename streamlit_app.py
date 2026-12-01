"""Entrada e navegação principal do painel Streamlit do JobPilot."""

import streamlit as st

from dashboard.widgets import CANDIDATE_KEY, reset_ranking_offset

st.set_page_config(page_title="JobPilot AI")

page = st.navigation(
    [
        st.Page("dashboard/pages/inicio.py", title="Início", default=True),
        st.Page("dashboard/pages/vagas.py", title="Vagas"),
        st.Page("dashboard/pages/ranking.py", title="Ranking"),
        st.Page("dashboard/pages/candidaturas.py", title="Candidaturas"),
        st.Page("dashboard/pages/analytics.py", title="Analytics"),
        st.Page("dashboard/pages/conexao.py", title="Conexão com a API"),
    ]
)
st.sidebar.text_input(
    "UUID do candidato",
    key=CANDIDATE_KEY,
    on_change=reset_ranking_offset,
    help="Usado no ranking, nas candidaturas e em analytics. Copie o ID do perfil na API.",
)
page.run()
