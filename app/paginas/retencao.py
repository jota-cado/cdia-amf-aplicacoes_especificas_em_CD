"""Página do gerente de retenção — fim de semana 1, bloco 6.

Sobe uma lista de clientes, recebe de volta o risco de cancelamento de
cada um, e explica cliente a cliente por que o modelo decidiu assim.
Este arquivo não treina nada e não calcula SHAP: só carrega o que o
treinar.py já deixou pronto em modelo.joblib e explicacoes.joblib. Se o
modelo precisar mudar, rode o treinar.py de novo — nunca edite um
modelo aqui dentro.

O conteúdo é o mesmo que foi construído no bloco 6: o que mudou no bloco
10 foi só a moldura. Antes este era o app inteiro; agora é uma página
dele, e o menu da esquerda escolhe qual problema está na tela.
"""

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# O Streamlit põe a pasta do script principal (app/) no caminho de
# importação, então `caminhos` é encontrado mesmo estando um nível acima.
from caminhos import CAMINHO_EXEMPLO, CAMINHO_EXPLICACOES, CAMINHO_MODELO

COLUNAS_NUMERICAS = ["SeniorCitizen", "tenure", "MonthlyCharges", "TotalCharges"]


# @st.cache_resource mantém o modelo em memória entre as interações do
# usuário: sem isso, o Streamlit recarregaria o arquivo do disco a cada
# clique, o que é lento e desnecessário — o modelo não muda durante a sessão.
@st.cache_resource
def carregar_modelo():
    pacote = joblib.load(CAMINHO_MODELO)
    return pacote["pipeline"], pacote["colunas_esperadas"]


# Mesma ideia do modelo: as explicações SHAP de toda a base já vêm prontas
# do treinar.py. Recarregar esse arquivo a cada interação do gerente (por
# exemplo, a cada cliente escolhido na aba de explicação) seria desperdício,
# já que o conteúdo não muda durante a sessão.
@st.cache_resource
def carregar_explicacoes():
    return joblib.load(CAMINHO_EXPLICACOES)


# @st.cache_data guarda o resultado pelo conteúdo do arquivo: se o gerente
# subir o mesmo CSV de novo, o app não relê nem repontua do zero.
@st.cache_data
def carregar_clientes(arquivo):
    return pd.read_csv(arquivo)


def corrigir_total_charges(dados):
    # Mesma correção do treinar.py: TotalCharges pode chegar como texto por
    # causa de clientes com tenure = 0 (ainda sem fatura fechada), cujo
    # valor correto é 0. Aplicamos aqui porque um CSV novo, de um cliente
    # que acabou de entrar, pode trazer o mesmo caso.
    dados = dados.copy()
    dados["TotalCharges"] = pd.to_numeric(dados["TotalCharges"], errors="coerce")
    dados.loc[dados["tenure"] == 0, "TotalCharges"] = 0.0
    return dados


def faixa_de_risco(escore):
    # Quatro faixas, em passos de 25 pontos percentuais: uma leitura rápida
    # do risco, sem exigir que o gerente decore o valor exato do escore.
    if escore >= 0.75:
        return "risco crítico"
    if escore >= 0.50:
        return "risco alto"
    if escore >= 0.25:
        return "risco médio"
    return "risco baixo"


def descrever_fator(nome_coluna_transformada, cliente_bruto):
    # Traduz o nome técnico da coluna, de depois do one-hot ("Contract_Month-
    # to-month"), de volta para uma frase "variável = valor" que faz sentido
    # para quem não programa. Para as numéricas, o nome já é o nome original;
    # para as categóricas, a primeira parte antes do "_" é a coluna, e o
    # resto é a categoria.
    if nome_coluna_transformada in COLUNAS_NUMERICAS:
        return f"{nome_coluna_transformada} = {cliente_bruto[nome_coluna_transformada]}"
    coluna_original, _, categoria = nome_coluna_transformada.partition("_")
    return f"{coluna_original} = {categoria}"


pipeline, colunas_esperadas = carregar_modelo()
explicacoes = carregar_explicacoes()

# --- 1. Título e explicação em linguagem de negócio -------------------------
st.title("Risco de cancelamento")
st.write(
    "Envie a lista de clientes ativos em CSV. Para cada um, a ferramenta "
    "calcula a chance de cancelamento (churn), aprendida a partir do "
    "histórico de clientes parecidos que já cancelaram ou não. Use o "
    "resultado para decidir a quem oferecer a promoção de retenção."
)

