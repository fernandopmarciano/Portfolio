"""Um voo: a largada sorteada, o que se mexe sozinho e as regras."""

import math
from typing import NamedTuple

import numpy as np

from foguete.desafios import ALVO, MISSAO, vaivem
from foguete.fisica import DT, EMPUXO_MAR, Foguete, Vento, gravidade, limitar

BARCA_LARGURA, CONVES = 50.0, 8.0  # m
BORDA = 5.0  # m: faixa perigosa nas pontas da barca
CENTRO = 20.0  # m: distância máxima até o meio da barca
ALVO_RAIO = 8.0  # m


class Toque(NamedTuple):
    """Até quanto o toque na barca vale, em relação ao convés."""

    vy: float  # m/s, na vertical
    v: float  # m/s, no total
    inclinacao: float  # graus
    rotacao: float  # graus/s


TOQUE_IA = Toque(5.0, 8.0, 10.0, 15.0)  # os do projeto original, em que a IA foi medida
TOQUE_JOGADOR = Toque(12.0, 15.0, 15.0, 30.0)

FIM = {
    "pousou": "POUSOU!",
    "missao": "MISSÃO CUMPRIDA!",
    "alvo": "ALVO ATINGIDO!",
    "agua": "Caiu na água",
    "borda": "Pousou na borda da barca",
    "cedo": "Tocou na barca antes da hora",
    "forte": "Bateu forte demais",
    "inclinado": "Tocou inclinado",
    "girando": "Tocou girando",
    "longe": "Longe do centro da barca",
    "corpo": "Bateu com o corpo do foguete",
    "fora": "Saiu do campo de voo",
    "seco": "Ficou sem combustível",
    "tempo": "Tempo esgotado",
}
SUCESSO = ("pousou", "missao", "alvo")


