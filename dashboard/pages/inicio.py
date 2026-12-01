"""Página inicial do painel com acesso à verificação da API."""

import streamlit as st

st.title("JobPilot AI")
st.write("Assistente pessoal para organizar vagas e acompanhar candidaturas.")
st.page_link("dashboard/pages/vagas.py", label="Consultar vagas")
st.page_link("dashboard/pages/ranking.py", label="Ver ranking")
st.page_link("dashboard/pages/candidaturas.py", label="Acompanhar candidaturas")
st.page_link("dashboard/pages/analytics.py", label="Consultar analytics")
