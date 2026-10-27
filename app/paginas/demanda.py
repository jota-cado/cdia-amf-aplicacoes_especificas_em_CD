"""Página do planejamento de demanda — fim de semana 2, bloco 10.

Mostra a previsão de pedidos dos próximos 28 dias com a banda de
incerteza e, a partir de dois custos que você informa, transforma essa
previsão em uma quantidade a comprar por dia.

Como na página de retenção, aqui não se treina nada: o
treinar_demanda.py já deixou a previsão pronta em disco.

Intervalo de confiança × intervalo de previsão — a distinção que esta
página inteira depende. O intervalo de CONFIANÇA cobre um parâmetro: a
média do processo, a inclinação da tendência. Ele encolhe sem limite
conforme a base cresce, porque incerteza sobre um parâmetro é ignorância
que mais dados compram. O intervalo de PREVISÃO cobre uma observação
futura individual — quantos pedidos entram na terça que vem — e soma
duas coisas: a incerteza do parâmetro MAIS a variação natural do
fenômeno. Por isso ele é sempre mais largo, e por isso ele NÃO encolhe
para zero com mais dados: a segunda parcela não vai embora. Quem
dimensiona estoque com um intervalo de confiança está planejando para a
média de um dia típico, e vai ficar sem produto em metade dos dias. As
bandas desta página são todas de previsão.
"""

from statistics import NormalDist

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from caminhos import CAMINHO_PREVISAO

AZUL = "#2a78d6"
LARANJA = "#eb6834"
VERDE = "#0ca30c"


def numero(valor, casas=0):
    """Formata no padrão brasileiro: ponto no milhar, vírgula no decimal."""
    return (f"{valor:,.{casas}f}".replace(",", "·").replace(".", ",").replace("·", "."))


def reais(valor):
    # A contrabarra antes do cifrão é obrigatória em texto de st.write: sem
    # ela, o Streamlit lê o par de cifrões como fórmula matemática e come o
    # trecho entre os dois.
    return "R\\$ " + numero(valor, 2)


# A previsão é um arquivo pequeno e imutável durante a sessão: carregar
# uma vez e manter em memória evita releitura a cada clique no slider.
@st.cache_resource
def carregar_previsao():
    return joblib.load(CAMINHO_PREVISAO)


try:
    pacote = carregar_previsao()
except FileNotFoundError:
    st.error(
        "A previsão ainda não foi gerada. Rode `python app/treinar_demanda.py` "
        "a partir da pasta raiz da disciplina e recarregue esta página."
    )
    st.stop()

previsao = pacote["previsao"].copy()
historico = pacote["historico"]

# --- 1. Título e explicação em linguagem de negócio -------------------------
st.title("Planejamento de demanda")
st.write(
    "Previsão do número de pedidos dos próximos 28 dias, com a faixa de "
    "incerteza em volta. Informe na barra lateral quanto custa faltar e "
    "quanto custa sobrar, e a ferramenta devolve quanto comprar por dia — "
    "que, como você vai ver, não é a previsão central."
)
st.caption(
    f"Modelo SARIMA{pacote['ordem']}{pacote['sazonal']}, treinado de "
    f"{pacote['treino_de']} a {pacote['treino_ate']}. No backtest de 16 origens "
    f"errou {pacote['mae_backtest']:.1f} pedidos por dia, contra "
    f"{pacote['mae_baseline']:.1f} do ingênuo sazonal."
)

# --- 2. Os dois custos, na barra lateral ------------------------------------
# Ficam na lateral porque são premissas de negócio, não parâmetros do
# modelo: mudam quando o contrato com o fornecedor muda, não quando a
# série muda.
st.sidebar.header("Custos da decisão")
custo_falta = st.sidebar.number_input(
    "Custo de faltar uma unidade (R$)", min_value=0.01, value=40.0, step=5.0,
    help="Margem perdida na venda que não aconteceu, mais o risco de perder o cliente.",
)
custo_sobra = st.sidebar.number_input(
    "Custo de sobrar uma unidade (R$)", min_value=0.01, value=10.0, step=5.0,
    help="Armazenagem, capital parado e risco de obsolescência.",
)

# A fórmula do jornaleiro (newsvendor). A intuição: comprar uma unidade a
# mais só compensa enquanto a chance de ela ser vendida for maior que a
# razão entre o custo de sobrar e o custo total dos dois erros. O ponto em
# que isso deixa de valer é exatamente este quantil.
quantil = custo_falta / (custo_falta + custo_sobra)
z = NormalDist().inv_cdf(quantil)
previsao["recomendado"] = np.clip(previsao["central"] + z * previsao["erro_padrao"], 0, None)

st.sidebar.caption(
    "custo_falta ÷ (custo_falta + custo_sobra). Com custos iguais ele dá 50% — "
    "a mediana. Quanto mais caro faltar, mais o quantil sobe."
)

