"""Treina o modelo de demanda diária do e-commerce e salva a previsão.

Mesma divisão de trabalho do treinar.py da retenção: este script é o
único que ajusta modelo. A página do app não chama `.fit()` em nada —
ela carrega o arquivo que este script deixa pronto e se preocupa só com
a decisão. Rode este arquivo sempre que a série for atualizada, e abra
o app depois.

A partir da pasta raiz da disciplina:

    python app/treinar_demanda.py
"""

import joblib
import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX

from caminhos import CAMINHO_PREVISAO, DADOS_OLIST

# O modelo vencedor do backtest do bloco 9, na série crua. Os números não
# saem de um palpite: foram escolhidos por busca automática minimizando o
# AIC, e depois conferidos nas 16 origens do backtest do bloco 8.
ORDEM = (2, 1, 2)
SAZONAL = (0, 1, 1, 7)      # o 7 é o ciclo da semana

# A série só é confiável neste intervalo. Antes de 2017 a plataforma ainda
# estava em rampa de adoção (o crescimento é de cadastro de lojistas, não
# de demanda); depois de 23/08/2018 o registro de pedidos fica incompleto
# e a série despenca por um motivo que não é de negócio. Treinar fora
# dessa janela é aprender ruído de coleta.
INICIO, FIM = "2017-01-01", "2018-08-22"
HORIZONTE = 28


def construir_serie():
    # Uma linha por pedido vira uma contagem por dia. O reindex com
    # fill_value=0 é importante: um dia sem nenhum pedido precisa aparecer
    # como zero, não sumir da série — se sumisse, o modelo passaria a tratar
    # dias diferentes como se fossem consecutivos, e o ciclo semanal
    # desandaria.
    pedidos = pd.read_csv(DADOS_OLIST, usecols=["order_purchase_timestamp"])
    pedidos["data"] = pd.to_datetime(pedidos["order_purchase_timestamp"]).dt.normalize()
    diaria = pedidos.groupby("data").size().rename("pedidos")
    calendario = pd.date_range(diaria.index.min(), diaria.index.max(), freq="D")
    return diaria.reindex(calendario, fill_value=0).asfreq("D").loc[INICIO:FIM]


print("--- 1. Série diária de pedidos -------------------------------------")
serie = construir_serie()
print(f"{len(serie)} dias, de {serie.index.min():%d/%m/%Y} a {serie.index.max():%d/%m/%Y}")
print(f"média {serie.mean():.1f} pedidos/dia · mínimo {serie.min()} · máximo {serie.max()}")
# valor ruim aqui seria um número de dias diferente do intervalo entre as
# duas datas: sinal de que algum dia ficou de fora e o calendário tem buraco.

print("\n--- 2. Ajuste do SARIMA na série completa --------------------------")
# enforce_stationarity e enforce_invertibility desligados: com diferenciação
# sazonal, o otimizador costuma passear por regiões que essas restrições
# proíbem, e o ajuste falha por um motivo que não é estatístico.
modelo = SARIMAX(
    serie,
    order=ORDEM,
    seasonal_order=SAZONAL,
    enforce_stationarity=False,
    enforce_invertibility=False,
).fit(disp=False)
print(f"SARIMA{ORDEM}{SAZONAL} · AIC {modelo.aic:.1f}")

residuos = pd.Series(modelo.resid[8:])          # as primeiras perdas da diferenciação
print(f"resíduo: média {residuos.mean():+.2f} · desvio {residuos.std():.1f}")
# valor ruim aqui seria uma média de resíduo longe de zero: o modelo estaria
# errando sempre para o mesmo lado, e a previsão central nasceria enviesada.

print("\n--- 3. Previsão dos próximos 28 dias -------------------------------")
previsao = modelo.get_forecast(HORIZONTE)
central = previsao.predicted_mean
erro_padrao = previsao.se_mean

