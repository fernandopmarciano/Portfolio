"""python -m pytest testes"""

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

import pygame  # noqa: E402
import pytest  # noqa: E402

from foguete import jogo  # noqa: E402
from foguete.desafios import ALVO, DIFICULDADES, FORA_DO_JOGO, MISSAO, POR_CHAVE  # noqa: E402
from foguete.pilotos import IA, Jogador  # noqa: E402
from foguete.voo import Voo, vencedor  # noqa: E402

REFERENCIA = json.loads((AQUI / "referencia.json").read_text(encoding="utf-8"))
CHAVES = list(POR_CHAVE)


@pytest.fixture
def tela():
    pygame.init()
    return jogo.abrir_janela()


def dedos(voo):
    """Um jogador de teste para os desafios de pouso: só as três teclas."""
    f = voo.foguete
    altura = max(f.base_y - voo.conves, 0)
    queda = -(1.2 + (2 * 1.7 * altura) ** 0.5)
    lado = 0.02 * (f.x - voo.barca_x) + 0.09 * f.vx
    inclinar = min(max(lado, -0.2), 0.2) if altura > 15 else 0.0
    psi = f.psi + 0.5 * f.wz  # onde ele vai parar de girar
    return {
        "sobe": bool(f.vy < queda),
        "esquerda": bool(psi < inclinar - 0.04),
        "direita": bool(psi > inclinar + 0.04),
    }


@pytest.mark.parametrize("desafio", [*POR_CHAVE.values(), *FORA_DO_JOGO], ids=lambda d: d.chave)
def test_voa_como_o_projeto_original(desafio):
    """referencia.json: voos da mesma IA no simulador do projeto. Mesmo fim, no mesmo passo."""
    casos = [caso for caso in REFERENCIA if caso[0] == desafio.chave]
    ia = IA(desafio)
    assert casos
    for _, semente, fim, passos in casos:
        voo = Voo(semente, desafio, original=True)
        ia.recomecar()
        while not voo.fim:
            voo.passo(*ia.comandar(voo))
        assert (voo.fim, voo.passos) == (fim, passos), semente


def test_menu_tem_tres_opcoes():
    assert [nome for nome, _ in jogo.MENU] == ["Solo Play", "Vs I.A.", "Exit"]


def test_sao_12_desafios_em_4_dificuldades():
    assert list(DIFICULDADES) == ["Fácil", "Médio", "Difícil", "Extremo"]
    assert len(CHAVES) == 12 == sum(map(len, DIFICULDADES.values()))


@pytest.mark.parametrize("modo", ["Solo Play", "Vs I.A."])
def test_do_menu_ate_qualquer_desafio_e_volta(tela, modo):
    def tecla(*teclas):
        for k in teclas:
            j.evento(pygame.event.Event(pygame.KEYDOWN, key=k))
            j.quadro()

    j = jogo.Jogo(tela)
    j.quadro()
    tecla(*([pygame.K_DOWN] * (modo == "Vs I.A.")), pygame.K_RETURN)
    vistos = set()
    for coluna, lista in enumerate(DIFICULDADES.values()):
        for linha in range(len(lista)):
            j.escolha.coluna, j.escolha.linha = coluna, linha
            tecla(pygame.K_RETURN)
            assert j.onde == "partida" and (j.partida.voo_ia is not None) == (modo == "Vs I.A.")
            vistos.add(j.partida.desafio.chave)
            tecla(pygame.K_w, pygame.K_ESCAPE)
            assert j.onde == "escolha"
    assert vistos == set(CHAVES)
    tecla(pygame.K_ESCAPE)
    assert j.onde == "menu" and j.aberto


def test_mouse_escolhe(tela):
    j = jogo.Jogo(tela)
    j.quadro()
    for caixas in (lambda: j.menu.caixas[1], lambda: j.escolha.caixas[3, 3]):
        clique = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=caixas().center, button=1)
        j.evento(clique)
        j.quadro()
    assert j.duelo and j.partida.desafio.chave == "motor"


def test_exit_fecha_o_jogo(monkeypatch):
    def tecla(k):
        return pygame.event.Event(pygame.KEYDOWN, key=k)

    lotes = [[tecla(pygame.K_DOWN), tecla(pygame.K_DOWN)], [tecla(pygame.K_RETURN)]]
    monkeypatch.setattr(pygame.event, "get", lambda: lotes.pop(0))
    jogo.rodar()  # sem o Exit, o próximo pop daria erro
    assert lotes == []


