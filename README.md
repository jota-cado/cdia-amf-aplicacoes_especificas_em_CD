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
app/                         o app Streamlit da disciplina, com uma página por tema
setup/                       instalação do ambiente, verificação e o guia de uso
```

Dentro de cada fim de semana:

| pasta | o que é |
|---|---|
| `prompts/` | os prompts usados em aula, um arquivo por prática, na ordem dos blocos |
| `notebooks/` | os notebooks com o sufixo **BCKP** — a versão de referência de cada prática, já executada, com as saídas e a leitura de cada número |
| `apresentacoes/` | os slides de cada bloco em PDF — e, no Tema 2, o PDF do **trabalho extraclasse** |
| `dados/` | **vazia no repositório** — veja abaixo |

---

## Os dados estão aqui

As bases que os notebooks abrem vêm junto no repositório. Clonou, rodou — não
há nada para baixar antes:

| base | onde | tamanho |
|---|---|---|
| `bank-additional-full.csv` | `fds1_modelos_preditivos/dados/` | 5,6 MB |
| `telco-customer-churn.csv` | `fds1_modelos_preditivos/dados/` | 948 KB |
| `olist_orders_dataset.csv` | `fds2_series_temporais/dados/olist/` | 17 MB |

**Uma exceção.** O pacote Olist completo tem nove arquivos e 121 MB, mas esta
disciplina só abre o de pedidos. Os outros oito — entre eles o
`olist_geolocation_dataset.csv`, de 59 MB — ficaram de fora porque dobrariam o
tamanho do repositório sem que nenhum notebook os use. Se você quiser o pacote
inteiro, para o seu próprio trabalho:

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
demanda no Tema 2 — e todas compartilham a mesma arquitetura: o treino roda em
script separado e salva em disco, o app apenas carrega.

Com o ambiente ativado, **a partir da raiz do repositório**:

```
streamlit run app/app.py
```

Se a página de demanda reclamar que falta a previsão, gere-a:

```
python app/treinar_demanda.py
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

## Calendário de publicação

O material do **fim de semana 3** (NLP, embeddings e recomendação) entra aqui
depois da última aula.

---

*Dúvidas sobre o conteúdo: procure o professor. Issues e pull requests neste
repositório não são acompanhados.*
