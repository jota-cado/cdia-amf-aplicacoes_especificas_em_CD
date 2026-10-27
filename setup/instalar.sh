#!/bin/bash
# =====================================================================
#  Instalacao do ambiente da disciplina
#  Aplicacoes Especificas em Ciencia de Dados — AMF
#
#  O que este script faz, na ordem:
#    1. Xcode Command Line Tools (git e compiladores)
#    2. uv — gerenciador de Python
#    3. Claude Code
#    4. Python 3.12 e ambiente virtual da disciplina
#    5. Bibliotecas, em tres camadas isoladas
#    6. Dados de apoio pre-baixados (NLTK e modelo de embeddings)
#    7. VS Code, extensao do Claude Code e configuracao
#    8. Atalhos no terminal
#
#  Pode ser executado mais de uma vez com seguranca: cada etapa
#  verifica antes se ja esta feita.
#
#  Tudo e registrado em setup/log_instalacao.txt
# =====================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DISC="$(dirname "$SCRIPT_DIR")"
VENV="$HOME/.venvs/cdia-amf"
LOG="$SCRIPT_DIR/log_instalacao.txt"
BIN="$HOME/.local/bin"

export PATH="$BIN:$PATH"

# --------------------------------------------------------------- infra
[ -f "$LOG" ] && mv "$LOG" "$SCRIPT_DIR/log_instalacao_anterior.txt"
: > "$LOG"

log()  { echo "$@" | tee -a "$LOG"; }
raw()  { echo "$@" >> "$LOG"; }
line() { log "----------------------------------------------------------"; }

FALHAS=()
AVISOS=()

# passo <rotulo> <comando...>
passo() {
  local rotulo="$1"; shift
  log ""
  log "==> $rotulo"
  raw "    \$ $*"
  if "$@" >> "$LOG" 2>&1; then
    log "    [OK] $rotulo"
    return 0
  else
    log "    [FALHOU] $rotulo  (detalhes no log)"
    FALHAS+=("$rotulo")
    return 1
  fi
}

# passo_opcional: uma falha aqui nao compromete a disciplina
passo_opcional() {
  local rotulo="$1"; shift
  log ""
  log "==> $rotulo  (opcional)"
  raw "    \$ $*"
  if "$@" >> "$LOG" 2>&1; then
    log "    [OK] $rotulo"
    return 0
  else
    log "    [AVISO] $rotulo nao concluiu — a disciplina funciona sem isso"
    AVISOS+=("$rotulo")
    return 1
  fi
}

log "=========================================================="
log " Ambiente da disciplina — Aplicacoes Especificas em CD"
log " Inicio: $(date '+%d/%m/%Y %H:%M:%S')"
log "=========================================================="
raw ""
raw "Pasta da disciplina : $DISC"
raw "Ambiente virtual    : $VENV"
raw "macOS               : $(sw_vers -productVersion 2>/dev/null)"
raw "Arquitetura         : $(uname -m)"
raw "Shell               : $SHELL"
raw "Espaco livre        : $(df -h "$HOME" | tail -1 | awk '{print $4}')"
raw ""

# limpeza de um arquivo temporario deixado pela verificacao de acesso
rm -f "$DISC/.__w" 2>/dev/null

# ============================================================== 1. Xcode
line
log "ETAPA 1 de 8 — Xcode Command Line Tools"

if xcode-select -p >/dev/null 2>&1; then
  log "    [OK] ja instaladas em $(xcode-select -p)"
else
  log "    Abrindo o instalador da Apple."
  log "    >>> UMA JANELA VAI APARECER NA SUA TELA. Clique em 'Instalar'."
  log "    >>> O download roda em segundo plano; o script continua."
  xcode-select --install >> "$LOG" 2>&1
  AVISOS+=("Xcode CLT — conferir ao final se o git ja funciona")
fi

# ================================================================ 2. uv
line
log "ETAPA 2 de 8 — uv (gerenciador de Python)"

