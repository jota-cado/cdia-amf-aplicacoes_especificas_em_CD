"""
Conferencia dos datasets da disciplina
Aplicacoes Especificas em Ciencia de Dados — AMF

Nao verifica so se o arquivo existe: abre cada um e confere se ele tem
o conteudo que o PLANO DE AULA pressupoe. Se o plano diz que a taxa de
adesao e de 11%, que `duration` e uma armadilha de vazamento e que ha um
pico de Black Friday em novembro de 2017, isso precisa ser verdade no
arquivo que esta no disco — senao a aula quebra ao vivo.

Uso:
    ~/.venvs/cdia-amf/bin/python setup/conferir_dados.py
"""

import sys
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")
pd.set_option("display.width", 100)

AQUI = Path(__file__).resolve().parent
DISC = AQUI.parent
D1 = DISC / "fds1_modelos_preditivos" / "dados"
D2 = DISC / "fds2_series_temporais" / "dados"
D3 = DISC / "fds3_nlp_embeddings_recomendacao" / "dados"
RELATORIO = AQUI / "relatorio_dados.txt"

linhas = []
prontos, faltando, alertas = [], [], []


def diz(t=""):
    print(t)
    linhas.append(t)


def bloco(t):
    diz("")
    diz("-" * 62)
    diz(t)
    diz("-" * 62)


def confere(rotulo, caminho, funcao):
    if not Path(caminho).exists():
        diz(f"  [FALTA] {rotulo}")
        diz(f"          esperado em: {Path(caminho).relative_to(DISC)}")
        faltando.append(rotulo)
        return
    try:
        funcao()
        prontos.append(rotulo)
    except Exception as e:
        msg = str(e).strip().splitlines()[0][:120]
        diz(f"  [ERRO] {rotulo} — {msg}")
        faltando.append(rotulo)


def nota(t):
    diz(f"         ! {t}")
    alertas.append(t)


diz("=" * 62)
diz(" CONFERENCIA DOS DATASETS")
diz("=" * 62)

# =====================================================================
bloco("FDS 1 — blocos B1 a B6")


def _bank():
    p = D1 / "bank-additional-full.csv"
    df = pd.read_csv(p, sep=";")
    diz(f"  [OK] Bank Marketing — {len(df):,} linhas x {df.shape[1]} colunas"
        .replace(",", "."))
    prev = (df["y"] == "yes").mean()
    diz(f"       taxa de adesao: {prev:.1%}")
    if not 0.09 <= prev <= 0.13:
        nota(f"taxa de adesao ({prev:.1%}) fora do esperado (~11%)")

    if "duration" in df.columns:
        diz("       'duration' presente — a armadilha de vazamento do B2 existe")
    else:
        nota("'duration' NAO esta no arquivo — o exercicio do B2 precisa de outro plano")

    if "pdays" in df.columns:
        n999 = int((df["pdays"] == 999).sum())
        diz(f"       pdays == 999: {n999:,} linhas ({n999/len(df):.0%}) — a armadilha do B1"
            .replace(",", "."))

    if "poutcome" in df.columns:
        n = int((df["poutcome"] == "success").sum())
        diz(f"       poutcome == 'success': {n:,} — baseline de regra de negocio do B2"
            .replace(",", "."))

    falt = int(df.isna().sum().sum())
    diz(f"       valores faltantes: {falt}")


def _telco():
    p = D1 / "telco-customer-churn.csv"
    df = pd.read_csv(p)
    diz(f"  [OK] Telco Churn — {len(df):,} linhas x {df.shape[1]} colunas"
        .replace(",", "."))
    if "Churn" in df.columns:
        prev = (df["Churn"] == "Yes").mean()
        diz(f"       taxa de evasao: {prev:.1%}")
        if not 0.23 <= prev <= 0.30:
            nota(f"taxa de evasao ({prev:.1%}) fora do esperado (~26,5%)")

    if "TotalCharges" in df.columns:
        tipo = df["TotalCharges"].dtype
        if tipo == object:
            brancos = int(df["TotalCharges"].astype(str).str.strip().eq("").sum())
            diz(f"       TotalCharges veio como TEXTO, com {brancos} valores em branco")
            diz("       -> a pegadinha do B5 esta la, intacta")
        else:
            nota("TotalCharges veio numerica — a pegadinha do B5 nao vai acontecer")


confere("Bank Marketing", D1 / "bank-additional-full.csv", _bank)
confere("Telco Churn", D1 / "telco-customer-churn.csv", _telco)

# =====================================================================
bloco("FDS 2 — blocos B7 a B10")


