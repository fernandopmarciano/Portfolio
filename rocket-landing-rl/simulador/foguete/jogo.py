"""O menu, a escolha da dificuldade e os dois modos: Solo Play e Vs I.A."""

import math
import random

import pygame

from foguete.desafios import DIFICULDADES, POR_CHAVE
from foguete.desenho import Cena, painel
from foguete.pilotos import IA, Jogador
from foguete.visual import (
    AZUL, BRANCO, CINZA, CORES, ESCURO, OURO, VERDE, VERMELHO, caixa, escrever, fundo, mar,
    misturar, numero, nuvens, teclas, titulo,
)  # fmt: skip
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


def intervalo(valor, ic95, unidade):
    """O valor e a margem do IC 95%: 98,75% ± 0,59% ou 13,17 ± 0,06 s."""
    margem = numero(max(valor - ic95[0], ic95[1] - valor), 2)
    return f"{numero(valor, 2)}{'%' if unidade == '%' else ''} ± {margem}{unidade}"


def sortear_semente():
    return random.randrange(10**9)


class Menu:
    """As três opções, com a IA voando ao fundo."""

    def __init__(self, tela):
        self.escolhido, self.caixas, self.quadro = 0, [], 0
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
        for k, area in enumerate(self.caixas):
            if area.collidepoint(onde):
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
        self.quadro += 1
        balanco = round(5 * math.sin(self.quadro / 28))
        titulo(tela, "ROCKET LANDING", w // 11, (w // 2, h // 5 + balanco), cor=OURO)
        escrever(tela, "pouse na barca antes da IA", 30, BRANCO, centro=(w // 2, round(h * 0.31)))
        self.caixas = []
        for k, (nome, _) in enumerate(MENU):
            ligado = k == self.escolhido
            area = pygame.Rect(0, 0, 380 if ligado else 330, 68)
            area.center = w // 2, round(h * 0.44) + 84 * k
            cor = (VERDE, AZUL, VERMELHO)[k]
            fundo_ = misturar(ESCURO, cor, 0.42 if ligado else 0.1)
            caixa(tela, area, fundo_, cor if ligado else misturar(ESCURO, cor, 0.5), 235, 18, 3)
            escrever(tela, nome, 46, BRANCO if ligado else CINZA, centro=area.center)
            if ligado:  # duas setas apontam a opção escolhida
                for lado in (-1, 1):
                    x = area.centerx + lado * (area.w // 2 + 20 + balanco)
                    seta = [(x, area.centery - 12), (x, area.centery + 12)]
                    pygame.draw.polygon(tela, cor, [*seta, (x - lado * 14, area.centery)])
            self.caixas.append(area)
        frase = MENU[self.escolhido][1]
        escrever(tela, frase, 28, BRANCO, centro=(w // 2, round(h * 0.44) + 244), placa=True)
        teclas(
            tela, [("W S", "escolhe"), ("ENTER", "confirma"), ("ESC", "volta")], (w // 2, h - 34)
        )


class Escolha:
    """A dificuldade, uma por coluna, e os desafios de cada uma."""

    NIVEIS = list(DIFICULDADES)

    def __init__(self):
        self.coluna = self.linha = self.quadro = 0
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
        for (coluna, linha), area in self.caixas.items():
            if area.collidepoint(onde):
                self.coluna, self.linha = coluna, linha
                return self.desafio if clicou else None
        return None

    def desenhar(self, tela, duelo):
        w, h = tela.get_size()
        self.quadro += 1
        nivel = self.NIVEIS[self.coluna]  # o céu ao fundo é o da dificuldade
        tela.blit(fundo((w, h), nivel), (0, 0))
        nuvens(tela, nivel, self.quadro * 0.3)
        mar(tela, nivel, self.quadro)
        titulo(tela, "Vs I.A." if duelo else "Solo Play", 62, (w // 2, 44))
        largura, alto = (w - 40) // len(self.NIVEIS), min((h - 262) // 4, 122)
        for c, nome in enumerate(self.NIVEIS):
            x, cor = 20 + c * largura, CORES[nome]
            faixa = pygame.Rect(x + 6, 84, largura - 12, 40)
            ligada = c == self.coluna
            caixa(tela, faixa, misturar(ESCURO, cor, 0.5 if ligada else 0.15), cor, 225, 10)
            escrever(tela, nome.upper(), 30, BRANCO, centro=faixa.center)
            for k, desafio in enumerate(DIFICULDADES[nome]):
                area = pygame.Rect(x + 6, 132 + k * alto, largura - 12, alto - 8)
                self._cartao(tela, area, desafio, cor, (c, k) == (self.coluna, self.linha))
                self.caixas[c, k] = area
        escrever(tela, self.desafio.frase, 34, OURO, centro=(w // 2, h - 100), placa=True)
        nota = "Os números são da IA: voos completos e tempo médio, com a margem de erro (IC 95%)"
        escrever(tela, nota, 21, BRANCO, centro=(w // 2, h - 68))
        teclas(tela, [("W A S D", "escolhe"), ("ENTER", "voa"), ("ESC", "volta")], (w // 2, h - 30))

    def _cartao(self, tela, area, desafio, cor, ligado):
        """O nome do desafio, quantos voos a IA completa nele e em quanto tempo."""
        fundo_ = misturar(ESCURO, cor, 0.3 if ligado else 0.05)
        caixa(tela, area, fundo_, cor if ligado else misturar(ESCURO, cor, 0.4), 230, 12, 3)
        tamanho = 30 if area.w > 260 else 24
        meio = area.y + round(area.h * 0.27)
        tom = BRANCO if ligado else misturar(CINZA, BRANCO, 0.5)
        escrever(tela, desafio.titulo, tamanho, tom, centro=(area.centerx, meio))
        m = IA(desafio).medida
        linhas = (
            ("completa", intervalo(m["sucesso"], m["ic95"], "%"), VERDE),
            ("tempo", intervalo(m["segundos"], m["segundos_ic95"], " s"), AZUL),
        )
        pequeno = 22 if area.w > 260 else 17
        for k, (nome, valor, tinta) in enumerate(linhas):
            y = area.y + round(area.h * (0.5 + 0.22 * k))
            escrever(tela, nome, pequeno, CINZA, canto=(area.x + 12, y))
            escrever(tela, valor, pequeno, tinta, direita=(area.right - 12, y))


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
            escrever(tela, self.desafio.frase, 32, OURO, centro=(w // 2, h - 82), placa=True)
            ajuda = [("W", "segure: acelera"), ("A D", "inclina"), ("T", "nivela"),
                     ("V", "velocidade")]  # fmt: skip
            teclas(tela, ajuda, (w // 2, h - 34))
            if self.cena.quadro // 30 % 2 == 0:
                texto = "Aperte W para começar"
                escrever(tela, texto, 38, BRANCO, centro=(w // 2, h // 2), placa=True)

    def _placar(self, tela, w):
        """No alto: o desafio e o placar. À direita: relógio, alvos e fim de cada um."""
        cor = CORES[self.cena.nivel]
        area = pygame.Rect(0, 0, 330, 44)
        area.midtop = w // 2, 12
        caixa(tela, area, misturar(ESCURO, cor, 0.25), cor)
        escrever(tela, self.desafio.titulo, 32, BRANCO, centro=area.center)
        linhas = [(self.voo, "P1", VERDE)]
        if self.duelo:
            linhas.append((self.voo_ia, "IA", AZUL))
            for lado, (nome, cor) in ((-1, ("P1", VERDE)), (1, ("IA", AZUL))):
                pontos = pygame.Rect(0, 0, 84, 44)
                pontos.midtop = w // 2 + lado * 212, 12
                caixa(tela, pontos, misturar(ESCURO, cor, 0.3), cor)
                escrever(tela, f"{nome} {self.placar[nome]}", 32, BRANCO, centro=pontos.center)
        for k, (voo, nome, cor) in enumerate(linhas):
            area = pygame.Rect(w - 224, 14 + 72 * k, 210, 64)
            caixa(tela, area, misturar(ESCURO, cor, 0.12), misturar(ESCURO, cor, 0.7))
            escrever(tela, nome, 30, cor, canto=(area.x + 14, area.y + 10))
            relogio = f"{numero(voo.segundos)} s"
            escrever(tela, relogio, 30, BRANCO, direita=(area.right - 14, area.y + 10))
            if voo.fim:
                tom = VERDE if voo.venceu else VERMELHO
                escrever(tela, FIM[voo.fim], 20, tom, canto=(area.x + 14, area.y + 41))
                continue
            for j in range(len(voo.alvos)):  # uma bolinha por alvo, cheia quando ele acertou
                centro = area.x + 22 + 20 * j, area.y + 47
                pygame.draw.circle(tela, OURO, centro, 7, 0 if j < voo.acertos else 2)

    def _final(self, tela, w, h):
        if self.duelo:
            texto, cor = {
                "P1": ("P1 VENCEU!", VERDE),
                "IA": ("A IA VENCEU!", AZUL),
                "EMPATE": ("EMPATE", BRANCO),
            }[self.resultado]
        else:
            texto, cor = FIM[self.voo.fim], VERDE if self.voo.venceu else VERMELHO
        titulo(tela, texto, 78, (w // 2, h // 3), cor)
        if self.voo.fim == "forte":
            f, limite = self.voo.foguete, self.voo.toque
            vy = abs(f.vy - self.voo.conves_vy)
            v, maximo = (vy, limite.vy) if vy >= limite.vy else (math.hypot(f.vx, vy), limite.v)
            batida = f"Você tocou a {numero(v)} m/s. O máximo é {numero(maximo, 0)}."
            escrever(tela, batida, 30, OURO, centro=(w // 2, h // 3 + 62), placa=True)
        ajuda = [("R", "repete este voo"), ("ENTER", "voo novo"), ("ESC", "desafios")]
        teclas(tela, ajuda, (w // 2, h - 34))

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
            self.tela = abrir_janela((max(e.w, 1100), max(e.h, 620)))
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
