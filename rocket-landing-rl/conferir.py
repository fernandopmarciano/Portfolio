"""Refaz as contas do artigo a partir de dados/ e confere cada medida das duas versões.

    python conferir.py

Só usa a biblioteca padrão. Uma rede tem uma taxa só: voos concluídos sobre voos feitos. Um método é
a média ± desvio-padrão amostral (divisor n - 1) entre os seus treinos ou ajustes independentes. Todo
percentual, tempo e diferença do artigo e da página do simulador precisa sair de algum arquivo de
dados/. Aceita uma unidade de diferença na última casa, porque os arquivos já guardam valores
arredondados.
"""

import csv
import itertools
import json
import math
import re
from pathlib import Path
from statistics import mean, stdev

AQUI = Path(__file__).resolve().parent
RETIRADO = "caos"  # desafio que saiu do jogo; os arquivos de dados/ ainda o trazem
COMUNS = ("classico", "chegada", "rasante", "alvo", "missao3")  # treinados pelas referências
INTEIROS = ("treinos_escolha.json",)  # a nota que escolhe a rede usa os 14 cenários


def texto(v, casas=2, sinal=""):
    s = f"{v:{sinal}.{casas}f}"
    return s if s.strip("+-0.") else s.lstrip("+-")


def percentual(acertos, n, casas=2):
    return f"{texto(100 * acertos / n, casas)}%"


def media_dp(valores, casas=2, unidade="%"):
    """99.60% ± 0.24% ou 24.3 ± 0.4 s."""
    m, dp = texto(mean(valores), casas), texto(stdev(valores), casas)
    return f"{m}% ± {dp}%" if unidade == "%" else f"{m} ± {dp}{unidade}"


def pior_caso(depois, antes):
    """Diferença entre as médias de dois métodos menos a margem de segurança da seção 4.5."""
    t_student = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78}  # graus de liberdade para baixo: mais duro
    partes_ = [(stdev(v) ** 2 / len(v), len(v) - 1) for v in (depois, antes)]
    total = sum(p for p, _ in partes_)
    livres = total**2 / sum(p**2 / k for p, k in partes_)
    return mean(depois) - mean(antes) - t_student[int(livres)] * math.sqrt(total)


def soma(linhas):
    linhas = list(linhas)
    return sum(a for a, _ in linhas), sum(n for _, n in linhas)


def taxa(linha):
    return 100 * linha[0] / linha[1]


def resultados(arquivo):
    """{modelo: {desafio: medidas}}, só com os desafios do artigo."""
    pilotos = json.loads(arquivo.read_text(encoding="utf-8")).get("resultados", {})
    if arquivo.name in INTEIROS:
        return pilotos
    return {p: {k: r for k, r in d.items() if k != RETIRADO} for p, d in pilotos.items()}


def contas(provas, chave="sucesso"):
    """{desafio: (voos que contam, voos feitos)}."""
    certo = (lambda r: round(r["sucesso"] * r["n"] / 100)) if chave == "sucesso" else None
    return {k: (certo(r) if certo else r[chave], r["n"]) for k, r in provas.items()}


def grupos(pilotos):
    """Os modelos do mesmo método, nos mesmos desafios. Nos duelos, um grupo por adversário."""
    saida = {}
    for nome, provas in pilotos.items():
        if nome != "PPO-MT23-s1":  # concorre à vaga do jogo, mas não é um dos dez treinos
            saida.setdefault((nome.partition(" x ")[2], *provas), []).append(provas)
    return [g for g in saida.values() if len(g) > 1]


def segundos(provas):
    return mean(r["segundos"] for r in provas.values())


