"""Refaz as contas do artigo a partir de dados/ e confere cada medida com erro das duas versões.

    python conferir.py

Só usa a biblioteca padrão. Um percentual passa se algum voo contado em dados/ o produz: uma prova,
a soma de várias provas do mesmo piloto, ou a média de três treinos. As diferenças em pontos são
refeitas pelo método de Newcombe (entre modelos) ou de Welch (entre três treinos e três). Em toda
medida, o valor depois de ± é a margem do IC 95%: a maior distância entre a estimativa e os limites
do intervalo. Também reprova percentual sem erro e a notação com os dois limites. Confere o artigo
e a página do simulador. Aceita uma unidade de diferença na última casa, porque os arquivos já
guardam valores arredondados.
"""

import csv
import itertools
import json
import math
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
T95 = {
    2: 4.302653,
    3: 3.182446,
    4: 2.776445,
    5: 2.570582,
    9: 2.262157,
}  # t de Student, por graus de liberdade
RETIRADO = "caos"  # desafio que saiu do jogo; os arquivos de dados/ ainda o trazem
COMUNS = (
    "classico",
    "chegada",
    "rasante",
    "alvo",
    "missao3",
)  # desafios que os modelos de referência treinaram


def wilson(acertos, n, z=1.96):
    p, d = acertos / n, 1 + z * z / n
    meio = (p + z * z / (2 * n)) / d
    raio = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * p, 100 * max(0, meio - raio), 100 * min(1, meio + raio)


def texto(v, casas, sinal=""):
    s = f"{v:{sinal}.{casas}f}"
    return s if s.strip("+-0.") else s.lstrip("+-")


def margem(v, baixo, alto):
    """O lado maior do intervalo."""
    return max(v - baixo, alto - v)


def percentual(acertos, n, casas=2):
    v = wilson(acertos, n)
    return f"{texto(v[0], casas)}% ± {texto(margem(*v), casas)}%"


def soma(linhas):
    return sum(a for a, _ in linhas), sum(n for _, n in linhas)


def media_dp(v):
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def dos_treinos(linhas):
    m, dp = media_dp([100 * a / n for a, n in linhas])
    raio = T95[len(linhas) - 1] * dp / math.sqrt(len(linhas))
    if dp == 0:
        raio = margem(*wilson(*soma(linhas)))
    return f"{texto(m, 2)}% ± {texto(raio, 2)}%"


def pontos(d, baixo, alto):
    return f"{texto(d, 2, '+')} ± {texto(margem(d, baixo, alto), 2)}"


def newcombe(a, b):
    (pa, la, ha), (pb, lb, hb) = wilson(*a), wilson(*b)
    d = pb - pa
    return pontos(d, d - math.hypot(pb - lb, ha - pa), d + math.hypot(hb - pb, pa - la))


def welch(a, b):
    (ma, sa), (mb, sb) = (
        media_dp([100 * x / n for x, n in a]),
        media_dp([100 * x / n for x, n in b]),
    )
    va, vb = sa**2 / len(a), sb**2 / len(b)
    livres = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
    raio = T95[int(livres + 1e-9)] * math.sqrt(va + vb)
    return pontos(mb - ma, mb - ma - raio, mb - ma + raio)


def tempo(piloto):
    """Média das provas, em segundos, com o IC 95% dos voos concluídos."""
    provas = piloto.values()
    m = sum(r["segundos"] for r in provas) / len(provas)
    raio = 1.96 * math.sqrt(
        sum(r["segundos_dp"] ** 2 / (r["n"] * r["sucesso"] / 100) for r in provas)
    )
    raio /= len(provas)
    return f"{texto(m, 2)} ± {texto(raio, 2)} s"


def tempo_dos_treinos(trio, casas=1):
    m, dp = media_dp([sum(r["segundos"] for r in p.values()) / len(p) for p in trio])
    raio = T95[2] * dp / math.sqrt(3)
    return f"{texto(m, casas)} ± {texto(raio, casas)} s"


def repeticoes(valores, casas):
    """Média ± margem do IC 95% (t de Student) de uma medida repetida."""
    m, dp = media_dp(valores)
    raio = T95[len(valores) - 1] * dp / math.sqrt(len(valores))
    return f"{texto(m, casas)} ± {texto(raio, casas)}"


