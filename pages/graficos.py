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

import streamlit as st

from analise import relatorio
from interface import abrir_pagina

base = abrir_pagina("Relatório e download")
texto = relatorio(base, st.session_state["origem"], st.session_state["periodo"])
st.download_button("Baixar relatório (.txt)", texto.encode("utf-8-sig"),
                   file_name="relatorio_churn.txt", mime="text/plain")
st.text(texto)

import streamlit as st

from analise import frequencia, segmentos
from interface import abrir_pagina

base = abrir_pagina("Tabelas")
cancelados = base[base["Cancelou"].eq(1)]
st.subheader("Motivos de saída")
if cancelados.empty:
    st.info("Nenhum cancelamento no recorte.")
else:
    for coluna in ("Categoria", "Motivo"):
        if coluna in base:
            st.table(frequencia(cancelados, coluna).set_index(coluna))
        else:
            st.caption(f"{coluna} ausente no arquivo.")
st.subheader("Churn por segmento")
opcoes = [col for col in ("Contrato", "Faixa de permanência", "Satisfação",
                           "Tecnologia de internet", "Internet", "Pagamento", "Oferta", "Cidade") if col in base]
if opcoes:
    coluna = st.selectbox("Segmento", opcoes)
    tabela = segmentos(base, coluna)
    st.table(tabela.head(25).set_index(coluna))
    if len(tabela) > 25:
        st.caption("Exibindo os 25 grupos com maior volume de cancelamentos.")
st.subheader("Composição da carteira")
for coluna in ("Status", "Oferta"):
    if coluna in base:
        st.table(frequencia(base, coluna).set_index(coluna))