@pytest.mark.parametrize("chave", CHAVES)
def test_duelo_justo_e_tela_parada(tela, chave):
    """Mesma largada para os dois, zoom que não muda, e o foguete da IA dentro do mapa."""
    partida = jogo.Partida(tela, POR_CHAVE[chave], duelo=True, semente=1)
    a, b = partida.voo, partida.voo_ia
    assert a.foguete == b.foguete and a.foguete is not b.foguete
    assert (a.barca_x, a.alvos, a.sopro, a.onda, a.orbita, a.apagao) == (
        b.barca_x, b.alvos, b.sopro, b.onda, b.orbita, b.apagao,
    )  # fmt: skip
    partida.desenhar()
    antes = partida.cena.ponto(0, 0), partida.cena.ponto(100, 100)
    partida.tecla(pygame.K_w)
    w, h = tela.get_size()
    while not b.fim:
        partida.atualizar({"sobe": True})
        if b.passos % 25 == 0:
            partida.desenhar()
            x, y = partida.cena.ponto(b.foguete.x, b.foguete.y)
            assert 0 <= x <= w and 0 <= y <= h
    assert antes == (partida.cena.ponto(0, 0), partida.cena.ponto(100, 100))


def test_jogador_com_motor_apagado_nao_tem_empuxo():
    voo, eu = Voo(3, POR_CHAVE["motor"], jogador=True), Jogador()
    apagou = 0
    while not voo.fim:
        sem = voo.sem_motor
        voo.passo(*eu.comandar(voo, sobe=True))
        if sem:
            apagou += 1
            assert voo.foguete.motor == 0.0
    assert apagou


def test_da_para_vencer_so_com_o_teclado(tela):
    partida = jogo.Partida(tela, POR_CHAVE["motor"], duelo=True, semente=7)
    for _ in range(40):
        partida.novo()
        partida.tecla(pygame.K_w)
        while not partida.resultado:
            partida.atualizar(dedos(partida.voo))
    assert partida.placar["P1"] >= 1 and partida.placar["IA"] >= 1


def test_solo_espera_o_jogador_e_nao_tem_limite_de_tempo(tela):
    partida = jogo.Partida(tela, POR_CHAVE["classico"], duelo=False, semente=1)
    assert partida.voo_ia is None and partida.voo.tempo_max == float("inf")
    partida.atualizar({})
    assert partida.voo.passos == 0
    partida.tecla(pygame.K_w)
    while not partida.resultado:
        partida.atualizar(dedos(partida.voo))
    partida.desenhar()
    assert partida.resultado == "pousou"


def test_motor_obedece_ao_dedo():
    """W liga na hora, soltar apaga na hora, e a inclinação fica onde está."""
    voo, eu = Voo(1, POR_CHAVE["classico"], jogador=True), Jogador()
    voo.passo(*eu.comandar(voo, sobe=True))
    assert voo.foguete.motor == 1.0
    voo.passo(*eu.comandar(voo))
    assert voo.foguete.motor == 0.0
    for _ in range(25):
        voo.passo(*eu.comandar(voo, esquerda=True))
    for _ in range(60):
        voo.passo(*eu.comandar(voo))
    parado = voo.foguete.psi
    for _ in range(25):
        voo.passo(*eu.comandar(voo))
    assert parado > 0.1 and voo.foguete.psi == pytest.approx(parado, abs=0.02)


@pytest.mark.parametrize("tanque", [18_000, 6_000, 1_500])
def test_sai_rapido_de_uma_queda(tanque):
    voo, eu = Voo(1, POR_CHAVE["classico"], jogador=True), Jogador()
    f = voo.foguete
    f.y, f.vy, f.psi, f.wz, f.combustivel = 400.0, -35.0, 0.0, 0.0, tanque
    while f.vy < 0:
        voo.passo(*eu.comandar(voo, sobe=True))
    assert 1.5 < voo.segundos < 2.0


def test_missao_decola_mesmo_sem_apertar_o_motor():
    voo, eu = Voo(1, POR_CHAVE["impossivel"], jogador=True), Jogador()
    while voo.decolando:
        voo.passo(*eu.comandar(voo))
    assert voo.fim is None and voo.foguete.base_y > voo.conves


