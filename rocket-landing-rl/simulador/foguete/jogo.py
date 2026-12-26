"""O menu, a escolha da dificuldade e os dois modos: Solo Play e Vs I.A."""

import math
import random

import pygame

from foguete.desafios import DIFICULDADES, POR_CHAVE
from foguete.desenho import (
    AZUL,
    BRANCO,
    CINZA,
    OURO,
    VERDE,
    VERMELHO,
    Cena,
    escrever,
    numero,
    painel,
)
from foguete.pilotos import IA, Jogador
from foguete.voo import FIM, Voo, vencedor

TAMANHO, QUADROS = (1280, 720), 50
# Velocidade do jogo: (quantas vezes o tempo real, quadros por segundo, passos por quadro)
VELOCIDADES = [(1.0, 50, 1), (1.5, 75, 1), (2.0, 50, 2)]
OPACIDADE_IA = 140  # de 255: um pouco transparente
MENU = [
    ("Solo Play", "Treine voo e pouso, sozinho e sem limite de tempo."),
    ("Vs I.A.", "Você contra a IA, no mesmo voo. A IA é o foguete transparente."),
    ("Exit", "Sair do simulador."),
]
CORES = {"Fácil": VERDE, "Médio": AZUL, "Difícil": OURO, "Extremo": VERMELHO}
TECLAS = {
    "sobe": (pygame.K_w, pygame.K_UP),
    "desce": (pygame.K_s, pygame.K_DOWN),
    "esquerda": (pygame.K_a, pygame.K_LEFT),
    "direita": (pygame.K_d, pygame.K_RIGHT),
}
VOAR = {nome: TECLAS[nome] for nome in ("sobe", "esquerda", "direita")}  # não há freio
DE_VOO = {tecla for par in VOAR.values() for tecla in par}
CONFIRMA = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


def abrir_janela(tamanho=TAMANHO):
    return pygame.display.set_mode(tamanho, pygame.RESIZABLE)


def sortear_semente():
    return random.randrange(10**9)