# --- Parâmetros de negócio, na barra lateral --------------------------------
# Ficam na barra lateral, e não no corpo principal, porque você ajusta esses
# três números raramente (mudam quando o contrato com o fornecedor da oferta
# muda, ou quando a equipe cresce) — separá-los do que muda o tempo todo (o
# limiar, mais abaixo) evita que você mexa no valor errado por engano.
st.sidebar.header("Parâmetros de negócio")
custo_oferta = st.sidebar.number_input(
    "Custo da oferta de retenção (R$)", min_value=0.0, value=240.0, step=10.0
)
valor_retencao = st.sidebar.number_input(
    "Valor de um cliente retido (R$)", min_value=0.0, value=1400.0, step=50.0
)
capacidade_mensal = st.sidebar.number_input(
    "Capacidade mensal de abordagens", min_value=1, value=300, step=10
)

# As duas abas separam duas perguntas diferentes: a primeira é "quem
# abordar, e quantos" (uma lista, um limiar, um orçamento); a segunda é "por
# que este cliente específico", que não depende do CSV enviado na primeira.
tab_lista, tab_explicacao = st.tabs(["Lista priorizada", "Explicação individual"])

with tab_lista:
    # --- 2. Upload do CSV, com exemplo carregado por padrão ------------------
    # Sem um arquivo de exemplo, a tela ficaria vazia até alguém subir um CSV
    # — ruim para uma primeira demonstração. Na ausência de upload, o app usa
    # um arquivo de exemplo já incluído.
    arquivo_enviado = st.file_uploader("CSV de clientes", type="csv")
    if arquivo_enviado is not None:
        clientes = carregar_clientes(arquivo_enviado)
    else:
        st.caption("Nenhum arquivo enviado: mostrando um exemplo com clientes da base.")
        clientes = carregar_clientes(CAMINHO_EXEMPLO)

    # Confere se o CSV tem as colunas que o modelo espera antes de tentar
    # pontuar — um CSV faltando coluna quebraria o modelo com um erro difícil
    # de entender para quem não programa.
    faltando = [coluna for coluna in colunas_esperadas if coluna not in clientes.columns]
    if faltando:
        st.error("Este CSV não tem todas as colunas que o modelo espera. Faltando: " + ", ".join(faltando))
        st.stop()

    clientes = corrigir_total_charges(clientes)

    # Se sobrar algum ausente depois da correção (um caso que a regra do
    # tenure = 0 não cobre), é melhor avisar do que deixar o modelo quebrar
    # sem explicação nenhuma.
    ausentes_numericas = clientes[COLUNAS_NUMERICAS].isnull().sum()
    if ausentes_numericas.sum() > 0:
        st.error(
            "Há valores numéricos ausentes que a correção automática não resolveu: "
            + ", ".join(f"{coluna} ({quantidade})" for coluna, quantidade in ausentes_numericas.items() if quantidade > 0)
        )
        st.stop()

    # --- 3. Pontuar os clientes -----------------------------------------------
    probabilidades = pipeline.predict_proba(clientes[colunas_esperadas])[:, 1]
    clientes_pontuados = clientes.copy()
    clientes_pontuados["risco de cancelamento"] = probabilidades
    clientes_pontuados = clientes_pontuados.sort_values("risco de cancelamento", ascending=False)

    # --- 4. Indicadores no topo -----------------------------------------------
    total_clientes = len(clientes_pontuados)
    risco_medio = clientes_pontuados["risco de cancelamento"].mean()
    acima_de_50 = int((clientes_pontuados["risco de cancelamento"] >= 0.5).sum())

    coluna_a, coluna_b, coluna_c = st.columns(3)
    coluna_a.metric("Clientes na base", total_clientes)
    coluna_b.metric("Risco médio de cancelamento", f"{risco_medio:.0%}")
    coluna_c.metric("Clientes acima de 50% de risco", acima_de_50)

    # --- 5. Limiar de corte: quem entra na lista de abordagem -----------------
    # O escore sozinho não diz quem abordar — é preciso um ponto de corte.
    # Este slider deixa você mover esse ponto de corte e ver, na hora, o que
    # cada posição custaria e traria de volta, antes de decidir onde parar.
    st.header("Quantos clientes abordar, e com que retorno")

    # Toda vez que você arrasta o slider, o Streamlit reexecuta o script
    # inteiro de cima a baixo (é assim que o Streamlit funciona: não existe
    # um jeito de atualizar só um pedaço da tela). Isso é seguro aqui porque
    # @st.cache_resource e @st.cache_data evitam que o modelo, as explicações
    # e o CSV sejam recarregados a cada reexecução — só as poucas contas
    # abaixo, que são rápidas, rodam de novo.
    limiar = st.slider("Limiar de corte", min_value=0.01, max_value=0.99, value=0.50, step=0.01)

    # Clientes com escore maior ou igual ao limiar entram na lista de
    # abordagem. Como ainda não sabemos, de verdade, quem vai cancelar (são
    # clientes ativos, não um teste com resposta conhecida), o retorno é uma
    # expectativa: a soma dos escores de quem foi abordado, multiplicada pelo
    # valor de retenção — em média, é isso que se espera reter, mesmo sem
    # saber caso a caso quem realmente cancelaria.
    abordar = clientes_pontuados["risco de cancelamento"] >= limiar
    n_abordagens = int(abordar.sum())
    custo_total = n_abordagens * custo_oferta
    retorno_estimado = clientes_pontuados.loc[abordar, "risco de cancelamento"].sum() * valor_retencao
    lucro_liquido = retorno_estimado - custo_total

    coluna_d, coluna_e, coluna_f, coluna_g = st.columns(4)
    coluna_d.metric("Clientes a abordar", n_abordagens)
    coluna_e.metric("Custo total estimado", f"R$ {custo_total:,.2f}")
    coluna_f.metric("Retorno estimado", f"R$ {retorno_estimado:,.2f}")
    coluna_g.metric("Lucro líquido estimado", f"R$ {lucro_liquido:,.2f}")
    # valor ruim aqui seria lucro líquido negativo: o custo das abordagens
    # superando o retorno esperado, sinal de que o limiar está baixo demais
    # para a taxa de acerto do modelo.

    if n_abordagens > capacidade_mensal:
        excedente = n_abordagens - capacidade_mensal
        st.warning(
            f"Este limiar geraria {n_abordagens} abordagens, "
            f"{excedente} a mais do que a capacidade de {int(capacidade_mensal)} por mês."
        )

    # --- 6. Lucro líquido em função do limiar ---------------------------------
    # Em vez de olhar só o limiar atual, este gráfico repete a mesma conta
    # acima para uma grade de limiares (de 0,01 a 0,99), o que mostra se o
    # ponto escolhido está perto do melhor lucro possível ou longe dele.
    limiares_grade = np.arange(0.01, 1.00, 0.01)
    lucros_grade = []
    for limiar_da_grade in limiares_grade:
        marcados = clientes_pontuados["risco de cancelamento"] >= limiar_da_grade
        custo_grade = marcados.sum() * custo_oferta
        retorno_grade = clientes_pontuados.loc[marcados, "risco de cancelamento"].sum() * valor_retencao
        lucros_grade.append(retorno_grade - custo_grade)
    lucros_grade = np.array(lucros_grade)
    limiar_otimo = float(limiares_grade[np.argmax(lucros_grade)])

    fig, eixo = plt.subplots(figsize=(8, 4))
    eixo.plot(limiares_grade, lucros_grade, color="#2a78d6", linewidth=2)
    eixo.axvline(limiar, color="#eb6834", linestyle="--", linewidth=2, label=f"limiar atual ({limiar:.2f})")
    eixo.axvline(limiar_otimo, color="#0ca30c", linestyle="--", linewidth=2, label=f"lucro máximo ({limiar_otimo:.2f})")
    eixo.set_xlabel("limiar de corte")
    eixo.set_ylabel("lucro líquido estimado (R$)")
    eixo.legend()
    st.pyplot(fig)
    # valor ruim aqui seria a linha do limiar atual (laranja) muito longe da
    # linha de lucro máximo (verde): sinal de que dá para ganhar bem mais só
    # ajustando o slider, sem mudar nada no modelo.

    # --- 7. Baixar a lista priorizada no limiar atual -------------------------
    lista_priorizada = clientes_pontuados.loc[abordar].sort_values("risco de cancelamento", ascending=False)
    csv_priorizado = lista_priorizada.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Baixar lista priorizada (CSV)",
        data=csv_priorizado,
        file_name="clientes_priorizados.csv",
        mime="text/csv",
    )

    # --- Tabela final, com o escore em porcentagem ----------------------------
    tabela_exibida = clientes_pontuados.copy()
    tabela_exibida["risco de cancelamento"] = tabela_exibida["risco de cancelamento"].map(lambda valor: f"{valor:.1%}")
    st.dataframe(tabela_exibida, width="stretch")

