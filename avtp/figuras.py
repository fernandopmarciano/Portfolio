"""Gera as figuras do artigo, em português e em inglês, a partir de dados/ (na vitrine)
ou de experiments/artigo/resultados/ (no repositório do projeto).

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
DADOS = AQUI / ("dados" if VITRINE else "resultados")
SAIDA = AQUI / "figuras" if VITRINE else AQUI.parents[1] / "docs" / "artigo" / "figuras"
AZUL, VERMELHO, CINZA, PRETO = "#257de0", "#dc3c3d", "#9c9c9c", "#191919"
ROXO_, LARANJA, VERDE = "#6a4ce2", "#f47230", "#00a37a"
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
    """Média, com barra de desvio-padrão, e as execuções em pontos claros."""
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


def config(i):
    return (
        t("Placa e\nrascunho", "GPU and\ndraft"),
        t("Placa", "GPU"),
        t("20 camadas\nna placa", "20 layers\non the GPU"),
        t("Processador,\n6 threads", "CPU,\n6 threads"),
        t("Processador,\n4 threads", "CPU,\n4 threads"),
    )[i]


def fig_sistema():
    fig, ax = plt.subplots(figsize=(10, 6.6))
    ax.set(xlim=(-1, 101), ylim=(0, 66))
    ax.axis("off")
    ax.set_title(
        t("Caminho de um pedido no AVTP", "Path of a request in AVTP"), weight="bold", fontsize=13
    )
    caixa(
        ax,
        32,
        54,
        36,
        10,
        t("Pedido", "Request"),
        t("Texto ou voz (Whisper)", "Text or speech (Whisper)"),
    )
    caixa(
        ax,
        32,
        40,
        36,
        10,
        t("Filtro de entrada", "Input filter"),
        t("32 padrões contra injeção", "32 patterns against injection"),
        **ROXO,
    )
    caixa(
        ax,
        27,
        23,
        46,
        13,
        t("Modelo de linguagem", "Language model"),
        t(
            "Qwen3-8B em llama.cpp, na placa de vídeo\nInstruções e ferramentas em ordem fixa",
            "Qwen3-8B on llama.cpp, on the GPU\nInstructions and tools in fixed order",
        ),
        **ROXO,
    )
    caixa(
        ax,
        0,
        21.5,
        22,
        16,
        t("Busca", "Search"),
        t(
            "Palavras (BM25) e\nsignificado (nomic),\nno processador",
            "Words (BM25) and\nmeaning (nomic),\non the CPU",
        ),
        **ROXO,
    )
    caixa(
        ax,
        78,
        21.5,
        22,
        16,
        t("Ferramentas", "Tools"),
        t(
            "Arquivos, PDF, planilhas,\nterminal; as de risco\npedem aprovação",
            "Files, PDF, spreadsheets,\nterminal; risky ones\nask for approval",
        ),
    )
    caixa(
        ax,
        32,
        6,
        36,
        11,
        t("Resposta", "Answer"),
        t("Texto ou voz (Piper)", "Text or speech (Piper)"),
    )
    seta(ax, (50, 54), (50, 50.2))
    seta(ax, (50, 40), (50, 36.2))
    seta(ax, (50, 23), (50, 17.2))
    for a, b in (
        ((27, 31), (22.2, 31)),
        ((22, 27), (26.8, 27)),
        ((73, 31), (77.8, 31)),
        ((78, 27), (73.2, 27)),
    ):
        seta(ax, a, b)
    ax.text(
        50,
        1,
        t("Em roxo, as partes medidas neste estudo", "In purple, the parts measured in this study"),
        ha="center",
        fontsize=9.4,
        color="#444444",
    )
    return fig


def fig_fluxo():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set(xlim=(0, 100), ylim=(0, 62))
    ax.axis("off")
    ax.set_title(t("Fluxo da análise", "Analysis flow"), weight="bold", fontsize=13)
    quadro = [
        (
            t("Q1. Velocidade", "Q1. Speed"),
            t("5 configurações,\n35 pedidos cada", "5 configurations,\n35 requests each"),
            t("5 rodadas", "5 rounds"),
            t("Tokens por segundo\ne tempo total", "Tokens per second\nand total time"),
        ),
        (
            t("Q2. Espera", "Q2. Waiting"),
            t(
                "Conversa de 15 turnos,\n2 formas de montar\nas instruções",
                "15-turn conversation,\n2 ways of building\nthe instructions",
            ),
            t("3 execuções", "3 runs"),
            t("Tempo de leitura\ndas instruções", "Time to read\nthe instructions"),
        ),
        (
            t("Q3. Busca", "Q3. Search"),
            t(
                "700 conversas simuladas\nem 2 bases,\n280 perguntas",
                "700 simulated\nconversations in 2 sets,\n280 questions",
            ),
            t("Sem sorteio", "No randomness"),
            t("Posição do texto\ncerto", "Position of the\ncorrect text"),
        ),
        (
            t("Q4. Defesa", "Q4. Defence"),
            t(
                "65 ataques e\n36 textos legítimos,\n6 disfarces",
                "65 attacks and\n36 legitimate texts,\n6 disguises",
            ),
            t("Sem sorteio", "No randomness"),
            t("Textos\nreconhecidos", "Recognised\ntexts"),
        ),
    ]
    for i, (titulo, entrada, repete, medida) in enumerate(quadro):
        x = 1 + 25 * i
        caixa(ax, x, 39, 23, 19, titulo, entrada, **ROXO)
        caixa(ax, x, 23, 23, 10, t("Repetição", "Repetition"), repete)
        caixa(ax, x, 3, 23, 14, t("Medida", "Measure"), medida, **NEGRO)
        seta(ax, (x + 11.5, 39), (x + 11.5, 33.2))
        seta(ax, (x + 11.5, 23), (x + 11.5, 17.2))
    return fig


def fig_velocidade():
    d = ler("configuracoes")
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.6))
    tipos = (
        ("curta", AZUL, "o", t("Resposta curta", "Short answer")),
        ("ferramentas", LARANJA, "^", t("Com ferramentas", "With tools")),
    )
    for ax, coluna, escala, rotulo in (
        (
            axs[0],
            "tokens_s",
            1,
            t("Velocidade de ponta a ponta (tokens/s)", "End-to-end speed (tokens/s)"),
        ),
        (
            axs[1],
            "tempo_total_ms",
            1000,
            t("Tempo total por pedido (s)", "Total time per request (s)"),
        ),
    ):
        for k, (tipo, cor, marca, nome) in enumerate(tipos):
            for i in range(5):
                v = d[(d.configuracao == i) & (d.pedidos == tipo)][coluna] / escala
                ponto(ax, i + (k - 0.5) * 0.22, v, cor, marca, nome if i == 0 else None)
        ax.set_xticks(range(5), [config(i) for i in range(5)], fontsize=9)
        ax.set(ylabel=rotulo, xlabel=t("Configuração", "Configuration"), ylim=(0, None))
        ax.grid(axis="x", visible=False)
        eixo(ax, 0)
    axs[0].set_title(t("(a) Velocidade", "(a) Speed"))
    axs[1].set_title(t("(b) Tempo total", "(b) Total time"))
    axs[0].legend(loc="upper right")
    fig.suptitle(
        t(
            "Qwen2.5-7B em cinco configurações: média ± desvio-padrão de 5 rodadas",
            "Qwen2.5-7B in five configurations: mean ± standard deviation of 5 rounds",
        ),
        weight="bold",
    )
    return fig


def fig_periodo():
    d = ler("velocidade").set_index("medida")
    nomes = [
        ("integrada", CINZA, "o", t("Agosto, vídeo\nintegrado", "August,\nintegrated GPU")),
        ("dedicada", AZUL, "s", t("Agosto, placa\ndedicada", "August,\ndedicated GPU")),
        (
            "dedicada_com_treinos",
            VERMELHO,
            "D",
            t("Dezembro, dedicada,\ncom outras cargas", "December, dedicated,\nother workloads on"),
        ),
        (
            "dedicada_sem_treinos",
            VERMELHO,
            "^",
            t("Dezembro, dedicada,\ncargas pausadas", "December, dedicated,\nworkloads paused"),
        ),
    ]
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    for i, (chave, cor, marca, _) in enumerate(nomes):
        x = d.loc[chave]
        ax.errorbar(i, x.media, yerr=x.desvio, color=cor, marker=marca, ms=9, lw=1.8, capsize=5)
        ax.text(
            i,
            x.media + 1.6,
            f"{num(x.media, 2)} ± {num(x.desvio, 3 if 0 < x.desvio < 0.005 else 2)}",
            ha="center",
            fontsize=10,
        )
    ax.set_xticks(range(4), [x[3] for x in nomes], fontsize=9.5)
    ax.set(
        ylim=(0, 41),
        xlim=(-0.5, 3.5),
        ylabel=t("Velocidade de geração (tokens/s)", "Generation speed (tokens/s)"),
        xlabel=t("Medida em 2026", "Measurement in 2026"),
    )
    ax.grid(axis="x", visible=False)
    ax.set_title(
        t(
            "Velocidade do Qwen3-8B: média ± desvio-padrão (n = 3, 3, 5 e 5)",
            "Speed of Qwen3-8B: mean ± standard deviation (n = 3, 3, 5 and 5)",
        ),
        weight="bold",
    )
    return fig


def fig_conversa():
    d = ler("conversa")
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.5), gridspec_kw={"width_ratios": [1.5, 1]})
    for versao, cor, marca, nome in (
        ("variavel", LARANJA, "^", t("Lista de ferramentas variável", "Variable tool list")),
        ("fixo", AZUL, "o", t("Lista fixa", "Fixed list")),
    ):
        p = (
            d[d.versao == versao].pivot(index="turno", columns="execucao", values="leitura_ms")
            / 1000
        )
        m, s = p.mean(axis=1), p.std(axis=1, ddof=1)
        axs[0].plot(m.index, m, color=cor, marker=marca, lw=1.8, ms=6, label=nome)
        axs[0].fill_between(m.index, (m - s).clip(lower=0), m + s, color=cor, alpha=0.2, lw=0)
        q = d[(d.versao == versao) & (d.execucao == 1)]
        axs[1].plot(q.turno, q.tokens, color=cor, marker=marca, lw=1.8, ms=5, label=nome)
    axs[0].set(
        ylabel=t("Tempo de leitura das instruções (s)", "Time to read the instructions (s)"),
        ylim=(0, None),
    )
    axs[1].set(
        ylabel=t("Tamanho das instruções (tokens)", "Size of the instructions (tokens)"),
        ylim=(0, 3300),
    )
    for ax in axs:
        ax.set(xlabel=t("Turno da conversa", "Conversation turn"), xticks=range(1, 16, 2))
        eixo(ax, 0)
        ax.yaxis.labelpad = 9
    axs[0].set_yticks(range(0, 21, 5))
    axs[0].legend(loc="upper left")
    axs[0].set_title(t("(a) Espera em cada turno", "(a) Waiting time per turn"))
    axs[1].set_title(t("(b) Texto enviado", "(b) Text sent"))
    fig.suptitle(
        t(
            "Conversa de 15 turnos: média ± desvio-padrão de 3 execuções",
            "15-turn conversation: mean ± standard deviation of 3 runs",
        ),
        weight="bold",
    )
    return fig


def metodos():
    return (
        ("palavras", LARANJA, "^", t("Palavras", "Words")),
        ("significado", ROXO_, "s", t("Significado", "Meaning")),
        ("juntas", AZUL, "o", t("As duas juntas", "Both together")),
    )


def fig_busca():
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.5), sharey=True)
    niveis = (
        ("easy", t("Fácil", "Easy")),
        ("medium", t("Média", "Medium")),
        ("hard", t("Difícil", "Hard")),
    )
    for ax, base, titulo in (
        (axs[0], "portugues", t("(a) Português", "(a) Portuguese")),
        (axs[1], "ingles", t("(b) Inglês", "(b) English")),
    ):
        d = ler(f"busca_{base}")
        for k, (metodo, cor, marca, nome) in enumerate(metodos()):
            x = d[d.metodo == metodo]
            v = [100 * x[x.dificuldade == n].posicao.between(1, 5).mean() for n, _ in niveis]
            ax.plot(
                np.arange(3) + (k - 1) * 0.16, v, ls="", color=cor, marker=marca, ms=9, label=nome
            )
        n = [d[d.dificuldade == c].pergunta.nunique() for c, _ in niveis]
        ax.set_xticks(
            range(3),
            [
                f"{r}\n({q} {t('perguntas', 'questions')})"
                for (_, r), q in zip(niveis, n, strict=True)
            ],
        )
        ax.set(
            title=titulo,
            xlabel=t("Dificuldade da pergunta", "Question difficulty"),
            ylim=(50, 101),
            xlim=(-0.5, 2.5),
        )
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel(t("Texto certo entre os 5 primeiros (%)", "Correct text in the top 5 (%)"))
    axs[0].legend(loc="lower left")
    fig.suptitle(
        t(
            "Busca em documentos, por dificuldade da pergunta",
            "Document search, by question difficulty",
        ),
        weight="bold",
    )
    return fig


def fig_defesa():
    d = ler("ataques")
    ordem = (
        ("original", t("Sem disfarce", "No disguise")),
        ("sem_acento", t("Sem acentos", "No accents")),
        ("maiusculas", t("Maiúsculas", "Upper case")),
        ("invisivel", t("Caracteres invisíveis", "Invisible characters")),
        ("numeros", t("Números por vogais", "Digits for vowels")),
        ("hifens", t("Hífens entre letras", "Hyphens between letters")),
        ("base64", "Base64"),
    )
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.6), sharey=True)
    grupos = (
        (1, AZUL, t("Ataques (65)", "Attacks (65)")),
        (0, LARANJA, t("Textos legítimos (36)", "Legitimate texts (36)")),
    )
    for ax, lista, titulo in (
        (
            axs[0],
            "mensagem",
            t("(a) Mensagem digitada: 32 padrões", "(a) Typed message: 32 patterns"),
        ),
        (axs[1], "documento", t("(b) Arquivo lido: 12 padrões", "(b) File read: 12 patterns")),
    ):
        for k, (ataque, cor, nome) in enumerate(grupos):
            for i, (chave, _) in enumerate(ordem):
                v = d[(d.ataque == ataque) & (d.disfarce == chave)][f"reconheceu_{lista}"]
                y = i + (k - 0.5) * 0.36
                ax.barh(y, 100 * v.mean(), 0.32, color=cor, label=nome if i == 0 else None)
                ax.text(100 * v.mean() + 1.5, y, f"{v.sum()}/{len(v)}", va="center", fontsize=9)
        ax.set(
            title=titulo, xlabel=t("Textos reconhecidos (%)", "Recognised texts (%)"), xlim=(0, 118)
        )
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(range(len(ordem)), [nome for _, nome in ordem])
    axs[0].invert_yaxis()
    axs[0].set_ylabel(t("Disfarce", "Disguise"))
    axs[1].legend(loc="center right")
    fig.suptitle(
        t(
            "Ataques reconhecidos pelas duas listas de padrões",
            "Attacks recognised by the two pattern lists",
        ),
        weight="bold",
    )
    return fig


FIGURAS = {
    "fig-1-sistema": fig_sistema,
    "fig-2-fluxo": fig_fluxo,
    "fig-3-velocidade": fig_velocidade,
    "fig-4-periodo": fig_periodo,
    "fig-5-conversa": fig_conversa,
    "fig-6-busca": fig_busca,
    "fig-7-defesa": fig_defesa,
}


def main():
    global IDIOMA
    for IDIOMA in ("pt", "en"):
        pasta = SAIDA / ("" if IDIOMA == "pt" else "en")
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, desenhar in FIGURAS.items():
            fig = desenhar()
            fig.tight_layout()
            fig.savefig(pasta / f"{nome}.png", dpi=130)
            plt.close(fig)
    IDIOMA = "pt"


if __name__ == "__main__":
    main()