# --- 3. Indicadores: o que a assimetria de custo muda, em unidades ----------
total_central = float(previsao["central"].sum())
total_recomendado = float(previsao["recomendado"].sum())
diferenca = total_recomendado - total_central

# O quantil do TOTAL do período não é a soma dos quantis diários. Somar
# quantis supõe que os 28 dias dão errado juntos, na mesma direção e no
# mesmo grau; a soma de variáveis normais é normal, e o seu desvio é bem
# menor que a soma dos desvios. Os dois números abaixo respondem a
# perguntas diferentes, e por isso aparecem lado a lado.
quantil_do_total = max(0.0, pacote["total_media"] + z * pacote["total_desvio"])

coluna_a, coluna_b, coluna_c, coluna_d = st.columns(4)
coluna_a.metric("Quantil ótimo", f"{quantil:.0%}")
coluna_b.metric("Previsão central (28 dias)", numero(total_central))
coluna_c.metric("Soma das recomendações diárias", numero(total_recomendado))
coluna_d.metric(f"Quantil {quantil:.0%} do total do período", numero(quantil_do_total))
# valor ruim aqui seria a soma das recomendações diárias ficar IGUAL ao
# quantil do total: significaria que o modelo acha que os 28 dias erram
# sempre em bloco, o que nenhuma série real faz.

# --- 4. O gráfico: passado recente, previsão e as três bandas ---------------
nivel = st.radio(
    "Faixa de incerteza exibida", options=[50, 80, 95], index=1,
    horizontal=True, format_func=lambda n: f"{n}%",
)

figura, eixo = plt.subplots(figsize=(11, 4.2))
eixo.plot(historico.index, historico.to_numpy(), color="#3d3c3a", linewidth=1.4,
          label="observado (últimos 120 dias)")
# A faixa escolhida no seletor é a única pintada; as outras duas ficam como
# contorno fino. Três faixas preenchidas ao mesmo tempo viram um borrão em
# que não se enxerga qual delas você pediu.
for faixa in (95, 80, 50):
    if faixa == nivel:
        eixo.fill_between(previsao["data"], previsao[f"lo{faixa}"], previsao[f"hi{faixa}"],
                          color=AZUL, alpha=.26, linewidth=0, zorder=2,
                          label=f"faixa de {faixa}%")
        for limite in (f"lo{faixa}", f"hi{faixa}"):
            eixo.plot(previsao["data"], previsao[limite], color=AZUL,
                      linewidth=1.3, alpha=.85, zorder=3)
    else:
        for limite in (f"lo{faixa}", f"hi{faixa}"):
            eixo.plot(previsao["data"], previsao[limite], color="#AEB6C2",
                      linewidth=1, linestyle=":", zorder=1)
eixo.plot(previsao["data"], previsao["central"], color=AZUL, linewidth=2.2,
          label="previsão central")
eixo.plot(previsao["data"], previsao["recomendado"], color=VERDE, linewidth=2.2,
          linestyle="--", label=f"recomendado (quantil {quantil:.0%})")
eixo.axvline(historico.index[-1], color=LARANJA, linewidth=1.4, linestyle=":")
eixo.set_ylabel("pedidos por dia")
eixo.legend(loc="upper left", frameon=False)
figura.autofmt_xdate()
figura.tight_layout()
st.pyplot(figura)
# valor ruim aqui seria a linha verde ABAIXO da azul com o custo de faltar
# maior que o de sobrar: significaria comprar menos justamente quando a
# falta é o erro caro.

largura_inicio = float(previsao[f"hi{nivel}"].iloc[0] - previsao[f"lo{nivel}"].iloc[0])
largura_fim = float(previsao[f"hi{nivel}"].iloc[-1] - previsao[f"lo{nivel}"].iloc[-1])
st.caption(
    f"A faixa de {nivel}% tem {numero(largura_inicio)} pedidos de largura no primeiro dia "
    f"e {numero(largura_fim)} no vigésimo oitavo. Ela alarga porque prever daqui a um mês "
    "é um problema mais difícil do que prever amanhã — e essa largura é informação, "
    "não defeito do modelo."
)

# --- 5. A tabela dia a dia, que é o que vai para a operação -----------------
st.header("Dia a dia")
tabela = previsao[["data", "dia_da_semana", "central", f"lo{nivel}", f"hi{nivel}",
                   "recomendado"]].copy()
tabela.columns = ["data", "dia", "central", "minimo", "maximo", "recomendado"]
tabela["data"] = pd.to_datetime(tabela["data"])

