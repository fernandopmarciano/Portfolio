"""As peças do visual: cores, letras, caixas, teclas e o cenário de fundo de cada dificuldade."""

import functools
import math
import random

import pygame

BRANCO, CINZA, AZUL = (245, 247, 255), (176, 186, 212), (96, 190, 255)
VERDE, VERMELHO, OURO = (110, 235, 140), (255, 104, 104), (255, 210, 74)
ESCURO, BORDA = (13, 16, 40), (92, 106, 160)
CORES = {"Fácil": VERDE, "Médio": AZUL, "Difícil": OURO, "Extremo": VERMELHO}
HORIZONTE = 0.83  # altura do mar na tela, de cima para baixo

# Cada dificuldade tem a sua hora do dia: céu em cima, no meio e no horizonte, mar, montanhas, astro
CENARIOS = {
    "Fácil": ((26, 96, 184), (84, 164, 226), (206, 234, 246), (24, 104, 158), (98, 146, 186),
              (255, 246, 206)),
    "Médio": ((42, 60, 140), (146, 122, 178), (255, 196, 138), (40, 82, 136), (102, 90, 140),
              (255, 226, 160)),
    "Difícil": ((30, 20, 72), (138, 46, 106), (255, 128, 84), (44, 40, 98), (68, 36, 86),
                (255, 178, 104)),
    "Extremo": ((6, 9, 28), (22, 28, 66), (66, 78, 128), (14, 28, 62), (22, 27, 58),
                (226, 232, 250)),
}  # fmt: skip


def misturar(a, b, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(a, b))


def numero(valor, casas=1):
    return f"{valor:.{casas}f}".replace(".", ",").replace("-", "−")


@functools.cache
def _fonte(tamanho):
    return pygame.font.Font(None, tamanho)


