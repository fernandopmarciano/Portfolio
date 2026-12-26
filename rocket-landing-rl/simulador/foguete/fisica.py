"""Física do foguete, no plano da tela: posição (x, y) e uma rotação (psi).

É a do projeto original, que tem 6 graus de liberdade, escrita só para os 3 que o jogo usa.
Unidades do SI. x cresce para a direita, y para cima, e psi positivo gira para a esquerda.
"""

import math
from dataclasses import dataclass

import numpy as np

DT = 0.02  # s: 50 passos por segundo

# Foguete, inspirado no primeiro estágio do Falcon 9
MASSA_SECA = 2_000.0  # kg
COMBUSTIVEL_MAX = 18_000.0  # kg
ALTURA, RAIO = 42.6, 3.7 / 2  # m
AREA = 10.75  # m²
EMPUXO_MAR, EMPUXO_VACUO = 3 * 98_100.0, 3 * 113_900.0  # N, três motores
ISP_MAR, ISP_VACUO = 282.0, 311.0  # s
MOTOR_MIN = 0.40  # o motor não regula abaixo disso: ou 40%, ou apagado
GIMBAL_MAX, GIMBAL_TAXA, GIMBAL_ATRASO = math.radians(7), math.radians(100), 0.05
TORQUE_RCS = 5_000_000.0  # N·m, jatos de atitude
JATO_LATERAL, JATO_LATERAL_TETO = 50_000.0, 100.0  # N, e altitude em que eles acabam (m)
CD_CORPO, CD_BASE, CL_ALFA, CENTRO_PRESSAO = 0.4, 0.2, 2.0, 5.0
SOLO_ALTURA, SOLO_GANHO = 50.0, 1.03  # efeito solo

# Sensores de contato: (nome, x em raios, y em alturas, é perna ou motor?)
SENSORES = [
    ("nariz", 0.0, 0.50, False),
    ("corpo", -1.0, 0.20, False),
    ("corpo", 1.0, 0.20, False),
    ("corpo", -1.0, -0.10, False),
    ("corpo", 1.0, -0.10, False),
    ("perna", -2.5, -0.50, True),
    ("perna", 2.5, -0.50, True),
    ("motor", 0.0, -0.50, True),
]


def limitar(valor, minimo, maximo):
    return min(max(valor, minimo), maximo)


def gravidade(y):
    return 9.80665 * (6_371_000 / (6_371_000 + y)) ** 2


class Vento:
    """Vento médio com perfil logarítmico e rajadas de Ornstein-Uhlenbeck."""

    def __init__(self, semente, media, rajada):
        self.rng = np.random.default_rng([semente, 1])
        lado = 1.0 if self.rng.uniform(0, 2 * math.pi) < math.pi else -1.0
        self.media, self.rajada = lado * media, rajada
        self.gx = self.gy = 0.0

    def soprar(self, y):
        """Velocidade do vento (x, y) nesta altitude, um passo depois."""
        perfil = limitar(math.log(max(y, 0.1) / 0.1) / math.log(100.0), 0.0, 3.0)
        ruido = self.rng.normal(0, 1, size=3)  # o terceiro eixo não aparece na tela
        queda = math.exp(-DT / 5.0)
        forca = self.rajada * math.sqrt(1 - queda**2)
        self.gx = queda * self.gx + forca * ruido[0]
        self.gy = queda * self.gy + forca * ruido[1]
        return self.media * perfil + self.gx, 0.3 * self.gy