with tab_explicacao:
    st.write(
        "Escolha um cliente para ver, fator por fator, o que mais pesou a "
        "favor e contra a previsão de cancelamento dele."
    )

    # A lista de clientes aqui vem das explicações pré-calculadas no
    # treinar.py, não do CSV enviado na aba anterior — explicar um cliente
    # novo, fora da base de treino, exigiria calcular o SHAP dele na hora, e
    # é exatamente essa conta pesada que o pré-cálculo evita.
    indices_por_id = {id_cliente: indice for indice, id_cliente in enumerate(explicacoes["customer_ids"])}
    id_escolhido = st.selectbox("Cliente (customerID)", options=explicacoes["customer_ids"])
    indice = indices_por_id[id_escolhido]

    # --- 1. Escore em destaque, com a faixa de risco --------------------------
    escore_cliente = float(explicacoes["escores"][indice])
    coluna_escore, coluna_faixa = st.columns(2)
    coluna_escore.metric("Risco de cancelamento", f"{escore_cliente:.0%}")
    coluna_faixa.metric("Faixa de risco", faixa_de_risco(escore_cliente))

    # --- 2. Os 6 fatores que mais pesaram, para cima ou para baixo ------------
    # Cada valor abaixo é a contribuição que o TreeExplainer calculou, no
    # treinar.py, para ESTE cliente: positivo empurra o risco para cima,
    # negativo empurra para baixo. Ordenamos pelo tamanho absoluto, porque um
    # fator que protege muito o cliente é tão relevante quanto um que
    # prejudica muito.
    valores_shap_cliente = explicacoes["valores_shap"][indice]
    nomes_colunas = explicacoes["nomes_colunas"]
    cliente_bruto = explicacoes["dados_originais"].iloc[indice]

    ordem_top6 = np.argsort(-np.abs(valores_shap_cliente))[:6]
    rotulos_top6 = [descrever_fator(nomes_colunas[i], cliente_bruto) for i in ordem_top6]
    valores_top6 = valores_shap_cliente[ordem_top6]

    # invertidos para o maior fator aparecer no topo do gráfico horizontal
    rotulos_top6 = rotulos_top6[::-1]
    valores_top6 = valores_top6[::-1]
    cores_top6 = ["#eb6834" if valor > 0 else "#2a78d6" for valor in valores_top6]

    fig, eixo = plt.subplots(figsize=(7, 4))
    barras = eixo.barh(rotulos_top6, valores_top6, color=cores_top6)
    for barra, valor in zip(barras, valores_top6):
        eixo.text(
            barra.get_width(), barra.get_y() + barra.get_height() / 2, f" {valor:+.2f}",
            va="center", ha="left" if valor >= 0 else "right",
        )
    eixo.axvline(0, color="#3d3c3a", linewidth=0.8)
    eixo.set_xlabel("contribuição para o escore (laranja empurra para cima, azul para baixo)")
    fig.tight_layout()
    st.pyplot(fig)
    # valor ruim aqui seria os 6 fatores todos do mesmo lado (só laranja ou só
    # azul): para um cliente que não está claramente seguro nem claramente em
    # risco, o esperado é uma disputa entre fatores dos dois lados, não um
    # veredito unânime.

    # --- 3. Texto automático em linguagem de negócio --------------------------
    indice_maior_risco = int(np.argmax(valores_shap_cliente))
    indice_maior_protecao = int(np.argmin(valores_shap_cliente))
    fator_contra = descrever_fator(nomes_colunas[indice_maior_risco], cliente_bruto)
    fator_a_favor = descrever_fator(nomes_colunas[indice_maior_protecao], cliente_bruto)

    st.write(
        f"Este cliente tem {escore_cliente:.0%} de risco de cancelar. "
        f"O que mais pesa contra ele é {fator_contra}; a favor, {fator_a_favor}."
    )

    # --- 4. Nota de rodapé, sempre visível -------------------------------------
    st.caption(
        "Esta explicação descreve o que o modelo aprendeu a associar ao "
        "cancelamento, não uma relação de causa e efeito: ela não prova que "
        "mudar um desses fatores, sozinho, mudaria o resultado."
    )