def escrever(tela, texto, tamanho, cor, centro=None, canto=None, direita=None, placa=False):
    """Escreve com sombra. A posição é do ``centro``, do ``canto`` de cima ou da ``direita``."""
    img = _fonte(tamanho).render(texto, True, cor)
    if centro:
        area = img.get_rect(center=centro)
    elif canto:
        area = img.get_rect(topleft=canto)
    else:
        area = img.get_rect(topright=direita)
    if placa:
        caixa(tela, area.inflate(26, 14))
    sombra = _fonte(tamanho).render(texto, True, (0, 0, 0))
    sombra.set_alpha(130)
    desce = max(1, tamanho // 22)
    tela.blit(sombra, area.move(0, desce))
    tela.blit(img, area)
    return area


def titulo(tela, texto, tamanho, centro, cor=BRANCO, contorno=ESCURO):
    """Letras grandes de cartaz: contorno grosso, relevo e metade de baixo mais escura."""
    letras = _fonte(tamanho).render(texto, True, cor)
    area = letras.get_rect(center=centro)
    borda = _fonte(tamanho).render(texto, True, contorno)
    g = max(2, tamanho // 22)
    for k in range(16):
        a = k * math.pi / 8
        tela.blit(borda, area.move(round(g * math.cos(a)), round(g * math.sin(a))))
        tela.blit(borda, area.move(round(g * math.cos(a)), round(g * math.sin(a)) + g))
    tom = pygame.Surface(area.size, pygame.SRCALPHA)
    tom.fill((255, 255, 255, 255))
    tom.fill((*misturar(cor, (255, 120, 60), 0.35), 255), (0, area.h // 2, area.w, area.h))
    baixo = letras.copy()
    baixo.blit(tom, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    tela.blit(baixo, area)
    return area


def caixa(tela, area, fundo=ESCURO, borda=BORDA, alfa=205, raio=11, grosso=2):
    folha = pygame.Surface(area.size, pygame.SRCALPHA)
    pygame.draw.rect(folha, (*fundo, alfa), folha.get_rect(), border_radius=raio)
    brilho = pygame.Rect(4, 3, area.w - 8, min(max(2, area.h // 3), 15))
    pygame.draw.rect(folha, (*misturar(fundo, BRANCO, 0.13), alfa), brilho, border_radius=raio - 3)
    if grosso:
        pygame.draw.rect(folha, (*borda, 255), folha.get_rect(), grosso, border_radius=raio)
    tela.blit(folha, area)


def teclas(tela, itens, centro, tamanho=24):
    """Uma linha de ajuda: [(tecla, o que faz)], com a tecla desenhada como tecla."""
    fonte = _fonte(tamanho)
    larguras = [(max(fonte.size(t)[0] + 16, 30), fonte.size(s)[0]) for t, s in itens]
    total = sum(a + b + 34 for a, b in larguras) - 26
    x, y = centro[0] - total // 2, centro[1]
    caixa(tela, pygame.Rect(x - 14, y - 22, total + 28, 44))
    for (tecla, texto), (a, b) in zip(itens, larguras):
        pygame.draw.rect(tela, (150, 158, 184), (x, y - 12, a, 28), border_radius=6)
        pygame.draw.rect(tela, BRANCO, (x, y - 15, a, 27), border_radius=6)
        img = fonte.render(tecla, True, ESCURO)
        tela.blit(img, img.get_rect(center=(x + a // 2, y - 1)))
        escrever(tela, texto, tamanho, BRANCO, canto=(x + a + 8, y - fonte.get_height() // 2 + 1))
        x += a + b + 34


def barra(tela, area, cheio, cor):
    pygame.draw.rect(tela, (38, 44, 82), area, border_radius=area.h // 2)
    dentro = pygame.Rect(area.x, area.y, round(area.w * min(max(cheio, 0), 1)), area.h)
    if dentro.w > 2:
        pygame.draw.rect(tela, cor, dentro, border_radius=area.h // 2)
        fio = pygame.Rect(dentro.x + 3, dentro.y + 2, max(dentro.w - 6, 1), max(area.h // 4, 1))
        pygame.draw.rect(tela, misturar(cor, BRANCO, 0.5), fio, border_radius=2)


@functools.cache
def halo(raio, cor):
    """Luz redonda que some para as bordas. Para somar à tela com BLEND_RGB_ADD."""
    folha = pygame.Surface((2 * raio, 2 * raio))
    for r in range(raio, 0, -max(1, raio // 40)):
        forca = (1 - r / raio) ** 2
        pygame.draw.circle(folha, [round(c * forca) for c in cor], (raio, raio), r)
    return folha


def luz(tela, x, y, raio, cor):
    onde = (round(x) - raio, round(y) - raio)
    tela.blit(halo(raio, cor), onde, special_flags=pygame.BLEND_RGB_ADD)


@functools.lru_cache(maxsize=6)
def fundo(tamanho, nivel):
    """Céu, astro e montanhas: a parte do cenário que não se mexe."""
    w, h = tamanho
    alto, meio, baixo, _, montanha, astro = CENARIOS[nivel]
    y0 = round(HORIZONTE * h)
    faixa = pygame.Surface((1, 64))
    for k in range(64):
        t = k / 63 * h / y0
        cor = misturar(alto, meio, t / 0.6) if t < 0.6 else misturar(meio, baixo, (t - 0.6) / 0.4)
        faixa.set_at((0, k), [min(max(c, 0), 255) for c in cor])
    folha = pygame.transform.smoothscale(faixa, tamanho)
    rng = random.Random(nivel)
    if nivel in ("Difícil", "Extremo"):
        for _ in range(150):
            x, y = rng.randrange(w), int(rng.random() ** 1.5 * 0.6 * h)
            tom = misturar(folha.get_at((x, y))[:3], BRANCO, rng.uniform(0.25, 0.9))
            pygame.draw.circle(folha, tom, (x, y), rng.choice((1, 1, 1, 2)))
    raio = h // 15
    onde = {"Fácil": 0.2, "Médio": 0.62, "Difícil": 0.66, "Extremo": 0.2}[nivel]
    x, y = round(0.77 * w), round(onde * h)
    luz(folha, x, y, 6 * raio, misturar((0, 0, 0), astro, 0.5))
    pygame.draw.circle(folha, astro, (x, y), raio)
    if nivel == "Extremo":
        for dx, dy, r in ((-0.35, -0.2, 0.2), (0.3, 0.25, 0.26), (0.1, -0.45, 0.13)):
            centro = round(x + dx * raio), round(y + dy * raio)
            pygame.draw.circle(folha, misturar(astro, meio, 0.25), centro, round(r * raio))
    for camada, (altura, perto) in enumerate(((0.15, 0.55), (0.08, 0.9))):
        pontos, x = [(0, y0)], -40
        while x < w + 120:
            pontos.append((x, y0 - round(h * altura * rng.uniform(0.25, 1))))
            x += rng.randint(50, 130) // (camada + 1)
        cor = misturar(baixo, montanha, perto)
        pygame.draw.polygon(folha, cor, [*pontos, (w + 120, y0)])
    return folha.convert()


@functools.cache
def _nuvem(largura, cor, molde):
    """Uma fila de bolas, maiores no meio, sobre uma base reta de pontas redondas."""
    rng = random.Random(molde)
    folha = pygame.Surface((largura, largura // 2), pygame.SRCALPHA)
    chao, n = round(largura * 0.42), 6
    bolas = []
    for k in range(n):
        meio = math.sin(math.pi * (k + 0.8) / (n + 0.6))
        r = largura * (0.055 + 0.11 * meio * rng.uniform(0.75, 1.1))
        bolas.append(
            (round(largura * (0.14 + 0.72 * k / (n - 1))), round(chao - 0.75 * r), round(r))
        )
    for desce, tom in ((0, misturar(cor, ESCURO, 0.13)), (-largura // 40, cor)):
        for x, y, r in bolas:
            pygame.draw.circle(folha, tom, (x, y + desce), r)
        grosso = largura // 11
        base = pygame.Rect(largura // 14, chao - grosso + desce // 2, largura * 6 // 7, grosso)
        pygame.draw.rect(folha, tom, base, border_radius=grosso // 2)
    folha.fill((0, 0, 0, 0), (0, chao, largura, largura))
    folha.fill((255, 255, 255, 165), special_flags=pygame.BLEND_RGBA_MULT)
    return folha


def nuvens(tela, nivel, andou):
    w, h = tela.get_size()
    cor = misturar(CENARIOS[nivel][1], CENARIOS[nivel][2], 0.75)
    if nivel == "Extremo":
        cor = (44, 50, 88)
    for k in range(6):
        largura = round(w * (0.13 + 0.035 * (k % 3)))
        x = (k * 0.231 * w + andou * (0.5 + 0.25 * (k % 3))) % (w + largura) - largura
        tela.blit(_nuvem(largura, cor, k), (round(x), round(h * (0.07 + 0.085 * (k * 5 % 6)))))


def mar(tela, nivel, quadro):
    w, h = tela.get_size()
    y0 = round(HORIZONTE * h)
    cor, astro, longe = CENARIOS[nivel][3], CENARIOS[nivel][5], CENARIOS[nivel][2]
    pygame.draw.rect(tela, misturar(cor, longe, 0.3), (0, y0, w, h - y0))
    for k in range(5):
        y = y0 + round((h - y0) * (0.1 + 0.19 * k))
        tom = misturar(cor, ESCURO, 0.16 * k)
        alto, comprido, anda = 2 + 1.1 * k, 30 + 13 * k, quadro / (30 - 3 * k) * (-1) ** k
        onda = []
        for x in range(0, w + 12, 12):
            bico = 1 - abs(math.sin(x / comprido + anda + 1.7 * k))
            onda.append((x, y - alto * 1.6 * bico))
        pygame.draw.polygon(tela, tom, [*onda, (w, h), (0, h)])
        pygame.draw.lines(tela, misturar(tom, BRANCO, 0.28), False, onda, 2)
    for k in range(13):  # o reflexo do sol ou da lua
        y = y0 + 4 + k * (h - y0) // 14
        meia = (12 + 3 * k) * (0.6 + 0.4 * math.sin(quadro / 13 + 2.4 * k))
        x = 0.77 * w + 9 * math.sin(quadro / 21 + k)
        tom = misturar(cor, astro, 0.62 - 0.03 * k)
        pygame.draw.line(tela, tom, (x - meia, y), (x + meia, y), 2)
