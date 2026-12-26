"""Quem voa: a IA (uma rede neural em NumPy) e o jogador (teclado).

Os dois devolvem o mesmo par de comandos, [acelerador, giro], para a mesma física.
"""

import functools
import json
import math
from pathlib import Path

import numpy as np

from foguete.fisica import DT, EMPUXO_MAR, MOTOR_MIN, gravidade, limitar

AQUI = Path(__file__).parent
REDES = ["ia.json", "ia_dificeis.json"]
GANHO_GIRO = 4.0
TAXA_MAX = math.radians(40)  # rad/s


@functools.cache
def ler_rede(nome):
    return json.loads((AQUI / nome).read_text(encoding="utf-8"))


class IA:
    """Rede 20 → 128 → 128 → 10. Decide 10 vezes por segundo: 5 níveis de motor × 5 de giro."""

    MOTOR = [-1.0, 0.0, 0.25, 0.5, 1.0]
    GIRO = [0.0, TAXA_MAX, -TAXA_MAX, math.radians(12), -math.radians(12)]
    REPETE = 5  # passos com a mesma decisão

    def __init__(self, desafio):
        """Carrega a melhor rede para este desafio: a que tem medida nele."""
        dados = next(d for d in map(ler_rede, REDES) if desafio.chave in d["medidas"])
        self.medida = dados["medidas"][desafio.chave]  # taxa de sucesso em 10.000 voos, e IC 95%
        pesos, self.camadas, i = np.array(dados["pesos"]), [], 0
        for n, m in zip(dados["camadas"], dados["camadas"][1:]):
            w, b = pesos[i : i + n * m].reshape(n, m), pesos[i + n * m : i + n * m + m]
            self.camadas.append((w, b))
            i += n * m + m
        if i != len(pesos):
            raise ValueError(f"a rede tem {len(pesos)} pesos, e as camadas pedem {i}")
        self.recomecar()

    def recomecar(self):
        self.faltam = 0

    def decidir(self, observacao):
        x = observacao
        for k, (w, b) in enumerate(self.camadas):
            x = x @ w + b
            if k < len(self.camadas) - 1:
                x = np.tanh(x)
        return int(np.argmax(x[:5])), int(np.argmax(x[5:]))

    def comandar(self, voo):
        if self.faltam == 0:
            self.decisao = self.decidir(voo.observar())
            self.faltam = self.REPETE
        self.faltam -= 1
        motor, giro = self.decisao
        return self.MOTOR[motor], GANHO_GIRO * (self.GIRO[giro] - voo.foguete.wz)


class Jogador:
    """W/S movem um acelerador que fica onde você deixar. A/D giram; soltos, o giro para."""

    SOBE = 1.8  # curso do acelerador por segundo, de -1 a 1
    TWR_MAX, TWR_ACENDE = 1.5, 0.6  # empuxo dividido pelo peso

    def __init__(self):
        self.nivelar = True
        self.recomecar()

    def recomecar(self, decolando=False):
        """Nas missões o motor já começa aceso: o convés não segura o foguete."""
        self.acelerador, self.twr = 0.5 if decolando else -1.0, 0.0

    def comandar(self, voo, sobe=False, desce=False, esquerda=False, direita=False):
        f = voo.foguete
        self.acelerador = limitar(self.acelerador + self.SOBE * DT * (sobe - desce), -1.0, 1.0)
        # O comando pede empuxo/peso, e não força: o foguete responde igual cheio ou vazio
        peso = f.massa * gravidade(f.y)
        pedido = (self.acelerador + 1) / 2 * self.TWR_MAX
        motor = pedido * peso / EMPUXO_MAR
        if motor < MOTOR_MIN:
            motor = MOTOR_MIN if pedido >= self.TWR_ACENDE else 0.0
        self.twr = min(motor, 1.0) * EMPUXO_MAR / peso
        taxa = TAXA_MAX * (esquerda - direita)
        if self.nivelar and esquerda == direita:
            taxa = limitar(-3.0 * f.psi, -TAXA_MAX, TAXA_MAX)
        return 2 * motor - 1, GANHO_GIRO * (taxa - f.wz)
