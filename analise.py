from io import BytesIO
from pathlib import Path
import re
import unicodedata

import pandas as pd


def normalizar(valor):
    texto = unicodedata.normalize("NFKD", str(valor).casefold())
    return re.sub(r"[^a-z0-9]", "", texto.encode("ascii", "ignore").decode())


def preparar(dados):
    dados = dados.copy()
    colunas = {normalizar(col): col for col in dados.columns}
    if "customerid" not in colunas:
        raise ValueError("A base precisa da coluna CustomerID.")
    identificadores = dados[colunas["customerid"]].astype("string").str.strip()
    if identificadores.fillna("").eq("").any() or identificadores.duplicated().any():
        raise ValueError("CustomerID precisa estar preenchido e ser único. Se houver vários trimestres por cliente, envie um trimestre por vez.")
    if dados.empty:
        raise ValueError("O arquivo não contém clientes.")

    indicadores = []
    mapeamentos = {
        "churnvalue": {"0": 0, "1": 1},
        "churnlabel": {"yes": 1, "sim": 1, "no": 0, "nao": 0},
        "customerstatus": {"churned": 1, "desligado": 1, "cancelado": 1,
                           "stayed": 0, "joined": 0, "permanecido": 0, "ingressado": 0},
    }
    for chave, mapa in mapeamentos.items():
        if chave in colunas:
            valores = dados[colunas[chave]]
            if chave == "churnvalue":
                indicadores.append(pd.to_numeric(valores, errors="coerce").where(lambda s: s.isin([0, 1])))
            else:
                indicadores.append(valores.map(normalizar).map(mapa))
    if not indicadores:
        raise ValueError("Inclua Churn Value, Churn Label ou Customer Status.")
    status = pd.concat(indicadores, axis=1)
    if status.nunique(axis=1).gt(1).any():
        raise ValueError("Há divergências entre as colunas de status de cancelamento.")
    churn = status.bfill(axis=1).iloc[:, 0]
    if churn.isna().any():
        raise ValueError("Há clientes sem um status de cancelamento reconhecido.")

    base = pd.DataFrame({"Cancelou": churn.astype(int)})
    nomes = {
        "Churn Category": "Categoria", "Churn Reason": "Motivo",
        "Contract": "Contrato", "Internet Type": "Tecnologia de internet",
        "Internet Service": "Internet", "Payment Method": "Pagamento",
        "Offer": "Oferta", "City": "Cidade", "Customer Status": "Status",
        "Quarter": "Trimestre", "Monthly Charge": "Mensalidade",
        "Satisfaction Score": "Satisfação", "Tenure in Months": "Tempo de casa",
        "CLTV": "CLTV", "Churn Score": "Escore de churn",
    }
    for origem, destino in nomes.items():
        chave = normalizar(origem)
        if origem == "CLTV" and chave not in colunas:
            chave = "cltvvalordevidadocliente"
        if chave in colunas:
            base[destino] = dados[colunas[chave]]
    for coluna in ("Mensalidade", "Satisfação", "Tempo de casa", "CLTV", "Escore de churn"):
        if coluna in base:
            base[coluna] = pd.to_numeric(base[coluna], errors="coerce")
    if "Tempo de casa" in base:
        base["Faixa de permanência"] = pd.cut(
            base["Tempo de casa"], [-1, 6, 12, 24, float("inf")],
            labels=["0 a 6 meses", "7 a 12 meses", "13 a 24 meses", "25 meses ou mais"],
        )
    return base