if command -v uv >/dev/null 2>&1; then
  log "    [OK] ja instalado: $(uv --version 2>/dev/null)"
else
  passo "Instalando o uv" bash -c 'curl -LsSf https://astral.sh/uv/install.sh | sh'
  export PATH="$BIN:$PATH"
  hash -r
  if command -v uv >/dev/null 2>&1; then
    log "    versao: $(uv --version)"
  fi
fi

# ======================================================= 3. Claude Code
line
log "ETAPA 3 de 8 — Claude Code"

if command -v claude >/dev/null 2>&1; then
  log "    [OK] ja instalado: $(claude --version 2>/dev/null)"
else
  passo "Instalando o Claude Code" bash -c 'curl -fsSL https://claude.ai/install.sh | bash'
  export PATH="$BIN:$PATH"
  hash -r
  if command -v claude >/dev/null 2>&1; then
    log "    versao: $(claude --version 2>/dev/null)"
  fi
fi

# =========================================================== 4. Python
line
log "ETAPA 4 de 8 — Python 3.12 e ambiente virtual"

if command -v uv >/dev/null 2>&1; then
  passo "Baixando o Python 3.12" uv python install 3.12

  if [ -x "$VENV/bin/python" ]; then
    log "    [OK] ambiente virtual ja existe em $VENV"
  else
    mkdir -p "$(dirname "$VENV")"
    passo "Criando o ambiente virtual" uv venv "$VENV" --python 3.12
  fi

  if [ -x "$VENV/bin/python" ]; then
    raw "    Python do ambiente: $("$VENV/bin/python" --version 2>&1)"
  fi
else
  log "    [FALHOU] uv indisponivel — as etapas 4 a 6 nao podem rodar"
  FALHAS+=("uv indisponivel — bloqueou a instalacao do Python")
fi

# ====================================================== 5. Bibliotecas
line
log "ETAPA 5 de 8 — Bibliotecas (o download mais demorado, ~2 GB)"

if [ -x "$VENV/bin/python" ]; then
  export VIRTUAL_ENV="$VENV"

  passo "Camada 1 — base, notebooks, SHAP, Streamlit" \
    uv pip install --python "$VENV/bin/python" -r "$SCRIPT_DIR/req_1_base.txt"

  passo "Camada 2 — series temporais (statsforecast)" \
    uv pip install --python "$VENV/bin/python" -r "$SCRIPT_DIR/req_2_series.txt"

  passo_opcional "Camada 2b — Prophet" \
    uv pip install --python "$VENV/bin/python" prophet

  passo "Camada 3 — embeddings e download de datasets" \
    uv pip install --python "$VENV/bin/python" -r "$SCRIPT_DIR/req_3_nlp.txt"

  passo_opcional "Registrando o kernel dos notebooks" \
    "$VENV/bin/python" -m ipykernel install --user \
      --name cdia-amf --display-name "Python (CDIA AMF)"

  raw ""
  raw "--- Pacotes instalados ---"
  uv pip list --python "$VENV/bin/python" >> "$LOG" 2>&1
  raw ""
fi

# ================================================ 6. Dados pre-baixados
line
log "ETAPA 6 de 8 — Pre-carregando dados de apoio"
log "    (evita depender da rede da faculdade no dia da aula)"

if [ -x "$VENV/bin/python" ]; then
  passo_opcional "Stopwords e tokenizadores do NLTK em portugues" \
    "$VENV/bin/python" -m nltk.downloader stopwords punkt punkt_tab rslp

  passo_opcional "Modelo de embeddings multilingue (~470 MB)" \
    "$VENV/bin/python" -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2'); print('modelo em cache')"
fi

# ========================================================== 7. VS Code
line
log "ETAPA 7 de 8 — VS Code"

APP_DEST="/Applications"
APP="/Applications/Visual Studio Code.app"

if [ -d "$APP" ] || [ -d "$HOME/Applications/Visual Studio Code.app" ]; then
  [ -d "$HOME/Applications/Visual Studio Code.app" ] && APP="$HOME/Applications/Visual Studio Code.app"
  log "    [OK] ja instalado em $APP"
