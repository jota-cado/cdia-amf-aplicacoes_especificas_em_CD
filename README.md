# Aplicações Específicas em Ciência de Dados

Material da disciplina — Especialização em Ciência de Dados e Inteligência
Artificial · Antonio Meneghetti Faculdade.

A disciplina trata de **auditar código gerado por IA**, não de gerá-lo. Os
prompts, os notebooks e as apresentações deste repositório existem para que
você possa reler em casa o que foi feito em aula, repetir por conta própria e
consultar depois.

---

## O que tem aqui

```
fds1_modelos_preditivos/     Tema 1 — modelos preditivos para decisão
fds2_series_temporais/       Tema 2 — séries temporais e previsão
fds3_nlp_embeddings_recomendacao/
                             Temas 3 e 4 — NLP, embeddings e recomendação
app/                         o app Streamlit da disciplina, com uma página por tema
setup/                       instalação do ambiente, verificação e o guia de uso
```

Dentro de cada fim de semana:

| pasta | o que é |
|---|---|
| `prompts/` | os prompts usados em aula, um arquivo por prática, na ordem dos blocos |
| `notebooks/` | os notebooks com o sufixo **BCKP** — a versão de referência de cada prática, já executada, com as saídas e a leitura de cada número |
| `apresentacoes/` | os slides de cada bloco em PDF — e, nos fins de semana 2 e 3, o PDF do **trabalho extraclasse** |
| `dados/` | as bases que os notebooks abrem — veja abaixo |

---

## Os dados estão aqui

As bases que os notebooks abrem vêm junto no repositório. Clonou, rodou — não
há nada para baixar antes:

| base | onde | tamanho |
|---|---|---|
| `bank-additional-full.csv` | `fds1_modelos_preditivos/dados/` | 5,6 MB |
| `telco-customer-churn.csv` | `fds1_modelos_preditivos/dados/` | 948 KB |
| `olist_orders_dataset.csv` | `fds2_series_temporais/dados/olist/` | 17 MB |
| `b2w-reviews01.csv` | `fds3_nlp_embeddings_recomendacao/dados/` | 48 MB |

No fim de semana 3, a pasta `dados/` traz também os arquivos que os notebooks
salvam e os seguintes reabrem — a amostra fixada no B11, o modelo do B12, os
embeddings do B13, a classificação do LLM no B14 —, para que você possa rodar
qualquer notebook sem ter rodado o anterior.

A base de avaliações é a [B2W-Reviews01](https://github.com/americanas-tech/b2w-reviews01),
publicada pela B2W Digital (hoje Americanas S.A.). Consulte a licença no
repositório original antes de usá-la fora da disciplina.

**Duas exceções.** A primeira: o **MovieLens 100k**, base dos blocos B15 e
B16, não está no repositório. A licença do GroupLens, que mantém a base, não
permite redistribuí-la. Baixe-a com o script abaixo; o notebook 15.1 gera, a
partir dela, a separação entre treino e teste que os notebooks 16.1 e 16.2
usam.

A segunda: o pacote Olist completo tem nove arquivos e 121 MB, mas esta
disciplina só abre o de pedidos. Os outros oito — entre eles o
`olist_geolocation_dataset.csv`, de 59 MB — ficaram de fora porque dobrariam o
tamanho do repositório sem que nenhum notebook os use. O script abaixo baixa o
MovieLens e, se você quiser, o pacote Olist inteiro:

```
bash setup/baixar_dados.sh
```

---

## Montando o ambiente

O guia completo está em [`setup/COMO_USAR.md`](setup/COMO_USAR.md). O caminho
curto, no macOS:

```
bash setup/instalar.sh      # cria o ambiente Python e instala tudo
bash setup/baixar_dados.sh  # baixa as bases
python setup/verificar.py   # confere se ficou tudo de pé
```

---

## Rodando o app

O app é **um só** para a disciplina inteira, e mora em `app/`. Cada tema
acrescenta uma página — retenção de clientes no Tema 1, planejamento de
demanda no Tema 2, recomendação de filmes no Tema 4 — e todas compartilham a mesma arquitetura: o treino roda em
script separado e salva em disco, o app apenas carrega.

Com o ambiente ativado, **a partir da raiz do repositório**:

```
streamlit run app/app.py
```

Os modelos já vêm treinados e salvos em `app/`: o app abre sem treinar nada.
Se quiser treinar de novo, cada página tem o seu script:

```
python app/treinar.py                # retenção (Tema 1)
python app/treinar_demanda.py        # demanda (Tema 2)
python app/treinar_recomendacao.py   # recomendação (Tema 4) — precisa do MovieLens
```

---

## Como ler os notebooks

Eles não são código comentado: são **texto com código no meio**. A explicação
vai nas células de texto, antes de cada etapa (o que ela faz e por que é
necessária) e depois de cada número impresso (como lê-lo, e o que seria um
valor ruim).

Os notebooks foram produzidos com o Claude Code a partir dos prompts da pasta
`prompts/`, e depois conferidos. Se você rodar o mesmo prompt, não vai sair
idêntico — e comparar a sua saída com a de referência é, em si, um exercício
da disciplina.

---

## A rubrica das seis perguntas

É o instrumento que atravessa a disciplina inteira. Diante de qualquer
resposta de IA, nesta ordem:

1. O que esse código **faz de verdade**?
2. Entrou alguma informação que **não existiria** no instante da decisão?
3. A **validação** simula a situação real de uso?
4. Existe **baseline**, e a diferença supera o desvio?
5. A métrica responde à **pergunta de negócio**?
6. O que esse resultado **faz com uma pessoa real**?

---

*Dúvidas sobre o conteúdo: procure o professor. Issues e pull requests neste
repositório não são acompanhados.*
