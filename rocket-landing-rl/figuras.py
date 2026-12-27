"""Gera as três figuras de resultados do artigo, em português e inglês, a partir de dados/.

    pip install matplotlib
    python figuras.py

As barras e a faixa são o IC 95%, calculado pelas funções de conferir.py.
"""

import csv
import math
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import conferir as c  # noqa: E402

DADOS, SAIDA = c.AQUI / "dados", c.AQUI / "figuras"
AZUL, LARANJA, CINZA = "#257de0", "#d9650b", "#8c8c8c"
TINTA, APAGADO, GRADE = "#191919", "#555555", "#e6e6e6"
REFERENCIA = ("GA-L1", "GA-L2", "GA-T1", "GA-M1", "PPO-T1", "PPO-M3")
PADRAO = {
    "classico": ("Pouso clássico", "Classic landing"),
    "chegada": ("Chegada veloz", "Fast approach"),
    "rasante": ("Voo rasante", "Low and far"),
    "tempestade": ("Tempestade", "Storm"),
    "cambalhota": ("De cabeça para baixo", "Upside down"),
    "deriva": ("Barca à deriva", "Drifting barge"),
    "tanque": ("Tanque no fim", "Almost out of fuel"),
    "alvo": ("Caça ao alvo", "Target hunt"),
    "missao3": ("Missão 3 alvos", "3-target mission"),
    "maratona": ("Maratona 10 alvos", "10-target marathon"),
    "impossivel": ("Missão impossível", "Mission impossible"),
    "caos": ("Caos", "Chaos"),
}
PERTURBACAO = {
    "ondas": ("Mar agitado", "Rough sea"),
    "alvo_movel": ("Alvo em movimento", "Moving target"),
    "motor": ("Motor falhando", "Failing engine"),
}
TEXTO = {
    "pt": {
        "sucesso": "Taxa de sucesso por desafio",
        "curva": "Taxa de sucesso durante o treinamento do PPO-MT23",
        "diferenca": "Diferença de taxa de sucesso entre PPO e controle clássico",
        "taxa": "Taxa de sucesso (%)",
        "decisoes": "Decisões de treinamento (milhões)",
        "pontos": "Diferença (pontos percentuais)",
        "referencia": "Melhor modelo de referência",
        "treino": "Treinos s0, s1 e s2",
        "media": "Média",
        "faixa": "IC 95% da média",
    },
    "en": {
        "sucesso": "Success rate by challenge",
        "curva": "Success rate during PPO-MT23 training",
        "diferenca": "Success rate difference between PPO and classical control",
        "taxa": "Success rate (%)",
        "decisoes": "Training decisions (millions)",
        "pontos": "Difference (percentage points)",
        "referencia": "Best baseline model",
        "treino": "Trainings s0, s1 and s2",
        "media": "Mean",
        "faixa": "95% CI of the mean",
    },
}


def contas(arquivo):
    piloto = next(iter(c.resultados(DADOS / arquivo).values()))
    return {k: (round(r["sucesso"] * r["n"] / 100), r["n"]) for k, r in piloto.items()}


def numero(texto, lingua):
    texto = texto.replace("-", "−")
    return re.sub(r"(?<=\d)\.(?=\d)", ",", texto) if lingua == "pt" else texto


def eixos(fig, onde, eixo):
    ax = fig.add_axes(onde)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(APAGADO)
    ax.tick_params(colors=APAGADO, labelsize=10)
    ax.grid(axis=eixo, color=GRADE, lw=0.8)
    ax.set_axisbelow(True)
    return ax


def nova(altura, titulo):
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10.5})
    fig = plt.figure(figsize=(10, altura), dpi=160, facecolor="white")
    fig.text(0.5, 1 - 0.16 / altura, titulo, fontsize=13.5, color=TINTA, ha="center", va="top")
    return fig


def ponto(ax, x, y, baixo, alto, cor, marca="o"):
    ax.errorbar(
        x, y, xerr=[[max(0, x - baixo)], [max(0, alto - x)]], fmt=marca, color=cor, ms=6.5,
        mec="white", mew=0.8, lw=1.6, capsize=3.5, capthick=1.6, zorder=3, clip_on=False,
    )  # fmt: skip