else
  ZIP="$SCRIPT_DIR/vscode_download.zip"
  if passo "Baixando o VS Code para Apple Silicon" \
      curl -fL --retry 2 -o "$ZIP" \
      "https://update.code.visualstudio.com/latest/darwin-arm64/stable"; then

    if ! ditto -x -k "$ZIP" "$APP_DEST" >> "$LOG" 2>&1; then
      log "    /Applications indisponivel — instalando na sua pasta pessoal"
      mkdir -p "$HOME/Applications"
      APP_DEST="$HOME/Applications"
      APP="$HOME/Applications/Visual Studio Code.app"
      if ditto -x -k "$ZIP" "$APP_DEST" >> "$LOG" 2>&1; then
        log "    [OK] VS Code instalado em $APP"
      else
        log "    [FALHOU] nao foi possivel descompactar o VS Code"
        FALHAS+=("VS Code — descompactacao")
      fi
    else
      log "    [OK] VS Code instalado em $APP"
    fi
    rm -f "$ZIP"
  fi
fi

# --- comando `code` no terminal ---
CODE_BIN="$APP/Contents/Resources/app/bin/code"
if [ -x "$CODE_BIN" ]; then
  mkdir -p "$BIN"
  ln -sf "$CODE_BIN" "$BIN/code"
  log "    [OK] comando 'code' disponivel no terminal"
  hash -r

  passo_opcional "Instalando a extensao do Claude Code no VS Code" \
    "$CODE_BIN" --install-extension anthropic.claude-code --force

  passo_opcional "Instalando a extensao de Python no VS Code" \
    "$CODE_BIN" --install-extension ms-python.python --force

  passo_opcional "Instalando a extensao de notebooks Jupyter" \
    "$CODE_BIN" --install-extension ms-toolsai.jupyter --force
else
  log "    [AVISO] comando 'code' nao encontrado"
  AVISOS+=("comando 'code' no terminal")
fi

# --- configuracao do VS Code ---
VSC_USER="$HOME/Library/Application Support/Code/User"
mkdir -p "$VSC_USER"
if [ -f "$VSC_USER/settings.json" ]; then
  cp "$VSC_USER/settings.json" "$VSC_USER/settings.json.backup-$(date +%Y%m%d-%H%M%S)"
  log "    Configuracao anterior do VS Code preservada como .backup"
fi
if sed "s|__VENV_PY__|$VENV/bin/python|" \
     "$SCRIPT_DIR/vscode_settings.json" > "$VSC_USER/settings.json" 2>> "$LOG"; then
  log "    [OK] VS Code configurado para projecao em sala"
else
  AVISOS+=("configuracao do VS Code")
fi

# ======================================= 8. Atalhos e preferencias
line
log "ETAPA 8 de 8 — Atalhos no terminal e preferencias globais"

# --- 8a. atalhos no terminal ---
ZSHRC="$HOME/.zshrc"
INI="# BEGIN disciplina CDIA AMF"
FIM="# END disciplina CDIA AMF"

touch "$ZSHRC"

if grep -q "$INI" "$ZSHRC" 2>/dev/null; then
  cp "$ZSHRC" "$ZSHRC.backup-$(date +%Y%m%d-%H%M%S)"
  log "    Bloco anterior encontrado — sera substituido (.zshrc salvo como .backup)"
  if sed "/$INI/,/$FIM/d" "$ZSHRC" > "$ZSHRC.tmp" 2>> "$LOG"; then
    mv "$ZSHRC.tmp" "$ZSHRC"
  else
    rm -f "$ZSHRC.tmp"
    AVISOS+=("limpeza do bloco antigo no .zshrc")
  fi
fi

{
  echo ""
  sed -e "s|__DISC__|$DISC|g" -e "s|__VENV__|$VENV|g" "$SCRIPT_DIR/zshrc_bloco.txt"
} >> "$ZSHRC" 2>> "$LOG"