# column_config dá a cada coluna um rótulo e um `help`: o texto do help vira
# a explicação que aparece ao passar o mouse sobre o cabeçalho. É o lugar
# certo para o detalhe que não cabe no nome da coluna e que, solto na tela,
# viraria mais um parágrafo para ninguém ler.
st.dataframe(
    tabela, width="stretch", hide_index=True,
    column_config={
        "data": st.column_config.DateColumn("Data", format="DD/MM/YYYY"),
        "dia": st.column_config.TextColumn(
            "Dia",
            help="O dia da semana. O padrão semanal é forte nesta série: "
                 "segunda vende 47% mais que sábado."),
        "central": st.column_config.NumberColumn(
            "Previsão central", format="%.0f",
            help="O valor mais provável para o dia: metade dos cenários fica acima "
                 "e metade abaixo. É previsão, não quantidade a comprar — "
                 "comprar por ela é aceitar ficar sem produto em metade dos dias."),
        "minimo": st.column_config.NumberColumn(
            f"Mínimo ({nivel}%)", format="%.0f",
            help=f"Em {nivel}% dos cenários a demanda do dia fica entre o mínimo e o "
                 "máximo. É intervalo de PREVISÃO: cobre um dia individual, e por "
                 "isso é bem mais largo que um intervalo de confiança, que cobriria "
                 "apenas a média."),
        "maximo": st.column_config.NumberColumn(
            f"Máximo ({nivel}%)", format="%.0f",
            help=f"O outro extremo da faixa de {nivel}%. Fora dela ficam "
                 f"{(100-nivel)/2:.0f}% dos cenários de cada lado — portanto a demanda "
                 "pode passar daqui, só que raramente."),
        "recomendado": st.column_config.NumberColumn(
            f"Comprar (quantil {quantil:.0%})", format="%.0f",
            help=f"Quanto comprar neste dia. É o quantil {quantil:.0%} da distribuição "
                 "prevista, escolhido pelos custos de faltar e de sobrar — e é por isso "
                 "que ele não coincide com a previsão central."),
    },
)

exportar = tabela.copy()
exportar["data"] = exportar["data"].dt.strftime("%d/%m/%Y")
exportar.columns = ["Data", "Dia", "Previsão central", f"Mínimo ({nivel}%)",
                    f"Máximo ({nivel}%)", f"Comprar (quantil {quantil:.0%})"]
st.download_button(
    "Baixar recomendação (CSV)",
    data=exportar.to_csv(index=False).encode("utf-8"),
    file_name="recomendacao_demanda.csv",
    mime="text/csv",
)

# --- 6. Por que a recomendação não é a previsão central ---------------------
st.subheader("Por que não comprar exatamente a previsão")
st.write(
    "A previsão central é o ponto em que há a mesma chance de vender mais ou "
    "menos do que ela: comprar por ela significa aceitar ficar sem produto em "
    "metade dos dias. Isso só seria razoável se faltar e sobrar custassem igual."
)
st.write(
    f"Aqui faltar custa {reais(custo_falta)} e sobrar custa {reais(custo_sobra)} — "
    f"faltar é {numero(custo_falta / custo_sobra, 1)} vezes mais caro. A conta do "
    f"quantil traduz essa assimetria em um alvo de {quantil:.0%}: comprar o suficiente "
    f"para atender a demanda em {quantil:.0%} dos dias."
)
st.write(
    f"Na prática, são {'+' if diferenca >= 0 else ''}{numero(diferenca)} unidades em "
    f"28 dias ({numero(100 * diferenca / total_central, 1)}%) em relação à previsão "
    "central. Esse excedente não é folga nem pessimismo: é o preço calculado de evitar "
    "um erro que custa mais caro que o outro."
)

st.subheader("Comprar todo dia, ou comprar uma vez?")
st.write(
    f"Os dois totais da tela de cima respondem a perguntas diferentes, e a sua "
    f"operação decide qual vale. Se você **repõe estoque todo dia**, cada dia é uma "
    f"decisão própria: some as recomendações diárias e chegue a "
    f"**{numero(total_recomendado)}** unidades ao longo do mês."
)
st.write(
    f"Mas se é **uma compra só**, que precisa cobrir os 28 dias, o alvo é "
    f"**{numero(quantil_do_total)}** — "
    f"{numero(total_recomendado - quantil_do_total)} unidades a menos. Somar quantis "
    f"diários supõe que todos os 28 dias vão dar errado juntos, na mesma direção e no "
    f"mesmo grau. Não vão: os dias ruins são em parte compensados pelos bons, e é por "
    f"isso que o estoque de um mês inteiro precisa de proporcionalmente menos folga "
    f"que o estoque de um dia."
)

st.caption(
    "As faixas desta página são intervalos de **previsão** (onde cai um dia "
    "qualquer), não intervalos de confiança (onde está a média do processo). "
    "É o primeiro que serve para dimensionar estoque — o segundo é bem mais "
    "estreito e levaria a comprar de menos."
)
