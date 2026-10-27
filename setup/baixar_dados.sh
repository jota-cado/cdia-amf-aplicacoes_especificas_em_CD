#!/bin/bash
# =====================================================================
#  Download dos datasets da disciplina
#  Aplicacoes Especificas em Ciencia de Dados — AMF
#
#  Baixa e organiza os cinco datasets nas pastas certas, e ao final
#  confere se cada um tem o conteudo que o plano de aula pressupoe.
#
#  Quatro dos cinco sao abertos e baixam sozinhos.
#  O Olist esta no Kaggle e precisa de autenticacao — veja abaixo.
#
#  Pode ser executado mais de uma vez: pula o que ja estiver baixado.
# =====================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DISC="$(dirname "$SCRIPT_DIR")"
VENV="$HOME/.venvs/cdia-amf"
LOG="$SCRIPT_DIR/log_dados.txt"

D1="$DISC/fds1_modelos_preditivos/dados"
D2="$DISC/fds2_series_temporais/dados"
D3="$DISC/fds3_nlp_embeddings_recomendacao/dados"

mkdir -p "$D1" "$D2" "$D3"

[ -f "$LOG" ] && mv "$LOG" "$SCRIPT_DIR/log_dados_anterior.txt"
: > "$LOG"

log()  { echo "$@" | tee -a "$LOG"; }
raw()  { echo "$@" >> "$LOG"; }
line() { log "----------------------------------------------------------"; }

FALHAS=()
PENDENTES=()

# baixa <rotulo> <url> <destino>
baixa() {
  local rotulo="$1" url="$2" destino="$3"
  if [ -s "$destino" ]; then
    log "    [JA EXISTE] $rotulo  ($(du -h "$destino" | cut -f1))"
    return 0
  fi
  log "    Baixando $rotulo ..."
  if curl -fL --retry 3 --progress-bar -o "$destino.parcial" "$url" 2>>"$LOG"; then
    mv "$destino.parcial" "$destino"
    log "    [OK] $rotulo  ($(du -h "$destino" | cut -f1))"
    return 0
  else
    rm -f "$destino.parcial"
    log "    [FALHOU] $rotulo"
    FALHAS+=("$rotulo")
    return 1
  fi
}

log "=========================================================="
log " Datasets da disciplina"
log " Inicio: $(date '+%d/%m/%Y %H:%M:%S')"
log "=========================================================="

# ================================================== 1. Bank Marketing
line
log "1 de 5 — Bank Marketing (UCI) — blocos B1 a B4"
log "    Campanhas de telemarketing de um banco portugues."

if [ -s "$D1/bank-additional-full.csv" ]; then
  log "    [JA EXISTE] bank-additional-full.csv"
else
  TMP="$D1/_bank.zip"
  if baixa "arquivo compactado do UCI" \
      "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip" "$TMP"; then
    TMPD="$D1/_bank_tmp"
    rm -rf "$TMPD"; mkdir -p "$TMPD"
    unzip -o -q "$TMP" -d "$TMPD" 2>>"$LOG"
    # o pacote do UCI traz zips aninhados
    find "$TMPD" -name "*.zip" -exec unzip -o -q {} -d "$TMPD" \; 2>>"$LOG"
    find "$TMPD" -name "bank-additional-full.csv" -exec cp {} "$D1/" \; 2>>"$LOG"
    find "$TMPD" -name "bank-additional.csv" -exec cp {} "$D1/" \; 2>>"$LOG"
    rm -rf "$TMPD" "$TMP"
    if [ -s "$D1/bank-additional-full.csv" ]; then
      log "    [OK] bank-additional-full.csv extraido"
    else
      log "    [FALHOU] nao encontrei bank-additional-full.csv dentro do pacote"
      FALHAS+=("Bank Marketing — extracao")
    fi
  fi
fi

# =========================================================== 2. Telco
line
log "2 de 5 — Telco Customer Churn — blocos B5 e B6"
log "    Evasao de clientes de telecom. Fonte: repositorio publico da IBM."

