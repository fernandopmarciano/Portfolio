"""Desenha o caminho de uma mensagem no Hermes. Uso: python figuras.py"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

SAIDA = Path(__file__).resolve().parent / "figuras"
CINZA, AZUL, VERDE, LARANJA = "#666666", "#247ce0", "#00a37a", "#f3722c"
FUNDO = {CINZA: "#f7f7f7", AZUL: "#edf4fd", VERDE: "#e6f6f1", LARANJA: "#fef2ec"}


def caixa(ax, x, y, w, h, titulo, corpo, cor):
    ax.add_patch(
        FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", ec=cor, fc=FUNDO[cor], lw=1.6)
    )
    ax.text(x + w / 2, y + h - 4, titulo, ha="center", va="center", weight="bold", fontsize=11)
    ax.text(x + w / 2, y + (h - 6) / 2, corpo, ha="center", va="center", fontsize=9.5, linespacing=1.35)


def seta(ax, pontos, texto="", em=None):
    xs, ys = zip(*pontos, strict=True)
    ax.plot(xs[:-1], ys[:-1], color="#444444", lw=1.5)
    ax.annotate("", pontos[-1], pontos[-2], arrowprops={"arrowstyle": "-|>", "color": "#444444", "lw": 1.5, "shrinkA": 0})
    if texto:
        ax.text(*em, texto, fontsize=9.5, ha="center", va="bottom")


def fluxo(t):
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    ax.set(xlim=(0, 105), ylim=(0, 60))
    ax.axis("off")
    ax.set_title(t("Caminho de uma mensagem no Hermes", "Path of a message in Hermes"), weight="bold", fontsize=14)
    legenda = [
        (1, AZUL, t("Regras escritas em código", "Rules written in code")),
        (35, VERDE, t("Banco de dados", "Database")),
        (59, LARANJA, t("Modelo de linguagem", "Language model")),
    ]
    for x, cor, nome in legenda:
        ax.add_patch(Rectangle((x, 54), 2.4, 2.4, color=cor))
        ax.text(x + 3.6, 55.2, nome, va="center", fontsize=10)
    caixa(ax, 1, 27, 17, 15, "Telegram", t("mensagem\nem um tópico", "message\nin a topic"), CINZA)
    caixa(ax, 27, 27, 19, 15, t("Roteador", "Router"), t("escolhe pelo\ntópico", "chooses by\ntopic"), AZUL)
    caixa(ax, 60, 34, 19, 15, t("Analisador", "Parser"), t("valor, categoria\ne descrição", "amount, category\nand description"), AZUL)
    caixa(ax, 88, 34, 16, 15, "SQLite", t("gasto\nregistrado", "expense\nrecorded"), VERDE)
    caixa(ax, 60, 10, 44, 14, t("Modelo", "Model"), t("responde à mensagem ou\nconfirma o gasto já registrado", "answers the message or\nconfirms the recorded expense"), LARANJA)
    seta(ax, [(18, 34.5), (27, 34.5)])
    seta(ax, [(46, 39), (60, 39)], t("gastos", "expenses"), (53, 39.7))
    seta(ax, [(36.5, 27), (36.5, 17), (60, 17)], t("outros tópicos", "other topics"), (48.5, 17.7))
    seta(ax, [(79, 41.5), (88, 41.5)])
    seta(ax, [(69.5, 34), (69.5, 24)])
    ax.text(68.5, 29, t("não reconhecido", "not recognised"), fontsize=9.5, ha="right", va="center")
    seta(ax, [(96, 34), (96, 24)])
    ax.text(95, 29, t("reconhecido", "recognised"), fontsize=9.5, ha="right", va="center")
    seta(ax, [(60, 13), (9.5, 13), (9.5, 27)], t("resposta", "reply"), (22, 13.7))
    fig.tight_layout()
    return fig


def main():
    for pasta, i in ((SAIDA, 0), (SAIDA / "en", 1)):
        pasta.mkdir(parents=True, exist_ok=True)
        fluxo(lambda *nomes, i=i: nomes[i]).savefig(pasta / "fig-1-fluxo.png", dpi=110, facecolor="white")
        plt.close("all")


if __name__ == "__main__":
    main()
