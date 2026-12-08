import streamlit as st

from analise import relatorio
from interface import abrir_pagina

base = abrir_pagina("Relatório e download")
texto = relatorio(base, st.session_state["origem"], st.session_state["periodo"])
st.download_button("Baixar relatório (.txt)", texto.encode("utf-8-sig"),
                   file_name="relatorio_churn.txt", mime="text/plain")
st.text(texto)
