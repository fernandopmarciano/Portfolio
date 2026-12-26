"""Os 12 desafios, em quatro dificuldades. Criar um desafio é criar uma entrada aqui.

Cada campo é a faixa (mínimo, máximo) do sorteio da largada, e são as faixas do projeto original.
O jogo ainda espalha a largada pelo mapa: ``solta_x`` e ``solta_y`` no ar, ou o barco nas missões.
A divisão em dificuldades é para quem joga: foi escolhida à mão.
"""

import math
from dataclasses import dataclass

from foguete.fisica import COMBUSTIVEL_MAX

POUSO, ALVO, MISSAO = "pouso", "alvo", "missao"
VOLTA = 2 * math.pi
ZERO = (0.0, 0.0)
BARCO = (-150.0, 150.0)  # m: onde o barco começa nas missões, longe dos cantos
LONGE_DO_ALVO = 80.0  # m: o foguete nunca começa em cima do alvo


def altura_segura(vy, psi, wz):
    """Altitude (m) em que ainda dá tempo de endireitar o foguete e frear."""
    inclinado = abs(math.atan2(math.sin(psi), math.cos(psi)))
    contra = max(wz if math.sin(psi) > 0 else -wz, 0.0)
    t = inclinado / 0.7 + contra + 0.25
    queda = max(-vy, 0.0)
    v = queda + 9.81 * t
    return 35.0 + queda * t + 0.5 * 9.81 * t * t + v * v / 20.0


@dataclass(frozen=True)
class Desafio:
    chave: str
    titulo: str
    frase: str
    tipo: str = POUSO
    altitude: tuple = ZERO  # do centro de massa (m)
    distancia: tuple = ZERO  # horizontal, até o ponto zero, lado sorteado (m)
    para_a_barca: bool = False  # a velocidade de lado já aponta para a barca
    vx: tuple = ZERO
    vy: tuple = ZERO
    psi: tuple = ZERO  # inclinação (rad)
    wz: tuple = ZERO  # rotação (rad/s)
    tanque: tuple = (0.75, 1.0)
    vento: tuple = ZERO  # a 10 m de altura (m/s)
    rajada: tuple = ZERO
    barca: tuple = ZERO  # deslocamento da barca (m)
    deriva: tuple = ZERO  # velocidade da barca (m/s)
    alvos: int = 0
    tempo: float = 60.0  # s, no duelo
    segura: bool = False  # sobe a largada que já nasceria perdida
    onda: tuple = ZERO  # quanto o convés sobe e desce (m)
    onda_periodo: tuple = ZERO
    orbita: tuple = ZERO  # raio do círculo do alvo (m)
    orbita_periodo: tuple = ZERO
    apagao: tuple = ZERO  # duração de cada falha do motor (s)
    apagao_periodo: tuple = ZERO
    solta_x: tuple = ZERO  # largada no jogo: distância até o ponto zero, lado sorteado (m)
    solta_y: tuple = ZERO  # largada no jogo: altitude (m)
    mapa: tuple = (250, 460)  # o que a tela mostra: metade da largura e teto (m)

    def sortear(self, rng):
        """A largada de um voo. A ordem dos sorteios é a do projeto original: a mesma semente
        dá o mesmo voo nos dois."""

        def u(faixa):
            return float(rng.uniform(*faixa))

        lado = -1.0 if rng.random() < 0.5 else 1.0
        rumo = -1.0 if rng.random() < 0.5 else 1.0
        d = {"barca_x": u(self.barca), "barca_vx": rumo * u(self.deriva)}
        d["combustivel"] = u(self.tanque) * COMBUSTIVEL_MAX
        d["vento"], d["rajada"] = u(self.vento), u(self.rajada)
        rng.random()
        if self.tipo == MISSAO:
            rng.uniform(1.0, 1.0)
            d["alvos"] = [(u((-150, 150)), u((100, 350))) for _ in range(self.alvos)]
        else:
            vx = u(self.vx)
            d["x"], d["y"] = lado * u(self.distancia), u(self.altitude)
            d["vx"], d["vy"] = -lado * vx if self.para_a_barca else vx, u(self.vy)
            rng.random(2)  # fora do plano da tela
            d["psi"], d["wz"] = u(self.psi), u(self.wz)
            if self.segura:
                d["y"] = max(d["y"], altura_segura(d["vy"], d["psi"], d["wz"]))
            if self.tipo == ALVO:
                x = u((-150, 150))
                d["alvos"] = [(d["barca_x"] + x, u((100, 350)))]
        if self.onda[1]:
            d["onda"] = u(self.onda), VOLTA / u(self.onda_periodo), u((0, VOLTA))
        if self.orbita[1]:
            giro = 1.0 if u((-1, 1)) > 0 else -1.0
            d["orbita"] = u(self.orbita), giro * VOLTA / u(self.orbita_periodo), u((0, VOLTA))
        if self.apagao[1]:
            dura, cada = u(self.apagao), u(self.apagao_periodo)
            d["apagao"] = dura, cada, u((0, cada))
        return d

    def espalhar(self, d, rng):
        """Muda só o lugar da largada ``d``: o foguete no ar, ou o barco de onde ele decola."""
        if self.tipo == MISSAO:
            d["barca_x"] = float(rng.uniform(*BARCO))
            # À deriva, o barco vem para o meio, e não para fora da tela
            d["barca_vx"] = -math.copysign(d["barca_vx"], d["barca_x"])
        elif self.solta_x[1]:
            raio = d["orbita"][0] if "orbita" in d else 0.0
            while True:
                lado = -1.0 if rng.random() < 0.5 else 1.0
                x, y = lado * float(rng.uniform(*self.solta_x)), float(rng.uniform(*self.solta_y))
                ax, ay = d["alvos"][0] if "alvos" in d else (x, y - 1e3)
                if math.hypot(x - ax, y - ay) > raio + LONGE_DO_ALVO:
                    break
            d["x"], d["y"] = x, y
            if self.para_a_barca:
                d["vx"] = -lado * abs(d["vx"])
            if self.segura:
                d["y"] = max(y, altura_segura(d["vy"], d["psi"], d["wz"]))
        return d


