"""Gera as figuras do artigo, em português e em inglês, a partir de dados/ (na vitrine)
ou de experiments/results/ (no repositório do projeto).

Uso: python figuras.py
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch

AQUI = Path(__file__).resolve().parent
VITRINE = (AQUI / "dados").exists()
DADOS = AQUI / ("dados" if VITRINE else "results")
SAIDA = AQUI / "figuras" if VITRINE else AQUI.parent / "assets" / "figuras"
AZUL, VERMELHO, CINZA, PRETO = "#257de0", "#dc3c3d", "#9c9c9c", "#191919"
CONJUNTOS = {"train": (CINZA, "o"), "test": ("#6a4ce2", "s"), "validation": (PRETO, "D")}
RECEITAS = {
    "siamesa": (AZUL, "o"),
    "sem_aumento": ("#d64a8c", "D"),
    "borda": ("#00b894", "^"),
    "copias": ("#f47230", "s"),
}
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


def erro():
    return t("média ± desvio-padrão de 5 treinos", "mean ± standard deviation of 5 trainings")


def conjunto(nome):
    return {
        "train": t("Treino", "Training"),
        "test": t("Teste", "Test"),
        "validation": t("Validação", "Validation"),
    }[nome]


def receita(nome):
    return {
        "siamesa": t("Rede em uso", "Network in use"),
        "sem_aumento": t("Sem aumento de dados", "Without data augmentation"),
        "borda": t("Com borda", "With border"),
        "copias": t("Com borda e cópias", "With border and copies"),
    }[nome]


def ponto(ax, x, valores, cor, marca, rotulo=None, horizontal=False):
    """Média, com barra de desvio-padrão, e os treinos em pontos claros."""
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
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=1.4
        )
    )
    ax.text(x + w / 2, y + h - 2, titulo, ha="center", va="top", weight="bold", fontsize=11)
    ax.text(
        x + w / 2, y + h - 2 - passo, corpo, ha="center", va="top", fontsize=9.4, linespacing=1.4
    )


def seta(ax, a, b):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.4))


ROXO, NEGRO = dict(ec="#6a4ce2", fc="#f4f1fd"), dict(ec=PRETO, fc="#eeeeee")


def fig_fluxo():
    fig, ax = plt.subplots(figsize=(10.5, 8.4))
    ax.set(xlim=(0, 100), ylim=(0, 100))
    ax.axis("off")
    ax.set_title(t("Fluxo da análise", "Analysis flow"), weight="bold", pad=8)
    caixa(
        ax,
        18,
        87,
        64,
        12,
        t(
            "FlickrLogos-27: 1.465 imagens de 1.055 fotografias",
            "FlickrLogos-27: 1,465 images from 1,055 photographs",
        ),
        t(
            "27 marcas e um grupo sem logo; estudo das imagens\n"
            "Divisão por fotografia em 5 partes",
            "27 brands and a group without logo; study of the images\n"
            "Split by photograph into 5 parts",
        ),
    )
    caixa(
        ax,
        2,
        62,
        27,
        18,
        t("Treino: 65%", "Training: 65%"),
        t(
            "5.000 pares por época\nAjusta a rede\nServe de referência\nna busca",
            "5,000 pairs per epoch\nFits the network\nServes as the search\nreference",
        ),
        **ROXO,
    )
    caixa(
        ax,
        34,
        62,
        27,
        18,
        t("Teste: 15%", "Test: 15%"),
        t(
            "Escolhe a época,\no limiar dos pares e\na regra de busca",
            "Chooses the epoch,\nthe pair threshold and\nthe search rule",
        ),
        **ROXO,
    )
    caixa(
        ax,
        71,
        62,
        27,
        18,
        t("Validação: 20%", "Validation: 20%"),
        t(
            "Fora do treino\ne das escolhas\nCobre cada imagem\numa vez em 5 treinos",
            "Out of training\nand of the choices\nCovers each image\nonce in 5 trainings",
        ),
        **NEGRO,
    )
    caixa(
        ax,
        2,
        39,
        59,
        15,
        t("5 treinos por receita, um por parte", "5 trainings per recipe, one per part"),
        t(
            "Rede em uso · sem aumento de dados · com borda\ncom borda e cópias adulteradas\n"
            "Modelo em uso: maior acerto da busca no teste (parte 0)",
            "Network in use · without augmentation · with border\nwith border and altered copies\n"
            "Model in use: highest search score on the test (part 0)",
        ),
        **ROXO,
    )
    larg = 30
    for x, titulo, corpo in (
        (
            2,
            t("Q1. Reconhecer a marca", "Q1. Recognising the brand"),
            t("Pares e busca\nRecall@1, MCC, AUC-ROC", "Pairs and search\nRecall@1, MCC, ROC-AUC"),
        ),
        (
            35,
            t("Q2. Fotografia inteira", "Q2. Whole photograph"),
            t("Busca por janelas\nDecisão de aceitação", "Search by windows\nAcceptance decision"),
        ),
        (
            68,
            t("Q3. Cópia adulterada", "Q3. Altered copy"),
            t(
                "7 alterações do logo\nTreino com cópias",
                "7 alterations of the logo\nTraining with copies",
            ),
        ),
    ):
        caixa(ax, x, 17, larg, 14, titulo, corpo, **NEGRO)
    caixa(
        ax,
        2,
        1,
        96,
        10,
        t(
            "Base externa: 1.121 fotografias de produtos",
            "External base: 1,121 product photographs",
        ),
        t(
            "Os mesmos 5 treinos, sem novo ajuste e sem novo limiar",
            "The same 5 trainings, with no new fit and no new threshold",
        ),
        **NEGRO,
    )
    for a, b in (
        ((32, 87), (15.5, 80)),
        ((49, 87), (47.5, 80)),
        ((68, 87), (84.5, 80)),
        ((15.5, 62), (15.5, 54)),
        ((47.5, 62), (47.5, 54)),
        ((17, 39), (17, 31)),
        ((50, 39), (50, 31)),
        ((58, 39), (76, 31)),
        ((90, 62), (90, 31)),
        ((83, 17), (83, 11)),
    ):
        seta(ax, a, b)
    return fig


def fig_rede():
    fig, ax = plt.subplots(figsize=(12.5, 4.6))
    ax.set(xlim=(-1, 126), ylim=(3, 43))
    ax.axis("off")
    ax.set_title(
        t("Rede siamesa e decisão sobre um par", "Siamese network and pair decision"),
        weight="bold",
        pad=6,
    )
    azul = dict(ec=AZUL, fc="#eef5fd")
    for y, letra in ((29, "A"), (5, "B")):
        caixa(ax, 0, y, 15, 12, t(f"Imagem {letra}", f"Image {letra}"), "224 × 224 px\nRGB")
        pesos = t(
            "Pré-treinada no ImageNet\n1.280 valores", "Pre-trained on ImageNet\n1,280 values"
        )
        caixa(ax, 21, y, 27, 12, "EfficientNetV2-S", pesos, **azul)
        camadas = t("1.280 → 512 → 128\nReLU, dropout 0,3", "1,280 → 512 → 128\nReLU, dropout 0.3")
        caixa(ax, 54, y, 20, 12, t("Projeção", "Projection"), camadas, **azul)
        saida = t("128 valores\nnorma 1", "128 values\nnorm 1")
        caixa(ax, 80, y, 18, 12, f"Embedding {letra}", saida)
        for x in (15, 48, 74):
            seta(ax, (x, y + 6), (x + 6, y + 6))
    for x in (34.5, 64):
        ax.plot([x, x], [17.4, 28.6], color=AZUL, ls=(0, (4, 3)), lw=1.4)
    ax.text(49, 23, t("mesmos pesos", "same weights"), ha="center", va="center", color="#444444")
    regra = t(
        "d < limiar:\nmesma marca\nd ≥ limiar:\noutra marca",
        "d < threshold:\nsame brand\nd ≥ threshold:\nother brand",
    )
    caixa(ax, 104, 13, 20, 20, t("Distância d", "Distance d"), regra, **NEGRO)
    seta(ax, (98, 35), (106, 33))
    seta(ax, (98, 11), (106, 13))
    return fig


def fig_dados():
    d = ler("imagens")
    logos = d[d["kind"] == "logo"]
    lado = np.sqrt(logos["width"] * logos["height"])
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.8))
    ax = axes[0, 0]
    marcas = logos["brand"].value_counts()
    ax.bar(
        range(len(marcas)),
        marcas,
        color=AZUL,
        width=0.7,
        label=t("Logos recortados", "Cropped logos"),
    )
    ax.bar(
        range(len(marcas)),
        5,
        bottom=marcas,
        color="#f47230",
        width=0.7,
        edgecolor="white",
        label=t("Fotografias inteiras com logo", "Whole photographs with logo"),
    )
    ax.set_xticks(range(len(marcas)), marcas.index, rotation=90, fontsize=8.5)
    ax.set(
        xlabel=t("Marca", "Brand"), ylabel=t("Imagens (contagem)", "Images (count)"), ylim=(0, 125)
    )
    ax.set_title(t("(a) Imagens por marca", "(a) Images per brand"))
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper right", fontsize=9.5)

    ax = axes[0, 1]
    ax.hist(
        lado,
        bins=np.geomspace(20, 512, 22),
        color=AZUL,
        alpha=0.85,
        edgecolor="white",
        label=t("Logos recortados", "Cropped logos"),
    )
    ax.axvline(
        224,
        color=PRETO,
        lw=1.6,
        ls="--",
        label=t("Entrada da rede: 224 px", "Network input: 224 px"),
    )
    ax.axvline(
        lado.median(),
        color=VERMELHO,
        lw=1.6,
        label=t(f"Mediana: {num(lado.median(), 0)} px", f"Median: {num(lado.median(), 0)} px"),
    )
    ax.set_xscale("log")
    ax.set_xticks([25, 50, 100, 200, 400], [25, 50, 100, 200, 400])
    ax.minorticks_off()
    ax.set(
        xlabel=t(
            "Lado médio do logo, √(largura × altura) (px, escala log)",
            "Mean side of the logo, √(width × height) (px, log scale)",
        ),
        ylabel=t("Logos (contagem)", "Logos (count)"),
        ylim=(0, 135),
    )
    ax.set_title(t("(b) Tamanho dos logos", "(b) Size of the logos"))
    ax.legend(loc="upper left", fontsize=9.5)

    ax = axes[1, 0]
    parte = np.sort(100 * logos["photo_share"])
    acumulado = 100 * np.arange(1, len(parte) + 1) / len(parte)
    ax.plot(parte, acumulado, color=AZUL, lw=2.2, label=t("Logos recortados", "Cropped logos"))
    mediana = np.median(parte)
    ax.plot([mediana] * 2, [0, 50], color=VERMELHO, ls="--", lw=1.4)
    ax.scatter(
        [mediana],
        [50],
        color=VERMELHO,
        zorder=3,
        label=t(
            f"Mediana: {num(mediana)}% da fotografia", f"Median: {num(mediana)}% of the photograph"
        ),
    )
    ax.set_xscale("log")
    ax.set_xticks(
        [0.3, 1, 3, 10, 30, 100], [num(v, 0 if v >= 1 else 1) for v in (0.3, 1, 3, 10, 30, 100)]
    )
    ax.minorticks_off()
    ax.set(
        xlabel=t(
            "Parte da fotografia ocupada pelo logo (%, escala log)",
            "Share of the photograph taken by the logo (%, log scale)",
        ),
        ylabel=t("Logos com até essa parte (%)", "Logos with up to that share (%)"),
        ylim=(0, 103),
    )
    ax.set_title(t("(c) Espaço ocupado na fotografia", "(c) Space taken in the photograph"))
    ax.legend(loc="lower right", fontsize=9.5)

    ax = axes[1, 1]
    forma = logos["width"] / logos["height"]
    ax.hist(
        forma,
        bins=np.geomspace(0.23, 9.4, 26),
        color=AZUL,
        alpha=0.85,
        edgecolor="white",
        label=t("Logos recortados", "Cropped logos"),
    )
    ax.axvline(
        1,
        color=PRETO,
        lw=1.6,
        ls="--",
        label=t("Quadrado: entrada da rede", "Square: network input"),
    )
    ax.set_xscale("log")
    ax.set_xticks(
        [0.25, 0.5, 1, 2, 4, 8],
        [num(v, c) for v, c in ((0.25, 2), (0.5, 1), (1, 0), (2, 0), (4, 0), (8, 0))],
    )
    ax.minorticks_off()
    ax.set(
        xlabel=t(
            "Proporção do logo, largura / altura (escala log)",
            "Logo proportion, width / height (log scale)",
        ),
        ylabel=t("Logos (contagem)", "Logos (count)"),
    )
    ax.set_title(t("(d) Proporção dos logos", "(d) Proportion of the logos"))
    ax.legend(loc="upper right", fontsize=9.5)
    fig.suptitle(
        t("Características das imagens de entrada", "Characteristics of the input images"),
        weight="bold",
    )
    return fig


def fig_treino():
    treinos = [
        r
        for r in json.loads((DADOS / "training.json").read_text("utf-8"))
        if r["split"] == "photo"
    ]
    fig, axes = plt.subplots(1, 5, figsize=(13.5, 3.7), sharey=True)
    for ax, r in zip(axes, treinos):
        x = np.arange(1, len(r["train_loss"]) + 1)
        ax.axvspan(0.5, 5.5, color="#f0f0f0", lw=0)
        for nome, coluna in (("train", "train_loss"), ("test", "test_loss")):
            cor, marca = CONJUNTOS[nome]
            ax.semilogy(
                x, r[coluna], color=cor, marker=marca, ms=3.5, lw=1.6, label=conjunto(nome)
            )
        melhor = r["best_epoch"]
        ax.scatter(
            [melhor],
            [r["test_loss"][melhor - 1]],
            s=130,
            fc="none",
            ec=VERMELHO,
            lw=1.8,
            zorder=4,
            label=t("Época escolhida", "Chosen epoch"),
        )
        ax.set_title(t(f"Parte {r['fold']}: época {melhor}", f"Part {r['fold']}: epoch {melhor}"))
        ax.set(xlabel=t("Época", "Epoch"), xlim=(0.5, 30.8))
        ax.set_xticks([1, 10, 20, 30])
    axes[0].set_ylabel(t("Perda contrastiva (escala log)", "Contrastive loss (log scale)"))
    axes[0].set_yticks(
        [0.01, 0.03, 0.1, 0.3, 1],
        [num(v, c) for v, c in ((0.01, 2), (0.03, 2), (0.1, 1), (0.3, 1), (1, 0))],
    )
    axes[0].minorticks_off()
    marcas, nomes = axes[0].get_legend_handles_labels()
    marcas.append(plt.Rectangle((0, 0), 1, 1, fc="#f0f0f0"))
    nomes.append(t("Fase 1: só a projeção é ajustada", "Phase 1: only the projection is fitted"))
    fig.legend(marcas, nomes, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.09))
    fig.suptitle(
        t("Curvas de treinamento dos cinco treinos", "Learning curves of the five trainings"),
        weight="bold",
    )
    return fig


def fig_desempenho():
    d = ler("medidas")
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.5), sharey=True)
    for ax, coluna, titulo in zip(
        axes,
        ("auc", "mcc", "recall_at_1"),
        (
            t("(a) Pares: AUC-ROC", "(a) Pairs: ROC-AUC"),
            t("(b) Pares: MCC", "(b) Pairs: MCC"),
            t("(c) Busca: Recall@1", "(c) Search: Recall@1"),
        ),
    ):
        for i, metodo in enumerate(("cor", "siamesa")):
            for j, (nome, (cor, marca)) in enumerate(CONJUNTOS.items()):
                v = d[(d["method"] == metodo) & (d["set"] == nome)][coluna].to_numpy()
                ponto(ax, i + 0.2 * (j - 1), v, cor, marca, conjunto(nome) if i == 0 else None)
        ax.set_xticks([0, 1], [t("Só a cor", "Colour only"), t("Rede siamesa", "Siamese network")])
        ax.set(xlim=(-0.5, 1.5), ylim=(-0.08, 1.05), xlabel=t("Método", "Method"))
        ax.set_title(titulo)
        ax.grid(axis="x", visible=False)
    axes[0].axhline(0.5, color="#777777", ls=":", lw=1.4)
    axes[0].text(
        1.48, 0.47, t("sorteio", "random"), ha="right", va="top", fontsize=9.5, color="#555555"
    )
    axes[1].axhline(0, color="#777777", ls=":", lw=1.4)
    axes[0].set_ylabel(t("Valor da métrica (0 a 1)", "Metric value (0 to 1)"))
    eixo(axes[0], 1)
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="lower center",
        ncol=3,
        bbox_to_anchor=(0.5, -0.07),
    )
    fig.suptitle(t("Reconhecimento da marca: ", "Brand recognition: ") + erro(), weight="bold")
    return fig


def fig_distancias():
    m = ler("medidas")
    limites = m[(m["method"] == "siamesa") & (m["set"] == "test")]["threshold"]
    pares = pd.concat([ler("pairs_train"), ler("pairs")])
    pares = pares[(pares["split"] == "photo") & (pares["rule"] == "photos")]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.2), sharey=True)
    faixas = np.linspace(0, 2, 41)
    for ax, nome in zip(axes, CONJUNTOS):
        d = pares[pares["set"] == nome]
        for valor, cor, rotulo in (
            (1, AZUL, t("Mesma marca", "Same brand")),
            (0, VERMELHO, t("Marcas diferentes", "Different brands")),
        ):
            v = d[d["genuine"] == valor]["distance"]
            pesos = np.full(len(v), 100 / len(v))
            ax.hist(v, faixas, weights=pesos, color=cor, alpha=0.55, label=rotulo)
            ax.hist(v, faixas, weights=pesos, color=cor, histtype="step", lw=1.6)
        ax.axvspan(
            limites.min(),
            limites.max(),
            color="#555555",
            alpha=0.35,
            lw=0,
            label=t("Limiares dos 5 treinos", "Thresholds of the 5 trainings"),
        )
        ax.set_yscale("log")
        ax.set(
            xlabel=t(
                "Distância entre as duas imagens (0 a 2)",
                "Distance between the two images (0 to 2)",
            ),
            ylim=(0.03, 130),
            xlim=(0, 2),
        )
        ax.set_title(conjunto(nome))
        eixo(ax, 1, "x")
    axes[0].set_yticks([0.1, 1, 10, 100], [num(0.1), "1", "10", "100"])
    axes[0].set_ylabel(t("Pares do tipo (%, escala log)", "Pairs of the kind (%, log scale)"))
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="lower center",
        ncol=3,
        bbox_to_anchor=(0.5, -0.08),
    )
    fig.suptitle(
        t(
            "Distâncias entre pares de imagens, nos cinco treinos",
            "Distances between pairs of images, in the five trainings",
        ),
        weight="bold",
    )
    return fig


def fig_mapa():
    d = ler("mapa").merge(
        ler("crops").reset_index(names="crop_id")[["crop_id", "brand"]],
        left_on="crop",
        right_on="crop_id",
    )
    destaque = {
        "Pepsi": (AZUL, "o"),
        "Vodafone": (VERMELHO, "s"),
        "Cocacola": ("#f47230", "^"),
        "Adidas": ("#00b894", "D"),
    }
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.8))
    for ax, metodo, titulo in zip(
        axes,
        ("cor", "siamesa"),
        (t("(a) Só a cor", "(a) Colour only"), t("(b) Rede siamesa", "(b) Siamese network")),
    ):
        g = d[d["method"] == metodo]
        resto = ~g["brand"].isin([*destaque, "none"])
        ax.scatter(
            g[resto]["x"],
            g[resto]["y"],
            s=20,
            color="#c9c9c9",
            label=t("Outras 23 marcas", "Other 23 brands"),
        )
        for marca, (cor, simbolo) in destaque.items():
            v = g[g["brand"] == marca]
            ax.scatter(
                v["x"],
                v["y"],
                s=34,
                color=cor,
                marker=simbolo,
                edgecolor="white",
                lw=0.6,
                label=marca.replace("Cocacola", "Coca-Cola"),
            )
        v = g[g["brand"] == "none"]
        ax.scatter(
            v["x"], v["y"], s=30, color=PRETO, marker="x", lw=1.4, label=t("Sem logo", "No logo")
        )
        ax.set(
            xlabel=t("t-SNE, dimensão 1 (sem unidade)", "t-SNE, dimension 1 (unitless)"),
            ylabel=t("t-SNE, dimensão 2 (sem unidade)", "t-SNE, dimension 2 (unitless)"),
        )
        ax.set_title(titulo)
        for qual in "xy":
            eixo(ax, 0, qual)
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="lower center",
        ncol=6,
        bbox_to_anchor=(0.5, -0.06),
    )
    n = d["crop"].nunique()
    fig.suptitle(
        t(
            f"As {n} imagens de validação da parte 0 em duas dimensões",
            f"The {n} validation images of part 0 in two dimensions",
        ),
        weight="bold",
    )
    return fig


def fig_erros():
    d, b = ler("erros"), ler("busca")
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6), gridspec_kw={"width_ratios": [1, 1.15]})
    ax = axes[0]
    tamanho, nomes = d[d["by"] == "size"], []
    for i, (_, g) in enumerate(tamanho.groupby("group")):
        ponto(ax, i, 100 * (g["hits"] / g["queries"]).to_numpy(), AZUL, "o")
        nomes.append(
            t(
                f"{num(g['low'].min(), 0)} a\n{num(g['high'].max(), 0)} px",
                f"{num(g['low'].min(), 0)} to\n{num(g['high'].max(), 0)} px",
            )
        )
    foto = b[(b["question"] == "recall") & (b["config"] == "whole") & (b["case"] == "photo")]
    ponto(ax, 4, 100 * foto["share"].to_numpy(), "#f47230", "s")
    ax.set_xticks(range(5), [*nomes, t("Fotografia\ninteira", "Whole\nphotograph")])
    ax.set(
        ylim=(45, 103),
        xlabel=t(
            "Lado médio do logo recortado, em quartis",
            "Mean side of the cropped logo, in quartiles",
        ),
        ylabel=t("Recall@1 na validação (%)", "Recall@1 on the validation (%)"),
    )
    ax.set_title("(a) " + erro()[0].upper() + erro()[1:])
    ax.grid(axis="x", visible=False)
    legenda = [
        Line2D([], [], color=c, marker=m, lw=1.8, ms=7) for c, m in ((AZUL, "o"), ("#f47230", "s"))
    ]
    ax.legend(
        legenda,
        [
            t("Logo recortado", "Cropped logo"),
            t("Fotografia inteira com logo", "Whole photograph with logo"),
        ],
        loc="lower left",
    )

    ax = axes[1]
    g = (
        d[(d["by"] == "brand") & (d["kind"] != "none")]
        .groupby(["group", "kind"])[["hits", "queries"]]
        .sum()
    )
    falhas = (g["queries"] - g["hits"]).unstack()
    falhas = (
        falhas[falhas.sum(axis=1) > 0]
        .assign(total=lambda x: x.sum(axis=1))
        .sort_values(["total", "photo"])
    )
    y = np.arange(len(falhas))
    ax.barh(y, falhas["logo"], color=AZUL, height=0.7, label=t("Logo recortado", "Cropped logo"))
    ax.barh(
        y,
        falhas["photo"],
        left=falhas["logo"],
        color="#f47230",
        height=0.7,
        edgecolor="white",
        label=t("Fotografia inteira com logo", "Whole photograph with logo"),
    )
    ax.set_yticks(y, falhas.index, fontsize=8.8)
    ax.set(
        xlabel=t(
            "Erros da busca nos 5 treinos (contagem)", "Search errors in the 5 trainings (count)"
        ),
        ylabel=t("Marca", "Brand"),
    )
    ax.set_title(t("(b) Erros por marca", "(b) Errors per brand"))
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right")
    fig.suptitle(
        t("Onde a busca erra na validação", "Where the search fails on the validation"),
        weight="bold",
    )
    return fig


def fig_janelas():
    d = ler("busca")
    fig, axes = plt.subplots(
        1, 2, figsize=(12.5, 5), gridspec_kw={"width_ratios": [1, 1.5]}, sharey=True
    )
    paineis = (
        (
            "recall",
            (
                ("whole", CINZA, "o", t("Só a imagem inteira", "Whole image only")),
                ("windows", AZUL, "s", t("Com janelas", "With windows")),
            ),
            {
                "logo": t("Logo\nrecortado", "Cropped\nlogo"),
                "photo": t("Fotografia\ncom logo", "Photograph\nwith logo"),
                "none": t("Fotografia\nsem logo", "Photograph\nwithout logo"),
            },
            t("(a) Busca: marca certa em primeiro", "(a) Search: right brand first"),
            t("Imagem consultada", "Query image"),
        ),
        (
            "api",
            (
                (
                    "antes",
                    CINZA,
                    "o",
                    t("Limiar 0,5, imagem inteira", "Threshold 0.5, whole image"),
                ),
                (
                    "whole",
                    "#6a4ce2",
                    "^",
                    t("Limiar medido, imagem inteira", "Measured threshold, whole image"),
                ),
                (
                    "windows",
                    AZUL,
                    "s",
                    t(
                        "Limiar medido e janelas (em uso)",
                        "Measured threshold and windows (in use)",
                    ),
                ),
            ),
            {
                "logo": t("Logo:\naceitar", "Logo:\naccept"),
                "photo": t("Fotografia com\nlogo: aceitar", "Photograph with\nlogo: accept"),
                "none": t("Fotografia sem\nlogo: recusar", "Photograph without\nlogo: refuse"),
                "outsider": t("Marca fora do\nbanco: recusar", "Brand not in the\nbank: refuse"),
                "mean": t("Média das\nquatro", "Mean of\nthe four"),
            },
            t("(b) Decisão de aceitação", "(b) Acceptance decision"),
            t("Situação e resposta correta", "Situation and correct answer"),
        ),
    )
    for ax, (questao, configs, casos, titulo, rotulo) in zip(axes, paineis):
        for j, (config, cor, marca, nome) in enumerate(configs):
            for i, caso in enumerate(casos):
                v = d[(d["question"] == questao) & (d["config"] == config) & (d["case"] == caso)][
                    "share"
                ].to_numpy()
                ponto(
                    ax,
                    i + 0.22 * (j - (len(configs) - 1) / 2),
                    100 * v,
                    cor,
                    marca,
                    nome if i == 0 else None,
                )
        ax.set_xticks(range(len(casos)), casos.values(), fontsize=9.3)
        ax.set(xlabel=rotulo, ylim=(38, 104))
        ax.set_title(titulo)
        ax.grid(axis="x", visible=False)
        ax.legend(loc="lower left" if questao == "recall" else "lower right", fontsize=9)
    axes[0].set_ylabel(
        t("Respostas corretas na validação (%)", "Correct answers on the validation (%)")
    )
    fig.suptitle(
        t("Busca com janelas e decisão: ", "Search with windows and decision: ") + erro(),
        weight="bold",
    )
    return fig


def alteracoes():
    return {
        "hue": t("Cor\ntrocada", "Changed\ncolour"),
        "erase": t("Pedaço\napagado", "Erased\npiece"),
        "swap": t("Pedaços\ntrocados", "Swapped\npieces"),
        "warp": t("Desenho\ntorto", "Warped\ndrawing"),
        "mirror": t("Espelhado", "Mirrored"),
        "stretch": t("Esticado", "Stretched"),
        "blur": t("Desfocado\n(controle)", "Blurred\n(control)"),
    }


def fig_copias():
    d, o = ler("copias"), ler("outras")
    d = d[d["method"] == "siamesa"]
    folha = plt.imread(DADOS / "alteracoes.png")
    lado, nomes = folha.shape[0] // 3, alteracoes()
    fig = plt.figure(figsize=(12.5, 9), layout="constrained")
    grade = fig.add_gridspec(4, 8, height_ratios=[1, 1, 1, 3.4])
    niveis = (t("leve", "mild"), t("média", "medium"), t("forte", "strong"))
    for y in range(3):
        for x in range(8):
            pedaco = folha[lado * y : lado * (y + 1), lado * x : lado * (x + 1)]
            ax = fig.add_subplot(grade[y, x])
            if y == 0:
                ax.set_title(["Original", *nomes.values()][x], fontsize=10)
            if pedaco.min() > 0.99:
                ax.axis("off")
                continue
            ax.imshow(pedaco)
            ax.set(xticks=[], yticks=[])
            ax.grid(False)
            for lado_ in ax.spines.values():
                lado_.set(visible=True, color="#dddddd")
            if x == 1:
                ax.set_ylabel(niveis[y])
    ax = fig.add_subplot(grade[3, :])
    tons = ("#84b9f3", AZUL, "#0f4a96")
    original = d[d["variant"] == "erase_1"]["original"].to_numpy() * 100
    outra = 100 * o[o["name"] == "crops_other_brand_accepted"]["value"].to_numpy()
    ponto(ax, 0, original, PRETO, "D")
    for i, tipo in enumerate(nomes, start=1):
        usados = sorted(d[d["variant"].str.startswith(tipo)]["variant"].unique())
        for j, variante in enumerate(usados):
            cor = tons[j] if len(usados) > 1 else tons[2]
            ponto(
                ax,
                i + 0.24 * (j - (len(usados) - 1) / 2),
                100 * d[d["variant"] == variante]["copy"].to_numpy(),
                cor,
                "oso"[j],
            )
    ponto(ax, 8, outra, VERMELHO, "X")
    ax.axhline(original.mean(), color=PRETO, ls=":", lw=1.3)
    ax.set_xticks(range(9), ["Original", *nomes.values(), t("Outra\nmarca", "Other\nbrand")])
    ax.set(
        ylim=(0, 104),
        xlabel=t(
            "Imagem comparada com outra fotografia do mesmo logo",
            "Image compared with another photograph of the same logo",
        ),
        ylabel=t("Aceitas como a mesma marca (%)", "Accepted as the same brand (%)"),
    )
    ax.grid(axis="x", visible=False)
    legenda = [
        Line2D([], [], color=c, marker=k, lw=1.8, ms=7)
        for c, k in ((PRETO, "D"), *zip(tons, "oso"), (VERMELHO, "X"))
    ]
    ax.legend(
        legenda,
        [
            t("Logo original", "Original logo"),
            *(t(f"Alteração {n}", f"{n.capitalize()} alteration") for n in niveis),
            t("Logo de outra marca", "Logo of another brand"),
        ],
        loc="lower left",
        ncol=3,
        bbox_to_anchor=(0, 0.08),
    )
    fig.suptitle(
        t("Cópias adulteradas na validação: ", "Altered copies on the validation: ") + erro(),
        weight="bold",
    )
    return fig


def fig_receitas():
    d, m = ler("copias"), ler("medidas")
    nomes = alteracoes()
    ordem = ("hue", "erase", "warp", "swap", "mirror", "stretch", "blur")
    fortes = d.groupby(d["variant"].str.split("_").str[0])["variant"].max()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [2.6, 1]})
    ax = axes[0]
    ax.axvspan(-0.5, 2.5, color="#f3f3f3", lw=0)
    for j, (nome, (cor, marca)) in enumerate(RECEITAS.items()):
        for i, tipo in enumerate(ordem):
            v = d[(d["method"] == nome) & (d["variant"] == fortes[tipo])]["auc"].to_numpy()
            ponto(ax, i + 0.19 * (j - 1.5), v, cor, marca, receita(nome) if i == 0 else None)
        v = m[(m["method"] == nome) & (m["set"] == "validation")]["recall_at_1"].to_numpy()
        ponto(axes[1], j, 100 * v, cor, marca)
    ax.axhline(0.5, color="#777777", ls=":", lw=1.4)
    ax.text(
        6.48,
        0.492,
        t("sem separação", "no separation"),
        ha="right",
        va="top",
        fontsize=9.5,
        color="#555555",
    )
    ax.text(
        1,
        1.035,
        t(
            "Alterações vistas no treino com cópias",
            "Alterations seen in the training with copies",
        ),
        ha="center",
        fontsize=9.5,
    )
    ax.text(
        4.5, 1.035, t("Alterações não vistas", "Alterations not seen"), ha="center", fontsize=9.5
    )
    ax.set_xticks(range(7), [nomes[k] for k in ordem], fontsize=9.6)
    ax.set(
        xlim=(-0.5, 6.5),
        ylim=(0.45, 1.07),
        xlabel=t("Alteração, na intensidade forte", "Alteration, at the strong level"),
        ylabel=t("AUC-ROC, original × cópia", "ROC-AUC, original × copy"),
    )
    ax.set_title(
        t("(a) Separação entre o original e a cópia", "(a) Separation between original and copy")
    )
    ax.grid(axis="x", visible=False)
    eixo(ax, 1)
    ax = axes[1]
    ax.set_xticks([])
    ax.set(
        xlim=(-0.6, 3.6),
        ylim=(82, 100),
        xlabel=t("Receita de treinamento", "Training recipe"),
        ylabel=t("Recall@1 na validação (%)", "Recall@1 on the validation (%)"),
    )
    ax.set_title(t("(b) Reconhecimento da marca", "(b) Brand recognition"))
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="lower center",
        ncol=4,
        bbox_to_anchor=(0.5, -0.07),
    )
    fig.suptitle(t("Receitas de treinamento: ", "Training recipes: ") + erro(), weight="bold")
    return fig


FIGURAS = {
    "fig-1-fluxo": fig_fluxo,
    "fig-2-rede": fig_rede,
    "fig-3-dados": fig_dados,
    "fig-4-treino": fig_treino,
    "fig-5-desempenho": fig_desempenho,
    "fig-6-distancias": fig_distancias,
    "fig-7-mapa": fig_mapa,
    "fig-8-erros": fig_erros,
    "fig-9-janelas": fig_janelas,
    "fig-10-copias": fig_copias,
    "fig-11-receitas": fig_receitas,
}


def main():
    global IDIOMA
    for idioma in ("pt", "en"):
        IDIOMA = idioma
        pasta = SAIDA if idioma == "pt" else SAIDA / "en"
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, desenha in FIGURAS.items():
            fig = desenha()
            if fig.get_layout_engine() is None and nome not in ("fig-1-fluxo", "fig-2-rede"):
                fig.tight_layout()
            fig.savefig(pasta / f"{nome}.png", dpi=130, bbox_inches="tight", pad_inches=0.15)
            plt.close(fig)
    IDIOMA = "pt"


if __name__ == "__main__":
    main()