def resultados(arquivo):
    """Os pilotos do arquivo, só com os desafios do artigo. A nota de seleção usou os 14 cenários."""
    pilotos = json.loads(arquivo.read_text(encoding="utf-8")).get("resultados", {})
    if arquivo.name == "sementes_selecao.json":
        return pilotos
    return {p: {k: r for k, r in d.items() if k != RETIRADO} for p, d in pilotos.items()}


def outras():
    """Minutos de treino, velocidade do simulador, freada usada e combustível gasto."""
    with open(AQUI / "dados" / "tempos_treino.csv", encoding="utf-8") as f:
        grupos = {}
        for linha in csv.DictReader(f):
            grupos.setdefault(linha["grupo"], []).append(float(linha["minutos"]))
    prontos = {repeticoes(v, 1) for v in grupos.values()}
    medidas = json.loads((AQUI / "dados" / "velocidade.json").read_text(encoding="utf-8"))[
        "medidas"
    ]
    for m in medidas.values():
        for escala, casas in ((1, 0), (1e6, 2)):
            prontos.add(repeticoes([v / escala for v in m["valores"]], casas))
    with open(AQUI / "dados" / "novos_freada.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raio = 1.96 * float(r["freada_desvio"]) / math.sqrt(int(r["pousos"]))
            prontos.add(f"{texto(float(r['freada_media']), 3)} ± {texto(raio, 3)}")
    for arquivo in (AQUI / "dados").glob("*.json"):
        for r in (
            r for p in resultados(arquivo).values() for r in p.values() if r.get("tanque_pct")
        ):
            m, dp = r["tanque_pct"], r["tanque_pct_dp"]
            raio = 1.96 * dp / math.sqrt(r["n"] * r["sucesso"] / 100)
            prontos.add(f"{texto(m, 2)}% ± {texto(raio, 2)}%")
    return prontos


def tempos():
    prontos = set()
    for arquivo in (AQUI / "dados").glob("*.json"):
        pilotos = list(resultados(arquivo).values())
        if len(pilotos) == 3 and all(r.get("segundos") for p in pilotos for r in p.values()):
            prontos |= {tempo_dos_treinos(pilotos, casas) for casas in (1, 2)}
        prontos |= {tempo(p) for p in pilotos if all(r.get("segundos_dp") for r in p.values())}
        for r in (r for p in pilotos for r in p.values() if r.get("segundos_ic95")):
            m, (baixo, alto) = r["segundos"], r["segundos_ic95"]
            prontos.add(f"{texto(m, 2)} ± {texto(margem(m, baixo, alto), 2)} s")
    return prontos


def ler():
    """{arquivo: [{prova: (acertos, voos)} de cada piloto]}, e as linhas cruas."""
    modelos, crus = {}, []
    for arquivo in sorted((AQUI / "dados").glob("*.json")):
        pilotos = list(resultados(arquivo).values())
        modelos[arquivo.name] = [
            {k: (round(r["sucesso"] * r["n"] / 100), r["n"]) for k, r in p.items()} for p in pilotos
        ]
        crus += pilotos
    return modelos, crus


def sustentados():
    modelos, crus = ler()
    todos = [m for lista in modelos.values() for m in lista]
    linhas = {r for m in todos for r in [*m.values(), soma(m.values())]}
    for m in crus:  # nos duelos, também as derrotas e os empates
        for chave in ("derrotas", "empates"):
            if all(chave in r for r in m.values()):
                linhas.add(soma([(r[chave], r["n"]) for r in m.values()]))
        for r in m.values():  # os motivos de falha e as largadas que ninguém venceu
            linhas |= {(k, r["n"]) for k in (r.get("falhas") or {}).values()}
            linhas.add((r.get("sem_solucao") or 0, r["n"]))
    for prefixo in ("ref_", "tanque_parado_ref_"):  # o melhor modelo de referência em cada prova
        antigos = [ms[0] for nome, ms in modelos.items() if nome.startswith(prefixo)]
        melhor = {k: max((m[k] for m in antigos), key=lambda r: r[0] / r[1]) for k in antigos[0]}
        linhas |= {*melhor.values(), soma(melhor.values())}
        linhas.add(soma([melhor[k] for k in COMUNS if k in melhor]))
    linhas |= {soma([m[k] for k in COMUNS]) for m in todos if all(k in m for k in COMUNS)}
    prontos = {percentual(*r, casas) for r in linhas for casas in (1, 2)}

    trios = [lista for lista in modelos.values() if len(lista) == 3]
    for trio in trios:
        for provas in [*([k] for k in trio[0]), list(trio[0])]:
            prontos.add(dos_treinos([soma([m[k] for k in provas]) for m in trio]))
    for arquivo in (AQUI / "dados").glob("duelo_treinos_*.json"):
        pilotos = list(resultados(arquivo).values())
        for chave in ("derrotas", "empates"):
            contas = [soma([(r[chave], r["n"]) for r in p.values()]) for p in pilotos]
            prontos.add(dos_treinos(contas))
    tres = [[soma(m.values()) for m in trio] for trio in trios]
    prontos |= {welch(a, b) for a, b in itertools.permutations(tres, 2) if a != b}
    for a, b in itertools.permutations(todos, 2):
        if a.keys() == b.keys():
            pares = [*((a[k], b[k]) for k in a), (soma(a.values()), soma(b.values()))]
            prontos |= {newcombe(x, y) for x, y in pares}
    return prontos


N = r"[+-]?\d+(?:\.\d+)?"
CITADO = re.compile(rf"{N}%? ± {N}(?:%| s\b)?")
LIMITES = re.compile(rf"\[{N}%?[;,] {N}%?\]")  # a notação com os dois limites, que não se usa mais


# Não são medidas: o nome do intervalo, constantes do jogo e do treino, e uma regra de cálculo
CONSTANTES = re.compile(
    r"IC 95%|95% (?:CI|interval|confidence)|(?:intervalos?|confiança) de 95%|Wilson's 95%"
    r"|40% (?:a|to) 100%|(?:primeiros|first) 30%|(?:empatam em|tie at) 100%"
)


def corrido(pagina):
    """O texto da página sem marcas que atrapalham a leitura dos números."""
    t = pagina.read_text(encoding="utf-8").replace("−", "-").replace("\u00a0", " ")
    return t.replace("**", "").replace("<br>", " ")


def citados(pagina):
    t = corrido(pagina)
    if ".en." not in pagina.name:
        t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    return CITADO.findall(t)


def sem_erro(pagina):
    """Percentuais escritos sem intervalo."""
    t = CONSTANTES.sub("", re.sub(r"\]\([^)]*\)|<http[^>]*>", "]", corrido(pagina)))
    t = re.sub(r"[\d.,]+% ± [\d.,]+%", "", t)
    return re.findall(r".{0,45}\d%.{0,25}", t) + LIMITES.findall(t.replace(",", "."))


def partes(citado):
    """O formato (sem os algarismos) e os números, em unidades da última casa."""
    numeros = [round(float(v) * 10 ** len(v.partition(".")[2])) for v in re.findall(N, citado)]
    return re.sub(rf"{N}", lambda v: str(len(v[0].partition(".")[2])), citado), numeros


def tem_dado(citado, prontos):
    forma, valores = partes(citado)
    vizinhos = itertools.product((-1, 0, 1), repeat=len(valores))
    return any((forma, tuple(map(sum, zip(valores, v)))) in prontos for v in vizinhos)


if __name__ == "__main__":
    prontos = {(forma, tuple(v)) for forma, v in map(partes, sustentados() | tempos() | outras())}
    ruins = 0
    for pasta in (AQUI, AQUI / "simulador"):
        for pagina in (pasta / "README.md", pasta / "README.en.md"):
            achados, nus = citados(pagina), sem_erro(pagina)
            fora = [c for c in achados if not tem_dado(c, prontos)]
            ruins += len(fora) + len(nus)
            nome = pagina.relative_to(AQUI).as_posix()
            print(
                f"{nome}: {len(achados)} medidas com erro, {len(fora)} sem dado que as sustente",
                end="",
            )
            print(f", {len(nus)} percentuais sem erro")
            print(*(f"   {c}" for c in fora + nus), sep="\n", end="\n" if fora + nus else "")
    raise SystemExit(1 if ruins else 0)
