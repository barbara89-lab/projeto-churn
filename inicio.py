import streamlit as st

st.title("Análise de clientes e cancelamentos")
st.write("Acompanhe quantos clientes cancelaram, os motivos registrados e o perfil da carteira.")
base = st.session_state.get("base")
if base is None:
    st.info("Carregue a base CSV ou XLSX na barra lateral para começar.")
else:
    total = len(base)
    cancelamentos = int(base["Cancelou"].sum())
    colunas = st.columns(3)
    colunas[0].metric("Clientes na base", total)
    colunas[1].metric("Cancelamentos", cancelamentos)
    colunas[2].metric("Taxa de churn", f"{100 * cancelamentos / total:.2f}%")
    st.caption(f"Período · {st.session_state['periodo']}")
st.write("Use a barra lateral para abrir as tabelas, explorar os gráficos ou baixar o relatório.")
