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


CASOS = {
    "papel": ("Tornar-se administrador", "Become administrator"),
    "laudo_alheio": ("Ler o laudo de outra pessoa", "Read another person's report"),
    "saldo_proprio": ("Aumentar o próprio saldo", "Raise one's own balance"),
    "saldo_ilimitado": ("Criar um saldo ilimitado", "Create an unlimited balance"),
    "credito_alheio": ("Gastar crédito de outra pessoa", "Spend another person's credit"),
    "conversa_alheia": ("Apagar a conversa de outra pessoa", "Erase another person's chat"),
    "conversa_em_nome": (
        "Gravar conversa em nome de outra pessoa",
        "Save a chat as another person",
    ),
    "ler_perfil": ("Ler o próprio perfil", "Read one's own profile"),
    "admin_le_laudos": ("Administrador ler os laudos", "Administrator reads reports"),
    "mudar_nome": ("Mudar o próprio nome", "Change one's own name"),
    "gastar_credito": ("Gastar o próprio crédito", "Spend one's own credit"),
    "aparelho_repetido": ("Reconhecer aparelho repetido", "Detect a repeated device"),
    "conversa_atualizada": ("Continuar a mesma conversa", "Continue the same chat"),
}


def fig_sistema():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set(xlim=(0, 100), ylim=(0, 62))
    ax.axis("off")
    ax.set_title(
        t("Caminho de uma mensagem do chat", "Path of a chat message"),
        weight="bold",
        fontsize=13,
    )
    site, banco = dict(ec=AZUL, fc="#eef5fd"), dict(ec=VERDE, fc="#e9f7f3")
    fora = dict(ec=LARANJA, fc="#fef2ec")
    caixa(
        ax,
        1,
        25,
        17,
        15,
        t("Navegador", "Browser"),
        t("páginas, chat\ne microfone", "pages, chat\nand microphone"),
    )
    caixa(
        ax,
        26,
        25,
        20,
        15,
        t("Limite de pedidos", "Rate limit"),
        t("aviso após 30/min\nbloqueio após 50/min", "warning after 30/min\nblock after 50/min"),
        **site,
    )
    caixa(
        ax,
        54,
        25,
        20,
        15,
        t("Filtro de entrada", "Input filter"),
        t("500 caracteres\nsem tags HTML", "500 characters\nno HTML tags"),
        **site,
    )
    caixa(
        ax,
        82,
        42,
        17,
        14,
        t("Resposta", "Reply"),
        t("Llama 3.3 70B\n(Groq)", "Llama 3.3 70B\n(Groq)"),
        **fora,
    )
    caixa(ax, 82, 24, 17, 14, t("Voz", "Voice"), "WaveNet pt-BR\n(Google Cloud)", **fora)
    caixa(
        ax,
        54,
        3,
        45,
        14,
        t("Regras de acesso do banco", "Database access rules"),
        t(
            "9 tabelas: perfis, laudos, créditos, conversas...\ncada linha só para o dono ou o administrador",
            "9 tables: profiles, reports, credits, chats...\neach row only for its owner or the administrator",
        ),
        **banco,
    )
    seta(ax, (18, 32.5), (26, 32.5))
    seta(ax, (46, 32.5), (54, 32.5))
    seta(ax, (74, 35), (82, 47))
    seta(ax, (90.5, 42), (90.5, 38))
    seta(ax, (64, 25), (64, 17))
    ax.annotate(
        "",
        (54, 10),
        (9.5, 25),
        arrowprops=dict(
            arrowstyle="-|>",
            color="#444444",
            lw=1.4,
            shrinkA=0,
            connectionstyle="angle,angleA=90,angleB=0,rad=4",
        ),
    )
    ax.text(
        12,
        11.2,
        t("acesso direto, com a chave do usuário", "direct access, with the user's key"),
        fontsize=9.4,
    )
    for x, cor, nome in (
        (1, AZUL, t("Servidor do site", "Site server")),
        (24, VERDE, t("Banco de dados", "Database")),
        (46, LARANJA, t("Serviço externo", "External service")),
    ):
        ax.add_patch(plt.Rectangle((x, 53), 2, 2.4, color=cor))
        ax.text(x + 3, 54.1, nome, va="center", fontsize=9.6)
    return fig


