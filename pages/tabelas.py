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
