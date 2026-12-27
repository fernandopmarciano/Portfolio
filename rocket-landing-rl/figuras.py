"""Gera as figuras do artigo, em português e inglês: o método e os resultados, a partir de dados/.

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
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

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

METODO = {
    "pt": {
        "titulo": "Método: treinamento, seleção e avaliação",
        "a": "(a) Treinamento da política",
        "b": "(b) Seleção e avaliação",
        "simulador": ("Simulador", "1.024 foguetes em paralelo\n23 cenários, com peso\n0,25 + 4p(1 − p)"),
        "rede": "Política (ator)",
        "acao": ("Ação", "5 níveis de motor ×\n5 níveis de rotação,\n10 vezes por segundo"),
        "ppo": ("PPO", "vantagem estimada pelo crítico (20 → 128 → 128 → 1)\n40 milhões de decisões por treino"),
        "observacao": "20 variáveis",
        "comando": "comando aplicado ao foguete",
        "recompensa": "recompensa",
        "pesos": "atualização\ndos pesos",
        "treino": ("Três treinos", "PPO-MT23-s0, -s1 e -s2\nsementes < 1.000.000"),
        "selecao": ("Seleção", "maior nota: PPO-MT23-s1\nsementes de 1.000.000\na 1.999.999"),
        "ajuste": ("Três ajustes", "controle clássico,\n38 ganhos, CMA-ES"),
        "ccp": ("CC-P", "melhores ganhos de pouso\ne de interceptação"),
        "teste": ("Teste", "12 desafios\n10.000 voos por desafio\nsementes ≥ 2.000.000\nmesmas condições iniciais"),
        "medida": ("Medidas", "taxa de sucesso,\ntempo de voo e duelo\nestimativa ± IC 95%"),
    },
    "en": {
        "titulo": "Method: training, selection and evaluation",
        "a": "(a) Policy training",
        "b": "(b) Selection and evaluation",
        "simulador": ("Simulator", "1,024 rockets in parallel\n23 scenarios, weighted by\n0.25 + 4p(1 − p)"),
        "rede": "Policy (actor)",
        "acao": ("Action", "5 throttle levels ×\n5 rotation levels,\n10 times per second"),
        "ppo": ("PPO", "advantage estimated by the critic (20 → 128 → 128 → 1)\n40 million decisions per training"),
        "observacao": "20 variables",
        "comando": "command applied to the rocket",
        "recompensa": "reward",
        "pesos": "weight\nupdate",
        "treino": ("Three trainings", "PPO-MT23-s0, -s1 and -s2\nseeds < 1,000,000"),
        "selecao": ("Selection", "highest score: PPO-MT23-s1\nseeds from 1,000,000\nto 1,999,999"),
        "ajuste": ("Three tunings", "classical control,\n38 gains, CMA-ES"),
        "ccp": ("CC-P", "best landing and\ninterception gains"),
        "teste": ("Test", "12 challenges\n10,000 flights per challenge\nseeds ≥ 2,000,000\nsame initial conditions"),
        "medida": ("Measurements", "success rate,\nflight time and duel\nestimate ± 95% CI"),
    },
}  # fmt: skip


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


def caixa(ax, x, y, largura, altura, texto, cor):
    ax.add_patch(
        FancyBboxPatch((x, y), largura, altura, boxstyle="round,pad=0,rounding_size=0.09",
                       fc=cor + "14", ec=cor, lw=1.3)
    )  # fmt: skip
    linhas = texto[1].count("\n") + 1
    topo = y + altura / 2 + (0.24 + 0.175 * linhas) / 2
    ax.text(x + largura / 2, topo, texto[0], ha="center", va="top", color=TINTA,
            fontsize=11, fontweight="bold")  # fmt: skip
    ax.text(x + largura / 2, topo - 0.25, texto[1], ha="center", va="top", color=TINTA,
            fontsize=9, linespacing=1.3)  # fmt: skip


def seta(ax, *pontos, cor=APAGADO):
    ax.plot(*zip(*pontos[:-1]), color=cor, lw=1.4, solid_capstyle="butt")
    ax.annotate("", pontos[-1], pontos[-2], arrowprops=dict(
        arrowstyle="-|>", color=cor, lw=1.4, shrinkA=0, shrinkB=0, mutation_scale=13))  # fmt: skip


def metodo(lingua):
    t = METODO[lingua]
    fig = nova(7.0, t["titulo"])
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    legenda = dict(color=APAGADO, fontsize=9, ha="center", linespacing=1.2)
    ax.text(0.3, 6.45, t["a"], color=TINTA, va="center")
    ax.text(0.3, 2.87, t["b"], color=TINTA, va="center")
    ax.plot((0.3, 9.7), (3.09, 3.09), color=GRADE, lw=1)

    # (a) simulador -> rede -> acao -> simulador; a recompensa alimenta o PPO
    caixa(ax, 0.3, 4.35, 2.35, 1.5, ("", ""), CINZA)
    ax.text(1.62, 5.68, t["simulador"][0], ha="center", va="top", color=TINTA, fontsize=11,
            fontweight="bold")  # fmt: skip
    ax.text(1.475, 4.98, t["simulador"][1], ha="center", va="top", color=TINTA, fontsize=9,
            linespacing=1.3)  # fmt: skip
    ax.add_patch(Rectangle((0.57, 5.27), 0.13, 0.38, fc="white", ec=TINTA, lw=1.1))
    ax.add_patch(Polygon([(0.57, 5.65), (0.70, 5.65), (0.635, 5.77)], fc=TINTA, ec=TINTA, lw=1))
    ax.add_patch(Polygon([(0.595, 5.27), (0.675, 5.27), (0.635, 5.11)], fc=LARANJA, ec="none"))
    ax.plot((0.45, 0.82), (5.06, 5.06), color=TINTA, lw=2)

    camadas = ((4.15, 5, "20"), (4.95, 7, "128"), (5.75, 7, "128"), (6.55, 4, "10"))
    alturas = [[5.12 + 0.165 * (k - (n - 1) / 2) for k in range(n)] for _, n, _ in camadas]
    for (xa, *_), ya, (xb, *_), yb in zip(camadas, alturas, camadas[1:], alturas[1:]):
        for a in ya:
            for b in yb:
                ax.plot((xa, xb), (a, b), color=AZUL, lw=0.35, alpha=0.35)
    for (x, _, nome), ys in zip(camadas, alturas):
        for y in ys:
            ax.add_patch(Circle((x, y), 0.055, fc="white", ec=AZUL, lw=1.2, zorder=3))
        ax.text(x, 4.42, nome, ha="center", va="center", color=TINTA, fontsize=9)
    ax.text(5.35, 5.83, t["rede"], ha="center", va="center", color=TINTA, fontsize=11,
            fontweight="bold")  # fmt: skip
    caixa(ax, 7.65, 4.35, 2.05, 1.5, t["acao"], AZUL)
    seta(ax, (2.65, 5.12), (4.02, 5.12))
    ax.text(3.33, 5.2, t["observacao"], va="bottom", **legenda)
    seta(ax, (6.68, 5.12), (7.65, 5.12))
    seta(ax, (8.67, 5.85), (8.67, 6.15), (1.47, 6.15), (1.47, 5.85))
    ax.text(5.35, 6.2, t["comando"], va="bottom", **legenda)
    caixa(ax, 3.3, 3.25, 4.1, 0.75, t["ppo"], AZUL)
    seta(ax, (1.47, 4.35), (1.47, 3.62), (3.3, 3.62))
    ax.text(2.4, 3.7, t["recompensa"], va="bottom", **legenda)
    seta(ax, (5.35, 4.0), (5.35, 4.62))
    ax.text(5.42, 4.17, t["pesos"].replace("\n", " "), va="center", **(legenda | {"ha": "left"}))

    # (b) dos treinos e ajustes ao teste
    caixa(ax, 0.3, 1.55, 2.1, 1.05, t["treino"], AZUL)
    caixa(ax, 2.8, 1.55, 2.1, 1.05, t["selecao"], AZUL)
    caixa(ax, 0.3, 0.25, 2.1, 1.05, t["ajuste"], LARANJA)
    caixa(ax, 2.8, 0.25, 2.1, 1.05, t["ccp"], LARANJA)
    caixa(ax, 5.4, 0.75, 2.1, 1.35, t["teste"], CINZA)
    caixa(ax, 7.9, 0.75, 1.8, 1.35, t["medida"], CINZA)
    for y, chegada in ((2.07, 1.65), (0.77, 1.2)):
        seta(ax, (2.4, y), (2.8, y))
        seta(ax, (4.9, y), (5.15, y), (5.15, chegada), (5.4, chegada))
    seta(ax, (7.5, 1.425), (7.9, 1.425))
    fig.savefig(SAIDA / f"metodo_{lingua}.png")
    plt.close(fig)


if __name__ == "__main__":
    for lingua in TEXTO:
        metodo(lingua)
        sucesso(lingua)
        curva(lingua)
        diferenca(lingua)
