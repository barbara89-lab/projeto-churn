import streamlit as st


def abrir_pagina(titulo):
    nome = st.session_state.get("nome", "").strip()
    st.write(f"Olá, {nome}!" if nome else "Olá!")
    st.title(titulo)
    base = st.session_state.get("base")
    if base is None:
        st.info("Carregue uma base CSV ou XLSX na barra lateral para ver esta página.")
        st.stop()
    st.caption(f"Período · {st.session_state['periodo']}")
    return base
