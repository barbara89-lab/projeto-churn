import plotly.express as px
import streamlit as st

from analise import frequencia, segmentos
from interface import abrir_pagina

base = abrir_pagina("Gráficos")
cancelados = base[base["Cancelou"].eq(1)]
st.subheader("Clientes por situação")
figura = px.bar(
    x=["Cancelaram", "Sem cancelamento"],
    y=[len(cancelados), len(base) - len(cancelados)],
    labels={"x": "Situação", "y": "Clientes"},
    color_discrete_sequence=["#145C63"],
)
st.plotly_chart(figura, config={"staticPlot": True})
if not cancelados.empty:
    for coluna in ("Categoria", "Motivo"):
        if coluna in base:
            tabela = frequencia(cancelados, coluna).head(10).iloc[::-1]
            figura = px.bar(tabela, x="Clientes", y=coluna, orientation="h",
                            hover_data=["Participação (%)"], color_discrete_sequence=["#145C63"])
            st.subheader("Categorias de cancelamento" if coluna == "Categoria" else "Até 10 motivos mais frequentes")
            st.plotly_chart(figura)
opcoes = [col for col in ("Contrato", "Faixa de permanência", "Satisfação", "Internet", "Tecnologia de internet", "Pagamento", "Oferta") if col in base]
if opcoes:
    st.subheader("Taxa de churn por segmento")
    coluna = st.selectbox("Comparar por", opcoes)
    tabela = segmentos(base, coluna)
    figura = px.bar(tabela, x=coluna, y="Taxa de churn (%)", hover_data=["Clientes", "Cancelamentos"],
                    color_discrete_sequence=["#145C63"])
    st.plotly_chart(figura)
    st.caption("Passe o mouse sobre uma barra para consultar o tamanho do grupo e os cancelamentos.")
if "Mensalidade" in base and base["Mensalidade"].notna().any():
    st.subheader("Distribuição das mensalidades")
    st.plotly_chart(px.histogram(base, x="Mensalidade", labels={"count": "Clientes"},
                                 color_discrete_sequence=["#145C63"]).update_yaxes(title="Clientes"))
