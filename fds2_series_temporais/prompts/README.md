# Prompts — Final de semana 2

Tema 2 — Séries Temporais e Previsão

Estes são os prompts usados nas práticas do fim de semana, um por
arquivo, em texto puro. **O arquivo inteiro é o prompt:** abra,
selecione tudo, cole no Claude Code.

Eles estão aqui para você repetir em casa o que foi feito em aula — e
para consultar depois, quando estiver escrevendo os seus próprios.

## Como usar

1. Abra **a pasta deste fim de semana** no VS Code (`File > Open
   Folder`). Tem de ser esta pasta, não a raiz do repositório: os
   caminhos dentro dos prompts são relativos a ela. A exceção é o prompt
   do bloco 10, que mexe no app — veja o final desta página.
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
Dados: `dados/olist/olist_orders_dataset.csv`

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
| `B07_7.1_construir_e_olhar_a_serie.md` | Constrói a série diária do Olist e **olha** para ela. Sai a lista de dias faltantes, que o 7.2 vai tratar. Nada de modelo aqui. |
| `B07_7.2_decomposicao_e_diagnostico.md` | Decomposição aditiva contra multiplicativa, perfil semanal, ACF de 40 defasagens e as datas comerciais brasileiras. |
| `B08_8.1_prompt_ingenuo.md` | **Propositalmente errado.** Usa `train_test_split` aleatório numa série temporal. É o erro que abre o bloco — não conserte este arquivo. |
| `B08_8.2_backtest_de_origem_movel.md` | O desenho de validação que rege o resto do fim de semana: origem móvel, horizonte de 28 dias, quatro baselines. A função tem que sair genérica, porque o bloco 9 a reaproveita. |
| `B09_9.1_sarima_e_prophet.md` | SARIMA e Prophet dentro da **mesma** função de backtest. A pergunta final: algum venceu o ingênuo sazonal, e por margem maior que o desvio entre origens? |
| `B09_9.2_previsao_como_regressao.md` | A mesma previsão tratada como regressão supervisionada, com verificação explícita de que nenhuma defasagem usa o futuro. |
| `B10_10.1_previsao_com_incerteza_no_app.md` | Nova página no app: previsão com bandas de 50%, 80% e 95% e a calculadora de quantil ótimo por custo de falta e de sobra. |

O prompt marcado como **propositalmente errado** é conteúdo, não
descuido. Rodá-lo como está é o que revela o erro que o bloco discute.

## Só o arquivo de pedidos está no repositório

Os prompts deste fim de semana usam
`dados/olist/olist_orders_dataset.csv`, e é esse que vem junto. O pacote
Olist completo tem mais oito arquivos e 104 MB que nenhuma prática abre —
se você quiser todos, por exemplo para o trabalho extraclasse, rode
`bash setup/baixar_dados.sh` a partir da raiz do repositório.

## A voz dos comentários

Todo prompt desta pasta termina pedindo **código comentado em
português**: o porquê antes de cada etapa e uma linha de leitura depois
de cada número impresso. É por isso que os notebooks de referência se
leem como texto com código no meio, e não como código com comentários.

Se você não quiser repetir a instrução a cada prompt, cole o
`00_regras_de_codigo.md` uma vez, no início da sessão.

## O prompt do app pede outra pasta

O app Streamlit **não fica dentro da pasta de nenhum fim de semana**:
ele mora em `app/`, na raiz do repositório, porque atravessa os três
temas — uma página por tema, sempre com a mesma arquitetura. A do Tema 1
é a de retenção de clientes; a deste fim de semana é a de planejamento
de demanda.

Por isso, **para o prompt do bloco 10 a sessão do Claude Code é aberta na
raiz do repositório**, e não nesta pasta: é assim que o `@app/app.py` do
prompt encontra o arquivo.

## O trabalho extraclasse

O enunciado está em
[`../apresentacoes/TRABALHO_extraclasse.pdf`](../apresentacoes/TRABALHO_extraclasse.pdf):
o que entregar, as três exigências da base, as sugestões de dataset no
Kaggle, o exemplo resolvido e o prazo.
