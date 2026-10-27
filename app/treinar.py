"""Treina o modelo de risco de cancelamento (churn) da base de telecom.

Este script só treina e avalia. Quem pontua clientes novos é o app.py,
que nunca chama .fit() em nada: só carrega o que este script deixa
salvo em modelo.joblib. Rode este arquivo sempre que quiser atualizar
o modelo (nova base, novo ajuste), e rode o app depois.
"""

import re

import joblib
import pandas as pd
import shap
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import average_precision_score, confusion_matrix, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Os caminhos ficam todos em caminhos.py, um nível acima: o app saiu da
# pasta do fim de semana 1 e foi para a raiz da disciplina, e os dados
# continuaram onde estavam. Centralizar isso evita que cada arquivo tenha
# a sua própria conta de "sobe um, entra noutro".
from caminhos import (
    CAMINHO_EXEMPLO,
    CAMINHO_EXPLICACOES,
    CAMINHO_MODELO,
    DADOS_TELECOM as CAMINHO_DADOS,
)

COLUNAS_NUMERICAS = ["SeniorCitizen", "tenure", "MonthlyCharges", "TotalCharges"]


def corrigir_total_charges(dados):
    # TotalCharges chega como texto por causa de linhas em branco: são
    # clientes com tenure = 0, ainda sem fatura fechada. O valor correto
    # não é uma média nem uma mediana, é 0 — é exatamente isso que
    # aconteceu. A mesma correção é usada aqui e no app.py, porque um CSV
    # novo pode trazer o mesmo tipo de cliente recém-chegado.
    dados = dados.copy()
    dados["TotalCharges"] = pd.to_numeric(dados["TotalCharges"], errors="coerce")
    dados.loc[dados["tenure"] == 0, "TotalCharges"] = 0.0
    return dados


def criar_pipeline():
    # As variáveis numéricas são padronizadas; o resto é texto e vira
    # colunas binárias por one-hot. O classificador é gradient boosting:
    # nos notebooks do bloco 5 ele empatou em AUC com uma regressão
    # logística mais simples, mas só um modelo baseado em árvore permite
    # o SHAP exato que a explicação individual do app vai precisar.
    colunas_categoricas = [c for c in COLUNAS_ESPERADAS if c not in COLUNAS_NUMERICAS]
    preprocessamento = ColumnTransformer([
        ("numericas", StandardScaler(), COLUNAS_NUMERICAS),
        ("categoricas", OneHotEncoder(handle_unknown="ignore"), colunas_categoricas),
    ])
    return Pipeline([
        ("preprocessamento", preprocessamento),
        ("classificador", GradientBoostingClassifier(random_state=42)),
    ])


# --- 1. Carregar os dados e preparar X, y -----------------------------------
df = pd.read_csv(CAMINHO_DADOS)
print(f"clientes carregados: {len(df)}")

# customerID é identificador, sem poder preditivo; Churn é o alvo, não uma
# variável explicativa. As duas saem de X.
X = df.drop(columns=["customerID", "Churn"])
print(f"colunas antes de tirar customerID e Churn: {df.shape[1]} | depois: {X.shape[1]}")
X = corrigir_total_charges(X)
y = (df["Churn"] == "Yes").astype(int)

print(f"valores ainda ausentes em TotalCharges depois da correção: {X['TotalCharges'].isnull().sum()}")
# valor ruim aqui seria qualquer ausente sobrando: indicaria uma linha com
# TotalCharges em branco e tenure diferente de zero, um caso que a regra
# acima não cobre.

COLUNAS_ESPERADAS = list(X.columns)
print(f"colunas que o app vai exigir de qualquer CSV novo: {len(COLUNAS_ESPERADAS)}")

# --- 2. Separar treino e teste -----------------------------------------------
# Um split único (não só validação cruzada) porque este script precisa de um
# grupo de clientes que o modelo nunca viu, para reportar uma matriz de
# confusão e um AUC de avaliação real, não só a média de vários folds.
X_treino, X_teste, y_treino, y_teste = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)
print(f"treino: {len(X_treino)} clientes | teste: {len(X_teste)} clientes")

# --- 3. Treinar no split de treino e avaliar no teste ------------------------
pipeline_avaliacao = criar_pipeline()
pipeline_avaliacao.fit(X_treino, y_treino)
probabilidades_teste = pipeline_avaliacao.predict_proba(X_teste)[:, 1]

auc_roc = roc_auc_score(y_teste, probabilidades_teste)
auc_pr = average_precision_score(y_teste, probabilidades_teste)
print(f"AUC-ROC no teste: {auc_roc:.4f}")
print(f"AUC precisão-recall no teste: {auc_pr:.4f}")
# valor ruim: AUC-ROC perto de 0,50 (o modelo não separa ninguém) ou um
# AUC-PR perto da prevalência da base (~0,265) — nesse caso o modelo não
# estaria fazendo melhor do que apostar direto na taxa geral de cancelamento.

