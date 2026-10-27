# Como usar o ambiente da disciplina

Guia de consulta rápida. Tudo aqui pressupõe que o `instalar.sh` já
rodou e que o relatório de verificação fechou sem falhas críticas.

---

## Os dois comandos que você vai usar sempre

Abra o **Terminal** e digite:

| Comando | O que faz |
|---|---|
| `cdia` | Entra na pasta da disciplina e ativa o Python dela |
| `aula` | Abre a pasta da disciplina no VS Code |
| `venv` | Cria ou ativa um ambiente Python **na pasta atual** |

Depois de `cdia`, o terminal está pronto. Digite `claude` e o Claude
Code inicia já com as suas preferências gerais carregadas.

---

## Usando o Claude Code fora da disciplina

O Claude Code é global: funciona em qualquer pasta do computador. Para
um projeto novo, de qualquer assunto:

```
cd ~/onde/for/seu/projeto
venv        # cria e ativa um ambiente Python só dessa pasta
claude
```

O `venv` é o que evita o atrito: sem ele, o Python do sistema não tem
pandas nem nada instalado. Com ele, cada projeto tem as próprias
bibliotecas e nada se mistura. Se a pasta já tiver um `.venv`, o
comando apenas o ativa.

Se o projeto não envolver Python, pule o `venv` e chame `claude`
direto.

### As três camadas de regras

O Claude Code lê os arquivos `CLAUDE.md` de cima para baixo e soma
todos:

| Arquivo | Onde vale |
|---|---|
| `~/.claude/CLAUDE.md` | Em todas as pastas — suas preferências gerais |
| `<projeto>/CLAUDE.md` | Só naquele projeto — convenções, caminhos, premissas |
| `<projeto>/<subpasta>/CLAUDE.md` | Só naquela subpasta |

Numa pasta sem `CLAUDE.md`, vale só o primeiro. É por isso que uma
regra escrita para um projeto não atrapalha quando você estiver fazendo
outra coisa — e é um recurso que vale a pena usar nos seus próprios
projetos: o que você cansar de repetir no chat, escreva ali uma vez.

> **Neste repositório** só a primeira camada vem pronta, pelo
> `instalar.sh`. Os arquivos de contexto que usei para produzir o
> material não foram publicados: eram instruções de produção, não de
> estudo. Os prompts das práticas não dependem deles — cada um já traz
> os caminhos dos dados e as premissas de negócio que precisa.

Para mudar suas preferências gerais, edite `~/.claude/CLAUDE.md`. Uma
cópia do original está em `setup/claude_global.md`.

---

## O primeiro login no Claude Code

Só precisa ser feito uma vez.

1. Feche e reabra o Terminal (para os atalhos entrarem em vigor)
2. `cdia`
3. `claude`
4. Ele abre o navegador. Entre com sua conta Claude Pro ou Max.
5. Volte ao Terminal: está autenticado.

Para conferir a instalação a qualquer momento: `claude doctor`.

---

## Trabalhando no VS Code

```
aula
```

O VS Code abre com a pasta da disciplina. Na barra lateral estão as
pastas de cada fim de semana.

**Onde fica o Claude Code:** o ícone na barra lateral abre o painel da
extensão, que mostra as alterações de código em diff colorido — é o
jeito mais confortável de acompanhar o que ele está mexendo. Se
preferir o modo terminal, abra o terminal integrado com `` Ctrl + ` ``
e digite `claude`.

**Terminal integrado:** já abre com o Python da disciplina ativado.

**Ao rodar os prompts:** abra a pasta do fim de semana, não a raiz — os
caminhos dentro dos prompts são relativos a ela. A exceção são os
prompts que mexem no app, que pedem a raiz. O `README.md` de cada pasta
`prompts/` explica.

---

## Rodando o app Streamlit

O app é um só para a disciplina inteira e mora em `app/`, na raiz.
Com o terminal na **pasta raiz da disciplina**:

```
streamlit run app/app.py
```

Abre sozinho no navegador, em `localhost:8501`. O app **recarrega
sozinho** a cada vez que o arquivo é salvo — e o VS Code está
configurado para salvar sozinho. Na prática: o Claude Code edita, e a
turma vê o app mudar na tela em um ou dois segundos.

Para parar: `Ctrl + C` no terminal.

---

## Notebooks

Crie um arquivo `.ipynb` dentro de `notebooks/` e o VS Code abre o
editor de notebook. No seletor de kernel, escolha **Python (CDIA AMF)**.

---

## Se algo falhar

**O relatório completo está em `setup/relatorio_verificacao.txt`.**
Para rodar a verificação de novo:

```
cdia
python setup/verificar.py
```

**Para reinstalar tudo** (é seguro, cada etapa confere antes se já está
feita):

```
bash setup/instalar.sh
```

### Problemas específicos

| Sintoma | O que fazer |
|---|---|
| `comando não encontrado: cdia` ou `venv` | Feche e reabra o Terminal |
| `comando não encontrado: claude` | `export PATH="$HOME/.local/bin:$PATH"` e tente de novo |
| `git` abre uma janela de instalação | As Xcode Command Line Tools ainda não terminaram. Clique em Instalar e aguarde |
| Prophet não instalou | Use `statsforecast` no bloco B9. O plano de aula já prevê essa alternativa |
| Modelo de embeddings não baixa em sala | Ele já está em cache local. Se falhar mesmo assim, use os vetores salvos em disco |
| Streamlit diz que a porta está ocupada | `streamlit run app/app.py --server.port 8502` |

---

## Onde cada coisa mora

```
~/.claude/CLAUDE.md               suas preferências, valem em todo lugar

aplicações_específicas_em_CD/
├── setup/                        instalação, verificação e este guia
├── app/                          o app Streamlit, um para a disciplina toda
│   ├── app.py                    monta o menu; cada tema é uma página
│   └── paginas/                  retencao.py, demanda.py, ...
├── fds1_modelos_preditivos/
│   ├── prompts/                  os prompts de cada prática
│   ├── notebooks/                a versão de referência, já executada
│   ├── apresentacoes/            os slides de cada bloco, em PDF
│   └── dados/                    as bases usadas nas práticas
└── fds2_series_temporais/        a mesma estrutura, para séries temporais
```

O ambiente Python fica fora da pasta, em `~/.venvs/cdia-amf`, de
propósito: são vários gigabytes que não devem entrar em backup nem em
sincronização do iCloud junto com o material da disciplina.

---

## Antes de começar a praticar

Uma lista curta de conferência:

- [ ] `cdia` e `claude` funcionam
- [ ] `python setup/verificar.py` fecha sem falha crítica
- [ ] Os dados do fim de semana estão em `dados/`
- [ ] Você abriu a pasta certa no VS Code — a do fim de semana para os
      prompts das práticas, a raiz para os prompts do app
- [ ] Você leu o notebook de referência do bloco antes de rodar o
      prompt por conta própria: saber aonde a prática chega ajuda a
      perceber quando a sua saída tomou outro rumo
