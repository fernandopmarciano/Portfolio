"""Gera as figuras do artigo, em português e em inglês, a partir de dados/ (na vitrine)
ou de experiments/results/ (no repositório do projeto).

Uso: python figuras.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch

AQUI = Path(__file__).resolve().parent
VITRINE = (AQUI / "dados").exists()
DADOS = AQUI / ("dados" if VITRINE else "results")
SAIDA = AQUI / "figuras" if VITRINE else AQUI.parent / "assets" / "figuras"
LEGIT, FRAUD = "#257de0", "#dc3c3d"
MODELOS = {
    "LogisticRegression": ("#d64a8c", "D"),
    "RandomForest": ("#f47230", "s"),
    "XGBoost": ("#257de0", "o"),
    "LightGBM": ("#00b894", "^"),
}
CONJUNTOS = {"treino": ("#9c9c9c", "o"), "teste": ("#6a4ce2", "s"), "validacao": ("#191919", "D")}
VARIAVEIS = ["amount", "type_encoded", "hour", "dest_count", "dest_received", "dest_hours_since"]
PRINCIPAIS = ("base", "preparo", "sem_pesos")
IDIOMA = "pt"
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


def t(pt, en):
    return pt if IDIOMA == "pt" else en


def num(x, casas=1):
    s = f"{x:,.{casas}f}".replace("-", "\u2212")
    return s if IDIOMA == "en" else s.replace(",", "_").replace(".", ",").replace("_", ".")


def eixo(ax, casas, qual="y"):
    getattr(ax, f"{qual}axis").set_major_formatter(lambda v, _: num(v, casas))


def modelo(nome):
    return {
        "LogisticRegression": t("Regressão logística", "Logistic regression"),
        "RandomForest": "Random Forest",
    }.get(nome, nome)


def conjunto(nome):
    return {
        "treino": t("Treino", "Training"),
        "teste": t("Teste", "Test"),
        "validacao": t("Validação", "Validation"),
    }[nome]


def variavel(nome):
    return {
        "amount": t("Valor", "Amount"),
        "type_encoded": t("Tipo", "Type"),
        "hour": t("Hora do dia", "Hour of day"),
        "dest_count": t("Transações já recebidas", "Transactions received"),
        "dest_received": t("Valor já recebido", "Amount received"),
        "dest_hours_since": t("Horas desde a última", "Hours since the last"),
        "history": t("As três do destino", "The three recipient variables"),
    }[nome]


def erro():
    return t("média ± desvio-padrão de 10 treinos", "mean ± standard deviation of 10 trainings")


def escolha(medidas):
    d = medidas[(medidas["set"] == "teste") & medidas["config"].isin(PRINCIPAIS)]
    medias = d.groupby(["model", "config"])["pr_auc"].mean()
    config = {m: medias[m].idxmax() for m in MODELOS}
    return config, max(MODELOS, key=lambda m: medias[m, config[m]])


def adotadas(medidas):
    config, _ = escolha(medidas)
    return medidas[medidas["config"] == medidas["model"].map(config)]


def fig_fluxo(medidas):
    _, melhor = escolha(medidas)
    fig, ax = plt.subplots(figsize=(10.5, 8))
    ax.set(xlim=(0, 100), ylim=(0, 100))
    ax.axis("off")
    ax.set_title(t("Fluxo da análise", "Analysis flow"), weight="bold", pad=8)
    roxo, preto = dict(ec="#6a4ce2", fc="#f4f1fd"), dict(ec="#191919", fc="#eeeeee")

    def caixa(x, y, w, h, titulo, corpo, ec="#666666", fc="#f7f7f7"):
        forma = FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=1.4
        )
        ax.add_patch(forma)
        ax.text(x + w / 2, y + h - 2, titulo, ha="center", va="top", weight="bold", fontsize=11)
        ax.text(x + w / 2, y + h - 6, corpo, ha="center", va="top", fontsize=9.3, linespacing=1.4)

    def seta(a, b):
        ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.4))

    caixa(
        22,
        86,
        56,
        13,
        t("PaySim: 6.362.620 transações", "PaySim: 6,362,620 transactions"),
        t(
            "8.213 fraudes; colunas de saldo excluídas\nOrdenadas no tempo e divididas em 90% e 10%",
            "8,213 frauds; balance columns excluded\nSorted in time and split into 90% and 10%",
        ),
    )
    caixa(
        2,
        64,
        58,
        15,
        t("Treino/teste: primeiros 90%", "Training/test: first 90%"),
        t(
            "5.725.897 transações, 4.449 fraudes\nEstudo das variáveis de entrada\n10 folds sorteados por golpe",
            "5,725,897 transactions, 4,449 frauds\nStudy of the input variables\n10 folds drawn by scheme",
        ),
        **roxo,
    )
    caixa(
        68,
        64,
        30,
        15,
        t("Validação: últimos 10%", "Validation: last 10%"),
        t(
            "636.723 transações\n3.764 fraudes\nFora do treino e da escolha",
            "636,723 transactions\n3,764 frauds\nOut of training and choice",
        ),
        **preto,
    )
    caixa(
        2,
        41,
        58,
        17,
        t("Validação cruzada, 10 rodadas por modelo", "Cross-validation, 10 rounds per model"),
        t(
            "Treino: fraudes de 9 folds e 10% das legítimas\nTeste: o fold restante, inteiro\n"
            "4 modelos; preparo e pesos de classe comparados",
            "Training: frauds of 9 folds and 10% of the legitimate\nTest: the remaining fold, whole\n"
            "4 models; preparation and class weights compared",
        ),
        **roxo,
    )
    caixa(
        2,
        22,
        27,
        13,
        t("Escolha", "Choice"),
        t(f"Maior PR-AUC média\nno teste: {melhor}", f"Highest mean test\nPR-AUC: {melhor}"),
        **roxo,
    )
    caixa(
        33,
        22,
        27,
        13,
        t("Modelo final", "Final model"),
        t("Treinado com os\n10 folds", "Trained with the\n10 folds"),
        **roxo,
    )
    caixa(
        68,
        22,
        30,
        36,
        t("Medida na validação", "Validation measurement"),
        t(
            "10 treinos de cada modelo:\nmédia ± desvio-padrão\n\n\n\nModelo final:\numa única medida",
            "10 trainings of each model:\nmean ± standard deviation\n\n\n\nFinal model:\na single measurement",
        ),
        **preto,
    )
    caixa(
        2,
        1,
        96,
        14,
        t(
            "Validação externa: MoMTSim, 4.225.958 transações",
            "External validation: MoMTSim, 4,225,958 transactions",
        ),
        t(
            "Os mesmos 10 treinos de cada modelo, sem novo treino nem novo corte\n"
            "Comparação com a regra “toda transferência é fraude”",
            "The same 10 trainings of each model, with no retraining and no new threshold\n"
            "Comparison with the rule “every transfer is fraud”",
        ),
        **preto,
    )
    for a, b in [
        ((40, 86), (31, 79)),
        ((60, 86), (83, 79)),
        ((31, 64), (31, 58)),
        ((15, 41), (15, 35)),
        ((29, 28.5), (33, 28.5)),
        ((83, 64), (83, 58)),
        ((60, 49.5), (68, 49.5)),
        ((60, 28.5), (68, 28.5)),
        ((83, 22), (83, 15)),
    ]:
        seta(a, b)
    ax.text(64, 51, t("10 treinos", "10 trainings"), ha="center", fontsize=8.5)
    ax.text(64, 30, t("1 modelo", "1 model"), ha="center", fontsize=8.5)
    return fig


def fig_variaveis(dist):
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.4))
    de = {n: g.reset_index(drop=True) for n, g in dist.groupby("variable")}
    ax = axes[0, 0]
    tipos = {
        "CASH_IN": t("Depósito", "Cash in"),
        "CASH_OUT": t("Saque", "Cash out"),
        "DEBIT": t("Débito", "Debit"),
        "PAYMENT": t("Pagamento", "Payment"),
        "TRANSFER": t("Transferência", "Transfer"),
    }
    d = de["type"].set_index("value").loc[list(tipos)]
    taxa = 100 * d["fraud"] / (d["fraud"] + d["legit"])
    ax.bar(
        range(5),
        taxa,
        color=FRAUD,
        width=0.6,
        label=t(
            "Fraudes entre as transações do tipo", "Frauds among the transactions of the type"
        ),
    )
    for i, v in enumerate(taxa):
        ax.text(i, v + 0.01, num(v, 2) + "%", ha="center")
    ax.set_xticks(range(5), tipos.values(), fontsize=9.5)
    ax.set(
        xlabel=t("Tipo da transação", "Transaction type"),
        ylabel=t("Proporção de fraudes (%)", "Share of frauds (%)"),
        ylim=(0, 0.62),
    )
    ax.set_title(
        t("(a) Proporção de fraudes por tipo", "(a) Share of frauds by type"), fontsize=11
    )
    eixo(ax, 1)
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(axis="x", visible=False)

    ax = axes[0, 1]
    d = de["hour"].astype({"value": int}).sort_values("value")
    ax.semilogy(
        d["value"],
        d["legit"],
        color=LEGIT,
        marker="o",
        ms=5,
        lw=2,
        label=t("Legítimas", "Legitimate"),
    )
    ax.semilogy(
        d["value"], d["fraud"], color=FRAUD, marker="s", ms=5, lw=2, label=t("Fraudes", "Frauds")
    )
    ax.set_xticks(range(0, 24, 3))
    ax.set(
        xlabel=t("Hora do dia (h)", "Hour of day (h)"),
        ylabel=t("Transações (escala logarítmica)", "Transactions (log scale)"),
        ylim=(50, 5e6),
    )
    ax.set_title(
        t("(b) Transações por hora do dia", "(b) Transactions by hour of day"), fontsize=11
    )
    ax.legend(loc="upper left", ncol=2, fontsize=9)

    def partes(ax, nome, passo):
        d = de[nome].astype({"value": float})
        d = d[np.isfinite(d["value"])]
        for coluna, cor, rotulo in (
            ("legit", LEGIT, t("Legítimas", "Legitimate")),
            ("fraud", FRAUD, t("Fraudes", "Frauds")),
        ):
            fatia = 100 * d[coluna] / de[nome][coluna].sum()
            ax.stairs(
                fatia,
                [*d["value"], d["value"].iloc[-1] + passo],
                color=cor,
                lw=2,
                fill=True,
                alpha=0.18,
            )
            ax.stairs(
                fatia, [*d["value"], d["value"].iloc[-1] + passo], color=cor, lw=2, label=rotulo
            )

    ax = axes[1, 0]
    partes(ax, "amount", 0.25)
    ax.set_xlim(1.5, 7.5)
    ax.set_xticks(range(2, 8), [f"$10^{i}$" for i in range(2, 8)])
    ax.set(
        xlabel=t(
            "Valor (unidade monetária do PaySim, escala logarítmica)",
            "Amount (PaySim currency unit, log scale)",
        ),
        ylabel=t("Transações da classe (%)", "Transactions of the class (%)"),
    )
    ax.set_title(t("(c) Valor da transação", "(c) Transaction amount"), fontsize=11)
    ax.legend(loc="upper left", fontsize=9)
    return fig, axes[1, 1]


def fig_entrada(dist, bases):
    fig, ax = fig_variaveis(dist)
    linhas = [("PaySim", 0), ("PaySim", 1), ("MoMTSim", 0), ("MoMTSim", 1)]
    d = bases[bases["variable"] == "dest_count"].set_index(["base", "fraud"])
    for i, chave in enumerate(linhas):
        r, cor = d.loc[chave], FRAUD if chave[1] else LEGIT
        y = 3 - i
        ax.plot(
            [r["q5"], r["q95"]],
            [y, y],
            color=cor,
            lw=2,
            label=t("Percentis 5 a 95", "Percentiles 5 to 95") if i == 0 else None,
        )
        ax.plot(
            [r["q25"], r["q75"]],
            [y, y],
            color=cor,
            lw=9,
            alpha=0.45,
            solid_capstyle="butt",
            label=t("Percentis 25 a 75", "Percentiles 25 to 75") if i == 0 else None,
        )
        ax.plot(
            r["q50"],
            y,
            "o",
            color=cor,
            mec="white",
            ms=9,
            label=t("Mediana", "Median") if i == 0 else None,
        )
    nomes = {0: t("legítimas", "legitimate"), 1: t("fraudes", "frauds")}
    ax.set_yticks(range(3, -1, -1), [f"{b},\n{nomes[f]}" for b, f in linhas], fontsize=9.5)
    ax.set_ylim(-0.6, 3.6)
    ax.set(
        xlabel=t(
            "Transações já recebidas pela conta de destino",
            "Transactions already received by the recipient",
        ),
        ylabel=t("Base e classe", "Dataset and class"),
    )
    ax.set_title(
        t(
            "(d) Passado da conta de destino, só transferências",
            "(d) Recipient history, transfers only",
        ),
        fontsize=11,
    )
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(axis="y", visible=False)
    fig.suptitle(
        t(
            "Fraudes e transações legítimas nas variáveis de entrada",
            "Frauds and legitimate transactions in the input variables",
        ),
        weight="bold",
    )
    fig.tight_layout()
    return fig


def fig_relacoes(var, corr):
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5), gridspec_kw=dict(width_ratios=[1, 1.15]))
    ax, v = axes[0], var.set_index("variable")
    for j, (escopo, cor, m, rotulo) in enumerate(
        (
            ("all", "#6a4ce2", "s", t("Todas as transações", "All transactions")),
            (
                "move",
                "#191919",
                "D",
                t("Só transferências e saques", "Transfers and cash outs only"),
            ),
        )
    ):
        ax.plot(
            v.loc[VARIAVEIS, f"roc_auc_{escopo}"],
            np.arange(5, -1, -1) + 0.12 - 0.24 * j,
            m,
            color=cor,
            ms=8,
            mec="white",
            label=rotulo,
        )
    ax.axvline(0.5, color="#444444", ls="--", lw=1.4, label=t("Sorteio", "Random"))
    ax.set_yticks(range(5, -1, -1), [variavel(n) for n in VARIAVEIS])
    ax.set(
        xlabel=t(
            "ROC-AUC da variável sozinha (adimensional)",
            "ROC-AUC of the variable alone (dimensionless)",
        ),
        ylabel=t("Variável", "Variable"),
        xlim=(0.47, 0.92),
    )
    ax.set_title(
        t("(a) Separação entre fraudes e legítimas", "(a) Separation of frauds and legitimate"),
        fontsize=11,
    )
    eixo(ax, 1, "x")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.15), ncol=3, fontsize=9)
    ax, m = axes[1], corr.set_index(corr.columns[0]).loc[VARIAVEIS, VARIAVEIS].to_numpy()
    cores = LinearSegmentedColormap.from_list("sinal", ["#b5531c", "#f7f7f7", "#1b64be"])
    imagem = ax.imshow(m, cmap=cores, vmin=-1, vmax=1, aspect="auto")
    for i in range(6):
        for j in range(6):
            ax.text(
                j,
                i,
                num(m[i, j], 2),
                ha="center",
                va="center",
                color="white" if abs(m[i, j]) > 0.6 else "#191919",
            )
    curtos = [variavel(n).replace(" ", "\n", 1) for n in VARIAVEIS]
    ax.set_xticks(range(6), [variavel(n).replace(" ", "\n") for n in VARIAVEIS], fontsize=8)
    ax.set_yticks(range(6), curtos, fontsize=8.5)
    ax.set(xlabel=t("Variável", "Variable"), ylabel=t("Variável", "Variable"))
    ax.set_title(
        t("(b) Correlação entre as variáveis", "(b) Correlation between the variables"),
        fontsize=11,
    )
    ax.grid(False)
    barra = fig.colorbar(
        imagem,
        ax=ax,
        ticks=[-1, 0, 1],
        label=t("Correlação de Spearman (adimensional)", "Spearman correlation (dimensionless)"),
    )
    barra.outline.set_visible(False)
    fig.suptitle(
        t("Informação e redundância das variáveis", "Information and redundancy of the variables"),
        weight="bold",
    )
    fig.tight_layout()
    return fig


def fig_tecnicas(medidas):
    d = medidas[medidas["set"] == "teste"].pivot(
        index=["model", "fold"], columns="config", values="pr_auc"
    )
    preparada = (
        d.loc["LogisticRegression", "preparo"].mean() > d.loc["LogisticRegression", "base"].mean()
    )
    ganhos = {
        t("Preparo\n(regressão logística)", "Preparation\n(logistic regression)"): (
            "LogisticRegression",
            "preparo",
            "base",
        ),
        **{
            t(f"Sem pesos\n({modelo(m)})", f"No weights\n({modelo(m)})")
            .replace("Regressão", "regressão")
            .replace("Logistic", "logistic"): (
                m,
                "sem_pesos",
                "preparo" if m == "LogisticRegression" and preparada else "base",
            )
            for m in MODELOS
        },
    }
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.axvline(
        0, color="#191919", ls="--", lw=1.4, label=t("Sem a técnica", "Without the technique")
    )
    for i, (m, novo, antes) in enumerate(ganhos.values()):
        g = (d[novo] - d[antes]).loc[m]
        ax.errorbar(
            g.mean(),
            len(ganhos) - 1 - i,
            xerr=g.std(ddof=1),
            color="#6a4ce2",
            marker="s",
            ms=8,
            lw=2,
            mec="white",
            label=(
                t(
                    "Diferença por fold: média ± desvio-padrão",
                    "Difference per fold: mean ± standard deviation",
                )
                if i == 0
                else None
            ),
        )
        ax.text(
            g.mean(),
            len(ganhos) - 1 - i + 0.22,
            ("+" if g.mean() > 0 else "") + num(g.mean(), 3),
            ha="center",
            fontsize=9.5,
            bbox=dict(fc="white", ec="none", pad=1),
        )
    ax.set_yticks(range(len(ganhos) - 1, -1, -1), ganhos)
    ax.set_ylim(-0.6, len(ganhos) - 0.4)
    ax.set(
        xlabel=t(
            "Mudança na PR-AUC do teste (adimensional)", "Change in test PR-AUC (dimensionless)"
        ),
        ylabel=t("Técnica e modelo", "Technique and model"),
    )
    ax.set_title(
        t("Efeito de cada técnica no teste", "Effect of each technique on the test"), weight="bold"
    )
    eixo(ax, 2, "x")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.14), ncol=2)
    fig.tight_layout()
    return fig


def pontos(ax, d, coluna, rotulos=True):
    ordem = list(MODELOS)
    for passo, (c, (cor, m)) in zip((0.22, 0, -0.22), CONJUNTOS.items()):
        g = d[d["set"] == c].groupby("model")[coluna].agg(["mean", "std"]).loc[ordem]
        ax.errorbar(
            g["mean"],
            np.arange(3, -1, -1) + passo,
            xerr=g["std"],
            color=cor,
            marker=m,
            ms=7.5,
            lw=0,
            elinewidth=2,
            mec="white",
            label=f"{conjunto(c)} ({erro()})",
        )
    ax.set_yticks(range(3, -1, -1), [modelo(m) for m in ordem])
    ax.set_ylabel(t("Modelo", "Model"))
    ax.grid(axis="y", visible=False)


def fig_modelos(medidas):
    d = adotadas(medidas)
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.9))
    for ax, coluna, titulo, rotulo, casas in (
        (
            axes[0],
            "pr_auc",
            t("(a) PR-AUC", "(a) PR-AUC"),
            t("PR-AUC (adimensional; maior é melhor)", "PR-AUC (dimensionless; higher is better)"),
            1,
        ),
        (
            axes[1],
            "roc_auc",
            t("(b) ROC-AUC", "(b) ROC-AUC"),
            t(
                "ROC-AUC (adimensional; maior é melhor)",
                "ROC-AUC (dimensionless; higher is better)",
            ),
            2,
        ),
        (
            axes[2],
            "brier_skill",
            t("(c) Índice de Brier", "(c) Brier skill score"),
            t("Índice de Brier (adim.; maior é melhor)", "Brier skill score (higher is better)"),
            1,
        ),
    ):
        pontos(ax, d, coluna)
        ax.set_xlabel(rotulo, fontsize=10)
        ax.set_title(titulo, fontsize=11)
        if coluna == "roc_auc":
            ax.set_xticks([0.88, 0.92, 0.96, 1])
        eixo(ax, casas, "x")
    fig.suptitle(
        t(
            "Desempenho dos modelos em treino, teste e validação",
            "Model performance in training, test and validation",
        ),
        weight="bold",
    )
    fig.tight_layout()
    h, r = axes[0].get_legend_handles_labels()
    fig.legend(h, r, loc="upper center", bbox_to_anchor=(0.5, 0.01), ncol=3, fontsize=9.5)
    return fig


def fig_curvas(curvas):
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), sharey=True)
    for ax, c, prev, letra in (
        (axes[0], "teste", 4449 / 5725897, "a"),
        (axes[1], "validacao", 3764 / 636723, "b"),
    ):
        for m, (cor, marca) in MODELOS.items():
            g = curvas[(curvas["model"] == m) & (curvas["set"] == c)].sort_values("recall")
            x, y, s = 100 * g["recall"], 100 * g["mean"], 100 * g["std"]
            ax.plot(
                x,
                y,
                color=cor,
                lw=2,
                marker=marca,
                markevery=(4, 20),
                ms=6,
                mec="white",
                label=modelo(m),
            )
            ax.fill_between(x, y - s, y + s, color=cor, alpha=0.18, lw=0)
        ax.axhline(100 * prev, color="#444444", ls="--", lw=1.4, label=t("Sorteio", "Random"))
        ax.set(
            xlabel=t("Recall: fraudes encontradas (%)", "Recall: frauds found (%)"),
            xlim=(0, 100),
            ylim=(-2, 103),
        )
        ax.set_title(f"({letra}) {conjunto(c)}", fontsize=11)
    axes[0].set_ylabel(t("Precisão: alertas corretos (%)", "Precision: correct alerts (%)"))
    fig.suptitle(
        t("Precisão e recall para todos os cortes", "Precision and recall for every threshold"),
        weight="bold",
    )
    fig.tight_layout()
    h, r = axes[0].get_legend_handles_labels()
    h.append(plt.Rectangle((0, 0), 1, 1, fc="#444444", alpha=0.18))
    r.append(t("± desvio-padrão de 10 treinos", "± standard deviation of 10 trainings"))
    fig.legend(h, r, loc="upper center", bbox_to_anchor=(0.5, 0.01), ncol=6, fontsize=9.5)
    return fig


def fig_importancia(imp, melhor):
    ordem = imp.groupby("variable")["drop"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    g = imp.groupby("variable")["drop"].agg(["mean", "std"]).loc[ordem.index]
    ax.barh(
        range(len(g)),
        g["mean"],
        xerr=g["std"],
        color="#6a4ce2",
        height=0.6,
        error_kw=dict(ecolor="#191919", capsize=4, lw=1.6),
        label=t(
            "Teste: média ± desvio-padrão de 10 treinos",
            "Test: mean ± standard deviation of 10 trainings",
        ),
    )
    ax.set_yticks(range(len(g)), [variavel(v) for v in g.index])
    ax.set(
        xlabel=t("Queda da PR-AUC no teste (adimensional)", "Drop in test PR-AUC (dimensionless)"),
        ylabel=t("Variável embaralhada", "Shuffled variable"),
    )
    ax.set_title(
        t(f"Importância das variáveis no {melhor}", f"Variable importance in {melhor}"),
        weight="bold",
    )
    eixo(ax, 2, "x")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", fontsize=9.5)
    fig.tight_layout()
    return fig


def fig_conjuntos(folds):
    nomes = {
        "basico": t("Básico", "Basic"),
        "historico": t("Histórico\n(principal)", "History\n(main)"),
        "par": t("Histórico\ne par", "History\nand pair"),
        "saldos": t("Com saldos\n(vazamento)", "With balances\n(leakage)"),
    }
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5), sharey=True)
    for ax, c, letra in zip(axes, ("teste", "validacao"), "ab"):
        for j, (m, (cor, marca)) in enumerate(MODELOS.items()):
            g = (
                folds[(folds["set"] == c) & (folds["model"] == m)]
                .groupby("features")["pr_auc"]
                .agg(["mean", "std"])
                .loc[list(nomes)]
            )
            ax.errorbar(
                np.arange(4) + (j - 1.5) * 0.14,
                g["mean"],
                yerr=g["std"],
                color=cor,
                marker=marca,
                ms=8,
                lw=0,
                elinewidth=2,
                mec="white",
                label=modelo(m),
            )
        ax.axvspan(
            2.5,
            3.5,
            color="#dc3c3d",
            alpha=0.07,
            lw=0,
            label=t("Usa colunas que revelam a fraude", "Uses columns that reveal the fraud"),
        )
        ax.set_xticks(range(4), nomes.values())
        ax.set(
            xlabel=t("Conjunto de variáveis", "Set of variables"),
            ylim=(-0.03, 1.05),
            xlim=(-0.5, 3.5),
        )
        ax.set_title(f"({letra}) {conjunto(c)}", fontsize=11)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel(t("PR-AUC (adimensional)", "PR-AUC (dimensionless)"))
    eixo(axes[0], 1)
    fig.suptitle(
        t(
            "PR-AUC por conjunto de variáveis (média ± desvio-padrão de 10 treinos)",
            "PR-AUC by set of variables (mean ± standard deviation of 10 trainings)",
        ),
        weight="bold",
    )
    fig.tight_layout()
    h, r = axes[0].get_legend_handles_labels()
    fig.legend(h, r, loc="upper center", bbox_to_anchor=(0.5, 0.01), ncol=5, fontsize=9.5)
    return fig


def fig_quantidade(medidas, melhor):
    config = escolha(medidas)[0][melhor]
    d = medidas[
        (medidas["model"] == melhor)
        & medidas["config"].isin([config, "fracao1", "fracao3", "fracao30"])
    ].copy()
    d["x"] = d["config"].map({config: 10, "fracao1": 1, "fracao3": 3, "fracao30": 30})
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.2), sharey=True)
    for ax, (c, (cor, marca)) in zip(axes, CONJUNTOS.items()):
        g = d[d["set"] == c].groupby("x")["pr_auc"].agg(["mean", "std"])
        ax.plot(
            g.index,
            g["mean"],
            color=cor,
            marker=marca,
            lw=2,
            ms=7,
            mec="white",
            label=t("Média de 10 treinos", "Mean of 10 trainings"),
        )
        ax.fill_between(
            g.index,
            g["mean"] - g["std"],
            g["mean"] + g["std"],
            color=cor,
            alpha=0.18,
            lw=0,
            label=t("± desvio-padrão", "± standard deviation"),
        )
        ax.set_xscale("log")
        ax.set_xticks([1, 3, 10, 30], ["1", "3", "10", "30"])
        ax.minorticks_off()
        ax.set_xlabel(
            t(
                "Legítimas usadas no treino (%, escala log.)",
                "Legitimate used in training (%, log scale)",
            ),
            fontsize=10,
        )
        ax.set_title(conjunto(c), fontsize=11)
        ax.legend(loc="lower right" if c != "treino" else "lower left", fontsize=9)
    axes[0].set_ylabel(t("PR-AUC (adimensional)", "PR-AUC (dimensionless)"))
    axes[0].set_yticks(np.arange(0.4, 0.61, 0.05))
    eixo(axes[0], 2)
    fig.suptitle(
        t(
            f"PR-AUC do {melhor} e quantidade de transações legítimas no treino",
            f"{melhor} PR-AUC and amount of legitimate transactions in training",
        ),
        weight="bold",
    )
    fig.tight_layout()
    return fig


def fig_externa(ext):
    fig, ax = plt.subplots(figsize=(10, 4.8))
    regra = ext[ext["model"] == "TransferRule"].iloc[0]
    for passo, coluna, cor, m, rotulo in (
        (0.14, "roc_auc", "#6a4ce2", "s", t("Todas as transações", "All transactions")),
        (-0.14, "roc_auc_transfer", "#191919", "D", t("Só transferências", "Transfers only")),
    ):
        g = ext[ext["fold"] > 0].groupby("model")[coluna].agg(["mean", "std"]).loc[list(MODELOS)]
        ax.errorbar(
            g["mean"],
            np.arange(3, -1, -1) + passo,
            xerr=g["std"],
            color=cor,
            marker=m,
            ms=8,
            lw=0,
            elinewidth=2,
            mec="white",
            label=f"{rotulo} ({erro()})",
        )
    ax.axvline(
        regra["roc_auc"],
        color=FRAUD,
        lw=2,
        label=t(
            "Regra “toda transferência é fraude”, todas as transações",
            "Rule “every transfer is fraud”, all transactions",
        ),
    )
    ax.axvline(0.5, color="#444444", ls="--", lw=1.4, label=t("Sorteio", "Random"))
    ax.set_yticks(range(3, -1, -1), [modelo(m) for m in MODELOS])
    ax.set(
        xlabel=t(
            "ROC-AUC no MoMTSim (adimensional; maior é melhor)",
            "ROC-AUC on MoMTSim (dimensionless; higher is better)",
        ),
        ylabel=t("Modelo", "Model"),
    )
    ax.set_title(
        t("Validação externa no MoMTSim", "External validation on MoMTSim"), weight="bold"
    )
    eixo(ax, 1, "x")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.14), ncol=1, fontsize=9.5)
    fig.tight_layout()
    return fig


def main():
    global IDIOMA
    nomes = "medidas curvas_pr importancia distribuicoes variaveis correlacao bases sem_saldos_cv10 validacao_externa"
    d = {n: pd.read_csv(DADOS / f"{n}.csv") for n in nomes.split()}
    _, melhor = escolha(d["medidas"])
    for IDIOMA in ("pt", "en"):
        figuras = {
            "fig-1-fluxo": fig_fluxo(d["medidas"]),
            "fig-2-variaveis": fig_entrada(d["distribuicoes"], d["bases"]),
            "fig-3-relacoes": fig_relacoes(d["variaveis"], d["correlacao"]),
            "fig-4-tecnicas": fig_tecnicas(d["medidas"]),
            "fig-5-modelos": fig_modelos(d["medidas"]),
            "fig-6-precisao-recall": fig_curvas(d["curvas_pr"]),
            "fig-7-importancia": fig_importancia(d["importancia"], melhor),
            "fig-9-conjuntos-de-variaveis": fig_conjuntos(d["sem_saldos_cv10"]),
            "fig-8-quantidade-de-legitimas": fig_quantidade(d["medidas"], melhor),
            "fig-10-validacao-externa": fig_externa(d["validacao_externa"]),
        }
        pasta = SAIDA / ("" if IDIOMA == "pt" else "en")
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, figura in figuras.items():
            figura.savefig(pasta / f"{nome}.png", dpi=150, bbox_inches="tight")
            plt.close(figura)


if __name__ == "__main__":
    main()
