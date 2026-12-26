"""O desenho do jogo, todo feito em código: nenhuma imagem de fora."""

import math
import random

import pygame

from foguete.fisica import ALTURA, RAIO
from foguete.voo import (
    ALVO_RAIO,
    BARCA_LARGURA,
    BORDA,
    CONVES,
    INCLINACAO_MAX,
    VY_MAX,
)

BRANCO, CINZA, AZUL = (240, 243, 250), (150, 160, 185), (110, 170, 255)
VERDE, VERMELHO, OURO = (95, 220, 130), (245, 95, 95), (255, 205, 60)
CEU_ALTO, CEU_BAIXO = (14, 20, 46), (92, 138, 190)
MAR, MAR_FUNDO = (24, 62, 108), (10, 26, 56)

_fontes = {}


def escrever(tela, texto, tamanho, cor, centro=None, canto=None, placa=False):
    if tamanho not in _fontes:
        _fontes[tamanho] = pygame.font.Font(None, tamanho)
    img = _fontes[tamanho].render(texto, True, cor)
    area = img.get_rect(center=centro) if centro else img.get_rect(topleft=canto)
    if placa:
        fundo = pygame.Surface(area.inflate(18, 10).size, pygame.SRCALPHA)
        pygame.draw.rect(fundo, (8, 12, 30, 175), fundo.get_rect(), border_radius=6)
        tela.blit(fundo, area.inflate(18, 10))
    tela.blit(img, area)
    return area


def numero(valor, casas=1):
    return f"{valor:.{casas}f}".replace(".", ",").replace("-", "−")


def _degrade(tamanho, alto, baixo):
    faixa = pygame.Surface((1, 64))
    for k in range(64):
        faixa.set_at((0, k), [round(a + (b - a) * k / 63) for a, b in zip(alto, baixo)])
    return pygame.transform.smoothscale(faixa, tamanho)


