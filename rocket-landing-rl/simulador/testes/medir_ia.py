"""Mede a IA num desafio: python testes/medir_ia.py motor [voos] [processos] [--original]

Com --original, as largadas e o fim do voo são os do projeto original, como no artigo.
"""

import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from foguete.desafios import POR_CHAVE  # noqa: E402
from foguete.pilotos import IA  # noqa: E402
from foguete.voo import FIM, SUCESSO, Voo  # noqa: E402

PRIMEIRA = 3_000_000  # sementes que nem o treino nem a escolha da rede usaram


def voar(chave, sementes, original=False):
    desafio = POR_CHAVE[chave]
    ia, fins = IA(desafio), []
    for semente in sementes:
        voo = Voo(semente, desafio, original=original)
        ia.recomecar()
        while not voo.fim:
            voo.passo(*ia.comandar(voo))
        fins.append((voo.fim, voo.segundos))
    return fins


if __name__ == "__main__":
    original = "--original" in sys.argv
    pedido = [a for a in sys.argv[1:] if a != "--original"]
    chave = pedido[0] if pedido else "motor"
    n = int(pedido[1]) if len(pedido) > 1 else 1000
    processos = int(pedido[2]) if len(pedido) > 2 else 4
    blocos = [range(PRIMEIRA + k, PRIMEIRA + n, processos) for k in range(processos)]
    with ProcessPoolExecutor(processos) as executor:
        partes = executor.map(voar, [chave] * processos, blocos, [original] * processos)
        voos = [v for parte in partes for v in parte]
    for fim, k in Counter(fim for fim, _ in voos).most_common():
        texto = f"{100 * k / n:.2f}%".replace(".", ",")
        print(f"{FIM[fim]:32} {k:6} de {n}   {texto}")
    tempos = [t for fim, t in voos if fim in SUCESSO]
    if tempos:
        texto = f"{mean(tempos):.2f} s".replace(".", ",")
        print(f"Tempo médio dos voos completos: {texto}")
