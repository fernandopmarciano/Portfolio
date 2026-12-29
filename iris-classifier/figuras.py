"""Gera as figuras do artigo a partir de dados/ e do conjunto Iris do scikit-learn.

Uso: python figuras.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import FancyBboxPatch
from sklearn.datasets import load_iris
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

AQUI = Path(__file__).resolve().parent
LABELS = ["LDA", "SVM", "KNN", "LogisticRegression", "NaiveBayes", "CART", "KMeans"]
SIZES = (12, 24, 36, 48, 60, 72, 84, 96, 108)
SUBSETS = [
    "four attributes",
    "petal length and width",
    "sepal length and width",
    "petal length",
    "petal width",
    "sepal length",
    "sepal width",
]
TEXT = {
    "feature": "Medida",
    "correlation": "Correlação de Pearson (adimensional)",
    "all": "Reta de todas as flores",
    "own": "Reta de cada espécie",
    "relations": (
        "(a) Correlação entre todas as flores",
        "(b) Correlação dentro das espécies",
        "(c) Comprimento e largura da sépala",
    ),
    "without": "Sem a técnica",
    "gain": "Mudança no F1-macro\n(pontos percentuais)",
    "techniques": {
        "standardization": "Padronização",
        "pca": "PCA, 2 componentes",
        "petals": "Só as pétalas",
        "qda": "Covariância por\nespécie (só o LDA)",
    },
    "species": "Espécie",
    "median": "Mediana",
    "algorithm": "Algoritmo",
    "measurements": "Medidas usadas no treino",
    "count": "Número de sorteios",
    "region": "Região atribuída a {}",
    "mean": "Média",
    "std": "± desvio-padrão",
    "bar": "média ± desvio-padrão",
    "titles": {
        "relations": "Relações entre as medidas de entrada",
        "techniques": "Efeito de cada técnica no F1-macro do teste",
        "flow": "Fluxo da análise",
        "species": "Medidas da flor por espécie",
        "models": "Desempenho dos algoritmos em treino, teste e validação",
        "f1": "F1-macro",
        "brier": "Escore de Brier",
        "projection": "Flores no plano dos discriminantes lineares do LDA",
        "draws": "Acertos do modelo final em 100 sorteios da validação",
        "subsets": "F1-macro do LDA por conjunto de medidas",
        "curve": "Curva de aprendizado do LDA",
    },
    "point": ",",
    "cm": "Medida (cm)",
    "attributes": {
        "sepal_length": "Comprimento da sépala",
        "sepal_width": "Largura da sépala",
        "petal_length": "Comprimento da pétala",
        "petal_width": "Largura da pétala",
    },
    "dev": "treino/teste",
    "val": "validação",
    "missed": "Erro do LDA no teste",
    "ld": "Discriminante linear {} ({}% da separação; adimensional)",
    "sets": {"train": "Treino", "test": "Teste", "validation": "Validação"},
    "f1": "F1-macro (%)",
    "brier": "Escore de Brier (adimensional; menor é melhor)",
    "draws": "Acertos na validação (flores, de 30)",
    "here": "Resultado do LDA na separação deste estudo",
    "size": "Tamanho do treino (flores)",
    "names": {
        "LDA": "LDA",
        "SVM": "SVM",
        "KNN": "KNN",
        "LogisticRegression": "Regressão logística",
        "NaiveBayes": "Naive Bayes",
        "CART": "Árvore de decisão",
        "KMeans": "K-Means",
        "four attributes": "Os quatro atributos",
        "petal length and width": "Pétala: comprimento e largura",
        "sepal length and width": "Sépala: comprimento e largura",
        "petal length": "Comprimento da pétala",
        "petal width": "Largura da pétala",
        "sepal length": "Comprimento da sépala",
        "sepal width": "Largura da sépala",
    },
    "flow_data": ("Conjunto Iris", "150 flores, 3 espécies, 4 medidas\nseparação única, estratificada"),
    "flow_dev": ("Treino/teste: 120 flores", "40 por espécie\nestudo das medidas de entrada e todas as decisões"),
    "flow_val": ("Validação: 30 flores", "10 por espécie\nfora do treino e da escolha"),
    "flow_cv": (
        "Validação cruzada estratificada, 10 folds",
        "10 treinamentos por algoritmo\ncada um: 108 flores de treino e 12 de teste\nmedida: média ± desvio-padrão entre os 10",
    ),
    "flow_pick": ("Escolha", "maior média no teste"),
    "flow_final": ("Modelo final", "treino nas 120 flores"),
    "flow_measure": (
        "Medida na validação",
        "10 modelos dos folds:\nvariação do modelo\nentre treinamentos\n\nmodelo final:\num resultado, em contagem",
    ),
    "flow_ten": "10 modelos",
    "flow_one": "1 modelo",
    "flow_draws": (
        "Análise de sensibilidade",
        "separação, validação cruzada e modelo final repetidos com 100 outros sorteios da validação",
    ),
}
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
SPECIES_STYLE = {"setosa": (BLUE, "o"), "versicolor": (ORANGE, "s"), "virginica": (AQUA, "^")}
SET_STYLE = {"train": ("#9c9c9c", "o"), "test": ("#6a4ce2", "s"), "validation": ("#191919", "D")}
plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "font.size": 11,
        "text.color": "#191919",
        "axes.labelcolor": "#191919",
        "xtick.color": "#444444",
        "ytick.color": "#444444",
        "axes.edgecolor": "#c2c2c2",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": "#e7e7e7",
        "grid.linewidth": 0.8,
        "legend.frameon": False,
    }
)


def spread(values):
    return values.mean(), values.std(ddof=1)


def figure_flow():
    fig, ax = plt.subplots(figsize=(10, 7.4))
    ax.set_title(TEXT["titles"]["flow"], weight="bold", pad=10)
    ax.set(xlim=(0, 100), ylim=(0, 100))
    ax.axis("off")

    def box(x, y, w, h, title, body, edge="#666666", fill="#f7f7f7"):
        shape = FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fill, ec=edge, lw=1.4
        )
        ax.add_patch(shape)
        middle = x + w / 2
        ax.text(middle, y + h - 2.0, title, ha="center", va="top", weight="bold", fontsize=11)
        ax.text(middle, y + h - 6.2, body, ha="center", va="top", fontsize=9.5, linespacing=1.4)

    def arrow(start, end, dashed=False):
        ax.annotate(
            "",
            end,
            start,
            arrowprops=dict(
                arrowstyle="-|>", color="#444444", lw=1.4, ls="--" if dashed else "-", shrinkA=0
            ),
        )

    box(30, 85, 40, 14, *TEXT["flow_data"])
    box(3, 60, 54, 16, *TEXT["flow_dev"], edge="#6a4ce2", fill="#f4f1fd")
    box(69, 60, 28, 16, *TEXT["flow_val"], edge="#191919", fill="#eeeeee")
    box(3, 34, 54, 18, *TEXT["flow_cv"], edge="#6a4ce2", fill="#f4f1fd")
    box(3, 17, 25, 11, *TEXT["flow_pick"], edge="#6a4ce2", fill="#f4f1fd")
    box(32, 17, 25, 11, *TEXT["flow_final"], edge="#6a4ce2", fill="#f4f1fd")
    box(69, 17, 28, 35, *TEXT["flow_measure"], edge="#191919", fill="#eeeeee")
    box(3, 0.5, 94, 10.5, *TEXT["flow_draws"])
    arrow((44, 85), (30, 76))
    arrow((56, 85), (83, 76))
    arrow((30, 60), (30, 52))
    arrow((15.5, 34), (15.5, 28))
    arrow((28, 22.5), (32, 22.5))
    arrow((83, 60), (83, 52))
    arrow((57, 43), (69, 43))
    arrow((57, 22.5), (69, 22.5))
    ax.text(63, 44.5, TEXT["flow_ten"], ha="center", fontsize=9)
    ax.text(63, 24, TEXT["flow_one"], ha="center", fontsize=9)
    return fig


def figure_attributes_by_species(X, species):
    fig, axes = plt.subplots(1, 4, figsize=(11, 4), sharey=True)
    noise = np.random.default_rng(0)
    for ax, column in zip(axes, X.columns):
        for i, (name, (color, marker)) in enumerate(SPECIES_STYLE.items()):
            values = X.loc[species == name, column]
            ax.scatter(
                i + noise.uniform(-0.2, 0.2, len(values)),
                values,
                s=14,
                color=color,
                marker=marker,
                alpha=0.45,
                lw=0,
                label=name.capitalize(),
            )
            ax.boxplot(
                values,
                positions=[i],
                widths=0.55,
                showfliers=False,
                medianprops=dict(color="#191919", lw=2, label=TEXT["median"] if i == 2 else None),
                boxprops=dict(color="#444444"),
                whiskerprops=dict(color="#444444"),
                capprops=dict(color="#444444"),
            )
        ax.set_xticks(range(3), [name.capitalize() for name in SPECIES_STYLE], fontsize=9)
        ax.set_title(TEXT["attributes"][column], fontsize=11)
        ax.set_xlabel(TEXT["species"])
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel(TEXT["cm"])
    fig.suptitle(TEXT["titles"]["species"], weight="bold")
    fig.tight_layout()
    handles, labels = axes[0].get_legend_handles_labels()
    legend = fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.02))
    for handle in legend.legend_handles:
        handle.set_alpha(1)
    return fig


def figure_projection(X_tt, tt_species, X_val, val_species, wrong):
    lda = LinearDiscriminantAnalysis().fit(X_tt, tt_species)
    dev, val = lda.transform(X_tt)[:, :2], lda.transform(X_val)[:, :2]
    plane = LinearDiscriminantAnalysis().fit(dev, tt_species)
    both = np.vstack([dev, val])
    low, high = both.min(axis=0) - 0.8, both.max(axis=0) + 0.8
    xx, yy = np.meshgrid(np.linspace(low[0], high[0], 1400), np.linspace(low[1], high[1], 1000))
    region = plane.predict(np.c_[xx.ravel(), yy.ravel()])
    codes = pd.Categorical(region, categories=list(SPECIES_STYLE)).codes.reshape(xx.shape)
    fig, ax = plt.subplots(figsize=(10, 6.4))
    tints = ListedColormap(["#e3eefb", "#fdebe1", "#dcf5f0"])
    ax.contourf(xx, yy, codes, levels=[-0.5, 0.5, 1.5, 2.5], colors=tints.colors)
    ax.contour(xx, yy, codes, levels=[0.5, 1.5], colors="#666666", linewidths=0.9)
    for name, (color, marker) in SPECIES_STYLE.items():
        a, b = dev[np.asarray(tt_species) == name], val[np.asarray(val_species) == name]
        ax.scatter(*a.T, s=34, color=color, marker=marker, ec="white", lw=0.6, label=f"{name.capitalize()}, {TEXT['dev']}")
        ax.scatter(*b.T, s=44, fc="white", ec=color, marker=marker, lw=1.6, label=f"{name.capitalize()}, {TEXT['val']}")
    missed = dev[X_tt.index.isin(wrong)]
    ax.scatter(*missed.T, s=210, fc="none", ec="#dc3c3d", lw=2, label=TEXT["missed"])
    share = lda.explained_variance_ratio_
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:.1f}".replace(".", TEXT["point"]))
    ax.set_xlabel(TEXT["ld"].format(1, f"{100 * share[0]:.1f}".replace(".", TEXT["point"])))
    ax.set_ylabel(TEXT["ld"].format(2, f"{100 * share[1]:.1f}".replace(".", TEXT["point"])), fontsize=10)
    ax.grid(False)
    ax.set_title(TEXT["titles"]["projection"], weight="bold")
    tint = [plt.Rectangle((0, 0), 1, 1, fc=c, ec="#c2c2c2") for c in tints.colors]
    handles, labels = ax.get_legend_handles_labels()
    labels += [TEXT["region"].format(name.capitalize()) for name in SPECIES_STYLE]
    ax.legend(handles + tint, labels, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, fontsize=9)
    fig.tight_layout()
    return fig


def dots(ax, data, group, order, column, scale=1.0):
    for shift, (role, (color, marker)) in zip((0.22, 0, -0.22), SET_STYLE.items()):
        rows = data[data["set"] == role].groupby(group)[column]
        for i, name in enumerate(order):
            mean, std = spread(rows.get_group(name) * scale)
            ax.errorbar(
                mean,
                len(order) - 1 - i + shift,
                xerr=std,
                color=color,
                marker=marker,
                ms=7,
                lw=2,
                mec="white",
                label=f"{TEXT['sets'][role]} ({TEXT['bar']})" if i == 0 else None,
            )
    ax.set_yticks(range(len(order)), [TEXT["names"].get(name, name) for name in reversed(order)])
    ax.grid(axis="y", visible=False)


def figure_models(measures):
    data = measures[measures["fold"] > 0]
    order = list(LABELS)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw=dict(wspace=0.62))
    dots(axes[0], data, "model", order, "f1", 100)
    axes[0].set_xlabel(TEXT["f1"])
    dots(axes[1], data[data["model"] != "KMeans"], "model", order[:-1], "brier")
    axes[1].set_xlabel(TEXT["brier"])
    axes[1].xaxis.set_major_formatter(lambda x, _: f"{x:.2f}".replace(".", TEXT["point"]))
    axes[0].set_title("(a) " + TEXT["titles"]["f1"], fontsize=11)
    axes[1].set_title("(b) " + TEXT["titles"]["brier"], fontsize=11)
    for ax in axes:
        ax.set_ylabel(TEXT["algorithm"])
    fig.suptitle(TEXT["titles"]["models"], weight="bold")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.05))
    return fig


def figure_draws(splits):
    hits = (splits["validation"] * 30).round().astype(int)
    order = [name for name in LABELS if name != "KMeans"]
    scale = range(hits.min(), 31)
    table = pd.crosstab(splits["model"], hits).reindex(index=order, columns=scale, fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 4.4))
    blues = LinearSegmentedColormap.from_list("blues", ["#ffffff", "#84b9f3", "#1b64be", "#0e3d7e"])
    image = ax.imshow(table, cmap=blues, aspect="auto", vmin=0)
    top = table.to_numpy().max()
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            value = table.iat[i, j]
            if value:
                color = "white" if value > 0.42 * top else "#191919"
                ax.text(j, i, value, ha="center", va="center", color=color)
    ax.set_xticks(range(len(scale)), scale)
    ax.set_yticks(range(len(order)), [TEXT["names"][name] for name in order])
    ax.set_xlabel(TEXT["draws"])
    ax.grid(False)
    here = plt.Rectangle((len(scale) - 1.5, -0.5), 1, 1, fc="none", ec="#dc3c3d", lw=2.5)
    ax.add_patch(here)
    ax.set_ylabel(TEXT["algorithm"])
    ax.set_title(TEXT["titles"]["draws"], weight="bold")
    fig.colorbar(image, ax=ax, label=TEXT["count"], pad=0.02)
    ax.legend([here], [TEXT["here"]], loc="upper center", bbox_to_anchor=(0.5, -0.16))
    fig.tight_layout()
    return fig


def figure_attribute_sets(attributes):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    dots(ax, attributes, "attributes", list(SUBSETS), "f1", 100)
    ax.set_xlabel(TEXT["f1"])
    ax.set_ylabel(TEXT["measurements"])
    ax.set_title(TEXT["titles"]["subsets"], weight="bold")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3)
    fig.tight_layout()
    return fig


def figure_learning_curve(curve):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.9), sharey=True)
    for ax, (role, (color, marker)) in zip(axes, SET_STYLE.items()):
        rows = curve[curve["set"] == role].groupby("flowers")["f1"].agg(["mean", "std"]) * 100
        ax.plot(rows.index, rows["mean"], color=color, marker=marker, lw=2, ms=6, mec="white", label=TEXT["mean"])
        low, high = rows["mean"] - rows["std"], rows["mean"] + rows["std"]
        ax.fill_between(rows.index, low, high, color=color, alpha=0.18, lw=0, label=TEXT["std"])
        ax.set_xticks(SIZES[::2])
        ax.set_xlabel(TEXT["size"])
        ax.set_title(TEXT["sets"][role], fontsize=11)
        ax.legend(loc="lower right", fontsize=9)
    axes[0].set_ylabel(TEXT["f1"])
    fig.suptitle(TEXT["titles"]["curve"], weight="bold")
    fig.tight_layout()
    return fig


def figure_relations(X, species):
    within = X - X.groupby(np.asarray(species)).transform("mean")
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5), gridspec_kw=dict(width_ratios=[1, 1, 1.25]))
    colors = LinearSegmentedColormap.from_list("signed", ["#b5531c", "#f7f7f7", "#1b64be"])
    ticks = [TEXT["attributes"][c].replace(" ", "\n", 1) for c in X.columns]
    for ax, data, title in zip(axes, (X, within), TEXT["relations"]):
        table = data.corr().to_numpy()
        image = ax.imshow(table, cmap=colors, vmin=-1, vmax=1)
        for i in range(4):
            for j in range(4):
                value = f"{table[i, j]:.2f}".replace(".", TEXT["point"]).replace("-", "\u2212")
                shade = "white" if abs(table[i, j]) > 0.6 else "#191919"
                ax.text(j, i, value, ha="center", va="center", color=shade)
        ax.set_xticks(range(4), ticks, fontsize=8)
        ax.set_yticks(range(4), ticks, fontsize=8)
        ax.set_xlabel(TEXT["feature"])
        ax.set_ylabel(TEXT["feature"])
        ax.set_title(title, fontsize=11)
        ax.grid(False)
        bar = fig.colorbar(image, ax=ax, shrink=0.72, label=TEXT["correlation"], ticks=[-1, 0, 1])
        bar.outline.set_visible(False)
    ax = axes[2]
    x, y = X["sepal_length"], X["sepal_width"]
    for name, (color, marker) in SPECIES_STYLE.items():
        own = np.asarray(species) == name
        ax.scatter(x[own], y[own], s=26, color=color, marker=marker, alpha=0.6, lw=0, label=name.capitalize())
        ends = np.array([x[own].min(), x[own].max()])
        ax.plot(ends, np.polyval(np.polyfit(x[own], y[own], 1), ends), color=color, lw=2.2)
    ends = np.array([x.min(), x.max()])
    ax.plot(ends, np.polyval(np.polyfit(x, y, 1), ends), color="#191919", lw=2, ls="--", label=TEXT["all"])
    ax.plot([], [], color="#666666", lw=2.2, label=TEXT["own"])
    ax.set_xlabel(TEXT["attributes"]["sepal_length"] + " (cm)")
    ax.set_ylabel(TEXT["attributes"]["sepal_width"] + " (cm)")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", TEXT["point"]))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", TEXT["point"]))
    ax.set_title(TEXT["relations"][2], fontsize=11)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, fontsize=9)
    fig.suptitle(TEXT["titles"]["relations"], weight="bold")
    fig.tight_layout()
    return fig


def figure_techniques(techniques):
    data = techniques[techniques["set"] == "test"]
    table = data.pivot(index=["model", "fold"], columns="technique", values="f1") * 100
    order = [name for name in LABELS if name != "KMeans"]
    fig, axes = plt.subplots(1, 4, figsize=(13.5, 4.6), sharex=True, sharey=True)
    color, marker = SET_STYLE["test"]
    for ax, name in zip(axes, ("standardization", "pca", "petals", "qda")):
        ax.axvline(0, color="#191919", lw=1.4, ls="--", label=TEXT["without"])
        gain = (table[name] - table["none"]).dropna()
        for i, model in enumerate(order):
            if model not in gain.index.get_level_values(0):
                continue
            mean, std = spread(gain[model])
            ax.errorbar(
                mean, len(order) - 1 - i, xerr=std, color=color, marker=marker, ms=7, lw=2, mec="white",
                label=TEXT["bar"].capitalize() if i == 0 else None,
            )
        ax.set_title(TEXT["techniques"][name], fontsize=11)
        ax.set_xlabel(TEXT["gain"], fontsize=10)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(range(len(order)), [TEXT["names"][name] for name in reversed(order)])
    axes[0].set_ylim(-0.6, len(order) - 0.4)
    axes[0].set_ylabel(TEXT["algorithm"])
    fig.suptitle(TEXT["titles"]["techniques"], weight="bold")
    fig.tight_layout()
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.02))
    return fig


def main():
    iris = load_iris()
    X = pd.DataFrame(iris.data, columns=list(TEXT["attributes"]))
    species = pd.Series(iris.target_names[iris.target])
    previsoes = pd.read_csv(AQUI / "dados" / "previsoes.csv")
    validacao = previsoes[previsoes["fold"] == 0]["flower"]
    teste = previsoes[previsoes["set"] == "test"]
    erradas = teste[teste["LDA"] != teste["species"]]["flower"]
    dev = X.index.difference(validacao)
    dados = {nome: pd.read_csv(AQUI / "dados" / f"{nome}.csv") for nome in ("medidas", "atributos", "curva", "sorteios", "tecnicas")}
    figuras = {
        "fig-1-fluxo": figure_flow(),
        "fig-2-medidas": figure_attributes_by_species(X.loc[dev], species[dev]),
        "fig-3-relacoes": figure_relations(X.loc[dev], species[dev]),
        "fig-4-tecnicas": figure_techniques(dados["tecnicas"]),
        "fig-5-modelos": figure_models(dados["medidas"]),
        "fig-6-discriminantes": figure_projection(X.loc[dev], species[dev], X.loc[validacao], species[validacao], erradas),
        "fig-7-sorteios": figure_draws(dados["sorteios"]),
        "fig-8-conjuntos-de-medidas": figure_attribute_sets(dados["atributos"]),
        "fig-9-curva-de-aprendizado": figure_learning_curve(dados["curva"]),
    }
    (AQUI / "figuras").mkdir(exist_ok=True)
    for nome, figura in figuras.items():
        figura.savefig(AQUI / "figuras" / f"{nome}.png", dpi=170, bbox_inches="tight")


if __name__ == "__main__":
    main()
