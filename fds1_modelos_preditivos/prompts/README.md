# Prompts — Final de semana 1

Tema 1 — Modelos Preditivos para Decisão: o método científico

Estes são os prompts usados nas práticas do fim de semana, um por
arquivo, em texto puro. **O arquivo inteiro é o prompt:** abra,
selecione tudo, cole no Claude Code.

Eles estão aqui para você repetir em casa o que foi feito em aula — e
para consultar depois, quando estiver escrevendo os seus próprios.

## Como usar

1. Abra **a pasta deste fim de semana** no VS Code (`File > Open
   Folder`). Tem de ser esta pasta, não a raiz do repositório: os
   caminhos dentro dos prompts são relativos a ela. A exceção são os
   prompts do bloco 6, que mexem no app — veja o final desta página.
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

## Os caminhos, no alto de cada prompt

Todo prompt que precisa de arquivo abre dizendo qual é:

```
Dados: `dados/bank-additional-full.csv`

Arquivos a alterar:
@app/app.py
```

Os **arquivos de código levam `@`** — é a forma de o Claude Code abrir o
arquivo e enxergar o que já está escrito antes de alterar. Os
**datasets vão em crases, sem `@`**: com `@`, o Claude despejaria
milhares de linhas de CSV no contexto a cada prompt, o que é lento, caro
e ainda o faz acreditar que viu a base inteira. O caminho em crases diz
exatamente onde o arquivo está, e ele o lê com pandas.

Vale a pena reparar nisso quando você for escrever os seus: decidir o
que entra no contexto é metade do trabalho de um bom prompt.

## Os prompts

| Arquivo | O que ele faz e o que deve sair |
|---|---|
| `B01_1.1_eda_orientada_ao_problema.md` | Primeira prática da disciplina. Exploração voltada à decisão de *para quem ligar*, não exploração genérica. Sai a **lista de variáveis suspeitas** que o bloco 2 vai cobrar. |
| `B02_2.1_prompt_ingenuo.md` | **Propositalmente ruim.** Sem nenhuma restrição metodológica. Sai um AUC de 0,9506 inflado por `duration`. Não conserte este arquivo: o fracasso é o conteúdo do bloco. |
| `B02_2.2_prompt_com_restricoes.md` | O mesmo pedido com a camada de restrições. O AUC cai para **0,8058 ± 0,0059** — e esse é o número honesto. |
| `B02_2.3_baselines_e_comparacao_honesta.md` | Quatro modelos na mesma validação, incluindo os dois baselines. Sai a tabela única e a resposta sobre se a complexidade se justifica. |
| `B03_3.1_metricas_em_linguagem_de_negocio.md` | Matriz de confusão com os quadrantes rotulados em negócio, ROC ao lado de precisão-recall, e a tabela de decis com lift. |
| `B03_3.2_limiar_otimo_por_custo.md` | Varredura do limiar com R$ 8 por ligação e R$ 120 por adesão. Sai a curva de lucro, as três políticas comparadas e a recomendação ao gerente, sem jargão. |
| `B04_4.1_importancia_e_shap.md` | As três importâncias lado a lado, o beeswarm, e três clientes explicados individualmente — incluindo a conferência de que os SHAP somam a previsão. |
| `B04_4.2_politica_de_faixas.md` | Do escore à ação: quatro faixas com nome de negócio, respeitando as 5.000 ligações por mês, mais os indicadores de monitoramento. |
| `B05_5.1_exploracao_e_vazamento.md` | Abre o bloco 5, agora na base de telecom. Exploração e diagnóstico, para serem auditados com a rubrica das seis perguntas. |
| `B05_5.2_baseline_e_modelo.md` | Etapa 2 do bloco 5: três baselines e um modelo, todos na mesma validação. A auditoria pergunta se a diferença supera o desvio. |
| `B05_5.3_custo_e_politica.md` | Fecha o bloco 5: custo, limiar e política de abordagem, com a capacidade de 300 clientes por mês como restrição dura. |
| `B06_6.1_app_minimo.md` | Iteração 1 do app. Estabelece a arquitetura obrigatória: `treinar.py` treina e salva, a página só carrega e pontua. |
| `B06_6.2_limiar_e_dinheiro.md` | Iteração 2. Barra lateral com custo, valor e capacidade; slider de limiar; lucro em tempo real; aviso de capacidade estourada. |
| `B06_6.3_explicacao_individual.md` | Iteração 3, fechando o fim de semana. Explicação SHAP por cliente, com o texto automático e a nota sobre causalidade. |

Os dois prompts marcados como **propositalmente ruins** são conteúdo, não
descuido. Rodá-los como estão é o que revela o erro que o bloco discute.

## A voz dos comentários

Todo prompt desta pasta termina pedindo **código comentado em
português**: o porquê antes de cada etapa e uma linha de leitura depois
de cada número impresso. É por isso que os notebooks de referência se
leem como texto com código no meio, e não como código com comentários.

Se você não quiser repetir a instrução a cada prompt, cole o
`00_regras_de_codigo.md` uma vez, no início da sessão.

## Os prompts do app pedem outra pasta

O app Streamlit **não fica dentro da pasta de nenhum fim de semana**:
ele mora em `app/`, na raiz do repositório, porque atravessa os três
temas — uma página por tema, sempre com a mesma arquitetura.

Por isso, **para os prompts do bloco 6 a sessão do Claude Code é aberta
na raiz do repositório**, e não nesta pasta: é assim que o `@app/app.py`
do prompt encontra o arquivo.
