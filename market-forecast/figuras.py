"""Figuras do artigo, em portugues e ingles, a partir dos resumos em CSV.

Uso: python figuras.py   (le resultados/ no repo, ou dados/ na pagina do Portfolio)
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

AQUI = Path(__file__).resolve().parent
NO_REPO = (AQUI / "resultados").exists()
DADOS = AQUI / ("resultados" if NO_REPO else "dados")
SAIDA = AQUI.parents[1] / "docs" / "artigo" / "figuras" if NO_REPO else AQUI / "figuras"
CORES = {"XGBoost": "#0072B2", "LightGBM": "#E69F00", "CatBoost": "#009E73"}
MARCAS = {"XGBoost": "o", "LightGBM": "s", "CatBoost": "D"}
CINZA, VERMELHO = "#555555", "#c0392b"
IDIOMA = "pt"
ALVOS = {
    "intradia": ("Pregão", "Trading\nday"),
    "intradia_macro": ("Pregão, com\nmercado externo", "Trading day,\nforeign\nmarkets"),
    "noite": ("Noite", "Overnight"),
    "dia": ("Dia inteiro", "Full day"),
}
ATRIBUTOS = {
    "Prev_Return": ("Retorno da véspera", "Previous return"),
    "Prev_Range": ("Amplitude da véspera", "Previous range"),
    "Volume_Change": ("Variação do volume", "Volume change"),
    "Prev_RSI": ("RSI", "RSI"),
    "Prev_MACD": ("MACD", "MACD"),
    "Prev_MACD_H": ("Histograma do MACD", "MACD histogram"),
    "Prev_BB_Width": ("Largura das bandas", "Band width"),
    "Prev_Volatility": ("Volatilidade, 30 dias", "Volatility, 30 days"),
    "Price_vs_MA7": ("Distância à média de 7", "Distance to 7-day mean"),
    "Price_vs_MA21": ("Distância à média de 21", "Distance to 21-day mean"),
    "Price_vs_MA50": ("Distância à média de 50", "Distance to 50-day mean"),
    "Momentum_3d": ("Retorno de 3 dias", "3-day return"),
    "Momentum_5d": ("Retorno de 5 dias", "5-day return"),
    "Gap_Open": ("Salto da abertura", "Opening gap"),
    "VIX_Level": ("VIX", "VIX"),
    "VIX_Change": ("Variação do VIX", "VIX change"),
    "DXY_Change": ("Variação do dólar", "Dollar change"),
    "SP500_Return": ("Retorno do S&P 500", "S&P 500 return"),
    "SP500_Momentum": ("S&P 500, 5 dias", "S&P 500, 5 days"),
}
plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False})
plt.rcParams.update({"axes.axisbelow": True, "legend.frameon": False})


def t(pt, en):
    return pt if IDIOMA == "pt" else en


def eixo(ax, casas, qual="y"):
    def texto(x, _):
        s = f"{x:.{casas}f}".replace("-", "−")
        return s.replace(".", ",") if IDIOMA == "pt" else s

    getattr(ax, f"{qual}axis").set_major_formatter(texto)
    ax.grid(axis=qual, color="#e3e3e3", lw=0.8)


def ler(nome):
    return pd.read_csv(DADOS / f"{nome}.csv")


def titulo(ax, texto):
    ax.set_title(texto, weight="bold", fontsize=12.5)


def fig_janela():
    """O que o modelo conhece em cada decisao, e a divisao do periodo."""
    fig, ax = plt.subplots(figsize=(9.5, 3.9))
    treino, prever, val = "#9ec5ea", VERMELHO, "#b7dfc9"
    passos = [(2017.27, 0), (2018.5, 1), (2021.5, 2), (2025.6, 3)]
    ax.axvspan(2025, 2027, color=val, alpha=0.55, lw=0)
    for x, i in passos:
        ax.add_patch(Rectangle((2016, 3 - i), x - 2016, 0.6, color=treino, lw=0))
        ax.add_patch(Rectangle((x, 3 - i), 0.07, 0.6, color=prever, lw=0))
        ax.text(x + 0.14, 3.3 - i, t("dia previsto", "predicted day"), va="center", fontsize=9)
    ax.text(2021.1, 4.05, t("Teste", "Test"), ha="center", weight="bold")
    ax.text(2026, 4.05, t("Validação", "Validation"), ha="center", weight="bold")
    ax.axvline(2017.27, color=CINZA, lw=1, ls=":")
    ax.set(xlim=(2016, 2027), ylim=(-0.25, 4.5), yticks=[3.3 - i for _, i in passos])
    ax.set_yticklabels([t("primeiro dia", "first day"), "2018", "2021", "2025"])
    ax.set_xticks(range(2016, 2028))
    ax.set_xlabel(t("Ano", "Year"))
    ax.set_ylabel(t("Dia da decisão", "Decision day"))
    titulo(ax, t("Treino refeito a cada dia", "Training repeated every day"))
    itens = [(treino, t("Dias de treino", "Training days")), (prever, t("Dia previsto", "Predicted day"))]
    ax.legend([Rectangle((0, 0), 1, 1, color=c) for c, _ in itens], [n for _, n in itens],
              loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)
    return fig


def fig_abertura():
    d = ler("abertura")
    fig, eixos = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    nomes = (("indice", t("Índice (^BVSP)", "Index (^BVSP)"), VERMELHO), ("fundo", "BOVA11", "#0072B2"))
    for ax, (serie, nome, cor) in zip(eixos, nomes, strict=True):
        x = d[d.serie == serie]
        ax.bar(x.centro, 100 * x.dias / x.dias.sum(), 0.1, color=cor)
        titulo(ax, nome)
        ax.set_xlabel(t("Abertura em relação ao fechamento anterior (%)", "Open relative to previous close (%)"))
        eixo(ax, 0, "y")
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "−"))
    eixos[0].set_ylabel(t("Dias de teste (%)", "Test days (%)"))
    fig.suptitle(t("Salto entre o fechamento e a abertura", "Gap between close and open"), weight="bold", fontsize=13)
    fig.subplots_adjust(top=0.82)
    return fig


def fig_atributos():
    d = ler("atributos")
    fig, ax = plt.subplots(figsize=(9.5, 7))
    for i, a in enumerate(ATRIBUTOS):
        v = d[d.atributo == a].sort_values("ano")
        ax.scatter(v.rho, [i] * len(v), s=22, color="#9ec5ea", zorder=2,
                   label=t("Um ano (2017 a 2024)", "One year (2017 to 2024)") if i == 0 else None)
        ax.errorbar(v.rho.mean(), i, xerr=v.rho.std(ddof=1), fmt="o", color="#0b3c6f", capsize=3, zorder=3,
                    label=t("Média ± desvio-padrão dos anos", "Mean ± standard deviation of years") if i == 0 else None)
    ax.axvline(0, color=CINZA, lw=1)
    ax.set_yticks(range(len(ATRIBUTOS)), [t(*n) for n in ATRIBUTOS.values()])
    ax.set_ylim(len(ATRIBUTOS) - 0.4, -0.6)
    ax.set_xticks(np.arange(-0.2, 0.21, 0.1))
    eixo(ax, 1, "x")
    ax.set_xlabel(t("Correlação de Spearman com o retorno do pregão (de −1 a 1)",
                    "Spearman correlation with the trading-day return (−1 to 1)"))
    ax.set_ylabel(t("Atributo", "Feature"))
    titulo(ax, t("Relação de cada atributo com o retorno", "Relation of each feature to the return"))
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.09), ncol=2)
    return fig


def pontos(ax, d, coluna, escala=1):
    for j, m in enumerate(CORES):
        v = [escala * d[(d.alvo == a) & (d.modelo == m)][coluna].to_numpy() for a in ALVOS]
        x = np.arange(len(ALVOS)) + (j - 1) * 0.2
        ax.errorbar(x, [k.mean() for k in v], yerr=[k.std(ddof=1) for k in v], fmt=MARCAS[m],
                    color=CORES[m], capsize=3, ms=6, label=m)
    ax.set_xticks(range(len(ALVOS)), [t(*n) for n in ALVOS.values()], fontsize=9)


def fig_acerto():
    d = ler("treinos")
    fig, eixos = plt.subplots(1, 3, figsize=(13, 4.3), sharey=True)
    partes = (
        ("acerto_treino", None, t("Treino", "Training")),
        ("acerto_teste", "base_teste", t("Teste, 2017 a 2024", "Test, 2017 to 2024")),
        ("acerto_val", "base_val", t("Validação, 2025 e 2026", "Validation, 2025 and 2026")),
    )
    for ax, (coluna, base, nome) in zip(eixos, partes, strict=True):
        pontos(ax, d, coluna, 100)
        if base:
            for i, a in enumerate(ALVOS):
                b = 100 * d[d.alvo == a][base].iloc[0]
                ax.plot([i - 0.36, i + 0.36], [b, b], color="#222222", lw=1.8,
                        label=t("Aposta fixa", "Fixed bet") if i == 0 else None)
        eixo(ax, 0)
        titulo(ax, nome)
        ax.set_xlabel(t("Operação", "Trade"))
        ax.set_ylim(45, 100)
    eixos[0].set_ylabel(t("Acerto (% dos dias)", "Accuracy (% of days)"))
    fig.legend(*eixos[1].get_legend_handles_labels(), loc="lower center", ncol=4)
    fig.suptitle(t("Acerto no treino, no teste e na validação", "Accuracy in training, test and validation"),
                 weight="bold", fontsize=13)
    fig.subplots_adjust(bottom=0.27, wspace=0.08, top=0.86)
    return fig


def fig_sharpe():
    d, a = ler("treinos"), ler("apostas")
    fig, eixos = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    for ax, coluna, nome in (
        (eixos[0], "sharpe_sem_custo", t("Sem custo", "Without cost")),
        (eixos[1], "sharpe", t("Com custo de 0,10% por operação", "With a cost of 0.10% per trade")),
    ):
        pontos(ax, d, f"{coluna}_teste")
        fixo = a[a.periodo == "teste"].set_index("alvo")[coluna]
        for i, alvo in enumerate(ALVOS):
            b = fixo[alvo.split("_")[0]]
            ax.plot([i - 0.36, i + 0.36], [b, b], color="#222222", lw=1.8,
                    label=t("Comprar todos os dias", "Buying every day") if i == 0 else None)
        ax.axhline(0, color=CINZA, lw=0.9, ls=":")
        eixo(ax, 1)
        titulo(ax, nome)
        ax.set_xlabel(t("Operação", "Trade"))
    eixos[0].set_ylabel(t("Índice de Sharpe anual (sem unidade)", "Annual Sharpe ratio (unitless)"))
    fig.legend(*eixos[0].get_legend_handles_labels(), loc="lower center", ncol=4)
    fig.suptitle(t("Índice de Sharpe no teste", "Sharpe ratio in the test"), weight="bold", fontsize=13)
    fig.subplots_adjust(bottom=0.27, wspace=0.06, top=0.86)
    return fig


def fig_anos():
    d = ler("anos")
    d = d[d.alvo == "intradia"]
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    ax.axvspan(2024.5, 2026.4, color="#b7dfc9", alpha=0.55, lw=0)
    for m, cor in CORES.items():
        g = 100 * d[d.modelo == m].pivot(index="ano", columns="semente", values="ganho")
        media, dp = g.mean(axis=1), g.std(axis=1, ddof=1)
        ax.plot(g.index, media, marker=MARCAS[m], color=cor, label=m)
        ax.fill_between(g.index, media - dp, media + dp, color=cor, alpha=0.18, lw=0)
    ax.axhline(0, color="#222222", lw=1.4, label=t("Aposta fixa", "Fixed bet"))
    topo = ax.get_ylim()[1]
    ax.text(2020.5, topo, t("Teste", "Test"), ha="center", va="top", weight="bold")
    ax.text(2025.5, topo, t("Validação", "Validation"), ha="center", va="top", weight="bold")
    ax.set_xticks(range(2017, 2027))
    ax.set_xlim(2016.7, 2026.4)
    ax.set_yticks(range(-10, 6, 5))
    eixo(ax, 0)
    ax.set_xlabel(t("Ano", "Year"))
    ax.set_ylabel(t("Acerto acima da aposta fixa\n(pontos percentuais)", "Accuracy above the fixed bet\n(percentage points)"))
    titulo(ax, t("Diferença para a aposta fixa, ano a ano (pregão)", "Difference from the fixed bet, year by year (trading day)"))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=4)
    return fig


FIGURAS = {
    "fig-2-janela": fig_janela,
    "fig-3-abertura": fig_abertura,
    "fig-1-atributos": fig_atributos,
    "fig-4-acerto": fig_acerto,
    "fig-5-anos": fig_anos,
    "fig-6-sharpe": fig_sharpe,
}


def main():
    global IDIOMA
    for idioma, pasta in (("pt", SAIDA), ("en", SAIDA / "en")):
        IDIOMA = idioma
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, f in FIGURAS.items():
            f().savefig(pasta / f"{nome}.png", dpi=120, bbox_inches="tight", facecolor="white")
            plt.close("all")
    IDIOMA = "pt"


if __name__ == "__main__":
    main()