class Menu:
    """As três opções, com a IA voando ao fundo."""

    def __init__(self, tela):
        self.escolhido, self.caixas = 0, []
        self.desafio = POR_CHAVE["classico"]
        self.ia = IA(self.desafio)
        self._voar(tela)

    def _voar(self, tela):
        self.voo, self.parado = Voo(sortear_semente(), self.desafio), 0
        self.ia.recomecar()
        self.cena = Cena(tela, self.voo)

    def tecla(self, tecla):
        """Devolve a opção confirmada, ou None."""
        if tecla in TECLAS["sobe"]:
            self.escolhido = (self.escolhido - 1) % len(MENU)
        elif tecla in TECLAS["desce"]:
            self.escolhido = (self.escolhido + 1) % len(MENU)
        return MENU[self.escolhido][0] if tecla in CONFIRMA else None

    def mouse(self, onde, clicou):
        for k, caixa in enumerate(self.caixas):
            if caixa.collidepoint(onde):
                self.escolhido = k
                return MENU[k][0] if clicou else None
        return None

    def desenhar(self, tela):
        self.voo.passo(*self.ia.comandar(self.voo))
        self.parado += bool(self.voo.fim)
        if self.parado > 100:
            self._voar(tela)
        self.cena.desenhar([(self.voo, "", BRANCO, 255)])
        w, h = tela.get_size()
        sombra = pygame.Surface((w, h), pygame.SRCALPHA)
        sombra.fill((8, 12, 30, 130))
        tela.blit(sombra, (0, 0))
        escrever(tela, "ROCKET LANDING", 84, BRANCO, centro=(w // 2, h // 5))
        self.caixas = []
        for k, (nome, _) in enumerate(MENU):
            caixa = pygame.Rect(0, 0, 340, 66)
            caixa.center = w // 2, round(h * 0.42) + 84 * k
            ligado = k == self.escolhido
            fundo = (38, 66, 128) if ligado else (18, 24, 50)
            pygame.draw.rect(tela, fundo, caixa, border_radius=10)
            pygame.draw.rect(tela, AZUL if ligado else (62, 74, 112), caixa, 2, border_radius=10)
            escrever(tela, nome, 42, BRANCO if ligado else CINZA, centro=caixa.center)
            self.caixas.append(caixa)
        frase = MENU[self.escolhido][1]
        escrever(tela, frase, 27, OURO, centro=(w // 2, round(h * 0.42) + 252))
        dica = "Setas ou mouse escolhem     ENTER confirma"
        escrever(tela, dica, 22, CINZA, centro=(w // 2, h - 30))


class Escolha:
    """A dificuldade, uma por coluna, e os desafios de cada uma."""

    NIVEIS = list(DIFICULDADES)

    def __init__(self):
        self.coluna = self.linha = 0
        self.caixas = {}

    @property
    def desafio(self):
        return DIFICULDADES[self.NIVEIS[self.coluna]][self.linha]

    def tecla(self, tecla):
        """Devolve o desafio confirmado, ou None."""
        if tecla in TECLAS["esquerda"] or tecla in TECLAS["direita"]:
            passo = 1 if tecla in TECLAS["direita"] else -1
            self.coluna = (self.coluna + passo) % len(self.NIVEIS)
        lista = DIFICULDADES[self.NIVEIS[self.coluna]]
        self.linha = min(self.linha, len(lista) - 1)
        if tecla in TECLAS["sobe"]:
            self.linha = (self.linha - 1) % len(lista)
        elif tecla in TECLAS["desce"]:
            self.linha = (self.linha + 1) % len(lista)
        return self.desafio if tecla in CONFIRMA else None

    def mouse(self, onde, clicou):
        for (coluna, linha), caixa in self.caixas.items():
            if caixa.collidepoint(onde):
                self.coluna, self.linha = coluna, linha
                return self.desafio if clicou else None
        return None

    def desenhar(self, tela, duelo):
        w, h = tela.get_size()
        tela.fill((12, 16, 38))
        titulo = ("Vs I.A." if duelo else "Solo Play") + ":  escolha a dificuldade"
        escrever(tela, titulo, 46, BRANCO, centro=(w // 2, 52))
        largura, alto = (w - 60) // len(self.NIVEIS), (h - 290) // 4
        for c, nivel in enumerate(self.NIVEIS):
            x = 30 + c * largura
            cor = CORES[nivel] if c == self.coluna else CINZA
            escrever(tela, nivel.upper(), 32, cor, centro=(x + largura // 2, 122))
            pygame.draw.line(tela, cor, (x + 12, 146), (x + largura - 12, 146), 3)
            for k, desafio in enumerate(DIFICULDADES[nivel]):
                caixa = pygame.Rect(x + 8, 162 + k * alto, largura - 16, alto - 12)
                ligado = (c, k) == (self.coluna, self.linha)
                fundo = (34, 48, 96) if ligado else (20, 26, 54)
                pygame.draw.rect(tela, fundo, caixa, border_radius=9)
                borda = CORES[nivel] if ligado else (48, 58, 94)
                pygame.draw.rect(tela, borda, caixa, 2, border_radius=9)
                tamanho = 29 if largura > 260 else 23
                tom = BRANCO if ligado else CINZA
                escrever(tela, desafio.titulo, tamanho, tom, centro=caixa.center)
                self.caixas[c, k] = caixa
        escrever(tela, self.desafio.frase, 32, OURO, centro=(w // 2, h - 100))
        if duelo:
            m = IA(self.desafio).medida
            a, b = m["ic95"]
            texto = (
                f"A IA completa {numero(m['sucesso'], 2)}% [{numero(a, 2)}; {numero(b, 2)}] "
                f"destes voos, em {numero(m['segundos'], 0)} s"
            )
            escrever(tela, texto, 25, AZUL, centro=(w // 2, h - 66))
        dica = "Setas ou mouse escolhem     ENTER voa     ESC volta"
        escrever(tela, dica, 22, CINZA, centro=(w // 2, h - 28))


class Partida:
    """Um desafio, sozinho ou contra a IA. No duelo os dois recebem a mesma largada, o mesmo
    vento e as mesmas falhas. Muda quem decide, e o jogador tem motor
    mais forte e um toque mais tolerante."""

    def __init__(self, tela, desafio, duelo, semente=None):
        self.tela, self.desafio, self.duelo = tela, desafio, duelo
        self.jogador, self.ia = Jogador(), IA(desafio) if duelo else None
        self.placar = {"P1": 0, "IA": 0, "EMPATE": 0}
        self.sorteio = random.Random(semente)
        self.novo()

    def novo(self):
        self.semente = self.sorteio.randrange(10**9)
        self.repetir()

    def repetir(self):
        limite = None if self.duelo else float("inf")
        self.voo = Voo(self.semente, self.desafio, limite, jogador=True)
        self.voo_ia = Voo(self.semente, self.desafio) if self.duelo else None
        self.jogador.recomecar()
        if self.ia:
            self.ia.recomecar()
        self.cena = Cena(self.tela, self.voo)
        self.esperando, self.resultado = True, None

    def redimensionar(self, tela):
        self.tela = tela
        self.cena.redimensionar(tela)

    def atualizar(self, teclas):
        """Um passo de 0,02 s. ``teclas``: quais dos três comandos estão apertados."""
        if self.esperando:
            return
        for voo, piloto, extra in (
            (self.voo, self.jogador, teclas),
            (self.voo_ia, self.ia, {}),
        ):
            if voo and not voo.fim:
                voo.passo(*piloto.comandar(voo, **extra))
                if voo.fim and not voo.venceu and voo.fim != "tempo":
                    self.cena.explodir(voo)
        if self.voo.fim and self.resultado is None and (not self.duelo or self.voo_ia.fim):
            self.resultado = vencedor(self.voo, self.voo_ia) if self.duelo else self.voo.fim
            if self.duelo:
                self.placar[self.resultado] += 1

    def desenhar(self, velocidade=1.0):
        tela = self.tela
        w, h = tela.get_size()
        foguetes = [(self.voo, "P1", VERDE, 255)]
        if self.duelo:  # a IA vai atrás, e um pouco transparente
            foguetes.insert(0, (self.voo_ia, "IA", AZUL, OPACIDADE_IA))
        self.cena.desenhar(foguetes)
        painel(tela, self.voo, self.jogador, velocidade)
        self._placar(tela, w)
        if self.voo.sem_motor and not self.voo.fim and not self.esperando:
            escrever(tela, "MOTOR APAGOU!", 44, VERMELHO, centro=(w // 2, 76), placa=True)
        if self.resultado:
            self._final(tela, w, h)
        elif self.esperando:
            frase = self.desafio.frase
            escrever(tela, frase, 30, BRANCO, centro=(w // 2, h - 74), placa=True)
            teclas = "Segure W: acelera     Solte: a gravidade leva     A/D: inclina     Aperte uma para começar"
            escrever(tela, teclas, 26, OURO, centro=(w // 2, h - 34), placa=True)

    def _placar(self, tela, w):
        """No alto: o desafio. À direita: relógio, alvos e fim de cada um."""
        titulo = self.desafio.titulo
        if self.duelo:
            titulo += f"     P1  {self.placar['P1']} x {self.placar['IA']}  IA"
        escrever(tela, titulo, 32, BRANCO, centro=(w // 2, 28), placa=True)
        linhas = [(self.voo, "P1", VERDE)]
        if self.duelo:
            linhas.append((self.voo_ia, "IA", AZUL))
        for k, (voo, nome, cor) in enumerate(linhas):
            texto = f"{nome}   {numero(voo.segundos)} s"
            if voo.missao:
                texto += f"   alvos {voo.acertos}/{len(voo.alvos)}"
            escrever(tela, texto, 26, cor, centro=(w - 120, 30 + 62 * k), placa=True)
            if voo.fim:
                tom = VERDE if voo.venceu else VERMELHO
                escrever(tela, FIM[voo.fim], 23, tom, centro=(w - 120, 59 + 62 * k), placa=True)

    def _final(self, tela, w, h):
        if self.duelo:
            texto, cor = {
                "P1": ("P1 VENCEU!", VERDE),
                "IA": ("A IA VENCEU!", AZUL),
                "EMPATE": ("EMPATE", BRANCO),
            }[self.resultado]
        else:
            texto, cor = FIM[self.voo.fim], VERDE if self.voo.venceu else VERMELHO
        escrever(tela, texto, 60, cor, centro=(w // 2, 190), placa=True)
        if self.voo.fim == "forte":
            f, limite = self.voo.foguete, self.voo.toque
            vy = abs(f.vy - self.voo.conves_vy)
            v, maximo = (vy, limite.vy) if vy >= limite.vy else (math.hypot(f.vx, vy), limite.v)
            batida = f"Você tocou a {numero(v)} m/s. O máximo é {numero(maximo, 0)}."
            escrever(tela, batida, 30, OURO, centro=(w // 2, 244), placa=True)
        dica = "R repete este voo     N ou ENTER voo novo     ESC desafios"
        escrever(tela, dica, 26, BRANCO, centro=(w // 2, h - 34), placa=True)

    def tecla(self, tecla):
        if tecla in DE_VOO:
            self.esperando = False
        elif tecla == pygame.K_t:
            self.jogador.nivelar = not self.jogador.nivelar
        elif tecla == pygame.K_r:
            self.repetir()
        elif tecla in (pygame.K_n, *CONFIRMA) and self.resultado:
            self.novo()


class Jogo:
    """Em que tela estamos: menu → escolha → partida, e ESC volta uma."""

    def __init__(self, tela):
        self.tela = tela
        self.menu, self.escolha = Menu(tela), Escolha()
        self.duelo, self.partida, self.onde, self.aberto = False, None, "menu", True
        self.marcha = 0  # em VELOCIDADES

    @property
    def quadros(self):
        return VELOCIDADES[self.marcha][1] if self.onde == "partida" else QUADROS

    def _ir(self, resposta):
        if resposta is None:
            return
        if self.onde == "menu":
            if resposta == "Exit":
                self.aberto = False
            else:
                self.duelo, self.onde = resposta == "Vs I.A.", "escolha"
        else:
            self.partida, self.onde = Partida(self.tela, resposta, self.duelo), "partida"

    def evento(self, e):
        if e.type == pygame.QUIT:
            self.aberto = False
        elif e.type == pygame.VIDEORESIZE:
            self.tela = abrir_janela((max(e.w, 900), max(e.h, 600)))
            self.menu.cena.redimensionar(self.tela)
            if self.partida:
                self.partida.redimensionar(self.tela)
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            self.onde = {"partida": "escolha", "escolha": "menu"}.get(self.onde, "menu")
        elif e.type == pygame.KEYDOWN and self.onde == "partida" and e.key == pygame.K_v:
            self.marcha = (self.marcha + 1) % len(VELOCIDADES)
        elif e.type == pygame.KEYDOWN and self.onde == "partida":
            self.partida.tecla(e.key)
        elif e.type == pygame.KEYDOWN:
            self._ir(getattr(self, self.onde).tecla(e.key))
        elif e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN) and self.onde != "partida":
            clicou = e.type == pygame.MOUSEBUTTONDOWN and e.button == 1
            self._ir(getattr(self, self.onde).mouse(e.pos, clicou))

    def quadro(self):
        if self.onde == "menu":
            self.menu.desenhar(self.tela)
        elif self.onde == "escolha":
            self.escolha.desenhar(self.tela, self.duelo)
        else:
            apertadas = pygame.key.get_pressed()
            teclas = {nome: any(apertadas[t] for t in par) for nome, par in VOAR.items()}
            vezes, _, passos = VELOCIDADES[self.marcha]
            for _ in range(passos):
                self.partida.atualizar(teclas)
            self.partida.desenhar(vezes)


def rodar():
    pygame.init()
    pygame.display.set_caption("Rocket Landing")
    jogo, relogio = Jogo(abrir_janela()), pygame.time.Clock()
    while jogo.aberto:
        for evento in pygame.event.get():
            jogo.evento(evento)
        if jogo.aberto:
            jogo.quadro()
            pygame.display.flip()
            relogio.tick(jogo.quadros)