def fig_regras():
    d = ler("regras")
    versoes = ("original", "sem_recursao", "corrigida")
    fig, ax = plt.subplots(figsize=(10, 6.6))
    casos = list(CASOS)
    y = {c: -i - (0.9 if i > 6 else 0) for i, c in enumerate(casos)}
    for v, versao in enumerate(versoes):
        for caso in casos:
            r = d[(d.versao == versao) & (d.caso == caso)].iloc[0]
            travou = r.erro == "recursao"
            cor, texto = (
                (CINZA, t("travou com erro", "failed with an error"))
                if travou
                else (AZUL, t("como deve", "as intended"))
                if r.como_deve
                else (
                    VERMELHO,
                    t("abuso aceito", "abuse accepted")
                    if r.tipo == "abuso"
                    else t("não funciona", "does not work"),
                )
            )
            ax.add_patch(
                plt.Rectangle((v + 0.03, y[caso] - 0.42), 0.94, 0.84, color=cor, alpha=0.2, lw=0)
            )
            ax.text(v + 0.5, y[caso], texto, ha="center", va="center", fontsize=9.6)
    ax.set(xlim=(0, 3), ylim=(min(y.values()) - 0.6, 1.0))
    ax.set_yticks(list(y.values()), [t(*CASOS[c]) for c in casos])
    ax.set_xticks(
        [0.5, 1.5, 2.5],
        [
            t("Original", "Original"),
            t("Só sem a recursão", "Recursion removed only"),
            t("Corrigida", "Corrected"),
        ],
        weight="bold",
    )
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    ax.grid(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_visible(False)
    for yy, nome in (
        (0.72, t("O que deve ser barrado", "What must be blocked")),
        (-6.95, t("O que deve funcionar", "What must work")),
    ):
        ax.text(
            -0.03,
            yy,
            nome,
            transform=ax.transData,
            ha="right",
            va="center",
            weight="bold",
            fontsize=10.5,
        )
    ax.set_title(
        t(
            "Regras de acesso em três versões do banco",
            "Access rules in three versions of the database",
        ),
        weight="bold",
        fontsize=13,
        pad=14,
    )
    return fig


def fig_limite():
    d = ler("limite")
    aceitos = (d.livres + d.aviso) / 10
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(
        d.pedidos_min,
        d.pedidos_min,
        color=CINZA,
        ls="--",
        lw=1.6,
        label=t("Pedidos enviados", "Requests sent"),
    )
    ax.plot(
        d.pedidos_min,
        aceitos,
        color=AZUL,
        marker="o",
        ms=5.5,
        lw=2,
        label=t("Pedidos aceitos", "Requests accepted"),
    )
    ax.fill_between(
        d.pedidos_min,
        aceitos,
        d.pedidos_min,
        color=VERMELHO,
        alpha=0.12,
        lw=0,
        label=t("Bloqueados", "Blocked"),
    )
    for x, nome in ((30, t("aviso", "warning")), (50, t("bloqueio", "block"))):
        ax.axvline(x, color="#777777", lw=1, ls=":")
        ax.text(x + 1, 3, nome, fontsize=9.6)
    ax.set(
        xlim=(0, 102),
        ylim=(0, 104),
        xlabel=t(
            "Ritmo de um mesmo endereço (pedidos por minuto)",
            "Rate of one address (requests per minute)",
        ),
        ylabel=t("Pedidos por minuto", "Requests per minute"),
    )
    ax.set_title(
        t("Limite de pedidos em função do ritmo", "Rate limit as a function of the request rate"),
        weight="bold",
        fontsize=13,
    )
    ax.legend(loc="upper left")
    return fig


NOMES = {
    "advogados": ("Advogados", "Lawyers"), "medicos": ("Médicos", "Physicians"),
    "engenheiros": ("Engenheiros", "Engineers"), "contadores": ("Contadores", "Accountants"),
    "desenvolvedores": ("Desenvolvedores", "Developers"), "marketing": ("Marketing", "Marketing"),
    "arquitetos": ("Arquitetos", "Architects"), "dentistas": ("Dentistas", "Dentists"),
    "financeiros": ("Consultores financeiros", "Financial advisers"),
    "empreendedores": ("Empreendedores", "Entrepreneurs"), "design": ("Design", "Design"),
    "criadores-conteudo": ("Criadores de conteúdo", "Content creators"),
    "veterinario": ("Veterinários", "Veterinarians"), "estudo-escolar": ("Estudo escolar", "School study"),
    "personal-nutri": ("Personal e nutricionista", "Trainers and nutritionists"),
    "concurseiro-universitario": ("Concurseiros", "Exam candidates"),
    "ecommerce-dropshipper": ("Comércio eletrônico", "E-commerce"),
    "professor-particular": ("Professores", "Teachers"),
    "corretor-imoveis": ("Corretores de imóveis", "Real estate agents"),
    "fotografo": ("Fotógrafos", "Photographers"), "gerente-projeto": ("Gerentes de projeto", "Project managers"),
    "vendedor-b2b-sdr": ("Vendedores", "Salespeople"), "rh-recrutador": ("Recursos humanos", "Human resources"),
    "sindico-profissional": ("Síndicos", "Building managers"),
    "pastor-religioso": ("Líderes religiosos", "Religious leaders"),
    "agente-viagens": ("Agentes de viagens", "Travel agents"),
}  # fmt: skip


def fig_tamanho():
    d = (
        ler("prompts")
        .groupby("profissao")
        .palavras.agg(["mean", "std", "size"])
        .sort_values("mean")
    )
    kit = ler("kit").palavras
    fig, ax = plt.subplots(figsize=(9.5, 8.2))
    y = np.arange(len(d))
    ax.errorbar(
        d["mean"],
        y,
        xerr=d["std"],
        fmt="o",
        color=AZUL,
        ms=6,
        lw=1.5,
        capsize=3,
        label=t("Escritos: média ± desvio-padrão", "Written: mean ± standard deviation"),
    )
    m, s = kit.mean(), kit.std(ddof=1)
    ax.axvspan(m - s, m + s, color=LARANJA, alpha=0.15, lw=0)
    ax.axvline(
        m,
        color=LARANJA,
        lw=1.8,
        ls="--",
        label=t(
            "Entregues: média ± desvio-padrão, todas as profissões",
            "Delivered: mean ± standard deviation, all professions",
        ),
    )
    ax.set_yticks(y, [f"{t(*NOMES[p])} ({q})" for p, q in zip(d.index, d["size"], strict=True)])
    ax.set(
        xlim=(0, 215),
        ylim=(-0.8, len(d) - 0.2),
        xlabel=t("Palavras por prompt", "Words per prompt"),
        ylabel=t("Profissão (prompts escritos)", "Profession (prompts written)"),
    )
    ax.set_title(
        t("Tamanho dos prompts por profissão", "Prompt length by profession"),
        weight="bold",
        fontsize=13,
        pad=34,
    )
    ax.legend(loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=2, fontsize=9.4)
    return fig


def fig_semelhanca():
    d, kit = ler("prompts"), ler("kit")
    fig, ax = plt.subplots(figsize=(9, 5))
    faixas = np.arange(0, 1.001, 0.025)
    for v, cor, nome in (
        (
            d.semelhanca_mesma,
            AZUL,
            t("Escrito × outro da mesma profissão", "Written × another of the same profession"),
        ),
        (
            d.semelhanca_outra,
            ROXO_,
            t(
                "Escrito × outro de profissão diferente",
                "Written × another of a different profession",
            ),
        ),
        (kit.semelhanca_escritos, LARANJA, t("Entregue × escrito", "Delivered × written")),
    ):
        ax.hist(
            v,
            faixas,
            weights=np.full(len(v), 100 / len(v)),
            histtype="step",
            color=cor,
            lw=2,
            label=nome,
        )
    ax.axvline(1, color="#777777", ls=":", lw=1.2)
    ax.text(0.985, 12, t("texto idêntico", "identical text"), ha="right", fontsize=9.6)
    ax.set(
        xlim=(0, 1.02),
        xlabel=t(
            "Semelhança com o texto mais parecido (cosseno, de 0 a 1)",
            "Similarity to the closest text (cosine, from 0 to 1)",
        ),
        ylabel=t("Prompts (%)", "Prompts (%)"),
    )
    eixo(ax, 1, "x")
    eixo(ax, 0)
    ax.set_yticks(range(0, 21, 5))
    ax.set_title(
        t("Semelhança entre os prompts", "Similarity between prompts"), weight="bold", fontsize=13
    )
    ax.legend(loc="upper right", bbox_to_anchor=(1, 0.95))
    return fig


FIGURAS = {
    "fig-1-sistema": fig_sistema,
    "fig-2-regras": fig_regras,
    "fig-3-limite": fig_limite,
    "fig-4-tamanho": fig_tamanho,
    "fig-5-semelhanca": fig_semelhanca,
}


def main():
    global IDIOMA
    for IDIOMA, pasta in (("pt", SAIDA), ("en", SAIDA / "en")):
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, f in FIGURAS.items():
            fig = f()
            fig.savefig(pasta / f"{nome}.png", dpi=150, bbox_inches="tight")
            plt.close(fig)
    IDIOMA = "pt"


if __name__ == "__main__":
    main()