def test_velocidade_muda_o_ritmo_e_nao_o_voo(tela):
    j = jogo.Jogo(tela)
    j._ir("Solo Play")
    j._ir(POR_CHAVE["classico"])
    j.partida.esperando = False
    vistas = []
    for _ in jogo.VELOCIDADES:
        antes = j.partida.voo.passos
        j.quadro()
        ritmo = (j.partida.voo.passos - antes) * j.quadros * 0.02
        vistas.append(ritmo)
        assert ritmo == pytest.approx(jogo.VELOCIDADES[j.marcha][0])
        j.evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_v))
    assert sorted(vistas) == pytest.approx([1.0, 1.5, 2.0])


@pytest.mark.parametrize("queda, jogador, fim", [
    (4, False, "pousou"), (6, False, "forte"), (11, True, "pousou"), (13, True, "forte"),
])  # fmt: skip
def test_toque_do_jogador_e_mais_tolerante(tela, queda, jogador, fim):
    partida = jogo.Partida(tela, POR_CHAVE["classico"], duelo=False, semente=1)
    voo = partida.voo = Voo(1, POR_CHAVE["classico"], jogador=jogador)
    f = voo.foguete
    f.x, f.vx, f.vy, f.psi, f.wz = voo.barca_x, 0.0, -queda, 0.0, 0.0
    f.y += voo.conves + 0.05 - f.base_y
    voo.passo(-1.0, 0.0)
    assert voo.fim == fim
    partida.resultado = fim
    partida.desenhar()


@pytest.mark.parametrize("chave", CHAVES)
def test_largada_em_lugar_aleatorio_dentro_do_mapa(chave):
    """No ar, muda o lugar do foguete. Nas missões muda o do barco, longe dos cantos."""
    desafio = POR_CHAVE[chave]
    meia, teto = desafio.mapa
    voos = [Voo(s, desafio) for s in range(200)]
    xs = [v.foguete.x for v in voos]
    assert max(xs) - min(xs) > 180 and max(map(abs, xs)) < 0.95 * meia
    if desafio.tipo == MISSAO:
        assert all(v.foguete.x == v.barca_x and abs(v.barca_x) <= 150 for v in voos)
        assert all(v.barca_x * v.barca_vx <= 0 for v in voos)
    else:
        ys = [v.foguete.y for v in voos]
        assert max(ys) - min(ys) > 40 and (desafio.segura or max(ys) < teto)
    for v in voos:
        if v.alvos:
            assert abs(v.alvos[0][0] - v.foguete.x) + abs(v.alvos[0][1] - v.foguete.y) > 20


@pytest.mark.parametrize("chave", ["alvo", "alvo_movel"])
def test_depois_do_alvo_ainda_falta_pousar(chave):
    desafio, ia = POR_CHAVE[chave], IA(POR_CHAVE[chave])
    fins = []
    for semente in range(6):
        voo = Voo(semente, desafio)
        assert desafio.tipo == ALVO and voo.cacando
        ia.recomecar()
        while not voo.fim:
            voo.passo(*ia.comandar(voo))
        assert not voo.venceu or voo.acertos == 1
        fins.append(voo.fim)
    assert "missao" in fins and "alvo" not in fins


@pytest.mark.parametrize("chave", CHAVES)
def test_acerto_e_tempo_da_ia_tem_erro(chave):
    m = IA(POR_CHAVE[chave]).medida
    assert m["ic95"][0] <= m["sucesso"] <= m["ic95"][1] and m["ic95"][0] < m["ic95"][1]
    assert m["segundos_ic95"][0] < m["segundos"] < m["segundos_ic95"][1]
    assert jogo.intervalo(1.5, (1.25, 1.75), " s") == "1,50 ± 0,25 s"
    assert jogo.intervalo(98.0, (97.0, 98.5), "%") == "98,00% ± 1,00%"


def test_quem_vence():
    def voo(fim, passos):
        v = Voo(0, POR_CHAVE["classico"])
        v.fim, v.passos = fim, passos
        return v

    assert vencedor(voo("pousou", 900), voo("forte", 300)) == "P1"
    assert vencedor(voo("agua", 300), voo("missao", 900)) == "IA"
    assert vencedor(voo("alvo", 600), voo("alvo", 900)) == "P1"
    assert vencedor(voo("forte", 600), voo("agua", 900)) == "EMPATE"
