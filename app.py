from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

from analise import carregar, preparar

st.set_page_config(page_title="Análise de clientes e churn", layout="wide")

def salvar_nome():
    st.session_state["nome"] = st.session_state["entrada_nome"]


st.sidebar.title("Clientes e churn")
if "entrada_nome" not in st.session_state:
    st.session_state["entrada_nome"] = st.session_state.get("nome", "")
st.sidebar.text_input("Seu nome", key="entrada_nome", on_change=salvar_nome)
arquivo = st.sidebar.file_uploader("Base de clientes", type=["csv", "xlsx"])
arquivo_local = Path(__file__).parent / "dados" / "clientes.csv"
base = None
origem = ""
periodo = "Base completa"

if arquivo is not None or arquivo_local.exists():
    origem = arquivo.name if arquivo is not None else arquivo_local.name
    conteudo = arquivo.getvalue() if arquivo is not None else arquivo_local.read_bytes()
    try:
        aba = None
        if origem.lower().endswith(".xlsx"):
            with pd.ExcelFile(BytesIO(conteudo)) as planilha:
                aba = st.sidebar.selectbox("Aba da planilha", planilha.sheet_names)
        base = preparar(carregar(origem, conteudo, aba))
        if aba:
            origem = f"{origem} / {aba}"
        if "Trimestre" in base:
            base["Trimestre"] = base["Trimestre"].astype("string").fillna("Não informado")
            opcoes = sorted(base["Trimestre"].unique())
            periodo = st.sidebar.selectbox("Trimestre", opcoes)
            base = base[base["Trimestre"].eq(periodo)]
    except Exception as erro:
        base = None
        st.sidebar.error(f"Não foi possível ler a base. {erro}")

st.session_state["base"] = base
st.session_state["origem"] = origem
st.session_state["periodo"] = periodo

pagina = st.navigation([
    st.Page("inicio.py", title="Início", default=True),
    st.Page("pages/tabelas.py", title="Tabelas"),
    st.Page("pages/graficos.py", title="Gráficos"),
    st.Page("pages/relatorio.py", title="Relatório e download"),
])
pagina.run()