def _olist():
    p = D2 / "olist" / "olist_orders_dataset.csv"
    df = pd.read_csv(p, parse_dates=["order_purchase_timestamp"])
    diz(f"  [OK] Olist pedidos — {len(df):,} linhas x {df.shape[1]} colunas"
        .replace(",", "."))

    ini = df["order_purchase_timestamp"].min()
    fim = df["order_purchase_timestamp"].max()
    diz(f"       periodo: {ini:%d/%m/%Y} a {fim:%d/%m/%Y}")

    if "order_status" in df.columns:
        st = df["order_status"].value_counts()
        resumo = ", ".join(f"{k}: {v:,}".replace(",", ".") for k, v in st.head(4).items())
        diz(f"       status ({len(st)} tipos): {resumo}")
        diz("       -> a decisao de quais status manter e a do B7")

    serie = df.set_index("order_purchase_timestamp").resample("D").size()
    dias = len(serie)
    vazios = int((serie == 0).sum())
    diz(f"       serie diaria: {dias} dias, {vazios} sem nenhum pedido")

    top = serie.sort_values(ascending=False).head(3)
    diz("       tres maiores dias:")
    for data, qtd in top.items():
        diz(f"         {data:%d/%m/%Y} ({data.strftime('%A')}): {qtd:,} pedidos"
            .replace(",", "."))

    pico = serie.idxmax()
    if pico.month == 11 and pico.year == 2017:
        diz("       -> o pico e a Black Friday de novembro de 2017, como o plano previa")
    else:
        nota(f"o maior dia e {pico:%d/%m/%Y}, e nao a Black Friday de 2017 — "
             "conferir o bloco B7")

    outros = sorted(x.name for x in (D2 / "olist").glob("*.csv"))
    diz(f"       outros arquivos na pasta: {len(outros)}")


def _b2w():
    p = D3 / "b2w-reviews01.csv"
    df = pd.read_csv(p)
    diz(f"  [OK] B2W-Reviews01 — {len(df):,} linhas x {df.shape[1]} colunas"
        .replace(",", "."))

    col_nota = next((c for c in df.columns
                     if c.lower() in ("overall_rating", "rating", "nota")), None)
    col_texto = next((c for c in df.columns
                      if c.lower() in ("review_text", "text", "texto")), None)

    if col_nota:
        vc = df[col_nota].value_counts().sort_index()
        dist = ", ".join(f"{int(k)}: {v/len(df):.0%}" for k, v in vc.items()
                         if pd.notna(k))
        diz(f"       coluna de nota: '{col_nota}' — distribuicao {dist}")
        neg = df[col_nota].isin([1, 2]).sum()
        pos = df[col_nota].isin([4, 5]).sum()
        tres = df[col_nota].eq(3).sum()
        diz(f"       rotulo do B11: {neg:,} negativas, {pos:,} positivas, "
            f"{tres:,} descartadas (nota 3)".replace(",", "."))
    else:
        nota("nao identifiquei a coluna de nota — conferir nomes das colunas")

    if col_texto:
        vazios = int(df[col_texto].isna().sum())
        comp = df[col_texto].dropna().astype(str).str.len()
        diz(f"       coluna de texto: '{col_texto}' — {vazios:,} vazios, "
            f"comprimento mediano {comp.median():.0f} caracteres".replace(",", "."))
    else:
        nota("nao identifiquei a coluna de texto livre")

    diz(f"       colunas: {', '.join(df.columns[:8])}"
        + (" ..." if len(df.columns) > 8 else ""))


confere("Olist", D2 / "olist" / "olist_orders_dataset.csv", _olist)

# =====================================================================
bloco("FDS 3 — blocos B11 a B16")


def _movielens():
    notas = pd.read_csv(D3 / "ml-100k" / "u.data", sep="\t",
                        names=["usuario", "item", "nota", "timestamp"])
    diz(f"  [OK] MovieLens 100k — {len(notas):,} notas".replace(",", "."))
    diz(f"       {notas['usuario'].nunique()} usuarios, "
        f"{notas['item'].nunique()} filmes")
    dens = len(notas) / (notas["usuario"].nunique() * notas["item"].nunique())
    diz(f"       densidade da matriz: {dens:.1%} — o resto e desconhecido")

    if len(notas) != 100000:
        nota(f"esperava 100.000 notas, encontrei {len(notas):,}".replace(",", "."))

    filmes = pd.read_csv(D3 / "ml-100k" / "u.item", sep="|", encoding="latin-1",
                         header=None, usecols=[0, 1], names=["item", "titulo"])
    exemplos = ", ".join(filmes["titulo"].head(3))
    diz(f"       titulos legiveis: {exemplos}")
    diz("       -> a turma reconhece os itens, requisito do B15")

    por_usuario = notas.groupby("usuario").size()
    diz(f"       notas por usuario: minimo {por_usuario.min()}, "
        f"mediana {por_usuario.median():.0f}, maximo {por_usuario.max()}")


confere("B2W-Reviews01", D3 / "b2w-reviews01.csv", _b2w)
confere("MovieLens 100k", D3 / "ml-100k" / "u.data", _movielens)

# =====================================================================
bloco("RESULTADO")

diz("")
diz(f"  Verificacoes: {len(prontos)} de {len(prontos) + len(faltando)} prontas")
if prontos:
    for r in prontos:
        diz(f"    OK    {r}")
if faltando:
    diz("")
    for r in faltando:
        diz(f"    FALTA {r}")
if alertas:
    diz("")
    diz("  Divergencias em relacao ao plano de aula:")
    for a in alertas:
        diz(f"    - {a}")

diz("")
if not faltando and not alertas:
    diz("  >>> TODOS OS DATASETS PRONTOS E CONFERIDOS <<<")
elif not faltando:
    diz("  >>> DATASETS PRESENTES, COM AS DIVERGENCIAS ACIMA <<<")
else:
    diz("  >>> FALTAM DATASETS — ver acima <<<")
diz("")
diz("=" * 62)

RELATORIO.write_text("\n".join(linhas) + "\n", encoding="utf-8")
print(f"\nRelatorio gravado em: {RELATORIO}")
sys.exit(0)