def sucesso(lingua):
    t = TEXTO[lingua]
    i = lingua == "en"
    ref = {nome: contas(f"ref_{nome}.json") for nome in REFERENCIA}
    ppo, cc = contas("piloto_desafios.json"), contas("controle_desafios.json")
    fig = nova(6.6, t["sucesso"])
    ax = eixos(fig, (0.165, 0.085, 0.37, 0.79), "x")
    ax.set_xlim(0, 100)
    ax.set_ylim(len(PADRAO) - 0.5, -0.5)
    ax.set_yticks(range(len(PADRAO)), [n[i] for n in PADRAO.values()], color=TINTA)
    ax.set_xlabel(t["taxa"], color=TINTA)
    for x, nome, cor in ((1.18, "PPO-MT23-s1", AZUL), (1.53, "CC-P", LARANJA)):
        ax.text(x, -0.75, nome, transform=ax.get_yaxis_transform(), color=cor, ha="center",
                va="bottom", fontweight="bold")  # fmt: skip
    ax.text(1.93, -0.75, t["referencia"], transform=ax.get_yaxis_transform(), color=APAGADO,
            ha="center", va="bottom", fontweight="bold")  # fmt: skip
    for y, k in enumerate(PADRAO):
        nome = max(ref, key=lambda m: ref[m][k][0])
        zerado = ref[nome][k][0] == 0
        for conta, cor, marca, dy in (
            (ref[nome][k], CINZA, "D", 0.26),
            (cc[k], LARANJA, "s", 0.0),
            (ppo[k], AZUL, "o", -0.26),
        ):
            p, baixo, alto = c.wilson(*conta)
            ponto(ax, p, y + dy, baixo, alto, cor, marca)
        onde = dict(transform=ax.get_yaxis_transform(), va="center", ha="center", color=TINTA)
        ax.text(1.18, y, numero(c.percentual(*ppo[k]), lingua), **onde)
        ax.text(1.53, y, numero(c.percentual(*cc[k]), lingua), **onde)
        antigo = numero(c.percentual(*ref[nome][k]), lingua)
        ax.text(1.93, y, antigo + ("" if zerado else f" ({nome})"), **onde)
    fig.savefig(SAIDA / f"sucesso_{lingua}.png")
    plt.close(fig)


def curva(lingua):
    t, treinos = TEXTO[lingua], []
    for s in range(3):
        with open(DADOS / f"curva_s{s}.csv", encoding="utf-8") as f:
            treinos.append(
                [(float(r["decisoes"]) / 1e6, 100 * float(r["nota"])) for r in csv.DictReader(f)]
            )
    x = [p[0] for p in treinos[0][: min(map(len, treinos))]]
    medidas = [c.media_dp([tr[k][1] for tr in treinos]) for k in range(len(x))]
    raio = [c.T95[2] * dp / math.sqrt(3) for _, dp in medidas]
    media = [m for m, _ in medidas]
    fig = nova(4.6, t["curva"])
    ax = eixos(fig, (0.075, 0.125, 0.9, 0.765), "y")
    ax.fill_between(
        x, [max(0, m - r) for m, r in zip(media, raio)],
        [min(100, m + r) for m, r in zip(media, raio)], color=AZUL, alpha=0.15, lw=0,
        label=t["faixa"],
    )  # fmt: skip
    for k, tr in enumerate(treinos):
        ax.plot(
            *zip(*tr[: len(x)]),
            color=AZUL,
            lw=0.9,
            alpha=0.5,
            label=t["treino"] if k == 0 else None,
        )
    ax.plot(x, media, color=AZUL, lw=2.2, label=t["media"])
    ax.set_xlim(0, x[-1])
    ax.set_ylim(0, 100)
    ax.set_xlabel(t["decisoes"], color=TINTA)
    ax.set_ylabel(t["taxa"], color=TINTA)
    ax.legend(loc="lower right", frameon=False, fontsize=10)
    fig.savefig(SAIDA / f"treinamento_{lingua}.png")
    plt.close(fig)


def diferenca(lingua):
    t, i = TEXTO[lingua], lingua == "en"
    fig = nova(6.3, t["diferenca"])
    paineis = (
        (PADRAO, "controle_desafios.json", "piloto_desafios.json", (0.165, 0.375, 0.64, 0.50),
         "(a) PPO-MT23-s1 − CC-P", (-1.5, 0.5)),
        (PERTURBACAO, "novos_controle_novos.json", "novos_piloto_provas.json",
         (0.165, 0.095, 0.64, 0.17), "(b) PPO-MT26b-sel − CC-X", (-18, 6)),
    )  # fmt: skip
    for nomes, de, para, onde, titulo, limites in paineis:
        a, b = contas(de), contas(para)
        ax = eixos(fig, onde, "x")
        ax.axvline(0, color=APAGADO, lw=1)
        ax.set_xlim(*limites)
        ax.set_ylim(len(nomes) - 0.5, -0.5)
        ax.set_yticks(range(len(nomes)), [n[i] for n in nomes.values()], color=TINTA)
        ax.set_title(titulo, fontsize=10.5, color=TINTA, loc="left")
        for y, k in enumerate(nomes):
            (pa, la, ha), (pb, lb, hb) = c.wilson(*a[k]), c.wilson(*b[k])
            d = pb - pa
            ponto(
                ax, d, y, d - math.hypot(pb - lb, ha - pa), d + math.hypot(hb - pb, pa - la), AZUL
            )
            ax.text(1.03, y, numero(c.newcombe(a[k], b[k]), lingua), va="center", color=TINTA,
                    transform=ax.get_yaxis_transform())  # fmt: skip
        ax.locator_params(axis="x", nbins=7)
        ax.xaxis.set_major_formatter(lambda v, _: numero(f"{v:.1f}", lingua))
    ax.set_xlabel(t["pontos"], color=TINTA)
    fig.savefig(SAIDA / f"diferenca_{lingua}.png")
    plt.close(fig)


if __name__ == "__main__":
    for lingua in TEXTO:
        sucesso(lingua)
        curva(lingua)
        diferenca(lingua)
