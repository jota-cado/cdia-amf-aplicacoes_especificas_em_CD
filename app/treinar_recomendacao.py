"""Treina os cinco recomendadores de filmes e salva o que a página precisa.

Mesma divisão de trabalho dos outros dois scripts de treino: este é o
único arquivo que aprende alguma coisa. A página de recomendação não
calcula similaridade, não roda descida de gradiente e não gera embedding:
ela carrega o arquivo que este script deixa pronto e só reordena e
desenha.

A partir da pasta raiz da disciplina:

    python app/treinar_recomendacao.py

Leva cerca de um minuto: a parte demorada é a fatoração de matrizes, que
é escrita à mão, nota por nota, para ser legível.
"""

import time

import joblib
import numpy as np
import pandas as pd

from caminhos import CAMINHO_RECOMENDACAO, DADOS_MOVIELENS

# Os parâmetros abaixo não são palpites: cada um foi escolhido numa
# validação dentro do treino, nos notebooks do fim de semana 3, e nunca
# olhando o teste.
VIZINHOS, BETA = 20, 40          # item-item: 20 vizinhos e o amortecedor do bloco 15
FATORES, EPOCAS = 30, 30         # fatoração do bloco 16.1
TAXA, REGULARIZACAO = 0.01, 0.05
PESO_FATORACAO = 0.6             # híbrido: escolhido na validação do notebook 16.2
CANDIDATOS = 50                  # quantos filmes por usuário a página pode reordenar
NIVEIS_DIVERSIDADE = [round(0.1 * k, 1) for k in range(10)]   # 0,0 a 0,9

GENEROS = ["desconhecido", "Ação", "Aventura", "Animação", "Infantil", "Comédia", "Crime",
           "Documentário", "Drama", "Fantasia", "Noir", "Terror", "Musical", "Mistério",
           "Romance", "Ficção científica", "Suspense", "Guerra", "Faroeste"]
METODOS = ["Mais populares", "Colaborativa item-item", "Fatoração de matrizes",
           "Conteúdo (embeddings)", "Híbrido (fatoração + conteúdo)"]

inicio_total = time.time()

# --- 1. Os dados e a separação temporal --------------------------------------
# A separação é a mesma do bloco 15: para cada usuário, as 20% notas mais
# recentes são o teste. Ela é refeita aqui, com a mesma regra, para que o app
# não dependa de nenhum notebook ter sido rodado antes. O teste não entra em
# nenhum treino: ele só serve para os indicadores que a página mostra.
print("--- 1. Dados e separação temporal ----------------------------------")
notas = pd.read_csv(DADOS_MOVIELENS / "u.data", sep="\t", names=["usuario", "filme", "nota", "momento"])
filmes = pd.read_csv(DADOS_MOVIELENS / "u.item", sep="|", encoding="latin-1",
                     names=["filme", "titulo", "lancamento", "video", "imdb"] + GENEROS)
filmes["generos"] = filmes[GENEROS].apply(lambda l: ", ".join(g for g in GENEROS if l[g] == 1), axis=1)
N_USUARIOS, N_FILMES = notas["usuario"].max(), len(filmes)

notas = notas.sort_values(["usuario", "momento", "filme"]).reset_index(drop=True)
posicao = notas.groupby("usuario").cumcount()
total = notas.groupby("usuario")["nota"].transform("size")
notas["conjunto"] = np.where(posicao >= np.ceil(total * 0.8), "teste", "treino")
treino = notas[notas["conjunto"] == "treino"]
teste = notas[notas["conjunto"] == "teste"]
print(f"{len(treino)} notas de treino e {len(teste)} de teste, {N_USUARIOS} usuários, {N_FILMES} filmes")
# valor ruim aqui seria um número diferente de 80367 e 19633: a separação não
# seria mais a dos notebooks, e os números da página não bateriam com os slides.

R = np.zeros((N_USUARIOS, N_FILMES))
R[treino["usuario"] - 1, treino["filme"] - 1] = treino["nota"]
avaliou = R > 0
media_usuario = R.sum(axis=1) / avaliou.sum(axis=1)
popularidade = avaliou.sum(axis=0)
relevantes = teste[teste["nota"] >= 4].groupby("usuario")["filme"].apply(lambda s: set(s - 1))

# --- 2. Item-item -------------------------------------------------------------
# Notas centradas na média de cada usuário, para a similaridade medir gosto e
# não generosidade; cosseno entre as colunas da matriz.
print("\n--- 2. Similaridade item-item --------------------------------------")
centrada = np.where(avaliou, R - media_usuario[:, None], 0.0)
norma = np.sqrt((centrada ** 2).sum(axis=0))
norma[norma == 0] = 1
similaridade = (centrada.T @ centrada) / np.outer(norma, norma)
np.fill_diagonal(similaridade, 0)
print(f"matriz {similaridade.shape[0]} × {similaridade.shape[1]}")


