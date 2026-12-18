"""Onde cada arquivo do app mora.

O app saiu da pasta do final de semana 1 e passou para a raiz da
disciplina, porque ele deixou de ser "o app do churn" e virou a prateleira
de modelos do curso: cada tema acrescenta uma página. Os dados, esses,
continuam na pasta do fim de semana que os usa — e é por isso que os
caminhos abaixo sobem um nível e entram na pasta certa.
"""

from pathlib import Path

PASTA_APP = Path(__file__).resolve().parent
RAIZ = PASTA_APP.parent

# --- retenção (fim de semana 1, bloco 6) ------------------------------------
DADOS_TELECOM = RAIZ / "fds1_modelos_preditivos" / "dados" / "telco-customer-churn.csv"
CAMINHO_MODELO = PASTA_APP / "modelo.joblib"
CAMINHO_EXPLICACOES = PASTA_APP / "explicacoes.joblib"
CAMINHO_EXEMPLO = PASTA_APP / "clientes_exemplo.csv"

# --- demanda (fim de semana 2, bloco 10) ------------------------------------
DADOS_OLIST = RAIZ / "fds2_series_temporais" / "dados" / "olist" / "olist_orders_dataset.csv"
CAMINHO_PREVISAO = PASTA_APP / "previsao_demanda.joblib"

# --- recomendação (fim de semana 3, bloco 16) -------------------------------
DADOS_MOVIELENS = RAIZ / "fds3_nlp_embeddings_recomendacao" / "dados" / "ml-100k"
CAMINHO_RECOMENDACAO = PASTA_APP / "recomendacao.joblib"
