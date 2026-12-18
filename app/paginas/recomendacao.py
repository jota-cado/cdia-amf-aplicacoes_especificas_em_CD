"""Página de recomendação de filmes — fim de semana 3, bloco 16.

Para um usuário escolhido, mostra o que ele avaliou melhor e os 10 filmes
que cada um de cinco métodos recomendaria, com um slider que troca um
pouco de relevância por variedade e, para cada filme, a explicação que o
método consegue dar.

Como nas outras páginas, aqui não se treina nada: o
treinar_recomendacao.py já deixou em disco os 50 melhores candidatos de
cada usuário em cada método, e os indicadores de cada combinação de
método e diversidade, medidos no teste. A página só reordena os
candidatos e desenha.

Os indicadores vêm da avaliação offline: as 20% notas mais recentes de
cada usuário, que nenhum modelo viu. Eles servem para comparar os métodos
entre si e eliminar os ruins — não para declarar um vencedor. Quem decide
o vencedor de verdade é um teste A/B, com usuários reais.
"""

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from caminhos import CAMINHO_RECOMENDACAO

AZUL = "#2a78d6"
LARANJA = "#eb6834"
VERDE = "#0ca30c"
CINZA = "#8A93A3"


def numero(valor, casas=0):
    """Formata no padrão brasileiro: ponto no milhar, vírgula no decimal."""
    return f"{valor:,.{casas}f}".replace(",", "·").replace(".", ",").replace("·", ".")


# O pacote tem uns 6 MB e não muda durante a sessão: carregar uma vez e
# manter em memória evita reler o disco a cada clique no slider.
@st.cache_resource
def carregar():
    return joblib.load(CAMINHO_RECOMENDACAO)


try:
    pacote = carregar()
except FileNotFoundError:
    st.error(
        "Os modelos de recomendação ainda não foram treinados. Rode "
        "`python app/treinar_recomendacao.py` a partir da pasta raiz da "
        "disciplina e recarregue esta página."
    )
    st.stop()

filmes = pacote["filmes"]
popularidade = pacote["popularidade"]
similaridade = pacote["similaridade"]
indicadores = pacote["indicadores"]
notas_treino = pacote["notas_treino"]
parametros = pacote["parametros"]

# --- 1. Título e o problema em linguagem de negócio --------------------------
st.title("Recomendação de filmes")
st.write(
    "Que 10 filmes mostrar na tela inicial de cada pessoa? Escolha um usuário, "
    "um método e quanto de variedade você quer na lista. Os indicadores do topo "
    "dizem como aquele método se saiu, para todos os usuários, no mês que "
    "nenhum modelo viu."
)
st.caption(
    "MovieLens 100k: 943 usuários, 1.682 filmes. Treino = as 80% notas mais "
    "antigas de cada usuário; teste = as 20% mais recentes. Acerto = filme "
    "que a pessoa viu e avaliou com 4 ou 5 no teste."
)

# --- 2. As escolhas, na barra lateral -----------------------------------------
st.sidebar.header("Recomendação")
metodo = st.sidebar.radio(
    "Método", pacote["metodos"], index=1,
    help="Popular: o mesmo para todos. Item-item: quem gostou daquele também gostou "
         "deste. Fatoração: fatores latentes de gosto. Conteúdo: descrição parecida. "
         f"Híbrido: {parametros['peso_fatoracao']:.0%} fatoração e o resto conteúdo.",
)
diversidade = st.sidebar.select_slider(
    "Peso da diversidade", options=pacote["niveis_diversidade"], value=0.0,
    format_func=lambda v: numero(v, 1),
    help="Zero é a lista ordenada só por relevância. Quanto maior, mais a lista evita "
         "filmes parecidos com os que já entraram nela — e mais relevância ela troca "
         "por variedade.",
)
usuario = st.sidebar.number_input(
    "Usuário", min_value=1, max_value=len(pacote["candidatos"][metodo]), value=541, step=1,
    help="Experimente o 541 (fã de animação), o 366 (terror, pouco histórico) e o "
         "257 (drama de autor).",
)
u = usuario - 1

# --- 3. A reordenação por diversidade -----------------------------------------
# A mesma do bloco 16.1: a lista é montada um filme por vez, e a cada passo
# entra o candidato com o maior valor de
#   (1 − peso) × relevância − peso × (similaridade com o mais parecido já escolhido).
# Com peso zero, é a lista original. A relevância já vem reescalada de 0 a 1
# pelo script de treino, para os dois termos estarem na mesma escala.