_CLASSICO = dict(
    altitude=(150, 350), vx=(-8, 8), vy=(-35, -12), psi=(-0.05, 0.05), tanque=(0.7, 1.0),
    vento=(0, 3), rajada=(0, 1), barca=(-30, 30),
    solta_x=(0, 180), solta_y=(250, 400),
)  # fmt: skip
_CHEGADA = dict(
    altitude=(240, 300), distancia=(140, 160), para_a_barca=True, vx=(26, 38), vy=(-20, -8),
    psi=(-0.03, 0.03), solta_x=(110, 220), solta_y=(240, 400),
)  # fmt: skip
_ALVO = dict(
    tipo=ALVO, altitude=(60, 120), vx=(-10, 10), vy=(-5, 5), psi=(-0.05, 0.05), tanque=(0.7, 1.0),
    solta_x=(0, 200), solta_y=(80, 380),
)  # fmt: skip
_TEMPESTADE = dict(vento=(8, 14), rajada=(4, 8))

DIFICULDADES = {
    "Fácil": [
        Desafio("classico", "Pouso clássico", "Caia do céu e pouse de pé na barca.", **_CLASSICO),
        Desafio("alvo", "Caça ao alvo", "Acerte o alvo e pouse na barca.", **_ALVO),
        Desafio("chegada", "Chegada veloz", "Venha de longe, freie e pouse.", **_CHEGADA),
    ],
    "Médio": [
        Desafio(
            "rasante", "Voo rasante", "Baixo e longe: não toque na água.",
            altitude=(40, 90), distancia=(80, 160), para_a_barca=True, vx=(8, 30), vy=(-8, 0),
            psi=(-0.03, 0.03), solta_x=(80, 180), solta_y=(45, 110), mapa=(210, 260),
        ),
        Desafio(
            "deriva", "Barca à deriva", "A barca anda: pouse nela em movimento.",
            deriva=(2, 4), **_CHEGADA,
        ),
        Desafio(
            "tempestade", "Tempestade", "Pouse com vento forte e rajadas.",
            **_CHEGADA, **_TEMPESTADE,
        ),
    ],
    "Difícil": [
        Desafio(
            "cambalhota", "De cabeça para baixo", "Desvire o foguete antes do mar.",
            altitude=(400, 550), distancia=(0, 100), vx=(-15, 15), vy=(-25, 0),
            psi=(0.7 * math.pi, 1.3 * math.pi), wz=(-1, 1), segura=True,
            solta_x=(0, 180), solta_y=(400, 550), mapa=(250, 640),
        ),
        Desafio(
            "tanque", "Tanque no fim", "Leve demais para pairar: freie em pulsos.",
            altitude=(300, 450), distancia=(0, 60), vx=(-5, 5), vy=(-40, -10), psi=(-0.05, 0.05),
            tanque=(0.05, 0.10), solta_x=(0, 100), solta_y=(300, 450), mapa=(250, 520),
        ),
    ],
    "Extremo": [
        Desafio(
            "impossivel", "5 alvos + pousar", "Decole, acerte 5 alvos na tempestade e pouse.",
            tipo=MISSAO, alvos=5, tanque=(0.85, 1.0), deriva=(1, 3), tempo=180, **_TEMPESTADE,
        ),
        Desafio(
            "ondas", "Mar agitado", "O convés sobe e desce: acerte a hora do toque.",
            onda=(3, 4), onda_periodo=(4, 5), **_CHEGADA,
        ),
        Desafio(
            "alvo_movel", "Alvo em movimento", "Ele voa em círculos: acerte e depois pouse.",
            orbita=(60, 80), orbita_periodo=(10, 14), **(_ALVO | {"mapa": (270, 480)}),
        ),
        Desafio(
            "motor", "Motor falhando", "O motor apaga por um instante, sem avisar.",
            apagao=(0.3, 0.5), apagao_periodo=(3, 5), **_CLASSICO,
        ),
    ],
}  # fmt: skip
# Saíram do jogo. Ficam aqui porque os testes e o artigo usam os voos deles
FORA_DO_JOGO = [
    Desafio(
        "caos", "Caos", "Qualquer lugar, velocidade, posição e vento.",
        altitude=(150, 600), distancia=(0, 300), vx=(-30, 30), vy=(-50, 10),
        psi=(-math.pi, math.pi), wz=(-1, 1), tanque=(0.6, 1.0), vento=(0, 6), rajada=(0, 3),
        barca=(-80, 80), segura=True, mapa=(400, 680),
    ),
    Desafio(
        "missao3", "Missão 3 alvos", "Decole, acerte 3 alvos na ordem e pouse.",
        tipo=MISSAO, alvos=3, tanque=(0.85, 1.0), tempo=120,
    ),
    Desafio(
        "maratona", "Maratona 10 alvos", "Dez alvos e o pouso com um tanque só.",
        tipo=MISSAO, alvos=10, tanque=(1.0, 1.0), tempo=330,
    ),
]  # fmt: skip
POR_CHAVE = {d.chave: d for lista in DIFICULDADES.values() for d in lista}
NIVEL = {d.chave: nivel for nivel, lista in DIFICULDADES.items() for d in lista}


def vaivem(t, tamanho, ritmo, fase):
    """Onda no instante t: (deslocamento, velocidade)."""
    a = fase + ritmo * t
    return tamanho * math.sin(a), tamanho * ritmo * math.cos(a)