baixa "telco-customer-churn.csv" \
  "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv" \
  "$D1/telco-customer-churn.csv"

# ==================================================== 3. B2W-Reviews01
line
log "3 de 5 — B2W-Reviews01 — blocos B11 a B14"
log "    Avaliacoes de produtos em portugues, com nota de 1 a 5 (~47 MB)."

# todo o NLP mora no FDS 3: o arquivo vai direto para la, sem copia no FDS 2
baixa "b2w-reviews01.csv" \
  "https://raw.githubusercontent.com/americanas-tech/b2w-reviews01/main/B2W-Reviews01.csv" \
  "$D3/b2w-reviews01.csv"

# ====================================================== 4. MovieLens
line
log "4 de 5 — MovieLens 100k — blocos B15 e B16"
log "    100 mil notas de 943 usuarios sobre 1.682 filmes."

if [ -s "$D3/ml-100k/u.data" ]; then
  log "    [JA EXISTE] ml-100k/u.data"
else
  TMP="$D3/_ml100k.zip"
  if baixa "ml-100k.zip" \
      "https://files.grouplens.org/datasets/movielens/ml-100k.zip" "$TMP"; then
    unzip -o -q "$TMP" -d "$D3" 2>>"$LOG"
    rm -f "$TMP"
    if [ -s "$D3/ml-100k/u.data" ]; then
      log "    [OK] ml-100k extraido"
    else
      log "    [FALHOU] extracao do MovieLens"
      FALHAS+=("MovieLens — extracao")
    fi
  fi
fi

# ========================================================== 5. Olist
line
log "5 de 5 — Olist, e-commerce brasileiro — blocos B7 a B10, B12 e B15"
log "    Unico que exige autenticacao: esta hospedado no Kaggle."

OLIST="$D2/olist"

if [ -s "$OLIST/olist_orders_dataset.csv" ]; then
  log "    [JA EXISTE] olist_orders_dataset.csv"