DIAS_PT = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
tabela = pd.DataFrame({
    "data": central.index,
    "dia_da_semana": [DIAS_PT[d] for d in central.index.dayofweek],
    "central": central.to_numpy(),
    # O erro-padrão da previsão é o que permite, lá no app, calcular
    # QUALQUER quantil sem ter de reajustar o modelo: basta central +
    # z(q) × erro_padrao. Guardar só os limites de 80% engessaria a
    # calculadora de custo nos níveis que escolhemos aqui.
    "erro_padrao": erro_padrao.to_numpy(),
})

for nivel in (50, 80, 95):
    limites = previsao.conf_int(alpha=1 - nivel / 100)
    # O piso em zero não é cosmético: número de pedidos não é negativo, e
    # uma banda que desce abaixo de zero sugere ao gestor uma possibilidade
    # que não existe.
    tabela[f"lo{nivel}"] = np.clip(limites.iloc[:, 0].to_numpy(), 0, None)
    tabela[f"hi{nivel}"] = limites.iloc[:, 1].to_numpy()

print(tabela[["data", "dia_da_semana", "central", "lo80", "hi80"]].head(7).to_string(index=False))
largura_1 = tabela["hi80"][0] - tabela["lo80"][0]
largura_28 = tabela["hi80"].iloc[-1] - tabela["lo80"].iloc[-1]
print(f"\nlargura da banda de 80%: {largura_1:.0f} pedidos no dia 1, "
      f"{largura_28:.0f} no dia 28 ({largura_28 / largura_1:.2f}×)")
# valor ruim aqui seria uma banda que NÃO alarga com o horizonte: previsão
# para 28 dias à frente é mais incerta que para amanhã, e uma banda de
# largura constante indicaria que a incerteza está sendo subestimada.

print("\n--- 4. A distribuição do TOTAL dos 28 dias -------------------------")
# Somar os quantis diários NAO da o quantil da soma. O quantil de 80% de
# cada dia supoe que todos os 28 dias dao errado juntos, na mesma direcao e
# no mesmo grau — e nem o pior cenario e assim. Para decidir uma compra
# unica que cobre o periodo, e preciso a distribuicao do total.
#
# Como as previsoes do SARIMA sao conjuntamente normais, a soma delas
# tambem e normal: bastam a media e o desvio. A media e a soma das medias;
# o desvio depende da covariancia entre os dias, que sai mais facil por
# simulacao do que por formula.
np.random.seed(42)
caminhos = np.asarray(modelo.simulate(nsimulations=HORIZONTE, anchor="end",
                                      repetitions=20000)).reshape(HORIZONTE, -1)
totais = caminhos.sum(axis=0)
total_media, total_desvio = float(totais.mean()), float(totais.std(ddof=1))
print(f"total dos 28 dias: média {total_media:.0f} · desvio {total_desvio:.0f}")
print(f"se os dias fossem independentes o desvio seria {np.sqrt((erro_padrao**2).sum()):.0f}; "
      f"se andassem perfeitamente juntos, {erro_padrao.sum():.0f}")
# valor ruim aqui seria um desvio do total igual a soma dos desvios diarios:
# significaria que o modelo acha que os 28 dias erram sempre em bloco, o que
# nenhuma serie real faz.

print("\n--- 5. Salvar para o app -------------------------------------------")
joblib.dump(
    {
        "previsao": tabela,
        # Os últimos 120 dias observados viajam junto: a página precisa
        # deles para desenhar o passado recente ao lado da previsão, e ir
        # buscá-los no CSV de 99 mil linhas a cada clique seria desperdício.
        "historico": serie.tail(120),
        "ordem": ORDEM,
        "sazonal": SAZONAL,
        "treino_de": str(serie.index.min().date()),
        "treino_ate": str(serie.index.max().date()),
        "mae_backtest": 44.6,     # do backtest de 16 origens do bloco 8
        "mae_baseline": 50.8,     # ingênuo sazonal, o adversário
        # a distribuicao do total, para a compra unica do periodo
        "total_media": total_media,
        "total_desvio": total_desvio,
    },
    CAMINHO_PREVISAO,
)
print(f"previsão salva em: {CAMINHO_PREVISAO}")
