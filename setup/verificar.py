"""
Verificacao do ambiente da disciplina
Aplicacoes Especificas em Ciencia de Dados — AMF

Nao so importa as bibliotecas: executa de verdade uma versao minuscula
de cada coisa que vai acontecer em sala. Importar funciona em muitos
casos em que USAR falha, e a hora de descobrir isso e agora.

Uso:
    ~/.venvs/cdia-amf/bin/python setup/verificar.py
"""

import io
import sys
import time
import warnings
import subprocess
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr

warnings.filterwarnings("ignore")

AQUI = Path(__file__).resolve().parent
RELATORIO = AQUI / "relatorio_verificacao.txt"

linhas = []
ok_count = 0
falhas = []


def diz(texto=""):
    print(texto)
    linhas.append(texto)


def titulo(texto):
    diz("")
    diz("-" * 62)
    diz(texto)
    diz("-" * 62)


def checa(rotulo, funcao, critico=True):
    """Roda `funcao`, silenciando a saida dela, e reporta o resultado."""
    global ok_count
    t0 = time.time()
    buf = io.StringIO()
    try:
        with redirect_stdout(buf), redirect_stderr(buf):
            detalhe = funcao()
        dt = time.time() - t0
        marca = "OK  "
        ok_count += 1
        extra = f" — {detalhe}" if detalhe else ""
        tempo = f"  ({dt:.1f}s)" if dt > 1.0 else ""
        diz(f"  [{marca}] {rotulo}{extra}{tempo}")
        return True
    except Exception as e:
        msg = str(e).strip().splitlines()[0][:110] if str(e).strip() else type(e).__name__
        diz(f"  [{'FALHA' if critico else 'AVISO'}] {rotulo} — {msg}")
        falhas.append((rotulo, msg, critico))
        return False


# =====================================================================
diz("=" * 62)
diz(" VERIFICACAO DO AMBIENTE DA DISCIPLINA")
diz("=" * 62)
diz(f" Python     : {sys.version.split()[0]}")
diz(f" Executavel : {sys.executable}")
diz(f" Data       : {time.strftime('%d/%m/%Y %H:%M:%S')}")

# =====================================================================
titulo("BASE — o que sustenta todos os quatro temas")


def _pandas():
    import pandas as pd
    df = pd.DataFrame({"a": [1, 2, 3, None], "b": list("xyzw")})
    assert df["a"].isna().sum() == 1
    return f"pandas {pd.__version__}"


def _numpy():
    import numpy as np
    assert abs(float(np.mean(np.arange(10))) - 4.5) < 1e-9
    return f"numpy {np.__version__}"


def _sklearn():
    import sklearn
    from sklearn.datasets import make_classification
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.model_selection import cross_val_score
    X, y = make_classification(n_samples=400, n_features=8, weights=[0.9], random_state=0)
    s = cross_val_score(HistGradientBoostingClassifier(max_iter=30),
                        X, y, cv=3, scoring="roc_auc")
    return f"scikit-learn {sklearn.__version__} — AUC de teste {s.mean():.2f}"


def _matplotlib():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(4, 2))
    ax.plot([1, 2, 3], [2, 1, 3])
    destino = AQUI / "teste_grafico.png"
    fig.savefig(destino, dpi=80)
    plt.close(fig)
    assert destino.exists() and destino.stat().st_size > 1000
    return f"matplotlib {matplotlib.__version__} — grafico gravado"


def _seaborn():
    import seaborn as sns
    return f"seaborn {sns.__version__}"


def _jupyter():
    import ipykernel
    return f"ipykernel {ipykernel.__version__}"


checa("pandas — leitura e valores faltantes", _pandas)
checa("numpy — calculo numerico", _numpy)
checa("scikit-learn — treina e valida um modelo", _sklearn)
checa("matplotlib — gera e grava um grafico", _matplotlib)
checa("seaborn — graficos estatisticos", _seaborn)
checa("jupyter — kernel de notebooks", _jupyter)

# =====================================================================
titulo("TEMA 1 — modelos preditivos para decisao (B1 a B6)")


def _shap():
    import shap
    import numpy as np
    from sklearn.datasets import make_classification
    from sklearn.ensemble import RandomForestClassifier
    X, y = make_classification(n_samples=250, n_features=6, random_state=0)
    m = RandomForestClassifier(n_estimators=25, random_state=0).fit(X, y)
    vals = shap.TreeExplainer(m).shap_values(X[:40])
    arr = np.array(vals)
    return f"shap {shap.__version__} — explicou 40 casos, formato {arr.shape}"