@dataclass
class Foguete:
    x: float = 0.0
    y: float = 200.0  # altitude do centro de massa (m)
    vx: float = 0.0
    vy: float = 0.0
    psi: float = 0.0  # inclinação (rad)
    wz: float = 0.0  # rotação (rad/s)
    combustivel: float = COMBUSTIVEL_MAX
    gimbal: float = 0.0
    motor: float = 0.0  # 0 a 1
    reforco: float = 1.0  # multiplica o empuxo: 1 é o motor original, o da IA

    @property
    def massa(self):
        return MASSA_SECA + self.combustivel

    @property
    def peso(self):
        return self.massa * gravidade(self.y)

    @property
    def cg(self):
        """Centro de massa em relação ao meio do foguete (m): sobe conforme o tanque esvazia."""
        return -5.0 + 3.0 * (1.0 - self.combustivel / COMBUSTIVEL_MAX)

    @property
    def base_y(self):
        """Altitude do bocal do motor (m)."""
        return self.y + math.cos(self.psi) * (self.cg - ALTURA / 2)

    def ponto(self, bx, by):
        """Leva um ponto do corpo, medido do meio do foguete, para o mundo."""
        c, s, by = math.cos(self.psi), math.sin(self.psi), by + self.cg
        return self.x + c * bx - s * by, self.y + s * bx + c * by

    def sensores(self):
        for nome, fx, fy, apoio in SENSORES:
            yield nome, *self.ponto(fx * RAIO, fy * ALTURA), apoio

    def passo(self, acelerador, giro, vento):
        """Avança DT. Os dois comandos vão de -1 a 1; ``giro`` move bocal e jatos juntos."""
        c, s = math.cos(self.psi), math.sin(self.psi)

        pedido = 0.5 * limitar(acelerador, -1.0, 1.0) + 0.5
        self.motor = 0.0 if pedido < MOTOR_MIN else min(pedido, 1.0)
        giro = limitar(giro, -1.0, 1.0)
        passo_max = GIMBAL_TAXA * DT
        alvo = self.gimbal + limitar(giro * GIMBAL_MAX - self.gimbal, -passo_max, passo_max)
        alvo = limitar(alvo, -GIMBAL_MAX, GIMBAL_MAX)
        self.gimbal += (1.0 - math.exp(-DT / GIMBAL_ATRASO)) * (alvo - self.gimbal)

        # Empuxo, no corpo: lado e eixo
        lado = eixo = consumo = 0.0
        if self.combustivel > 0:
            ar = limitar(self.y / 70_000, 0.0, 1.0)
            empuxo = self.reforco * self.motor * (EMPUXO_MAR + (EMPUXO_VACUO - EMPUXO_MAR) * ar)
            if self.y < SOLO_ALTURA:
                empuxo *= 1.0 + (SOLO_GANHO - 1.0) * (1.0 - self.y / SOLO_ALTURA)
            lado, eixo = empuxo * math.sin(self.gimbal), empuxo * math.cos(self.gimbal)
            consumo = empuxo / ((ISP_MAR + (ISP_VACUO - ISP_MAR) * ar) * 9.80665)

        # Arrasto e sustentação, pela velocidade em relação ao ar
        ux, uy = self.vx - vento[0], self.vy - vento[1]
        v = math.hypot(ux, uy)
        ar_x = ar_y = 0.0
        if v > 0.1:
            alfa = math.atan2(abs(c * ux + s * uy), abs(-s * ux + c * uy))
            q = 0.5 * 1.225 * math.exp(-max(self.y, 0.0) / 8_500.0) * v * v * AREA
            arrasto = q * (CD_CORPO + CD_BASE * math.sin(alfa) ** 2)
            ar_x, ar_y = -arrasto * ux / v, -arrasto * uy / v
            ao_longo = (-s * ux + c * uy) / v
            nx, ny = -s - ao_longo * ux / v, c - ao_longo * uy / v
            norma = math.hypot(nx, ny)
            if alfa > 0.001 and norma > 1e-6:
                sustentacao = q * CL_ALFA * math.sin(alfa) * math.cos(alfa)
                ar_x += sustentacao * nx / norma
                ar_y += sustentacao * ny / norma

        fx = c * lado - s * eixo + ar_x
        fy = s * lado + c * eixo + ar_y - self.peso
        if self.y < JATO_LATERAL_TETO:
            fx += giro * JATO_LATERAL * (1.0 - self.y / JATO_LATERAL_TETO)
        torque = (
            lado * (ALTURA / 2 + self.cg)
            - (c * ar_x + s * ar_y) * (CENTRO_PRESSAO + self.cg)
            + giro * TORQUE_RCS
            - 50.0 * self.wz
        )

        # Força constante durante o passo: a integração abaixo é o RK4 do projeto, já resolvido
        self.combustivel = max(0.0, self.combustivel - consumo * DT)
        inercia = self.massa * (0.08 * ALTURA**2 + self.cg**2)
        ax, ay, aw = fx / self.massa, fy / self.massa, torque / inercia
        self.x += DT * (self.vx + 0.5 * DT * ax)
        self.y += DT * (self.vy + 0.5 * DT * ay)
        self.psi += DT * (self.wz + 0.5 * DT * aw)
        self.psi = (self.psi + math.pi) % (2 * math.pi) - math.pi
        self.vx += DT * ax
        self.vy += DT * ay
        self.wz += DT * aw