def prever_item_item(u):
    vistos = np.where(avaliou[u])[0]
    k = min(VIZINHOS, len(vistos))
    sim_vistos = similaridade[:, vistos]
    melhores = np.argpartition(-sim_vistos, k - 1, axis=1)[:, :k]
    pesos = np.maximum(np.take_along_axis(sim_vistos, melhores, axis=1), 0)
    notas_viz = centrada[u, vistos][melhores]
    return media_usuario[u] + (pesos * notas_viz).sum(axis=1) / (pesos.sum(axis=1) + BETA)


# --- 3. Fatoração de matrizes com vieses --------------------------------------
# nota prevista = média global + viés do usuário + viés do filme + p_u · q_i,
# aprendida por descida de gradiente só nas notas observadas.
print("\n--- 3. Fatoração de matrizes (a parte demorada) --------------------")
sorteio = np.random.default_rng(42)
mu = treino["nota"].mean()
b_usuario, b_filme = np.zeros(N_USUARIOS), np.zeros(N_FILMES)
P = sorteio.normal(0, 0.1, (N_USUARIOS, FATORES))
Q = sorteio.normal(0, 0.1, (N_FILMES, FATORES))
us, its, ns = treino["usuario"].values - 1, treino["filme"].values - 1, treino["nota"].values.astype(float)
inicio = time.time()
for epoca in range(EPOCAS):
    soma_erro2 = 0.0
    for t in sorteio.permutation(len(ns)):
        u, i = us[t], its[t]
        erro = ns[t] - (mu + b_usuario[u] + b_filme[i] + P[u] @ Q[i])
        soma_erro2 += erro ** 2
        b_usuario[u] += TAXA * (erro - REGULARIZACAO * b_usuario[u])
        b_filme[i] += TAXA * (erro - REGULARIZACAO * b_filme[i])
        p_antigo = P[u].copy()
        P[u] += TAXA * (erro * Q[i] - REGULARIZACAO * P[u])
        Q[i] += TAXA * (erro * p_antigo - REGULARIZACAO * Q[i])
print(f"{EPOCAS} épocas em {time.time() - inicio:.0f} s · erro de treino final {np.sqrt(soma_erro2 / len(ns)):.3f}")
# valor ruim aqui seria um erro de treino acima de 0,9: a fatoração não teria
# aprendido nada além dos vieses.


def prever_fatoracao(u):
    return mu + b_usuario[u] + b_filme + Q @ P[u]


# --- 4. Conteúdo: embeddings da descrição de cada filme -----------------------
# O mesmo modelo de sentence embeddings do bloco 13. O perfil do usuário é a
# soma dos embeddings do que ele avaliou, com peso igual à nota centrada: o que
# ele gostou puxa o perfil, o que ele não gostou empurra.
print("\n--- 4. Embeddings das descrições -----------------------------------")
from sentence_transformers import SentenceTransformer  # noqa: E402  (import pesado, só aqui)