def _streamlit():
    import streamlit
    r = subprocess.run([sys.executable, "-m", "streamlit", "--version"],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[:100]
    return f"streamlit {streamlit.__version__} — comando funciona"


def _joblib():
    import joblib
    from sklearn.linear_model import LogisticRegression
    from sklearn.datasets import make_classification
    X, y = make_classification(n_samples=100, n_features=4, random_state=0)
    caminho = AQUI / "teste_modelo.joblib"
    joblib.dump(LogisticRegression().fit(X, y), caminho)
    m = joblib.load(caminho)
    caminho.unlink()
    assert m.predict(X[:3]).shape == (3,)
    return "joblib — salva e recarrega modelo (essencial para o app)"


checa("shap — interpretabilidade do bloco B4", _shap)
checa("streamlit — o app dos blocos B6, B10 e B16", _streamlit)
checa("joblib — treino separado do app", _joblib)

# =====================================================================
titulo("TEMA 2 — series temporais (B7 a B10)")


def _statsmodels():
    import statsmodels
    import numpy as np
    import pandas as pd
    from statsmodels.tsa.seasonal import seasonal_decompose
    idx = pd.date_range("2024-01-01", periods=120, freq="D")
    s = pd.Series(np.arange(120) * 0.4
                  + 8 * np.sin(np.arange(120) * 2 * np.pi / 7)
                  + np.random.RandomState(0).normal(0, 1, 120), index=idx)
    d = seasonal_decompose(s, model="additive", period=7)
    assert d.seasonal is not None
    return f"statsmodels {statsmodels.__version__} — decomposicao semanal"


def _statsforecast():
    import numpy as np
    import pandas as pd
    from statsforecast import StatsForecast
    from statsforecast.models import AutoARIMA, SeasonalNaive
    idx = pd.date_range("2024-01-01", periods=90, freq="D")
    df = pd.DataFrame({
        "unique_id": "serie1",
        "ds": idx,
        "y": np.arange(90) * 0.3 + 6 * np.sin(np.arange(90) * 2 * np.pi / 7) + 40,
    })
    sf = StatsForecast(models=[AutoARIMA(season_length=7), SeasonalNaive(season_length=7)],
                       freq="D", n_jobs=1)
    prev = sf.forecast(df=df, h=14)
    assert len(prev) == 14
    return "statsforecast — AutoARIMA e ingenuo sazonal previram 14 dias"


def _prophet():
    import numpy as np
    import pandas as pd
    from prophet import Prophet
    idx = pd.date_range("2024-01-01", periods=120, freq="D")
    df = pd.DataFrame({"ds": idx,
                       "y": np.arange(120) * 0.3
                            + 6 * np.sin(np.arange(120) * 2 * np.pi / 7) + 40})
    m = Prophet(weekly_seasonality=True, yearly_seasonality=False,
                daily_seasonality=False)
    m.fit(df)
    f = m.predict(m.make_future_dataframe(periods=14))
    assert {"yhat", "yhat_lower", "yhat_upper"} <= set(f.columns)
    return "prophet — ajustou e previu com intervalo de incerteza"


checa("statsmodels — decomposicao do bloco B7", _statsmodels)
checa("statsforecast — ARIMA automatico do bloco B9", _statsforecast)
checa("prophet — alternativa do bloco B9", _prophet, critico=False)

# =====================================================================
titulo("TEMA 3 — NLP e embeddings (B11 a B14)")


def _sklearn_texto():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    textos = ["produto excelente chegou rapido", "nao gostei veio quebrado",
              "otimo custo beneficio recomendo", "pessimo atendimento nao resolveram",
              "entrega no prazo muito bom", "produto ruim nao funciona"]
    y = [1, 0, 1, 0, 1, 0]
    v = TfidfVectorizer(ngram_range=(1, 2))
    X = v.fit_transform(textos)
    LogisticRegression().fit(X, y)
    return f"TF-IDF — vocabulario de {len(v.vocabulary_)} termos, modelo treinado"


def _nltk():
    from nltk.corpus import stopwords
    sw = stopwords.words("portuguese")
    assert len(sw) > 50
    tem_nao = "não" in sw
    aviso = " (contem 'nao' — lembre de remove-la da lista no B11)" if tem_nao else ""
    return f"nltk — {len(sw)} stopwords em portugues{aviso}"


def _embeddings():
    from sentence_transformers import SentenceTransformer
    import numpy as np
    m = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    v = m.encode(["o produto veio quebrado",
                  "chegou danificado na entrega",
                  "adorei, recomendo muito"])
    def cos(a, b):
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    sim_par = cos(v[0], v[1])
    sim_dif = cos(v[0], v[2])
    assert v.shape[1] > 100
    assert sim_par > sim_dif, "similaridade semantica nao se comportou como esperado"
    return (f"dimensao {v.shape[1]} — 'veio quebrado' x 'chegou danificado' = "
            f"{sim_par:.2f}; x 'adorei' = {sim_dif:.2f}")


checa("TF-IDF e classificacao de texto (B11 e B12)", _sklearn_texto)
checa("nltk — stopwords em portugues", _nltk)
checa("sentence-transformers — busca semantica do B13", _embeddings, critico=False)

# =====================================================================
titulo("APOIO — download de datasets")


def _kagglehub():
    import kagglehub
    return f"kagglehub {kagglehub.__version__} — pronto (falta so autenticar)"


checa("kagglehub — baixar Olist e Telco", _kagglehub, critico=False)

# =====================================================================
titulo("RESULTADO")

criticas = [f for f in falhas if f[2]]
avisos = [f for f in falhas if not f[2]]

diz("")
diz(f"  Verificacoes bem-sucedidas : {ok_count}")
diz(f"  Falhas criticas            : {len(criticas)}")
diz(f"  Avisos                     : {len(avisos)}")
diz("")

if criticas:
    diz("  FALHAS CRITICAS — precisam ser resolvidas antes da aula:")
    for r, m, _ in criticas:
        diz(f"    - {r}")
        diz(f"      {m}")
    diz("")

if avisos:
    diz("  AVISOS — a disciplina funciona sem isso, com adaptacao:")
    for r, m, _ in avisos:
        diz(f"    - {r}")
        diz(f"      {m}")
    diz("")

if not criticas:
    diz("  >>> AMBIENTE PRONTO PARA A DISCIPLINA <<<")
    if avisos:
        diz("      (com as ressalvas acima)")
else:
    diz("  >>> AMBIENTE INCOMPLETO — ver falhas acima <<<")

diz("")
diz("=" * 62)

RELATORIO.write_text("\n".join(linhas) + "\n", encoding="utf-8")
print(f"\nRelatorio gravado em: {RELATORIO}")

sys.exit(1 if criticas else 0)
