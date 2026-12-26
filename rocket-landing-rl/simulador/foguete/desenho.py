"""O desenho do jogo, todo feito em código: nenhuma imagem de fora."""

import math
import random

import pygame

from foguete.desafios import NIVEL
from foguete.fisica import ALTURA, DT, RAIO
from foguete.visual import (
    AZUL, BRANCO, CINZA, ESCURO, HORIZONTE, OURO, VERDE, VERMELHO, barra, caixa, escrever, fundo,
    luz, mar, misturar, numero, nuvens,
)  # fmt: skip
from foguete.voo import ALVO_RAIO, BARCA_LARGURA, BORDA, CONVES


class Cena:
    """O mapa inteiro, com zoom fixo: a tela não segue ninguém.

    ``desenhar`` recebe [(voo, nome, cor, opacidade)], o jogador por último."""

    def __init__(self, tela, voo):
        self.redimensionar(tela)
        self.recomecar(voo)

    def redimensionar(self, tela):
        self.tela = tela

    def recomecar(self, voo):
        """Escolhe o zoom pelo mapa do desafio. Ele só cresce se a largada for ainda mais alta."""
        meia, teto = voo.desafio.mapa
        self.mapa = meia, max(teto, voo.foguete.y + 60)
        self.nivel = NIVEL[voo.desafio.chave]
        self.fumaca, self.explosoes, self.quadro = [], [], 0
        self.riscos = [
            (random.random(), random.random(), random.uniform(0.6, 1.4)) for _ in range(26)
        ]
        self.ventou = self.festa = 0

    @property
    def escala(self):
        """Pixels por metro."""
        w, h = self.tela.get_size()
        return min(w / (2 * self.mapa[0]), HORIZONTE * h / self.mapa[1])

    def ponto(self, x, y):
        w, h = self.tela.get_size()
        return round(w / 2 + x * self.escala), round(HORIZONTE * h - y * self.escala)

    # --- mundo --------------------------------------------------------------
    def desenhar(self, foguetes):
        self.quadro += 1
        # A barca e o alvo seguem quem ainda voa; quem já pousou fica parado em cima da barca
        self.vivo = max((f[0] for f in foguetes), key=lambda voo: voo.passos)
        self.tela.blit(fundo(self.tela.get_size(), self.nivel), (0, 0))
        nuvens(self.tela, self.nivel, self.quadro * 0.12 + self.ventou * 0.03)
        self._vento()
        mar(self.tela, self.nivel, self.quadro)
        self._barca()
        for voo, nome, cor, _ in foguetes:
            self._alvos(voo, cor, seguintes=voo is foguetes[-1][0], nome=nome)
        self._particulas()
        inteiros = [f for f in foguetes if f[0].fim is None or f[0].venceu or f[0].fim == "tempo"]
        for voo, _nome, cor, opacidade in inteiros:
            self._foguete(voo, cor, opacidade)
        self._marcadores(inteiros)
        self._confete(foguetes[-1][0])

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

    def _vento(self):
        """Riscos no ar: apontam para onde o vento sopra, e correm mais quando ele é forte."""
        w, h = self.tela.get_size()
        sopro = self.vivo.sopro[0]
        self.ventou += sopro * DT * self.escala * 3
        forca = min(abs(sopro) / 14, 1.0)
        if forca < 0.08:
            return
        comprido = round(16 + 60 * forca)
        risco = pygame.Surface((comprido, 2))
        risco.fill(BRANCO)
        risco.set_alpha(round(40 + 90 * forca))
        for x, y, ritmo in self.riscos[: round(6 + 20 * forca)]:
            onde = (x * w + self.ventou * ritmo) % (w + comprido) - comprido
            self.tela.blit(risco, (round(onde), round(y * HORIZONTE * h)))

    def _confete(self, voo):
        """Papel picado quando o jogador completa o desafio."""
        self.festa = self.festa + 1 if voo.venceu else 0
        w, h = self.tela.get_size()
        for k in range(70 if 0 < self.festa < 260 else 0):
            y = self.festa * (3 + k % 4) - 13 * (k * 7 % 40)
            x = (k * 0.137 % 1) * w + 24 * math.sin(self.festa / 14 + k)
            if 0 < y < h:
                cor = (OURO, VERDE, AZUL, VERMELHO, BRANCO)[k % 5]
                largo = 2 + abs(round(7 * math.sin(self.festa / 6 + k)))
                pygame.draw.rect(self.tela, cor, (round(x), y, largo, 7))

    def _barca(self):
        x, alto = self.vivo.barca_x, self.vivo.conves
        p, m = self.ponto, BARCA_LARGURA / 2
        baixo = alto - CONVES - 3
        casco = [p(x - m, alto), p(x + m, alto), p(x + m - 5, baixo), p(x - m + 5, baixo)]
        pygame.draw.polygon(self.tela, (52, 58, 82), casco)
        faixa = [p(x - m + 2, alto - 4.5), p(x + m - 2, alto - 4.5), p(x + m - 3, alto - 6.5),
                 p(x - m + 3, alto - 6.5)]  # fmt: skip
        pygame.draw.polygon(self.tela, (206, 74, 66), faixa)
        pygame.draw.polygon(self.tela, ESCURO, casco, 1)
        grosso = max(3, round(1.4 * self.escala))
        pygame.draw.line(self.tela, (214, 220, 234), casco[0], casco[1], grosso)
        for lado in (-1, 1):  # as pontas, onde o toque não vale
            pontas = p(x + lado * m, alto), p(x + lado * (m - BORDA), alto)
            pygame.draw.line(self.tela, VERMELHO, *pontas, grosso)
            if self.quadro // 25 % 2:
                luz(self.tela, *p(x + lado * m, alto), 16, (255, 70, 60))
        pygame.draw.line(self.tela, OURO, p(x - 6, alto), p(x + 6, alto), grosso)
        luz(self.tela, *p(x, alto), 30, (90, 74, 26))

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
            onde = self.ponto(p[0], p[1])
            pygame.draw.circle(self.tela, cor, onde, max(2, round(e * p[4] / 14)))
            if p[4] > 25:
                luz(self.tela, *onde, 22, (90, 45, 12))
        self.explosoes = [p for p in self.explosoes if p[4] > 0]

    def explodir(self, voo):
        x, y = voo.foguete.x, max(voo.foguete.base_y, 0) + 6
        for _ in range(70):
            a, v = random.uniform(0, 2 * math.pi), random.uniform(0.1, 0.9)
            vida = random.randint(25, 60)
            self.explosoes.append([x, y, v * math.cos(a), v * math.sin(a) + 0.2, vida])

    # --- foguetes -----------------------------------------------------------
    def _foguete(self, voo, cor, opacidade):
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
            claro = opacidade / 255
            fogo = self.ponto(*f.ponto(0, -h - 6))
            luz(self.tela, *fogo, 48, misturar((0, 0, 0), (150, 86, 30), claro))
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
                folha, (64, 70, 92), [q(k * r, -h + 9), q(k * 2.5 * r, -h), q(k * r, -h + 4)]
            )
            pygame.draw.polygon(
                folha, (64, 70, 92), [q(k * r, h - 9), q(k * 1.9 * r, h - 10), q(k * r, h - 11.5)]
            )
        corpo = [q(-r, -h + 1.5), q(-r, h - 6), q(0, h), q(r, h - 6), q(r, -h + 1.5)]
        pygame.draw.polygon(folha, (246, 248, 252), corpo)
        sombra = [q(0.35 * r, -h + 1.5), q(0.35 * r, h - 5), q(r, h - 6), q(r, -h + 1.5)]
        pygame.draw.polygon(folha, (188, 197, 218), sombra)
        for baixo, alto in ((h - 13.5, h - 11.5), (-2.0, 1.5), (-h + 1.5, -h + 5)):
            faixa = [q(-r, baixo), q(-r, alto), q(r, alto), q(r, baixo)]
            pygame.draw.polygon(folha, misturar(cor, ESCURO, 0.25), faixa)
        ponta = [q(-r, h - 6), q(0, h), q(r, h - 6)]
        pygame.draw.polygon(folha, misturar(cor, ESCURO, 0.1), ponta)
        pygame.draw.polygon(folha, ESCURO, corpo, 1)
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
    """O guia do jogador: a luz fica verde quando a medida já serve para tocar a barca."""
    f = voo.foguete
    area = pygame.Rect(14, 14, 252, 262)
    caixa(tela, area)
    graus, cheio = math.degrees(f.psi), f.combustivel / 180

    if voo.cacando:
        nome = "ACERTE O ALVO"
        ax, ay = voo.alvos[voo.acertos]
        vx, vy = f.vx, f.vy
        linhas = [("Até o alvo", f"{numero(math.hypot(f.x - ax, f.y - ay), 0)} m", None)]
        linhas.append(("Altura no mar", f"{numero(max(f.base_y, 0), 0)} m", None))
    else:
        nome = "POUSE NA BARCA"
        vx, vy = f.vx, f.vy - voo.conves_vy  # o toque é julgado em relação ao convés
        desvio = f.x - voo.barca_x
        linhas = [("Até o centro", f"{numero(desvio, 0)} m", abs(desvio) < 15)]
        linhas.append(("Altura", f"{numero(max(f.base_y - voo.conves, 0), 0)} m", None))
    linhas += [
        ("Vertical", f"{numero(vy)} m/s", abs(vy) < voo.toque.vy),
        ("De lado", f"{numero(vx)} m/s", math.hypot(vx, vy) < voo.toque.v),
        ("Inclinação", f"{numero(graus)}°", abs(graus) < voo.toque.inclinacao),
    ]
    escrever(tela, nome, 26, OURO, canto=(30, 26))
    for k, (texto, valor, serve) in enumerate(linhas):
        y = 56 + 25 * k
        cor = BRANCO if serve is None or voo.cacando else VERDE if serve else VERMELHO
        pygame.draw.circle(tela, cor, (36, y + 8), 5)
        escrever(tela, texto, 22, CINZA, canto=(50, y))
        escrever(tela, valor, 25, cor, direita=(area.right - 16, y - 1))
    cor = VERDE if cheio > 25 else OURO if cheio > 8 else VERMELHO
    escrever(tela, "Combustível", 22, CINZA, canto=(30, 184))
    escrever(tela, f"{cheio:.0f}%", 22, cor, direita=(area.right - 16, 184))
    barra(tela, pygame.Rect(30, 204, area.w - 32, 11), cheio / 100, cor)
    ligado = "ligado" if jogador.nivelar else "desligado"
    cor = VERDE if jogador.nivelar else CINZA
    escrever(tela, f"T  nivelar sozinho: {ligado}", 20, cor, canto=(30, 226))
    texto = f"V  velocidade do jogo: {numero(velocidade)}x"
    escrever(tela, texto, 20, CINZA, canto=(30, 246))