def reordenar(candidatos, relevancia, peso):
    restantes = list(range(len(candidatos)))
    escolhidos = []
    # antes do primeiro filme não há com quem comparar: a penalidade começa em zero
    maior_parecido = np.full(len(candidatos), -np.inf)
    while len(escolhidos) < 10:
        penalidade = np.where(np.isinf(maior_parecido), 0.0, maior_parecido)
        valor = (1 - peso) * relevancia[restantes] - peso * penalidade[restantes]
        k = restantes[int(np.argmax(valor))]
        escolhidos.append(k)
        restantes.remove(k)
        maior_parecido = np.maximum(maior_parecido, similaridade[candidatos, candidatos[k]])
    return escolhidos          # posições dentro dos 50 candidatos


candidatos = pacote["candidatos"][metodo][u].astype(int)
posicoes = reordenar(candidatos, pacote["relevancia"][metodo][u], diversidade)
lista = candidatos[posicoes]

# --- 4. Os indicadores do método, medidos no teste ----------------------------
# Eles não dependem do usuário escolhido: são a média dos 904 usuários que
# gostaram de algum filme no teste. Ao lado de cada um, a diferença para os
# mais populares sem diversidade — o baseline que todo método precisa encarar.
linha = indicadores[(indicadores["metodo"] == metodo) & (indicadores["diversidade"] == diversidade)].iloc[0]
base = indicadores[(indicadores["metodo"] == "Mais populares") & (indicadores["diversidade"] == 0.0)].iloc[0]

col_a, col_b, col_c = st.columns(3)
col_a.metric("Precisão@10 no teste", numero(linha["precisao"], 4),
             delta=f"{numero(linha['precisao'] - base['precisao'], 4)} vs. populares",
             help="Dos 10 filmes de cada lista, a fração que a pessoa viu e avaliou com 4 ou 5 "
                  "no mês seguinte. Média dos 904 usuários que gostaram de algo no teste.")
col_b.metric("Cobertura do catálogo", f"{numero(linha['cobertura'] * 100, 1)}%",
             delta=f"{numero((linha['cobertura'] - base['cobertura']) * 100, 1)} p.p. vs. populares",
             help="A fração dos 1.682 filmes que aparece na lista de pelo menos um usuário. "
                  "Baixa cobertura é a vitrine: todo mundo vê os mesmos filmes.")
col_c.metric("Popularidade média da lista", numero(linha["popularidade"]),
             help="Em quantas avaliações do treino se apoia, em média, cada filme recomendado. "
                  "Quanto mais alto, mais óbvia a recomendação. O filme médio do catálogo "
                  f"tem {numero(pacote['media_catalogo'], 1)}.")
col_c.caption(f"o filme médio do catálogo tem {numero(pacote['media_catalogo'], 1)} avaliações")
# valor ruim aqui seria um método personalizado com precisão abaixo dos
# populares E cobertura parecida com a deles: não acertaria mais nem mostraria
# mais catálogo — não haveria por que usá-lo.

# --- 5. O usuário: o que ele avaliou e o que recebe ---------------------------
historico = notas_treino[notas_treino["usuario"] == usuario]
favoritos = historico.sort_values(["nota", "momento"], ascending=[False, False]).head(10)
relevantes = pacote["relevantes_teste"].get(int(usuario), set())

esquerda, direita = st.columns([1, 1.45])
with esquerda:
    st.subheader("O que este usuário avaliou melhor")
    st.caption(f"{len(historico)} filmes no treino · nota média {numero(historico['nota'].mean(), 2)}")
    st.dataframe(
        pd.DataFrame({"filme": [filmes.loc[f - 1, "titulo"] for f in favoritos["filme"]],
                      "gêneros": [filmes.loc[f - 1, "generos"] for f in favoritos["filme"]],
                      "nota": favoritos["nota"].values}),
        hide_index=True, width="stretch",
    )


def explicacao(posicao_candidato, filme):
    """O porquê disponível em cada método — e a confissão, quando não há."""
    motivo = int(pacote["motivo"][metodo][u][posicao_candidato])
    sim = float(pacote["motivo_similaridade"][metodo][u][posicao_candidato])
    nota_motivo = historico.loc[historico["filme"] == motivo + 1, "nota"]
    nota_motivo = int(nota_motivo.iloc[0]) if len(nota_motivo) else None
    nome_motivo = filmes.loc[motivo, "titulo"] if motivo >= 0 else "—"

    if metodo == "Mais populares":
        return (f"Recomendado porque está entre os mais vistos: **{numero(popularidade[filme])} "
                "pessoas** o avaliaram no treino. Não é personalizado — todo mundo recebe esta "
                "lista, tirando o que já viu.")
    if metodo == "Colaborativa item-item":
        return (f"Quem avaliou **{nome_motivo}** (sua nota: {nota_motivo}) avaliou este filme de "
                f"forma parecida — similaridade de {numero(sim, 2)} entre os dois, calculada só "
                "a partir de quem viu o quê e com que nota. É o *quem gostou daquele também "
                "gostou deste*.")
    if metodo == "Fatoração de matrizes":
        vies_u = float(pacote["vies_usuario"][u])
        vies_f = float(pacote["vies_filme"][filme])
        return (
            "**A fatoração não tem uma explicação com nome.** A previsão soma a média geral "
            f"({numero(pacote['media_global'], 2)}), o seu viés ({numero(vies_u, 2)}: "
            f"{'você costuma dar notas acima' if vies_u >= 0 else 'você costuma dar notas abaixo'} "
            f"da média), o viés deste filme ({numero(vies_f, 2)}) e o alinhamento entre "
            f"{parametros['fatores']} fatores latentes seus e dele. Esses fatores não "
            "significam nada que se possa nomear — inventar um *porque* aqui seria inventar."
        )
    if metodo == "Conteúdo (embeddings)":
        return (f"A descrição deste filme (título e gêneros) é parecida com a de **{nome_motivo}**, "
                f"que você avaliou com {nota_motivo} — similaridade de {numero(sim, 2)} entre os "
                "embeddings das duas descrições.")
    return (f"{parametros['peso_fatoracao']:.0%} do escore vem da fatoração, que não tem explicação "
            f"com nome; o resto vem do conteúdo: a descrição é parecida com a de **{nome_motivo}**, "
            f"que você avaliou com {nota_motivo} (similaridade {numero(sim, 2)}).")


