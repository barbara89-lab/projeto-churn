# Análise de clientes e cancelamentos

Projeto de Dataviz de Bárbara Rodrigues. O painel reúne motivos declarados de saída, volume e taxa de churn, comparações por segmento e indicadores da carteira.

## Abrir no Windows

Extraia o ZIP, abra a pasta que contém `app.py` no VS Code e execute no terminal:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Carregue o CSV ou XLSX na barra lateral. Para Excel, selecione a aba que contém a base consolidada. Use os cabeçalhos originais do enunciado. São necessários `CustomerID` e pelo menos um entre `Churn Value`, `Churn Label` e `Customer Status`. Para analisar os motivos, inclua `Churn Category` e `Churn Reason`. Use uma linha por cliente. Se houver diferentes linhas para o mesmo cliente por trimestre, envie um trimestre por vez. A interface permite selecionar o trimestre quando a coluna existe.

Se o dataset do curso tiver autorização para publicação, salve um CSV consolidado em `dados/clientes.csv`, remova a regra `dados/` do arquivo `.gitignore` e inclua o CSV no repositório. Assim o professor verá os resultados ao abrir o link. Com a configuração de upload, cada visitante carrega sua própria base.

## Publicar e entregar

1. Coloque o conteúdo desta pasta em um repositório público no GitHub. Confirme que `app.py` e `requirements.txt` estão na raiz.
2. Acesse [Streamlit Community Cloud](https://share.streamlit.io/), selecione **Create app** e indique repositório, branch e `app.py`. Em **App URL**, informe o nome completo separado por hífens, por exemplo `barbara-rodrigues` se corresponder ao nome completo e estiver disponível.
3. Abra a URL publicada e confira a navegação, as tabelas, os gráficos e o download. Registre a data real da publicação.
4. Até 17/12/2026 às 23h59, envie o link por e-mail para guilherme.trevisan@ytonihon.com.br. Inclua a data do deploy no corpo. Se a confirmação não chegar, contate o professor via WhatsApp.

**Assunto sugerido** — Entrega do projeto de Dataviz | Bárbara Rodrigues

Olá, Guilherme!

Segue o link do meu projeto de Dataviz sobre cancelamento de clientes.

Site: [cole o link publicado]  
Data do deploy: [dd/mm/aaaa]

Obrigada,  
Bárbara Rodrigues

## Roteiro do vídeo de 2 a 3 minutos

- **0:00–0:25** — Na página inicial, explique a pergunta do negócio e mostre quantos clientes cancelaram e qual foi a taxa.
- **0:25–1:05** — Abra Gráficos, mostre um motivo declarado da base e compare dois contratos ou duas faixas de permanência. Aponte também o volume de clientes de cada grupo.
- **1:05–1:45** — Abra a função `segmentos` de `analise.py`. Explique que cada grupo recebe uma contagem de clientes, a soma dos cancelamentos e a divisão entre essas duas medidas.
- **1:45–2:15** — Mostre o relatório e clique em baixar. Em `pages/relatorio.py`, mostre que a mesma variável `texto` alimenta a tela e o arquivo.