class Cena:
    """O mapa inteiro, com zoom fixo: a tela não segue ninguém.

    ``desenhar`` recebe [(voo, nome, cor, opacidade)], o jogador por último."""

    def __init__(self, tela, voo):
        self.redimensionar(tela)
        self.recomecar(voo)

    def redimensionar(self, tela):
        self.tela = tela
        self.ceu = _degrade(tela.get_size(), CEU_ALTO, CEU_BAIXO)

    def recomecar(self, voo):
        """Escolhe o zoom pelo mapa do desafio. Ele só cresce se a largada for ainda mais alta."""
        meia, teto = voo.desafio.mapa
        self.mapa = meia, max(teto, voo.foguete.y + 60)
        self.fumaca, self.explosoes, self.quadro = [], [], 0

    @property
    def escala(self):
        """Pixels por metro."""
        w, h = self.tela.get_size()
        return min(w / (2 * self.mapa[0]), 0.83 * h / self.mapa[1])

    def ponto(self, x, y):
        w, h = self.tela.get_size()
        return round(w / 2 + x * self.escala), round(0.83 * h - y * self.escala)

    # --- mundo --------------------------------------------------------------
    def desenhar(self, foguetes):
        self.quadro += 1
        # A barca e o alvo seguem quem ainda voa; quem já pousou fica parado em cima da barca
        self.vivo = max((f[0] for f in foguetes), key=lambda voo: voo.passos)
        self.tela.blit(self.ceu, (0, 0))
        self._mar()
        self._barca()
        for voo, nome, cor, _ in foguetes:
            self._alvos(voo, cor, seguintes=voo is foguetes[-1][0], nome=nome)
        self._particulas()
        inteiros = [f for f in foguetes if f[0].fim is None or f[0].venceu or f[0].fim == "tempo"]
        for voo, _nome, _cor, opacidade in inteiros:
            self._foguete(voo, opacidade)
        self._marcadores(inteiros)

    def _no_corpo(self, voo, bx, by):
        """Um ponto do foguete no mundo. Pousado, ele anda e balança junto com a barca."""
        x, y = voo.foguete.ponto(bx, by)
        if voo.fim in ("pousou", "missao"):
            x += self.vivo.barca_x - voo.barca_x
            y += self.vivo.conves - voo.conves
        return x, y

    def _alvos(self, voo, cor, seguintes, nome):
        """O alvo de agora de cada um, na cor dele; os próximos do jogador, numerados."""
        if not voo.cacando or (voo.fim and voo.fim != "alvo"):
            return
        fonte = self.vivo if voo.orbita else voo
        if voo.orbita:
            centro, raio = self.ponto(*voo.centro), round(voo.orbita[0] * self.escala)
            pygame.draw.circle(self.tela, (120, 135, 175), centro, raio, 1)
        r = max(9, round(ALVO_RAIO * self.escala))
        if seguintes:
            for k in range(len(voo.alvos) - 1, voo.acertos, -1):
                x, y = self.ponto(*voo.alvos[k])
                pygame.draw.circle(self.tela, (105, 115, 145), (x, y), r, 2)
                escrever(self.tela, str(k + 1), 22, (165, 175, 200), centro=(x, y))
        x, y = self.ponto(*fonte.alvos[voo.acertos])
        if seguintes:
            for parte, tom in ((1.0, VERMELHO), (0.68, BRANCO), (0.36, VERMELHO)):
                pygame.draw.circle(self.tela, tom, (x, y), round(r * parte))
        if nome:
            pygame.draw.circle(self.tela, cor, (x, y), r + (5 if seguintes else 9), 2)

    def _mar(self):
        w, h = self.tela.get_size()
        y0 = self.ponto(0, 0)[1]
        pygame.draw.rect(self.tela, MAR, (0, y0, w, h - y0))
        for k in range(1, 5):
            cor = [a + (b - a) * k // 4 for a, b in zip(MAR, MAR_FUNDO)]
            y = y0 + k * (h - y0) // 5
            onda = [
                (x, y + 3 * math.sin(x / (34 + 9 * k) + self.quadro / 28 + 2 * k))
                for x in range(0, w + 20, 20)
            ]
            pygame.draw.polygon(self.tela, cor, [*onda, (w, h), (0, h)])
        pygame.draw.line(self.tela, (120, 165, 215), (0, y0), (w, y0))

    def _barca(self):
        x, alto = self.vivo.barca_x, self.vivo.conves
        p, m = self.ponto, BARCA_LARGURA / 2
        fundo = alto - CONVES - 3
        casco = [p(x - m, alto), p(x + m, alto), p(x + m - 5, fundo), p(x - m + 5, fundo)]
        pygame.draw.polygon(self.tela, (44, 50, 66), casco)
        grosso = max(2, round(1.2 * self.escala))
        pygame.draw.line(self.tela, (175, 182, 198), casco[0], casco[1], grosso)
        for lado in (-1, 1):  # as pontas, onde o toque não vale
            pontas = p(x + lado * m, alto), p(x + lado * (m - BORDA), alto)
            pygame.draw.line(self.tela, VERMELHO, *pontas, grosso)
        pygame.draw.line(self.tela, OURO, p(x - 5, alto), p(x + 5, alto), grosso)

    def _particulas(self):
        e = self.escala
        for p in self.fumaca:
            p[0] += p[2]
            p[1] += p[3]
            p[4] -= 1
            raio = max(2, round((1.0 + (30 - p[4]) * 0.09) * e))
            bola = pygame.Surface((2 * raio, 2 * raio), pygame.SRCALPHA)
            pygame.draw.circle(bola, (225, 228, 235, p[5] * p[4] // 30), (raio, raio), raio)
            x, y = self.ponto(p[0], p[1])
            self.tela.blit(bola, (x - raio, y - raio))
        self.fumaca = [p for p in self.fumaca if p[4] > 0]
        for p in self.explosoes:
            p[0] += p[2]
            p[1] += p[3]
            p[3] -= 0.012
            p[4] -= 1
            cor = OURO if p[4] > 35 else (240, 110, 40) if p[4] > 15 else (110, 100, 100)
            pygame.draw.circle(self.tela, cor, self.ponto(p[0], p[1]), max(2, round(e * p[4] / 14)))
        self.explosoes = [p for p in self.explosoes if p[4] > 0]

    def explodir(self, voo):
        x, y = voo.foguete.x, max(voo.foguete.base_y, 0) + 6
        for _ in range(70):
            a, v = random.uniform(0, 2 * math.pi), random.uniform(0.1, 0.9)
            vida = random.randint(25, 60)
            self.explosoes.append([x, y, v * math.cos(a), v * math.sin(a) + 0.2, vida])

    # --- foguetes -----------------------------------------------------------
    def _foguete(self, voo, opacidade):
        """Desenha numa folha à parte, para a transparência valer para o foguete inteiro."""
        f, e = voo.foguete, self.escala
        lado = max(24, round(2.6 * ALTURA * e))
        folha = pygame.Surface((lado, lado), pygame.SRCALPHA)
        c, s = math.cos(f.psi), math.sin(f.psi)
        grossura = max(1.0, 9 / (2 * RAIO * e))  # de longe, o foguete não some

        def q(x, y):  # do corpo (m, medido do meio) para a folha
            x *= grossura
            return lado / 2 + (c * x - s * y) * e, lado / 2 - (s * x + c * y) * e

        r, h = RAIO, ALTURA / 2
        if f.motor > 0 and not voo.fim:
            tam = (10 + 16 * f.motor) * random.uniform(0.85, 1.1)
            for largo, parte, cor in (
                (1.0, 1.0, (255, 120, 40, 170)),
                (0.7, 0.72, (255, 185, 60, 220)),
                (0.35, 0.42, (255, 245, 210, 255)),
            ):
                bico = [q(-r * largo, -h), q(r * largo, -h), q(r * f.gimbal, -h - tam * parte)]
                pygame.draw.polygon(folha, cor, bico)
            if self.quadro % 2 == 0:
                x, y = f.ponto(0, -h - tam)
                vx, vy = random.uniform(-0.1, 0.1), random.uniform(-0.05, 0.1)
                self.fumaca.append([x, max(y, voo.conves), vx, vy, 30, opacidade // 3])
        for k in (-1, 1):  # pernas e aletas
            pygame.draw.polygon(
                folha, (58, 62, 74), [q(k * r, -h + 9), q(k * 2.5 * r, -h), q(k * r, -h + 4)]
            )
            pygame.draw.polygon(
                folha, (58, 62, 74), [q(k * r, h - 9), q(k * 1.9 * r, h - 10), q(k * r, h - 11.5)]
            )
        corpo = [q(-r, -h + 1.5), q(-r, h - 6), q(0, h), q(r, h - 6), q(r, -h + 1.5)]
        pygame.draw.polygon(folha, (236, 239, 245), corpo)
        sombra = [q(0.35 * r, -h + 1.5), q(0.35 * r, h - 5), q(r, h - 6), q(r, -h + 1.5)]
        pygame.draw.polygon(folha, (192, 199, 214), sombra)
        for baixo, alto in ((h - 13.5, h - 11.5), (-2.0, 1.5), (-h + 1.5, -h + 5)):
            faixa = [q(-r, baixo), q(-r, alto), q(r, alto), q(r, baixo)]
            pygame.draw.polygon(folha, (38, 42, 56), faixa)
        bocal = [q(-1.2, -h + 1.5), q(1.2, -h + 1.5), q(1.6, -h), q(-1.6, -h)]
        pygame.draw.polygon(folha, (80, 84, 98), bocal)
        folha.set_alpha(opacidade)
        x, y = self.ponto(*self._no_corpo(voo, 0, 0))
        self.tela.blit(folha, (x - lado // 2, y - lado // 2))

    def _marcadores(self, foguetes):
        """P1 e IA em cima de cada foguete. Se os dois se cruzam, os nomes se afastam. Quem sai
        do quadro ganha uma seta na borda, com a distância que falta para voltar."""
        w, h = self.tela.get_size()
        pontas = []
        for voo, *_ in foguetes:
            nariz, base = self._no_corpo(voo, 0, ALTURA / 2), self._no_corpo(voo, 0, -ALTURA / 2)
            pontas.append(self.ponto(*max(nariz, base, key=lambda ponto: ponto[1])))
        lados = [0] * len(foguetes)
        if len(foguetes) == 2:
            (ax, ay), (bx, by) = pontas
            if abs(ax - bx) < 56 and abs(ay - by) < 40:
                lados = [-28, 28] if ax <= bx else [28, -28]
        for (voo, nome, cor, _), (x, y), lado in zip(foguetes, pontas, lados):
            if not nome:
                continue
            fora_x = max(-x, x - w, 0) / self.escala
            fora_y = max(-y - ALTURA * self.escala, 0) / self.escala
            if fora_x or fora_y:
                bx, by = min(max(x, 70), w - 70), min(max(y, 110), h - 60)
                a = math.atan2(y - by, x - bx)
                bico = [(bx + r * math.cos(a + d), by + r * math.sin(a + d))
                        for r, d in ((46, 0), (30, 0.4), (30, -0.4))]  # fmt: skip
                pygame.draw.polygon(self.tela, cor, bico)
                texto = f"{nome} {numero(max(fora_x, fora_y), 0)} m"
                escrever(self.tela, texto, 24, cor, centro=(bx, by), placa=True)
                continue
            y = max(y, 40)
            escrever(self.tela, nome, 26, cor, centro=(x + lado, y - 30), placa=True)
            seta = [(x + lado - 6, y - 17), (x + lado + 6, y - 17), (x, y - 5)]
            pygame.draw.polygon(self.tela, cor, seta)


def painel(tela, voo, jogador, velocidade):
    """O guia do jogador: verde quando a medida já serve para tocar a barca."""
    f = voo.foguete
    folha = pygame.Surface((236, 244), pygame.SRCALPHA)
    pygame.draw.rect(folha, (8, 12, 30, 185), folha.get_rect(), border_radius=8)
    tela.blit(folha, (14, 14))
    graus, cheio = math.degrees(f.psi), f.combustivel / 180

    def cor(serve):
        return BRANCO if voo.cacando else VERDE if serve else VERMELHO

    if voo.cacando:
        titulo = "GUIA: ACERTE O ALVO"
        ax, ay = voo.alvos[voo.acertos]
        perto = math.hypot(f.x - ax, f.y - ay)
        vx, vy = f.vx, f.vy
        linhas = [("Altura no mar", f"{numero(max(f.base_y, 0))} m", BRANCO)]
        meta = "Até o alvo", f"{numero(perto)} m", OURO
    else:
        titulo = "GUIA DE POUSO"
        vx, vy = f.vx, f.vy - voo.conves_vy  # o toque é julgado em relação ao convés
        desvio = f.x - voo.barca_x
        linhas = [("Altura", f"{numero(max(f.base_y - voo.conves, 0))} m", BRANCO)]
        meta = "Até o centro", f"{numero(desvio)} m", cor(abs(desvio) < 15)
    linhas += [
        ("Subida ou queda", f"{numero(vy)} m/s", cor(abs(vy) < VY_MAX)),
        # Com a queda no limite de 5 m/s, até 6 m/s de lado ainda cabem nos 8 no total
        ("De lado", f"{numero(vx)} m/s", cor(abs(vx) < 6)),
        ("Inclinação", f"{numero(graus)}°", cor(abs(graus) < INCLINACAO_MAX)),
        meta,
        ("Empuxo / peso", numero(jogador.twr, 2), BRANCO),
        ("Combustível", f"{cheio:.0f}%", BRANCO if cheio > 3 else VERMELHO),
    ]
    escrever(tela, titulo, 22, AZUL, canto=(28, 24))
    for k, (nome, valor, tom) in enumerate(linhas):
        y = 50 + 21 * k
        escrever(tela, nome, 21, CINZA, canto=(28, y))
        img = _fontes[21].render(valor, True, tom)
        tela.blit(img, (236 - img.get_width(), y))
    ajuda = "Nivelar sozinho (T): " + ("ligado" if jogador.nivelar else "desligado")
    escrever(tela, ajuda, 20, VERDE if jogador.nivelar else CINZA, canto=(28, 206))
    texto = f"Velocidade do jogo (V): {numero(velocidade)}x"
    escrever(tela, texto, 20, CINZA, canto=(28, 228))
