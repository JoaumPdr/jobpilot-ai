"""Entrada e navegação principal do painel Streamlit do JobPilot."""

import streamlit as st

st.set_page_config(page_title="JobPilot AI")

page = st.navigation(
    [
        st.Page("dashboard/pages/inicio.py", title="Início", default=True),
        st.Page("dashboard/pages/conexao.py", title="Conexão com a API"),
    ]
)
page.run()
