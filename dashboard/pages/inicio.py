"""Página inicial do painel com acesso à verificação da API."""

import streamlit as st

st.title("JobPilot AI")
st.write("Assistente pessoal para organizar vagas e acompanhar candidaturas.")
st.page_link("dashboard/pages/conexao.py", label="Verificar conexão com a API")