def carregar(nome, conteudo, aba=None):
    if Path(nome).suffix.lower() == ".xlsx":
        return pd.read_excel(BytesIO(conteudo), sheet_name=aba if aba is not None else 0)
    try:
        return pd.read_csv(BytesIO(conteudo), sep=None, engine="python", encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(BytesIO(conteudo), sep=None, engine="python", encoding="cp1252")


def frequencia(base, coluna):
    valores = base[coluna].astype("string").str.strip().replace("", pd.NA).fillna("Não informado")
    tabela = valores.value_counts().rename("Clientes").rename_axis(coluna).reset_index()
    tabela["Participação (%)"] = (100 * tabela["Clientes"] / len(base)).round(2)
    return tabela


def segmentos(base, coluna):
    grupos = base[coluna].astype("string").str.strip().replace("", pd.NA).fillna("Não informado")
    tabela = base.groupby(grupos)["Cancelou"].agg(Clientes="size", Cancelamentos="sum").reset_index()
    tabela["Taxa de churn (%)"] = (100 * tabela["Cancelamentos"] / tabela["Clientes"]).round(2)
    return tabela.sort_values(["Cancelamentos", "Clientes"], ascending=False)


def relatorio(base, origem, periodo):
    cancelados = base[base["Cancelou"].eq(1)]
    total = len(base)
    quantidade = len(cancelados)
    linhas = [
        "RELATÓRIO DE CLIENTES E CANCELAMENTOS",
        f"Arquivo: {origem}",
        f"Período: {periodo}",
        "",
        f"Clientes na base: {total}",
        f"Cancelamentos: {quantidade}",
        f"Clientes sem cancelamento: {total - quantidade}",
        f"Taxa de churn: {100 * quantidade / total:.2f}%",
        "",
        "DESTAQUES",
    ]
    if quantidade and "Motivo" in base:
        motivos = frequencia(cancelados, "Motivo")
        motivos = motivos[motivos["Motivo"].ne("Não informado")]
        if not motivos.empty:
            maior = motivos["Clientes"].max()
            lideres = ", ".join(motivos.loc[motivos["Clientes"].eq(maior), "Motivo"])
            linhas.append(f"- Motivo(s) informado(s) mais frequente(s): {lideres} ({maior} cancelamentos por motivo).")
    if quantidade and "Contrato" in base:
        contratos = segmentos(base, "Contrato")
        maior = contratos["Cancelamentos"].max()
        for grupo, clientes, perdas, taxa in contratos[contratos["Cancelamentos"].eq(maior)].itertuples(index=False, name=None):
            linhas.append(f"- Contrato com maior volume de saída: {grupo}, {perdas} de {clientes} clientes ({taxa:.2f}%).")
    linhas.extend(["", "MOTIVOS DECLARADOS"])
    if quantidade == 0:
        linhas.append("Nenhum cancelamento no recorte.")
    for coluna in ("Categoria", "Motivo"):
        if quantidade and coluna in base:
            linhas.append(coluna.upper())
            for rotulo, clientes, percentual in frequencia(cancelados, coluna).itertuples(index=False, name=None):
                linhas.append(f"- {rotulo}: {clientes} ({percentual:.2f}% dos cancelamentos)")
        elif quantidade:
            linhas.append(f"{coluna}: coluna ausente no arquivo.")
    linhas.extend(["", "CANCELAMENTOS POR SEGMENTO"])
    for coluna in ("Contrato", "Faixa de permanência", "Satisfação", "Tecnologia de internet", "Internet", "Pagamento", "Oferta"):
        if coluna in base:
            linhas.append(coluna.upper())
            for rotulo, clientes, perdas, taxa in segmentos(base, coluna).itertuples(index=False, name=None):
                linhas.append(f"- {rotulo}: {perdas} de {clientes} clientes ({taxa:.2f}%)")
    linhas.extend(["", "INDICADORES DA CARTEIRA"])
    for coluna in ("Mensalidade", "Satisfação", "Tempo de casa", "CLTV"):
        if coluna in base and base[coluna].notna().any():
            linhas.append(f"- {coluna} média: {base[coluna].mean():.2f} ({base[coluna].count()} valores válidos)")
    for coluna in ("Status", "Oferta"):
        if coluna in base:
            linhas.append(coluna.upper())
            for rotulo, clientes, percentual in frequencia(base, coluna).itertuples(index=False, name=None):
                linhas.append(f"- {rotulo}: {clientes} ({percentual:.2f}% da carteira)")
    linhas.extend([
        "", "COMO INTERPRETAR",
        "A taxa de churn divide os cancelamentos por todos os clientes do recorte, incluindo ingressantes quando presentes.",
        "Os motivos são respostas registradas entre clientes que cancelaram. As taxas por grupo mostram associações e devem ser lidas com o tamanho do grupo.",
        "Compare volume e taxa para priorizar os segmentos e investigue o motivo declarado mais frequente antes de definir uma ação.",
    ])
    return "\n".join(linhas)
