"""Mede a IA num desafio: python testes/medir_ia.py motor [voos] [processos]"""

import math
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean, stdev

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from foguete.desafios import POR_CHAVE  # noqa: E402
from foguete.pilotos import IA  # noqa: E402
from foguete.voo import FIM, SUCESSO, Voo  # noqa: E402

PRIMEIRA = 3_000_000  # sementes que nem o treino nem a escolha da rede usaram


def voar(chave, sementes):
    desafio = POR_CHAVE[chave]
    ia, fins = IA(desafio), []
    for semente in sementes:
        voo = Voo(semente, desafio)
        ia.recomecar()
        while not voo.fim:
            voo.passo(*ia.comandar(voo))
        fins.append((voo.fim, voo.segundos))
    return fins


def wilson(k, n, z=1.959964):
    """Intervalo de confiança de 95% de uma proporção."""
    p, d = k / n, 1 + z * z / n
    meio = (p + z * z / (2 * n)) / d
    folga = z / d * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return 100 * p, 100 * (meio - folga), 100 * (meio + folga)


if __name__ == "__main__":
    chave = sys.argv[1] if len(sys.argv) > 1 else "motor"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    processos = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    blocos = [range(PRIMEIRA + k, PRIMEIRA + n, processos) for k in range(processos)]
    with ProcessPoolExecutor(processos) as executor:
        voos = [v for bloco in executor.map(voar, [chave] * processos, blocos) for v in bloco]
    for fim, k in Counter(fim for fim, _ in voos).most_common():
        p, a, b = wilson(k, n)
        texto = f"{p:.2f}% [{a:.2f}; {b:.2f}]".replace(".", ",")
        print(f"{FIM[fim]:32} {k:6} de {n}   {texto}")
    tempos = [t for fim, t in voos if fim in SUCESSO]
    if len(tempos) > 1:
        media, erro = mean(tempos), 1.959964 * stdev(tempos) / math.sqrt(len(tempos))
        texto = f"{media:.2f} s [{media - erro:.2f}; {media + erro:.2f}]".replace(".", ",")
        print(f"Tempo médio dos voos completos, com IC 95%: {texto}")