descricoes = [f"{t}. Gêneros: {g}." for t, g in zip(filmes["titulo"], filmes["generos"])]
modelo_emb = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
E = modelo_emb.encode(descricoes, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
similaridade_conteudo = E @ E.T
np.fill_diagonal(similaridade_conteudo, 0)
print(f"{E.shape[0]} filmes × {E.shape[1]} dimensões")


def prever_conteudo(u):
    pesos = np.where(avaliou[u], R[u] - media_usuario[u], 0.0)
    return E @ (pesos @ E)


def padronizar(escores, ja_viu):
    resto = escores[~ja_viu]
    return (escores - resto.mean()) / (resto.std() + 1e-12)


def prever_hibrido(u):
    return (PESO_FATORACAO * padronizar(prever_fatoracao(u), avaliou[u])
            + (1 - PESO_FATORACAO) * padronizar(prever_conteudo(u), avaliou[u]))


PREVISORES = {
    "Mais populares": lambda u: popularidade.astype(float),
    "Colaborativa item-item": prever_item_item,
    "Fatoração de matrizes": prever_fatoracao,
    "Conteúdo (embeddings)": prever_conteudo,
    "Híbrido (fatoração + conteúdo)": prever_hibrido,
}

# --- 5. Candidatos e explicações de cada usuário ------------------------------
# Para cada usuário e método, os 50 melhores filmes que ele ainda não viu, com
# o escore reescalado de 0 a 1 (é sobre ele que a página reordena) e o
# "motivo": o filme que ele avaliou bem mais parecido com o candidato — pela
# régua colaborativa ou pela régua da descrição, conforme o método.
print("\n--- 5. Candidatos por usuário --------------------------------------")
cand = {m: np.zeros((N_USUARIOS, CANDIDATOS), dtype=np.int16) for m in METODOS}
relev = {m: np.zeros((N_USUARIOS, CANDIDATOS)) for m in METODOS}
motivo = {m: np.full((N_USUARIOS, CANDIDATOS), -1, dtype=np.int16) for m in METODOS}
motivo_sim = {m: np.zeros((N_USUARIOS, CANDIDATOS), dtype=np.float32) for m in METODOS}
inicio = time.time()
for u in range(N_USUARIOS):
    gostou = np.where(R[u] >= 4)[0]
    if len(gostou) == 0:
        gostou = np.where(avaliou[u])[0]
    for metodo, prever in PREVISORES.items():
        escores = np.array(prever(u), dtype=float)
        escores[avaliou[u]] = -np.inf
        top = np.argsort(-escores, kind="stable")[:CANDIDATOS]
        valores = escores[top]
        cand[metodo][u] = top
        relev[metodo][u] = (valores - valores.min()) / (valores.max() - valores.min() + 1e-12)
        regua = similaridade_conteudo if metodo.startswith(("Conteúdo", "Híbrido")) else similaridade
        sims = regua[np.ix_(top, gostou)]
        motivo[metodo][u] = gostou[sims.argmax(axis=1)]
        motivo_sim[metodo][u] = sims.max(axis=1)
print(f"{N_USUARIOS} usuários × {len(METODOS)} métodos em {time.time() - inicio:.0f} s")

# --- 6. A reordenação por diversidade e os indicadores no teste ---------------
# A mesma reordenação do bloco 16.1: monta a lista um filme por vez, trocando
# relevância por distância dos já escolhidos. Ela usa a similaridade
# colaborativa, que é a mesma régua da diversidade intra-lista do 16.1.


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
    return candidatos[escolhidos]


print("\n--- 6. Indicadores por método e diversidade ------------------------")
usuarios_avaliados = relevantes.index.values - 1
indicadores = []
inicio = time.time()
for metodo in METODOS:
    for peso in NIVEIS_DIVERSIDADE:
        acertos, recomendados, pop_listas = [], set(), []
        for u in usuarios_avaliados:
            lista = reordenar(cand[metodo][u], relev[metodo][u], peso)
            acertos.append(len(set(lista) & relevantes[u + 1]) / 10)
            recomendados |= set(lista.tolist())
            pop_listas.append(popularidade[lista].mean())
        indicadores.append({"metodo": metodo, "diversidade": peso, "precisao": np.mean(acertos),
                            "cobertura": len(recomendados) / N_FILMES,
                            "popularidade": np.mean(pop_listas)})
indicadores = pd.DataFrame(indicadores)
print(f"{len(indicadores)} combinações em {time.time() - inicio:.0f} s")
print(indicadores[indicadores["diversidade"] == 0].round(4).to_string(index=False))
# Leia a precisão@10 da tabela acima ao lado da cobertura: os populares devem
# ter precisão alta e cobertura perto de 4%; a item-item, precisão um pouco
# maior e cobertura perto de 55%. Valor ruim aqui seria a item-item abaixo
# dos populares: algo mudou em relação ao bloco 15.

# --- 7. Salvar para a página --------------------------------------------------
joblib.dump(
    {
        "metodos": METODOS,
        "niveis_diversidade": NIVEIS_DIVERSIDADE,
        "filmes": filmes[["titulo", "generos"]].reset_index(drop=True),
        "popularidade": popularidade,
        "media_catalogo": float(popularidade.mean()),
        "notas_treino": treino[["usuario", "filme", "nota", "momento"]].reset_index(drop=True),
        "relevantes_teste": {int(k): v for k, v in relevantes.items()},
        "candidatos": cand, "relevancia": relev,
        "motivo": motivo, "motivo_similaridade": motivo_sim,
        # a régua da reordenação, a mesma usada nos indicadores acima
        "similaridade": similaridade.astype(np.float32),
        "vies_filme": b_filme.astype(np.float32),
        "vies_usuario": b_usuario.astype(np.float32),
        "media_global": float(mu),
        "indicadores": indicadores,
        "parametros": {"vizinhos": VIZINHOS, "beta": BETA, "fatores": FATORES,
                       "peso_fatoracao": PESO_FATORACAO},
    },
    CAMINHO_RECOMENDACAO,
    compress=3,
)
print(f"\nmodelos salvos em: {CAMINHO_RECOMENDACAO} · tempo total {time.time() - inicio_total:.0f} s")
