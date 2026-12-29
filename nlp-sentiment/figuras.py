"""Gera as figuras do artigo, em português e em inglês, a partir de dados/ (na vitrine)
ou de experiments/results/ (no repositório do projeto).

Uso: python figuras.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

AQUI = Path(__file__).resolve().parent
VITRINE = (AQUI / "dados").exists()
DADOS = AQUI / ("dados" if VITRINE else "results")
SAIDA = AQUI / "figuras" if VITRINE else AQUI.parent / "assets" / "figuras"
AZUL, VERMELHO, CINZA, PRETO = "#257de0", "#dc3c3d", "#9c9c9c", "#191919"
ROXO_, LARANJA, VERDE = "#6a4ce2", "#f47230", "#00a37a"
CONJUNTOS = {
    "treino": (CINZA, "o"),
    "teste": (ROXO_, "s"),
    "validacao": (PRETO, "D"),
    "externa": (LARANJA, "^"),
}
CLASSES = ((VERMELHO, "o"), (CINZA, "s"), (VERDE, "^"))  # negativo, neutro, positivo
MODELOS = {
    "FinBERT": "FinBERT",
    "BERT": "BERT",
    "LinearSVC": "TF-IDF + SVM",
    "LogisticRegression": "TF-IDF + LogReg",
    "MultinomialNB": "TF-IDF + NB",
    "Word2VecRandomForest": "Word2Vec + RF",
    "Word2VecXGBoost": "Word2Vec + XGB",
    "MostCommonClass": None,
}
TRES = {"FinBERT": (AZUL, "o"), "BERT": (ROXO_, "s"), "LinearSVC": (LARANJA, "^")}
IDIOMA = "pt"
plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "font.size": 11,
        "text.color": PRETO,
        "axes.labelcolor": PRETO,
        "xtick.color": "#444444",
        "ytick.color": "#444444",
        "axes.edgecolor": "#c2c2c2",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "axes.titlesize": 11,
        "grid.color": "#e7e7e7",
        "grid.linewidth": 0.8,
        "legend.frameon": False,
    }
)


def t(pt, en):
    return pt if IDIOMA == "pt" else en


def num(x, casas=1):
    s = f"{x:,.{casas}f}".replace("-", "\u2212")
    return s if IDIOMA == "en" else s.replace(",", "_").replace(".", ",").replace("_", ".")


def eixo(ax, casas, qual="y"):
    getattr(ax, f"{qual}axis").set_major_formatter(lambda v, _: num(v, casas))


def ler(nome):
    return pd.read_csv(DADOS / f"{nome}.csv")


def ponto(ax, x, valores, cor, marca, rotulo=None, horizontal=False):
    """Média, com barra de desvio-padrão, e os treinamentos em pontos claros."""
    media, dp = np.mean(valores), np.std(valores, ddof=1)
    xs = np.full(len(valores), x)
    a, b = (valores, xs) if horizontal else (xs, valores)
    ax.scatter(a, b, s=13, color=cor, alpha=0.35, lw=0, zorder=2)
    a, b = (media, x) if horizontal else (x, media)
    barra = {"xerr" if horizontal else "yerr": dp}
    ax.errorbar(
        a, b, **barra, color=cor, marker=marca, ms=7.5, lw=1.8, capsize=4, label=rotulo, zorder=3
    )


def caixa(ax, x, y, w, h, titulo, corpo="", ec="#666666", fc="#f7f7f7", passo=4.2):
    ax.add_patch(
        FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=1.4)
    )
    ax.text(x + w / 2, y + h - 2, titulo, ha="center", va="top", weight="bold", fontsize=11)
    ax.text(
        x + w / 2, y + h - 2 - passo, corpo, ha="center", va="top", fontsize=9.4, linespacing=1.4
    )


def seta(ax, a, b):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.4))


ROXO, NEGRO = dict(ec=ROXO_, fc="#f4f1fd"), dict(ec=PRETO, fc="#eeeeee")


def conjunto(nome):
    return {
        "treino": t("Treino", "Training"),
        "teste": t("Teste", "Test"),
        "validacao": t("Validação", "Validation"),
        "externa": t("Validação externa", "External validation"),
    }[nome]


def classe(i):
    return (
        t("Negativo", "Negative"),
        t("Neutro", "Neutral"),
        t("Positivo", "Positive"),
    )[i]


def modelo(nome):
    return MODELOS[nome] or t("Sempre neutro", "Always neutral")


def folds():
    return pd.concat([ler(f"cv_{nivel}") for nivel in ("finbert", "bert", "classical", "word2vec")])


def finais():
    return pd.concat(
        [ler(f"test_{nivel}") for nivel in ("finbert", "bert", "classical", "word2vec")]
    )


def legenda(fig, alvo, **opcoes):
    """Legenda unica, abaixo dos paineis."""
    marcas, rotulos = alvo.get_legend_handles_labels()
    opcoes = {"ncol": len(rotulos), "bbox_to_anchor": (0.5, -0.05)} | opcoes
    fig.legend(marcas, rotulos, loc="lower center", **opcoes)


def fig_fluxo():
    fig, ax = plt.subplots(figsize=(10.5, 8.2))
    ax.set(xlim=(0, 100), ylim=(0, 100))
    ax.axis("off")
    ax.set_title(t("Fluxo da análise", "Analysis flow"), weight="bold", pad=8)
    caixa(
        ax,
        18,
        88,
        64,
        11,
        t("Financial PhraseBank: 3.453 frases", "Financial PhraseBank: 3,453 sentences"),
        t("Negativas, neutras ou positivas", "Negative, neutral or positive"),
    )
    caixa(
        ax,
        2,
        63,
        62,
        17,
        t("Treino/teste: 2.762 frases (80%)", "Training/test: 2,762 sentences (80%)"),
        t(
            "5 folds estratificados, iguais para todos os modelos\n"
            "Estudo das frases e das técnicas de preparo\nO teste escolhe o modelo final",
            "5 stratified folds, the same for all models\n"
            "Study of the sentences and preparation techniques\nThe test chooses the final model",
        ),
        **ROXO,
    )
    caixa(
        ax,
        71,
        63,
        27,
        17,
        t("Validação: 691 (20%)", "Validation: 691 (20%)"),
        t("Fora do treino\ne das escolhas", "Out of training\nand of the choices"),
        **NEGRO,
    )
    for x, titulo, corpo in (
        (
            2,
            "TF-IDF",
            t("Contagem\nde termos", "Term\ncounts"),
        ),
        (
            18,
            "Word2Vec",
            t("Vetores\nde palavras", "Word\nvectors"),
        ),
        (34, "BERT", t("Textos\ngerais", "General\ntexts")),
        (
            50,
            "FinBERT",
            t("Textos\nfinanceiros", "Financial\ntexts"),
        ),
    ):
        caixa(ax, x, 41, 14, 14, titulo, corpo, **ROXO)
        seta(ax, (x + 7, 63), (x + 7, 55))
    for x, titulo, corpo in (
        (
            2,
            t("Q1. Pré-treino", "Q1. Pre-training"),
            t("Redes contra contagem\nde termos", "Networks against\nterm counting"),
        ),
        (
            35,
            t("Q2. Textos financeiros", "Q2. Financial texts"),
            t("FinBERT contra BERT", "FinBERT against BERT"),
        ),
        (
            68,
            t("Q3. Outra fonte", "Q3. Another source"),
            t(
                "Os mesmos 5 treinamentos,\nsem novo ajuste",
                "The same 5 trainings,\nwith no new fit",
            ),
        ),
    ):
        caixa(ax, x, 19, 30, 13, titulo, corpo, **NEGRO)
    caixa(
        ax,
        50,
        2,
        48,
        10,
        t("Twitter Financial News: 11.931 textos", "Twitter Financial News: 11,931 texts"),
        t("Validação externa", "External validation"),
        **NEGRO,
    )
    for a, b in (
        ((40, 88), (33, 80)),
        ((68, 88), (84, 80)),
        ((17, 41), (17, 32)),
        ((57, 41), (52, 32)),
        ((62, 41), (76, 32)),
        ((84, 63), (84, 32)),
        ((83, 12), (83, 19)),
    ):
        seta(ax, a, b)
    return fig


def fig_dados():
    f = ler("frases")
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(13, 4.4))
    bases = {
        "phrasebank": (AZUL, "PhraseBank"),
        "twitter": (LARANJA, "Twitter"),
    }
    for k, (base, (cor, nome)) in enumerate(bases.items()):
        d = f[f["base"] == base]
        parte = 100 * d["label"].value_counts(normalize=True).sort_index()
        barras = a.bar(np.arange(3) + 0.4 * k - 0.2, parte, 0.37, color=cor, label=nome)
        a.bar_label(barras, [num(v) for v in parte], fontsize=9, padding=2)
        b.hist(
            d["words"],
            np.arange(0, 84, 3),
            weights=np.full(len(d), 100 / len(d)),
            histtype="stepfilled",
            color=cor,
            alpha=0.3,
            label=nome,
        )
        b.hist(
            d["words"],
            np.arange(0, 84, 3),
            weights=np.full(len(d), 100 / len(d)),
            histtype="step",
            color=cor,
            lw=1.6,
        )
        b.axvline(d["words"].median(), color=cor, ls="--", lw=1.4)
    a.set(
        xticks=range(3),
        xticklabels=[classe(i) for i in range(3)],
        ylim=(0, 90),
        xlabel=t("Classe", "Class"),
        ylabel=t("Textos da base (%)", "Texts of the dataset (%)"),
        title=t("(a) Classes", "(a) Classes"),
    )
    a.legend(loc="upper left", ncol=2)
    b.set(
        xlabel=t("Palavras por texto", "Words per text"),
        ylabel=t("Textos da base (%)", "Texts of the dataset (%)"),
        title=t("(b) Tamanho (tracejado: mediana)", "(b) Length (dashed: median)"),
    )
    b.legend()
    d = f[(f["base"] == "phrasebank") & (f["set"] == "treino_teste")]
    tab = pd.crosstab(d["label"], d["direction"], normalize="index") * 100
    grupos = {
        "up": (VERDE, t("só alta", "only up")),
        "down": (VERMELHO, t("só queda", "only down")),
        "both": (ROXO_, t("alta e queda", "up and down")),
        "none": ("#d5d5d5", t("nenhuma", "none")),
    }
    base = np.zeros(3)
    for g, (cor, nome) in grupos.items():
        v = tab[g].to_numpy()
        c.bar(range(3), v, 0.62, bottom=base, color=cor, label=nome, edgecolor="white", lw=1.5)
        for i, x in enumerate(v):
            if x > 7:
                c.text(
                    i,
                    base[i] + x / 2,
                    num(x),
                    ha="center",
                    va="center",
                    fontsize=9,
                    color=PRETO if g == "none" else "white",
                )
        base += v
    c.set(
        xticks=range(3),
        xticklabels=[classe(i) for i in range(3)],
        ylim=(0, 100),
        xlabel=t("Classe", "Class"),
        ylabel=t("Frases da classe (%)", "Sentences of the class (%)"),
        title=t("(c) Palavras de alta e de queda", "(c) Up and down words"),
    )
    c.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.17))
    c.grid(axis="x", visible=False)
    a.grid(axis="x", visible=False)
    fig.suptitle(t("Características dos textos", "Characteristics of the texts"), weight="bold")
    return fig


def fig_termos():
    d = ler("termos")
    fig, eixos = plt.subplots(1, 3, figsize=(12.5, 4.6))
    for i, ax in enumerate(eixos):
        x = d[d["label"] == i].sort_values("z")
        ax.barh(x["term"], x["z"], color=CLASSES[i][0], height=0.68)
        ax.set(
            title=f"({'abc'[i]}) {classe(i)}",
            xlabel=t("Associação à classe (escore z)", "Association with the class (z-score)"),
        )
        ax.grid(axis="y", visible=False)
    eixos[0].set_ylabel(t("Termo (texto original)", "Term (original text)"))
    fig.suptitle(
        t(
            "Termos que mais distinguem cada classe nas 2.762 frases de treino/teste",
            "Terms that best distinguish each class in the 2,762 training/test sentences",
        ),
        weight="bold",
    )
    return fig


def fig_tecnicas():
    d, k = ler("tecnicas"), ler("curva")
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 4.8))
    nomes = list(MODELOS)[2:7][::-1]
    formas = (
        (1, 0, CINZA, "o", t("Preparo completo", "Full preparation")),
        (1, 1, PRETO, "D", t("Preparo e pesos", "Preparation and weights")),
        (0, 0, AZUL, "s", t("Texto original", "Original text")),
        (0, 1, LARANJA, "^", t("Original e pesos", "Original and weights")),
    )
    for i, nome in enumerate(nomes):
        for j, (prep, pesos, cor, marca, rot) in enumerate(formas):
            v = d[(d["model"] == nome) & (d["prepared"] == prep) & (d["weights"] == pesos)]
            ponto(
                a,
                i + 0.27 - 0.18 * j,
                100 * v["accuracy"],
                cor,
                marca,
                rot if i == 0 else None,
                True,
            )
    for y in np.arange(0.5, len(nomes) - 1):
        a.axhline(y, color="#e7e7e7", lw=0.8)
    a.grid(axis="y", visible=False)
    a.set(
        yticks=range(len(nomes)),
        yticklabels=[modelo(x) for x in nomes],
        xlabel=t("Acurácia no teste (%)", "Accuracy on the test (%)"),
        ylabel=t("Modelo", "Model"),
        title=t("(a) Preparo do texto e pesos de classe", "(a) Text preparation and class weights"),
    )
    a.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.45, -0.16))
    k = k.assign(parte=k.groupby("fold").cumcount())
    g = k.groupby("parte")
    x = g["sentences"].mean()
    for col, cor, marca, rot in (
        ("accuracy", LARANJA, "^", t("Acurácia", "Accuracy")),
        ("f1_macro", AZUL, "o", t("F1-macro", "Macro F1")),
    ):
        m, s = g[col].mean(), g[col].std(ddof=1)
        b.fill_between(x, m - s, m + s, color=cor, alpha=0.2, lw=0)
        b.plot(x, m, color=cor, marker=marca, lw=1.8, label=rot)
    eixo(b, 0, "x")
    eixo(b, 2)
    b.set(
        xlabel=t("Frases de treino", "Training sentences"),
        ylabel=t("Medida no teste (0 a 1)", "Measure on the test (0 to 1)"),
        title=t("(b) SVM com partes do treino", "(b) SVM with parts of the training set"),
    )
    b.legend(loc="lower right")
    fig.suptitle(
        t(
            "Preparo do texto e quantidade de frases: média ± desvio-padrão de 5 treinamentos",
            "Text preparation and number of sentences: " "mean ± standard deviation of 5 trainings",
        ),
        weight="bold",
    )
    return fig


def fig_desempenho():
    d = folds()
    fig, eixos = plt.subplots(1, 2, figsize=(13, 5.4), sharey=True)
    nomes = list(MODELOS)[::-1]
    for ax, col, k, titulo in zip(
        eixos,
        ("accuracy", "f1_macro"),
        (100, 1),
        (t("(a) Acurácia", "(a) Accuracy"), t("(b) F1-macro", "(b) Macro F1")),
    ):
        for i, nome in enumerate(nomes):
            for j, (s, (cor, marca)) in enumerate(CONJUNTOS.items()):
                v = k * d[(d["model"] == nome) & (d["set"] == s)][col]
                ponto(ax, i + 0.27 - 0.18 * j, v, cor, marca, conjunto(s) if i == 0 else None, True)
        unidade = "%" if k == 100 else t("0 a 1", "0 to 1")
        ax.set(title=titulo, xlabel=f"{titulo[4:]} ({unidade})", yticks=range(len(nomes)))
        eixo(ax, 0 if k == 100 else 1, "x")
        ax.set_yticklabels([modelo(x) for x in nomes])
        for y in np.arange(0.5, len(nomes) - 1):
            ax.axhline(y, color="#e7e7e7", lw=0.8)
        ax.grid(axis="y", visible=False)
    eixos[0].set_ylabel(t("Modelo", "Model"))
    legenda(fig, eixos[0])
    fig.suptitle(
        t(
            "Desempenho nos quatro conjuntos: média ± desvio-padrão de 5 treinamentos",
            "Performance on the four sets: mean ± standard deviation of 5 trainings",
        ),
        weight="bold",
    )
    return fig


def fig_classes():
    d = folds()
    fig, eixos = plt.subplots(1, 3, figsize=(13, 4.5), sharey=True)
    for k, (ax, s) in enumerate(zip(eixos, ("teste", "validacao", "externa"))):
        for j, (nome, (cor, marca)) in enumerate(TRES.items()):
            x = d[(d["model"] == nome) & (d["set"] == s)]
            for i in range(3):
                v = 100 * x[f"c_{i}_{i}"] / x[[f"c_{i}_{c}" for c in range(3)]].sum(axis=1)
                ponto(ax, i + 0.2 * (j - 1), v, cor, marca, modelo(nome) if i == 0 else None)
        ax.set(
            xticks=range(3),
            xticklabels=[classe(i) for i in range(3)],
            ylim=(0, 102),
            title=f"({'abc'[k]}) {conjunto(s)}",
            xlabel=t("Classe real", "True class"),
        )
        ax.grid(axis="x", visible=False)
    eixos[0].set_ylabel(t("Textos da classe reconhecidos (%)", "Texts of the class recognised (%)"))
    legenda(fig, eixos[0])
    fig.suptitle(
        t(
            "Acerto em cada classe: média ± desvio-padrão de 5 treinamentos",
            "Hit rate in each class: mean ± standard deviation of 5 trainings",
        ),
        weight="bold",
    )
    return fig


def direcoes():
    """Acerto do modelo final por palavra de direcao, na validacao."""
    f = ler("frases")
    f = f[f["base"] == "phrasebank"].set_index("row")["direction"].replace("both", "down")
    d = finais()
    d = d[d["model"].isin(TRES)].assign(hit=lambda x: x["label"] == x["pred"])
    return d.assign(direction=d["row"].map(f))


FAIXAS = (0, 0.8, 0.95, 0.98, 0.99, 1.0001)


def fig_erros():
    d = direcoes()
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.6))
    grupos = {
        "none": t("Nenhuma", "None"),
        "up": t("Só alta", "Only up"),
        "down": t("Com queda", "With down"),
    }
    for i, g in enumerate(grupos):
        for j, (nome, (cor, marca)) in enumerate(TRES.items()):
            v = 100 * d[(d["direction"] == g) & (d["model"] == nome)].groupby("seed")["hit"].mean()
            rot = modelo(nome) if i == 0 else None
            if len(v) > 1:
                ponto(a, i + 0.2 * (j - 1), v, cor, marca, rot)
            else:
                a.plot(i + 0.2 * (j - 1), v, color=cor, marker=marca, ms=7.5, ls="none", label=rot)
    frases = d[(d["model"] == "LinearSVC")]["direction"].value_counts()
    a.set(
        xticks=range(3),
        ylim=(50, 101),
        xticklabels=[
            f"{r}\n({num(frases[g], 0)} {t('frases', 'sentences')})" for g, r in grupos.items()
        ],
        xlabel=t("Palavras de direção na frase", "Direction words in the sentence"),
        ylabel=t("Acurácia na validação (%)", "Accuracy on the validation (%)"),
        title=t("(a) Palavras de alta e de queda", "(a) Up and down words"),
    )
    a.grid(axis="x", visible=False)
    a.legend(loc="lower left")
    f = ler("test_finbert")
    f["conf"] = f[["p_negative", "p_neutral", "p_positive"]].max(axis=1)
    f["faixa"] = pd.cut(f["conf"], FAIXAS, labels=False)
    f["hit"] = f["label"] == f["pred"]
    for i in range(len(FAIXAS) - 1):
        x = f[f["faixa"] == i].groupby("seed")
        ponto(b, i, 100 * x["hit"].mean(), AZUL, "o", t("Acurácia", "Accuracy") if i == 0 else None)
        parte = 100 * x.size() / 691
        b.bar(
            i,
            parte.mean(),
            0.6,
            yerr=parte.std(ddof=1),
            color="#d5d5d5",
            capsize=3,
            error_kw={"ecolor": "#777777"},
            label=t("Frases na faixa", "Sentences in the range") if i == 0 else None,
        )
    p = [num(100 * x, 0) for x in FAIXAS]
    b.set(
        xticks=range(5),
        ylim=(0, 106),
        xticklabels=[t(f"até {p[1]}", f"up to {p[1]}")]
        + [f"{p[i]}–{p[i + 1]}" for i in range(1, 5)],
        xlabel=t("Probabilidade da classe prevista (%)", "Probability of the predicted class (%)"),
        ylabel=t("Validação (%)", "Validation (%)"),
        title=t("(b) Confiança do FinBERT", "(b) Confidence of FinBERT"),
    )
    b.grid(axis="x", visible=False)
    b.legend(loc="center right", bbox_to_anchor=(1, 0.62))
    fig.suptitle(
        t(
            "Acertos do modelo final: média ± desvio-padrão de 3 sementes (SVM: um treinamento)",
            "Hits of the final model: mean ± standard deviation of 3 seeds (SVM: one training)",
        ),
        weight="bold",
    )
    return fig


def fig_externa():
    c, d = ler("cobertura"), folds()
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw={"width_ratios": [1, 1.7]})
    for i, s in enumerate(("teste", "externa")):
        ponto(a, i, 100 * c[c["set"] == s]["unseen"], *CONJUNTOS[s])
    a.set(
        xticks=(0, 1),
        xticklabels=[conjunto("teste"), conjunto("externa")],
        xlim=(-0.6, 1.6),
        ylim=(0, None),
        xlabel=t("Conjunto", "Set"),
        ylabel=t("Palavras ausentes do treino (%)", "Words absent from training (%)"),
        title=t("(a) Vocabulário", "(a) Vocabulary"),
    )
    x = d[d["set"] == "externa"]
    for i in range(3):
        real = 100 * x[[f"c_{i}_{k}" for k in range(3)]].iloc[0].sum() / x["n"].iloc[0]
        rot = t("Proporção real", "True share") if i == 0 else None
        b.hlines(real, i - 0.36, i + 0.36, color=PRETO, ls="--", lw=1.6, label=rot)
        for j, (nome, (cor, marca)) in enumerate(TRES.items()):
            y = x[x["model"] == nome]
            v = 100 * y[[f"c_{k}_{i}" for k in range(3)]].sum(axis=1) / y["n"]
            ponto(b, i + 0.2 * (j - 1), v, cor, marca, modelo(nome) if i == 0 else None)
    b.set(
        xticks=range(3),
        xticklabels=[classe(i) for i in range(3)],
        ylim=(0, 102),
        xlabel=t("Classe", "Class"),
        ylabel=t("Textos da validação externa (%)", "Texts of the external validation (%)"),
        title=t("(b) Quanto cada classe é prevista", "(b) How often each class is predicted"),
    )
    b.legend(loc="upper right")
    b.grid(axis="x", visible=False)
    a.grid(axis="x", visible=False)
    fig.suptitle(
        t(
            "Mudança de fonte: média ± desvio-padrão de 5 treinamentos",
            "Change of source: mean ± standard deviation of 5 trainings",
        ),
        weight="bold",
    )
    return fig


FIGURAS = {
    "fig-1-fluxo": fig_fluxo,
    "fig-2-dados": fig_dados,
    "fig-3-termos": fig_termos,
    "fig-4-tecnicas": fig_tecnicas,
    "fig-5-desempenho": fig_desempenho,
    "fig-6-classes": fig_classes,
    "fig-7-erros": fig_erros,
    "fig-8-externa": fig_externa,
}


def main():
    global IDIOMA
    for idioma in ("pt", "en"):
        IDIOMA = idioma
        pasta = SAIDA if idioma == "pt" else SAIDA / "en"
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, desenha in FIGURAS.items():
            fig = desenha()
            if fig.get_layout_engine() is None and nome != "fig-1-fluxo":
                fig.tight_layout()
            fig.savefig(pasta / f"{nome}.png", dpi=130, bbox_inches="tight", pad_inches=0.15)
            plt.close(fig)
    IDIOMA = "pt"


if __name__ == "__main__":
    main()