if grep -q "$INI" "$ZSHRC" 2>/dev/null; then
  log "    [OK] atalhos instalados: 'cdia', 'aula' e 'venv'"
  log "         cdia -> pasta da disciplina com o Python dela"
  log "         aula -> abre a disciplina no VS Code"
  log "         venv -> cria ou ativa um ambiente Python em QUALQUER pasta"
else
  log "    [FALHOU] nao foi possivel escrever os atalhos no .zshrc"
  FALHAS+=("atalhos no .zshrc")
fi

# --- 8b. preferencias globais do Claude Code ---
CLAUDE_DIR="$HOME/.claude"
mkdir -p "$CLAUDE_DIR"

if [ -f "$CLAUDE_DIR/CLAUDE.md" ]; then
  log "    [OK] ja existe um CLAUDE.md global — preservado, nada foi alterado"
  log "         (o arquivo sugerido esta em setup/claude_global.md)"
elif cp "$SCRIPT_DIR/claude_global.md" "$CLAUDE_DIR/CLAUDE.md" 2>> "$LOG"; then
  log "    [OK] preferencias globais gravadas em ~/.claude/CLAUDE.md"
  log "         valem em todas as pastas; edite a vontade"
else
  AVISOS+=("CLAUDE.md global")
fi

# ====================================================== VERIFICACAO
line
log ""
log "VERIFICACAO — executando de verdade cada peca da disciplina"
log "(treina um modelo, gera um grafico, preve uma serie, compara"
log " duas frases por significado). Leva cerca de um minuto."
log ""

if [ -x "$VENV/bin/python" ]; then
  "$VENV/bin/python" "$SCRIPT_DIR/verificar.py" 2>&1 | tee -a "$LOG"
  VERIF_STATUS=${PIPESTATUS[0]}
  if [ "$VERIF_STATUS" -ne 0 ]; then
    FALHAS+=("verificacao final apontou problemas — ver relatorio_verificacao.txt")
  fi
else
  log "    [FALHOU] sem Python, nao ha o que verificar"
fi

# ======================================================== FECHAMENTO
line
log ""
log "=========================================================="
log " RESUMO"
log "=========================================================="

vers() { command -v "$1" >/dev/null 2>&1 && echo "$($@ 2>&1 | head -1)" || echo "NAO ENCONTRADO"; }

log ""
log "  uv          : $(vers uv --version)"
log "  Claude Code : $(vers claude --version)"
if [ -x "$VENV/bin/python" ]; then
  log "  Python      : $("$VENV/bin/python" --version 2>&1)"
else
  log "  Python      : NAO ENCONTRADO"
fi
log "  VS Code     : $([ -d "$APP" ] && echo "$APP" || echo "NAO ENCONTRADO")"
if xcode-select -p >/dev/null 2>&1 && git --version >/dev/null 2>&1; then
  log "  git         : $(git --version 2>/dev/null)"
else
  log "  git         : pendente — o instalador do Xcode ainda esta rodando"
fi
log ""

if [ ${#FALHAS[@]} -eq 0 ]; then
  log "  Falhas criticas: nenhuma"
else
  log "  FALHAS CRITICAS (${#FALHAS[@]}):"
  for f in "${FALHAS[@]}"; do log "    - $f"; done
fi

if [ ${#AVISOS[@]} -gt 0 ]; then
  log ""
  log "  Avisos (${#AVISOS[@]}) — nao impedem a disciplina:"
  for a in "${AVISOS[@]}"; do log "    - $a"; done
fi

log ""
log " Fim: $(date '+%d/%m/%Y %H:%M:%S')"
log "=========================================================="
log ""
log " PROXIMO PASSO — fazer login no Claude Code:"
log ""
log "   1) Feche e reabra o Terminal"
log "   2) Digite:  cdia"
log "   3) Digite:  claude"
log "   4) Faca o login no navegador que abrir"
log ""
log "=========================================================="