def sustentados():
    """Todo texto que os dados sustentam, por tipo."""
    linhas, prontos, unicos, metodos = set(), set(), [], []
    for arquivo in sorted((AQUI / "dados").glob("*.json")):
        if arquivo.name == "velocidade.json":
            continue
        pilotos = resultados(arquivo)
        for provas in pilotos.values():
            for chave in ("sucesso", "derrotas", "empates"):
                if all(chave in r for r in provas.values()):
                    c = contas(provas, chave)
                    linhas |= {*c.values(), soma(c.values())}
                    if chave == "sucesso":
                        unicos.append({k: taxa(v) for k, v in c.items()} | {"": taxa(soma(c.values()))})
                        if all(k in c for k in COMUNS):
                            linhas.add(soma(c[k] for k in COMUNS))
            for r in provas.values():
                linhas |= {(k, r["n"]) for k in (r.get("falhas") or {}).values()}
                linhas.add((r.get("sem_solucao") or 0, r["n"]))
                if r.get("tanque_pct"):
                    prontos.add(f"{texto(r['tanque_pct'])}%")
                if r.get("segundos"):
                    prontos.add(f"{texto(r['segundos'])} s")
            if all(r.get("segundos") for r in provas.values()):
                prontos.add(f"{texto(segundos(provas))} s")
        for grupo in grupos(pilotos):
            for chave in ("sucesso", "derrotas", "empates"):
                if not all(chave in r for p in grupo for r in p.values()):
                    continue
                cada = [contas(p, chave) for p in grupo]
                valores = {k: [taxa(c[k]) for c in cada] for k in cada[0]}
                valores[""] = [taxa(soma(c.values())) for c in cada]
                if all(k in cada[0] for k in COMUNS):
                    prontos.add(media_dp([taxa(soma(c[k] for k in COMUNS)) for c in cada]))
                prontos |= {media_dp(v) for v in valores.values()}
                if chave == "sucesso":
                    metodos.append({k: mean(v) for k, v in valores.items()})
                    if arquivo.name.startswith("regra_") and arquivo.name.endswith("_12.json"):
                        anteriores = grupos(resultados(AQUI / "dados" / "treinos_anteriores.json"))[0]
                        antes = [taxa(soma(contas(p).values())) for p in anteriores]
                        prontos.add(texto(pior_caso(valores[""], antes), 2, "+"))
            if all(r.get("segundos") for p in grupo for r in p.values()):
                tempos = [segundos(p) for p in grupo]
                prontos |= {media_dp(tempos, casas, " s") for casas in (1, 2)}
    for prefixo in ("ref_", "tanque_parado_ref_"):  # o melhor modelo de referência em cada prova
        antigos = [
            contas(next(iter(resultados(a).values())))
            for a in (AQUI / "dados").glob(f"{prefixo}*.json")
        ]
        melhor = {k: max((m[k] for m in antigos), key=taxa) for k in antigos[0]}
        linhas |= {*melhor.values(), soma(melhor.values())}
        linhas.add(soma(melhor[k] for k in COMUNS if k in melhor))
    prontos |= {percentual(*r, casas) for r in linhas for casas in (1, 2)}
    for lista in (unicos, metodos):
        for a, b in itertools.permutations(lista, 2):
            if a.keys() == b.keys():
                prontos |= {texto(b[k] - a[k], 2, "+") for k in a}
    return prontos | outros()


def outros():
    """Minutos de treino, velocidade do simulador e freada usada."""
    prontos, minutos = set(), {}
    with open(AQUI / "dados" / "tempos_treino.csv", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            minutos.setdefault(linha["grupo"], []).append(float(linha["minutos"]))
    prontos |= {media_dp(v, 1, "") for v in minutos.values()}
    velocidade = json.loads((AQUI / "dados" / "velocidade.json").read_text(encoding="utf-8"))
    for m in velocidade["medidas"].values():
        prontos.add(media_dp(m["valores"], 0, ""))
        prontos.add(media_dp([v / 1e6 for v in m["valores"]], 2, ""))
    with open(AQUI / "dados" / "novos_freada.csv", encoding="utf-8") as f:
        prontos |= {f"{float(r['freada_media']):.3f}" for r in csv.DictReader(f)}
    return prontos


N = r"\d+(?:\.\d+)?"
CITADO = re.compile(
    rf"{N}% ± {N}%"  # um método
    rf"|(?<![\d.]){N} ± {N}(?: s\b)?"  # tempo ou velocidade de um método
    rf"|(?<![\d.]){N}%"  # uma rede
    rf"|(?<![\d.–])\d+\.\d\d s\b"  # tempo de uma rede
    rf"|(?<=[ |(])[+-]\d+\.\d\d(?![\d%])"  # diferença, em pontos percentuais
    rf"|(?<![\d.])0\.\d{{3}}\b"  # fração da freada
)
# Não são medidas: faixas do motor, partes do treino e constantes das equações e da rede
CONSTANTES = re.compile(
    r"40% (?:a|to) 100%|(?:próxima de|close to) 100%|(?:primeiros|first) 30%|```math.*?```|\$`.*?`\$|0\.02 s|0\.998|<https?[^>]*>"
    r"|\]\([^)]*\)|\n## (?:Referências|References).*",
    re.DOTALL,
)


def citados(pagina):
    """As medidas escritas na página, com ponto decimal."""
    t = pagina.read_text(encoding="utf-8").replace("−", "-").replace("\u00a0", " ")
    t = t.replace("**", "").replace("<br>", " ")
    if ".en." not in pagina.name:
        t = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", t)
        t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    else:
        t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    return CITADO.findall(CONSTANTES.sub(" ", t))


def partes(citado):
    """O formato (sem os algarismos) e os números, em unidades da última casa."""
    numeros = [round(float(v) * 10 ** len(v.partition(".")[2])) for v in re.findall(N, citado)]
    return re.sub(N, lambda v: str(len(v[0].partition(".")[2])), citado), tuple(numeros)


def tem_dado(citado, prontos):
    forma, valores = partes(citado)
    vizinhos = itertools.product((-1, 0, 1), repeat=len(valores))
    return any((forma, tuple(map(sum, zip(valores, v)))) in prontos for v in vizinhos)


if __name__ == "__main__":
    prontos, ruins = set(map(partes, sustentados())), 0
    for pasta in (AQUI, AQUI / "simulador"):
        for pagina in (pasta / "README.md", pasta / "README.en.md"):
            achados = citados(pagina)
            fora = [c for c in achados if not tem_dado(c, prontos)]
            ruins += len(fora)
            nome = pagina.relative_to(AQUI).as_posix()
            print(f"{nome}: {len(achados)} medidas, {len(fora)} sem dado que as sustente")
            print(*(f"   {c}" for c in fora), sep="\n", end="\n" if fora else "")
    raise SystemExit(1 if ruins else 0)
