"""Quem voa: a IA (uma rede neural em NumPy) e o jogador (teclado).

Os dois devolvem o mesmo par de comandos, [acelerador, giro], para a mesma física.
"""

import functools
import json
import math
from pathlib import Path

import numpy as np

from foguete.desafios import ALVO
from foguete.fisica import EMPUXO_MAR, MOTOR_MIN, limitar

AQUI = Path(__file__).parent
REDES = ["ia.json", "ia_dificeis.json"]
GANHO_GIRO = 4.0
TAXA_MAX = math.radians(40)  # rad/s


@functools.cache
def ler_rede(nome):
    """As medidas da rede e as camadas dela, já como matrizes."""
    dados = json.loads((AQUI / nome).read_text(encoding="utf-8"))
    pesos, camadas, i = np.array(dados["pesos"]), [], 0
    for n, m in zip(dados["camadas"], dados["camadas"][1:]):
        w, b = pesos[i : i + n * m].reshape(n, m), pesos[i + n * m : i + n * m + m]
        camadas.append((w, b))
        i += n * m + m
    if i != len(pesos):
        raise ValueError(f"a rede tem {len(pesos)} pesos, e as camadas pedem {i}")
    return dados["medidas"], camadas


class IA:
    """Rede 20 → 128 → 128 → 10. Decide 10 vezes por segundo: 5 níveis de motor × 5 de giro."""

    MOTOR = [-1.0, 0.0, 0.25, 0.5, 1.0]
    GIRO = [0.0, TAXA_MAX, -TAXA_MAX, math.radians(12), -math.radians(12)]
    REPETE = 5  # passos com a mesma decisão

    def __init__(self, desafio):
        """Carrega a melhor rede para este desafio: a que tem medida nele.

        Nos desafios de alvo, depois do acerto quem pousa é sempre a rede principal."""
        principal, *outras = map(ler_rede, REDES)
        medidas, self.antes = next((r for r in outras if desafio.chave in r[0]), principal)
        self.depois = principal[1] if desafio.tipo == ALVO else self.antes
        self.medida = medidas.get(desafio.chave)  # taxa de sucesso em 2.000 voos, e IC 95%
        self.recomecar()

    def recomecar(self):
        self.faltam = 0

    def decidir(self, x, camadas):
        for k, (w, b) in enumerate(camadas):
            x = x @ w + b
            if k < len(camadas) - 1:
                x = np.tanh(x)
        return int(np.argmax(x[:5])), int(np.argmax(x[5:]))

    def comandar(self, voo):
        if self.faltam == 0:
            self.decisao = self.decidir(voo.observar(), self.antes if voo.cacando else self.depois)
            self.faltam = self.REPETE
        self.faltam -= 1
        motor, giro = self.decisao
        return self.MOTOR[motor], GANHO_GIRO * (self.GIRO[giro] - voo.foguete.wz)


class Jogador:
    """W segurado empurra com 3 vezes o peso, cheio ou vazio; solto, o motor apaga e a gravidade
    leva. Não há freio: para frear, é virar o foguete e acelerar no sentido contrário. A/D
    inclinam; soltos, o giro para e o foguete fica na inclinação em que estava.

    É um motor mais forte que o da IA, que foi treinada com o original: com ele, tirar da queda um
    foguete cheio levava 7 s."""

    TAXA = math.radians(60)  # rad/s
    FORCA, DECOLAR = 3.0, 1.2  # empuxo dividido pelo peso

    def __init__(self):
        self.nivelar = False
        self.recomecar()

    def recomecar(self):
        self.twr = 0.0

    def comandar(self, voo, sobe=False, esquerda=False, direita=False):
        f = voo.foguete
        # Na decolagem o motor não apaga: o convés não segura o foguete
        self.twr = self.FORCA if sobe else self.DECOLAR if voo.decolando else 0.0
        f.reforco = self.FORCA * f.peso / EMPUXO_MAR
        motor = max(self.twr / self.FORCA, MOTOR_MIN) if self.twr else 0.0
        taxa = self.TAXA * (esquerda - direita)
        if self.nivelar and esquerda == direita:
            taxa = limitar(-3.0 * f.psi, -self.TAXA, self.TAXA)
        return 2 * motor - 1, GANHO_GIRO * (taxa - f.wz)