else
  mkdir -p "$OLIST"
  BAIXOU=0

  # --- caminho A: download manual, em qualquer nome ou formato ---
  log "    Procurando um download manual (zip ou pasta ja extraida)..."
  BUSCA=("$HOME/Downloads" "$DISC" "$HOME/Desktop")

  # A1 — CSVs ja extraidos (o Safari descompacta sozinho por padrao)
  ACHADO=$(find "${BUSCA[@]}" -maxdepth 4 -name "olist_orders_dataset.csv" \
             -not -path "$OLIST/*" 2>/dev/null | head -1)
  if [ -n "$ACHADO" ]; then
    ORIGEM="$(dirname "$ACHADO")"
    log "    Encontrei os arquivos ja extraidos em:"
    log "      $ORIGEM"
    if cp "$ORIGEM"/*.csv "$OLIST"/ 2>>"$LOG"; then
      log "    [OK] Olist copiado"
      BAIXOU=1
    fi
  fi

  # A2 — qualquer arquivo .zip que contenha o dataset, com qualquer nome
  if [ "$BAIXOU" -eq 0 ]; then
    while IFS= read -r Z; do
      [ -s "$Z" ] || continue
      if unzip -l "$Z" 2>/dev/null | grep -q "olist_orders_dataset.csv"; then
        log "    Encontrei o arquivo compactado em:"
        log "      $Z"
        if unzip -o -q "$Z" -d "$OLIST" 2>>"$LOG"; then
          log "    [OK] Olist extraido"
          BAIXOU=1
          break
        fi
      fi
    done < <(find "${BUSCA[@]}" -maxdepth 3 -iname "*.zip" 2>/dev/null)
  fi

  # A3 — se o zip trouxe os CSVs dentro de uma subpasta, sobe para a raiz
  if [ ! -s "$OLIST/olist_orders_dataset.csv" ]; then
    SUB=$(find "$OLIST" -maxdepth 3 -name "olist_orders_dataset.csv" 2>/dev/null | head -1)
    if [ -n "$SUB" ]; then
      log "    Arquivos vieram dentro de uma subpasta — reorganizando"
      mv "$(dirname "$SUB")"/*.csv "$OLIST"/ 2>>"$LOG"
      [ -s "$OLIST/olist_orders_dataset.csv" ] && BAIXOU=1
    fi
  fi

  # --- caminho B: API do Kaggle ---
  if [ "$BAIXOU" -eq 0 ]; then
    if [ -f "$HOME/.kaggle/kaggle.json" ] || [ -n "$KAGGLE_USERNAME" ]; then
      log "    Credencial do Kaggle encontrada. Baixando pela API ..."
      chmod 600 "$HOME/.kaggle/kaggle.json" 2>/dev/null
      OLIST_DEST="$OLIST" "$VENV/bin/python" - <<'PY' >>"$LOG" 2>&1
import shutil, os, pathlib
import kagglehub
caminho = kagglehub.dataset_download("olistbr/brazilian-ecommerce")
alvo = os.environ["OLIST_DEST"]
n = 0
for p in pathlib.Path(caminho).rglob("*.csv"):
    shutil.copy2(p, alvo); n += 1
print(f"{n} arquivos CSV copiados de {caminho}")
PY
      if [ -s "$OLIST/olist_orders_dataset.csv" ]; then
        log "    [OK] Olist baixado pela API do Kaggle"
        BAIXOU=1
      fi
    fi
  fi

  if [ "$BAIXOU" -eq 0 ]; then
    log ""
    log "    [PENDENTE] Olist nao foi baixado — falta a credencial do Kaggle."
    log ""
    log "    Escolha um dos dois caminhos e rode este script de novo:"
    log ""
    log "    CAMINHO 1 — baixar pelo navegador (mais simples, uma vez so)"
    log "      1. Acesse kaggle.com e crie uma conta gratuita"
    log "      2. Abra:"
    log "         https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce"
    log "      3. Clique em Download (cerca de 45 MB)"
    log "      4. Deixe o arquivo .zip na pasta Downloads, sem descompactar"
    log "      5. Rode este script novamente — ele acha o arquivo sozinho"
    log ""
    log "    CAMINHO 2 — credencial de API (util se voce for usar mais dados)"
    log "      1. Acesse kaggle.com > foto do perfil > Settings"
    log "      2. Secao API > Create New Token > baixa kaggle.json"
    log "      3. No terminal:"
    log "           mkdir -p ~/.kaggle"
    log "           mv ~/Downloads/kaggle.json ~/.kaggle/"
    log "           chmod 600 ~/.kaggle/kaggle.json"
    log "      4. Rode este script novamente"
    log ""
    PENDENTES+=("Olist — falta credencial do Kaggle")
  fi
fi

# ====================================================== CONFERENCIA
line
log ""
log "CONFERENCIA — abrindo cada arquivo e checando o conteudo"
log ""

if [ -x "$VENV/bin/python" ]; then
  "$VENV/bin/python" "$SCRIPT_DIR/conferir_dados.py" 2>&1 | tee -a "$LOG"
else
  log "    [FALHOU] ambiente Python nao encontrado em $VENV"
  FALHAS+=("ambiente Python")
fi

# ======================================================= FECHAMENTO
line
log ""
log "=========================================================="
log " RESUMO DO DOWNLOAD"
log "=========================================================="
log ""
if [ ${#FALHAS[@]} -eq 0 ]; then
  log "  Falhas de download: nenhuma"
else
  log "  FALHAS (${#FALHAS[@]}):"
  for f in "${FALHAS[@]}"; do log "    - $f"; done
fi
if [ ${#PENDENTES[@]} -gt 0 ]; then
  log ""
  log "  PENDENTES (${#PENDENTES[@]}):"
  for p in "${PENDENTES[@]}"; do log "    - $p"; done
fi
log ""
log " Fim: $(date '+%d/%m/%Y %H:%M:%S')"
log "=========================================================="
