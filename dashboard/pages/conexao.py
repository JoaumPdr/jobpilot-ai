"""Mostra o resultado da consulta de saúde com reconsulta sob demanda."""

import streamlit as st

from dashboard.api import ApiConnectionError, DashboardSettings, check_api_health

st.title("Conexão com a API")

# O clique reexecuta a página e consulta /health novamente.
st.button("Verificar novamente")
try:
    status = check_api_health(DashboardSettings().jobpilot_api_url)
except ApiConnectionError as exc:
    st.error(str(exc))
else:
    if status == "healthy":
        st.success("API conectada e operacional.")
    else:
        st.warning("API conectada com serviço degradado. Verifique o PostgreSQL.")