with direita:
    st.subheader("As 10 recomendações")
    st.caption(f"Método: **{metodo}** · peso da diversidade {numero(diversidade, 1)} · "
               "✔ = viu e gostou no mês seguinte (teste)")
    for ordem, (pos, filme) in enumerate(zip(posicoes, lista), start=1):
        c1, c2 = st.columns([2.7, 1.6])
        marca = "✔ " if filme in relevantes else ""
        c1.markdown(f"**{ordem}.** {marca}{filmes.loc[filme, 'titulo']}  \n"
                    f"<span style='color:{CINZA}'>{filmes.loc[filme, 'generos']}</span>",
                    unsafe_allow_html=True)
        with c2.popover("Por que este item?"):
            st.markdown(explicacao(pos, filme))
            if diversidade > 0:
                st.caption(f"Sem diversidade, este filme estaria na posição {pos + 1} dos "
                           f"{len(candidatos)} candidatos.")
    acertos = sum(f in relevantes for f in lista)
    st.caption(f"Acertos deste usuário: {acertos} de 10 · gostou de {len(relevantes)} filmes no teste.")

# --- 6. O preço da diversidade, para o método escolhido -----------------------
st.header("Quanto custa a variedade")
curva = indicadores[indicadores["metodo"] == metodo]
figura, eixo = plt.subplots(figsize=(9, 3.4))
eixo.plot(curva["cobertura"] * 100, curva["precisao"], marker="o", color=AZUL, lw=2,
          label=metodo)
eixo.scatter([linha["cobertura"] * 100], [linha["precisao"]], s=160, color=LARANJA, zorder=5,
             label=f"peso escolhido ({numero(diversidade, 1)})")
eixo.scatter([base["cobertura"] * 100], [base["precisao"]], s=90, color=CINZA, marker="s", zorder=4,
             label="mais populares")
eixo.set_xlabel("cobertura do catálogo (%)")
eixo.set_ylabel("precisão@10 no teste")
eixo.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: numero(v, 3)))
eixo.spines[["top", "right"]].set_visible(False)
eixo.legend(frameon=False, loc="lower left")
figura.tight_layout()
st.pyplot(figura)
st.caption(
    "Cada ponto azul é um peso de diversidade, de 0,0 a 0,9. Ir para a direita é mostrar mais "
    "catálogo; descer é acertar menos. Até certo ponto a variedade sai quase de graça — a lista "
    "perde filmes redundantes. Depois, cada ganho de cobertura custa precisão."
)

# --- 7. A leitura de negócio --------------------------------------------------
st.subheader("Como ler esta página")
st.write(
    "Os **mais populares** acertam bem e mostram quase nada do catálogo: todo mundo recebe a "
    "mesma vitrine. A **colaborativa item-item** acerta um pouco mais e mostra mais da metade "
    "do catálogo. A **fatoração** prevê notas melhor que todos, mas monta listas piores — foi "
    "treinada para a pergunta errada. O **conteúdo** acerta pouco, mostra muito e é o único que "
    "consegue recomendar um filme que ainda não tem nenhuma avaliação. O **híbrido** fica entre "
    "a fatoração e o conteúdo."
)
st.write(
    "Até onde empurrar o slider de diversidade não é uma pergunta técnica: é uma decisão de "
    "produto. Uma plataforma que vive da cauda longa aceita perder um pouco de precisão para "
    "mostrar mais filmes; uma que vive de conversão imediata, não. E nenhum destes números "
    "decide sozinho: a avaliação offline só conhece o que cada pessoa viu, não o que ela teria "
    "gostado de ver. Antes de trocar o método em produção, um teste A/B."
)
