"""A prateleira de modelos da disciplina.

Este arquivo não calcula nada: ele só diz quais páginas existem e deixa o
Streamlit montar o menu lateral. Cada página é um arquivo dentro de
`paginas/`, e cada uma carrega o que o seu próprio script de treino já
deixou salvo em disco.

Por que um app só, com várias páginas, e não um app por tema: porque é
assim que um time de dados entrega de verdade. A arquitetura — treino
separado da entrega, modelo salvo em disco, app que só carrega — é a
mesma para qualquer modelo. Trocar o problema não deveria obrigar
ninguém a reconstruir a casa.

Para rodar, a partir da pasta raiz da disciplina:

    streamlit run app/app.py
"""

import streamlit as st

st.set_page_config(page_title="Painel de decisões — CDIA AMF", layout="wide")

# st.Page registra um arquivo como página; st.navigation monta o menu e
# devolve a página escolhida, que o .run() executa. Acrescentar um tema
# novo ao app é acrescentar uma linha aqui e um arquivo em paginas/.
retencao = st.Page(
    "paginas/retencao.py",
    title="Retenção de clientes",
    icon=":material/person_alert:",
    default=True,
)
demanda = st.Page(
    "paginas/demanda.py",
    title="Planejamento de demanda",
    icon=":material/inventory:",
)

recomendacao = st.Page(
    "paginas/recomendacao.py",
    title="Recomendação de filmes",
    icon=":material/movie:",
)

pagina = st.navigation(
    {
        "Tema 1 · Modelos preditivos": [retencao],
        "Tema 2 · Séries temporais": [demanda],
        "Tema 4 · Recomendação": [recomendacao],
    }
)

st.sidebar.caption(
    "Três problemas de negócio, a mesma arquitetura: "
    "o treino roda fora do app e salva em disco; o app apenas carrega."
)

pagina.run()