previsoes_05 = (probabilidades_teste >= 0.5).astype(int)
tn, fp, fn, tp = confusion_matrix(y_teste, previsoes_05).ravel()
print("matriz de confusão no limiar 0,50 (real x previsto):")
print(f"  não cancelaria e não foi sinalizado: {tn}")
print(f"  não cancelaria mas foi sinalizado (oferta desperdiçada): {fp}")
print(f"  cancelaria e não foi sinalizado (cliente perdido): {fn}")
print(f"  cancelaria e foi sinalizado (abordagem certeira): {tp}")
# este limiar de 0,50 é só um retrato de avaliação; o limiar de verdade,
# ajustado por custo e capacidade da equipe, é assunto de uma versão futura
# do app, não desta primeira tela.

# --- 4. Treinar o modelo final com todos os dados ----------------------------
# Já sabemos, pela avaliação acima, o desempenho esperado do modelo. Para o
# modelo que vai para produção, treinamos de novo com 100% dos clientes
# (mesmo desenho de pipeline, mesmos hiperparâmetros), para não deixar de
# aproveitar os 30% que ficaram de fora só para teste.
pipeline_final = criar_pipeline()
pipeline_final.fit(X, y)

# --- 5. Salvar o modelo e as colunas esperadas -------------------------------
joblib.dump(
    {"pipeline": pipeline_final, "colunas_esperadas": COLUNAS_ESPERADAS},
    CAMINHO_MODELO,
)
print(f"modelo salvo em: {CAMINHO_MODELO}")

# --- 6. Pré-calcular as explicações SHAP para a aba de explicação individual -
# O TreeExplainer decompõe a previsão de um cliente numa soma de
# contribuições, uma por variável — mas calcular isso na hora, a cada clique
# do gerente na aba de explicação, seria lento, e o app.py não pode fazer
# conta pesada sozinho (ele só carrega e pontua). Por isso a conta roda aqui,
# uma única vez, para a base inteira, e o app só busca o resultado pronto
# pelo ID do cliente.
classificador_final = pipeline_final.named_steps["classificador"]
preprocessamento_final = pipeline_final.named_steps["preprocessamento"]

# Os nomes que saem do ColumnTransformer vêm com um prefixo técnico do
# pipeline ("numericas__tenure", "categoricas__Contract_Month-to-month").
# Sem tirar esse prefixo, o gráfico da aba de explicação mostraria o nome
# interno da transformação, não o nome real da variável.
nomes_colunas_transformadas = preprocessamento_final.get_feature_names_out()
nomes_colunas_transformadas = [
    re.sub(r"^(numericas__|categoricas__)", "", nome) for nome in nomes_colunas_transformadas
]
X_transformado = pd.DataFrame(
    preprocessamento_final.transform(X), columns=nomes_colunas_transformadas, index=X.index
)

explainer = shap.TreeExplainer(classificador_final)
explicacao = explainer(X_transformado)
escores_completos = pipeline_final.predict_proba(X)[:, 1]

print(f"valores SHAP calculados para {explicacao.values.shape[0]} clientes e {explicacao.values.shape[1]} variáveis")
# valor ruim aqui seria o número de variáveis não bater com
# len(nomes_colunas_transformadas): sinalizaria que o explainer não
# entendeu a mesma estrutura de colunas que o pré-processamento produziu.

joblib.dump(
    {
        "customer_ids": df["customerID"].tolist(),
        "dados_originais": X,
        "escores": escores_completos,
        "valores_shap": explicacao.values,
        "valor_base": explicacao.base_values,
        "nomes_colunas": nomes_colunas_transformadas,
    },
    CAMINHO_EXPLICACOES,
)
print(f"explicações SHAP salvas em: {CAMINHO_EXPLICACOES}")

# --- 7. Gerar um CSV de exemplo para o app funcionar sem upload --------------
# Sem Churn (é o desfecho que ainda não aconteceu para esses clientes) e sem
# a correção de TotalCharges (o app precisa aplicá-la sozinho, do jeito que
# aplicaria a qualquer CSV novo que alguém subisse). Usamos a base inteira,
# não uma amostra pequena: é o cenário real do app (toda a carteira ativa no
# início do mês), e só com volume suficiente o alerta de capacidade (300
# abordagens) chega a aparecer com o limiar padrão do slider.
exemplo = df.drop(columns=["Churn"])
exemplo.to_csv(CAMINHO_EXEMPLO, index=False)
print(f"exemplo de {len(exemplo)} clientes salvo em: {CAMINHO_EXEMPLO}")
