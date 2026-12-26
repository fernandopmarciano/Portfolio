"""Refaz as contas do artigo a partir de dados/ e confere cada percentual das duas versões.

    python conferir.py

Só usa a biblioteca padrão. Um percentual passa se algum voo contado em dados/ o produz: uma prova,
a soma de várias provas do mesmo piloto, ou a média de três treinos. As diferenças em pontos são
refeitas pelo método de Newcombe (entre pilotos) ou de Welch (entre três treinos e três). Aceita uma
unidade de diferença na última casa, porque os arquivos já guardam valores arredondados.
"""

import itertools
import json
import math
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
T95 = {2: 4.302653, 3: 3.182446, 4: 2.776445}  # t de Student, por graus de liberdade
JULHO = ("classico", "chegada", "rasante", "alvo", "missao3")  # o que os modelos antigos treinaram


def wilson(acertos, n, z=1.96):
    p, d = acertos / n, 1 + z * z / n
    meio = (p + z * z / (2 * n)) / d
    raio = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * p, 100 * max(0, meio - raio), 100 * min(1, meio + raio)


def texto(v, casas, sinal=""):
    s = f"{v:{sinal}.{casas}f}"
    return s if s.strip("+-0.") else s.lstrip("+-")


def percentual(acertos, n):
    casas = 2 if n >= 5000 else 1
    return "{}% [{}; {}]".format(*(texto(v, casas) for v in wilson(acertos, n)))


def soma(linhas):
    return sum(a for a, _ in linhas), sum(n for _, n in linhas)


def media_dp(v):
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def dos_treinos(linhas):
    m, dp = media_dp([100 * a / n for a, n in linhas])
    raio = T95[len(linhas) - 1] * dp / math.sqrt(len(linhas))
    baixo, alto = max(0, m - raio), min(100, m + raio)
    if dp == 0:
        _, baixo, alto = wilson(*soma(linhas))
    return f"{texto(m, 2)}% ± {texto(dp, 2)} [{texto(baixo, 2)}; {texto(alto, 2)}]"


def pontos(d, baixo, alto):
    return f"{texto(d, 2, '+')} [{texto(baixo, 2, '+')}; {texto(alto, 2, '+')}]"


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


def ler():
    """{arquivo: [{prova: (acertos, voos)} de cada piloto]}, e as linhas cruas."""
    modelos, crus = {}, []
    for arquivo in sorted((AQUI / "dados").glob("*.json")):
        pilotos = list(json.loads(arquivo.read_text(encoding="utf-8"))["resultados"].values())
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
    for prefixo in ("julho_", "tanque_parado_julho_"):  # o melhor modelo antigo em cada prova
        antigos = [ms[0] for nome, ms in modelos.items() if nome.startswith(prefixo)]
        melhor = {k: max((m[k] for m in antigos), key=lambda r: r[0] / r[1]) for k in antigos[0]}
        linhas |= {*melhor.values(), soma(melhor.values())}
        linhas.add(soma([melhor[k] for k in JULHO if k in melhor]))
    linhas |= {soma([m[k] for k in JULHO]) for m in todos if all(k in m for k in JULHO)}
    prontos = {percentual(*r) for r in linhas}

    trios = [lista for lista in modelos.values() if len(lista) == 3]
    for trio in trios:
        for provas in [*([k] for k in trio[0]), list(trio[0])]:
            prontos.add(dos_treinos([soma([m[k] for k in provas]) for m in trio]))
    tres = [[soma(m.values()) for m in trio] for trio in trios]
    prontos |= {welch(a, b) for a, b in itertools.permutations(tres, 2) if a != b}
    for a, b in itertools.permutations(todos, 2):
        if a.keys() == b.keys():
            pares = [*((a[k], b[k]) for k in a), (soma(a.values()), soma(b.values()))]
            prontos |= {newcombe(x, y) for x, y in pares}
    return prontos


N = r"[+-]?\d+\.\d+"
CITADO = re.compile(rf"{N}%?(?: ± {N})? \[{N}; {N}\]")


def citados(pagina):
    t = pagina.read_text(encoding="utf-8").replace("−", "-")
    if ".en." in pagina.name:
        t = re.sub(r"(\[[+-]?[\d.]+), ", r"\1; ", t)
    else:
        t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    return CITADO.findall(t)


def partes(citado):
    """O formato (sem os algarismos) e os números, em unidades da última casa."""
    numeros = [round(float(v) * 10 ** len(v.partition(".")[2])) for v in re.findall(N, citado)]
    return re.sub(rf"{N}", lambda v: str(len(v[0].partition(".")[2])), citado), numeros


def tem_dado(citado, prontos):
    forma, valores = partes(citado)
    vizinhos = itertools.product((-1, 0, 1), repeat=len(valores))
    return any((forma, tuple(map(sum, zip(valores, v)))) in prontos for v in vizinhos)


if __name__ == "__main__":
    prontos = {(forma, tuple(v)) for forma, v in map(partes, sustentados())}
    ruins = 0
    for pagina in (AQUI / "README.md", AQUI / "README.en.md"):
        achados = citados(pagina)
        fora = [c for c in achados if not tem_dado(c, prontos)]
        ruins += len(fora)
        print(
            f"{pagina.name}: {len(achados)} números com erro, {len(fora)} sem dado que os sustente"
        )
        print(*(f"   {c}" for c in fora), sep="\n", end="\n" if fora else "")
    raise SystemExit(1 if ruins else 0)
