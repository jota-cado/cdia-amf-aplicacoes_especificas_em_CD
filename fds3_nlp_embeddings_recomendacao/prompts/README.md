# Prompts — Final de semana 3

Tema 3 — NLP, do esparso ao denso · Tema 4 — Recomendação

Estes são os prompts usados nas práticas do fim de semana, um por
arquivo, em texto puro. **O arquivo inteiro é o prompt:** abra,
selecione tudo, cole no Claude Code.

Eles estão aqui para você repetir em casa o que foi feito em aula — e
para consultar depois, quando estiver escrevendo os seus próprios.

## Como usar

1. Abra **a pasta deste fim de semana** no VS Code (`File > Open
   Folder`). Tem de ser esta pasta, não a raiz do repositório: os
   caminhos dentro dos prompts são relativos a ela. A exceção é o prompt
   16.2, que mexe no app — veja o final desta página.
2. Abra o painel do Claude Code.
3. Abra o arquivo do prompt, copie o conteúdo inteiro e cole.
4. No primeiro prompt da sessão, cole antes o `00_regras_de_codigo.md`:
   ele define como o código deve sair comentado e vale para tudo o que
   vier depois, enquanto a sessão estiver aberta.

**O que sair não vai ser idêntico ao notebook de referência** em
`../notebooks/`. Modelos de linguagem não repetem a mesma resposta duas
vezes, e a versão de referência ainda passou por conferência. Comparar a
sua saída com a de referência — e descobrir onde elas divergem e por quê
— é um exercício da disciplina, não um defeito.

## Os prompts se encadeiam

Neste fim de semana, cada prompt usa arquivos que o anterior salvou em
`dados/`. É isso que torna as comparações justas: TF-IDF, embeddings e o
LLM são avaliados **nas mesmas avaliações**, e os recomendadores, **na
mesma separação** entre treino e teste.

| Arquivo salvo | Criado no | Usado no |
|---|---|---|
| `amostra_sabado.csv` — as 8.000 avaliações e o corte de teste | 11.1 | 12.1, 12.3, 13.1, 13.2, 14.1 |
| `resultados_cv_b12.csv`, `previsoes_teste_b12.csv`, `modelo_sentimento_b12.joblib` | 12.1 | 12.2, 13.2, 14.1 |
| `embeddings_amostra.npy` | 13.1 | 13.2 |
| `zero_shot_b14.csv` — a classificação feita pelo LLM | 14.1 | 14.1 |
| `movielens_treino_teste.csv` e `resultados_recomendacao.csv` | 15.1 | 16.1, 16.2 |

Os arquivos do Tema 3 já estão no repositório, com os resultados dos
notebooks de referência: se você rodar um prompt sem ter rodado o
anterior, ele encontra o que precisa. Os do Tema 4 não estão, porque a
licença do MovieLens não permite redistribuir a base: baixe-a com
`bash setup/baixar_dados.sh` e rode o prompt 15.1 primeiro.

## Os caminhos, no alto de cada prompt

Todo prompt que precisa de arquivo abre dizendo qual é:

```
Dados: `dados/amostra_sabado.csv` (criada no prompt 11.1)

Arquivos a alterar:
@app/app.py
```

Os **arquivos de código levam `@`** — é a forma de o Claude Code abrir o
arquivo e enxergar o que já está escrito antes de alterar. Os
**datasets vão em crases, sem `@`**: com `@`, o Claude despejaria
milhares de linhas de CSV no contexto a cada prompt, o que é lento, caro
e ainda o faz acreditar que viu a base inteira. O caminho em crases diz
exatamente onde o arquivo está, e ele o lê com pandas.

## Os prompts

| Arquivo | O que ele faz e o que deve sair |
|---|---|
| `B11_11.1_do_texto_ao_vetor.md` | Do texto ao número no B2W. **Fixa a amostra e o teste do sábado inteiro**, e vetoriza com TF-IDF em duas versões — com e sem as palavras de negação — para você ver o estrago que a lista de stopwords errada faz. |
| `B12_12.1_classificador_de_sentimento.md` | Sentimento com o método do Tema 1: baselines primeiro, tudo dentro de um Pipeline, 5 folds estratificados, o teste uma única vez. Sai um AUC de 0,976 na validação e 0,973 no teste. |
| `B12_12.2_textos_que_o_modelo_errou.md` | Análise de erro lendo os textos: falsos negativos, falsos positivos e casos de dúvida. Só diagnóstico — não mexe no modelo. |
| `B12_12.3_topicos_nas_reclamacoes.md` | NMF com k=6 e k=10 sobre as reclamações. Os tópicos saem **sem nome de propósito**: quem dá o nome é você. |
| `B13_13.1_busca_semantica.md` | Embeddings das 8.000 avaliações e busca semântica, lado a lado com a busca por TF-IDF nas mesmas consultas. |
| `B13_13.2_a_comparacao_justa.md` | TF-IDF contra embeddings contra os dois juntos, nos mesmos folds do bloco 12 — e os casos em que eles discordam. |
| `B14_14.1_zero_shot_contra_o_classico.md` | O próprio Claude classifica 250 avaliações do teste sem ver a nota, e o resultado é comparado ao classificador clássico em seis eixos: acurácia, custo, latência, reprodutibilidade, explicabilidade e privacidade. |
| `B15_15.1_colaborativa_item_item.md` | MovieLens: corte temporal por usuário, três baselines e a colaborativa item-item, com métricas de lista. RMSE **não** é a métrica principal. |
| `B16_16.1_fatoracao_e_diversidade.md` | Fatoração de matrizes com vieses, escrita à mão, nota por nota; os vieses aprendidos; e uma reordenação que troca relevância por variedade. |
| `B16_16.2_conteudo_e_aba_do_app.md` | Recomendação por conteúdo com embeddings, o início frio, um híbrido — e a página de recomendação do app. |

## O prompt 14.1 pede que o Claude faça o papel do LLM

No 14.1 não há chamada de API: o Claude Code lê um arquivo **só com id e
texto**, sem nota e sem rótulo, e escreve a classificação de cada
avaliação. Se você rodar o prompt, a classificação vai sair um pouco
diferente da salva em `dados/zero_shot_b14.csv` — e isso já é, em si, o
eixo da **reprodutibilidade** que o bloco discute.

## A voz dos comentários

Todo prompt desta pasta termina pedindo **código comentado em
português**: o porquê antes de cada etapa e uma linha de leitura depois
de cada número impresso. É por isso que os notebooks de referência se
leem como texto com código no meio, e não como código com comentários.

Se você não quiser repetir a instrução a cada prompt, cole o
`00_regras_de_codigo.md` uma vez, no início da sessão.

## O prompt do app pede outra pasta

O app Streamlit **não fica dentro da pasta de nenhum fim de semana**:
ele mora em `app/`, na raiz do repositório, porque atravessa os temas —
uma página por problema de negócio, sempre com a mesma arquitetura. A do
Tema 1 é a de retenção de clientes; a do Tema 2, a de planejamento de
demanda; a deste fim de semana, a de recomendação de filmes.

Por isso, **para o prompt 16.2 a sessão do Claude Code é aberta na raiz
do repositório**, e não nesta pasta: é assim que o `@app/app.py` do
prompt encontra o arquivo. Os caminhos de dados desse prompt já vêm
escritos a partir da raiz.

Para ver a página pronta, a partir da raiz:

```
python app/treinar_recomendacao.py
streamlit run app/app.py
```