class Voo:
    """A mesma semente dá a mesma largada, o mesmo vento e as mesmas falhas. O toque do
    jogador é mais tolerante."""

    def __init__(self, semente, desafio, tempo_max=None, jogador=False, original=False):
        d = desafio.sortear(np.random.default_rng(semente))
        if not original:  # as largadas do projeto original quase não mudam de lugar
            d = desafio.espalhar(d, np.random.default_rng([semente, 2]))
        self.desafio = desafio
        self.missao = desafio.tipo == MISSAO
        # No projeto original, o desafio de alvo acaba no alvo. No jogo ainda falta pousar
        extra = desafio.tipo == ALVO and not original
        self.pousa_depois = self.missao or extra
        self.tempo_max = desafio.tempo + 30.0 * extra if tempo_max is None else tempo_max
        self.barca_x, self.barca_vx = d["barca_x"], d["barca_vx"]
        self.conves, self.conves_vy = CONVES, 0.0
        self.alvos, self.acertos = d.get("alvos", []), 0
        self.alvo_v = 0.0, 0.0
        self.onda, self.orbita, self.apagao = (d.get(k) for k in ("onda", "orbita", "apagao"))
        self.centro = self.alvos[0] if self.orbita else None
        if self.missao:  # decola do convés, já com um empurrão
            largada = {"x": self.barca_x, "y": CONVES + 31.3, "vy": 5.0}
        else:
            largada = {k: d[k] for k in ("x", "y", "vx", "vy", "psi", "wz")}
        self.foguete = Foguete(combustivel=d["combustivel"], **largada)
        self.toque = TOQUE_JOGADOR if jogador else TOQUE_IA
        self.vento = Vento(semente, d["vento"], d["rajada"])
        self.sopro = self.vento.soprar(self.foguete.y)
        self.passos = 0
        self.fim = None  # uma chave de FIM quando o voo termina
        self._mover()

    @property
    def segundos(self):
        return self.passos * DT

    @property
    def venceu(self):
        return self.fim in SUCESSO

    @property
    def cacando(self):
        """O objetivo de agora é um alvo, e não a barca?"""
        return self.acertos < len(self.alvos)

    @property
    def sem_motor(self):
        """O motor está apagado agora? Ele não avisa, nem para a IA."""
        if self.apagao is None:
            return False
        dura, cada, primeiro = self.apagao
        t = self.segundos
        return t >= primeiro and (t - primeiro) % cada < dura

    @property
    def decolando(self):
        """Os 2 primeiros segundos de uma missão, em que encostar no convés não conta."""
        return self.missao and self.passos <= 100

    def _mover(self):
        """Leva o convés e o alvo até onde eles estão neste instante."""
        t = self.segundos
        if self.onda:
            sobe, self.conves_vy = vaivem(t, *self.onda)
            self.conves = CONVES + sobe
        if self.orbita:
            tamanho, ritmo, fase = self.orbita
            x, vx = vaivem(t, tamanho, ritmo, fase + 0.5 * math.pi)
            y, vy = vaivem(t, tamanho, ritmo, fase)
            self.alvos, self.alvo_v = [(self.centro[0] + x, self.centro[1] + y)], (vx, vy)

    def passo(self, acelerador, giro):
        if self.fim:
            return
        self.sopro = self.vento.soprar(self.foguete.y)
        self.foguete.passo(-1.0 if self.sem_motor else acelerador, giro, self.sopro)
        self.passos += 1
        self.barca_x += self.barca_vx * DT
        self._mover()
        self.fim = self._regras()
        if self.pousa_depois and self.fim == "alvo":  # um alvo a menos: o voo continua
            self.acertos += 1
            self.fim = None
        elif self.pousa_depois and self.fim == "pousou":
            self.fim = "missao"

    def _regras(self):
        f = self.foguete
        if self.segundos >= self.tempo_max - 1e-9:
            return "tempo"
        sensores = list(f.sensores())
        if self.cacando:
            ax, ay = self.alvos[self.acertos]
            if any(math.hypot(x - ax, y - ay) <= ALVO_RAIO for _, x, y, _ in sensores):
                return "alvo"
        corpo = False
        for _nome, x, y, apoio in sensores:
            na_barca = abs(x - self.barca_x) < BARCA_LARGURA / 2
            if y > (self.conves if na_barca else 0.0):
                continue
            vy = f.vy - self.conves_vy
            if not apoio:
                corpo = True
            elif not na_barca:
                return "agua"
            elif BARCA_LARGURA / 2 - abs(x - self.barca_x) < BORDA:
                return "borda"
            elif self.cacando:
                if not self.decolando:
                    return "cedo"
            elif abs(vy) >= self.toque.vy or math.hypot(f.vx, vy) >= self.toque.v:
                return "forte"
            elif abs(f.psi) >= math.radians(self.toque.inclinacao):
                return "inclinado"
            elif abs(f.wz) >= math.radians(self.toque.rotacao):
                return "girando"
            else:
                return "pousou" if abs(f.x - self.barca_x) < CENTRO else "longe"
        if corpo:
            return "corpo"
        if abs(f.x) > 500 or f.y > 5000:
            return "fora"
        if f.combustivel <= 0 and f.y > 50:
            return "seco"
        return None

    def observar(self):
        """As 20 variáveis que a rede lê. Nenhuma diz em que desafio ela está."""
        f, base = self.foguete, self.foguete.base_y
        barca = self.barca_x, self.conves
        depois_x = depois_y = tem_depois = 0.0
        if self.cacando:
            alvo, v = self.alvos[self.acertos], self.alvo_v
            dx, dh = f.x - alvo[0], f.y - alvo[1]
            if self.missao:
                resto = self.alvos[self.acertos + 1 :]
                seguinte = resto[0] if resto else barca
                depois_x, depois_y, tem_depois = seguinte[0] - alvo[0], seguinte[1] - alvo[1], 1.0
        else:
            v = self.barca_vx, self.conves_vy
            dx, dh = f.x - self.barca_x, base - self.conves
        vx, vy = f.vx - v[0], f.vy - v[1]
        perto = math.sqrt(dx * dx + dh * dh) + 1e-6
        peso = f.massa * gravidade(f.y) / EMPUXO_MAR
        return np.array(
            [
                math.asinh(dx / 10) / 4,
                math.asinh(dh / 10) / 4,
                math.asinh(base / 10) / 4,
                limitar(dx / 20, -1, 1),
                limitar(dh / 30, -1, 1),
                limitar(vx / 40, -2, 2),
                limitar(vy / 40, -3, 3),
                limitar(vx / 6, -1, 1),
                limitar(vy / 6, -1, 1),
                math.sin(f.psi),
                math.cos(f.psi),
                limitar(f.wz, -2, 2),
                limitar(4 * (peso - 0.5), -2, 2),
                2 * f.motor - 1,
                -1.0 if self.cacando else 1.0,
                limitar(-(dx * vx + dh * vy) / perto / 40, -2, 2),
                0.0,  # era o relógio de uma regra que o jogo não usa mais
                math.asinh(depois_x / 10) / 4,
                math.asinh(depois_y / 10) / 4,
                tem_depois,
            ],
            dtype=np.float32,
        )


def vencedor(p1, ia):
    """Quem completa vence. Se os dois completam, vence o mais rápido."""
    if p1.venceu != ia.venceu:
        return "P1" if p1.venceu else "IA"
    if not p1.venceu or abs(p1.segundos - ia.segundos) < 0.1:
        return "EMPATE"
    return "P1" if p1.segundos < ia.segundos else "IA"
