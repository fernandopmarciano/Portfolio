"""A versão de navegador voa como a de Python? Precisa do Node.js; sem ele, os testes são pulados."""

import json
import shutil
import subprocess

import numpy as np
import pytest
from exportar_web import DESTINO, exportar
from test_simulador import AQUI, CHAVES, dedos

from foguete.desafios import MISSAO, POR_CHAVE
from foguete.fisica import Vento
from foguete.pilotos import IA, Jogador
from foguete.voo import Voo

SEMENTES = range(6)


def test_dados_do_navegador_estao_em_dia():
    assert DESTINO.read_text(encoding="utf-8") == exportar(), "rode testes/exportar_web.py"


def gravar(chave, semente, humano):
    """Voa em Python e guarda tudo o que o JavaScript precisa para repetir o voo."""
    desafio = POR_CHAVE[chave]
    voo, ia, jogador = Voo(semente, desafio, jogador=humano), IA(desafio), Jogador()
    f = voo.foguete
    largada = {k: getattr(f, k) for k in ("x", "y", "vx", "vy", "psi", "wz", "combustivel")}
    largada |= {"barca_x": voo.barca_x, "barca_vx": voo.barca_vx}
    largada["alvos"] = [voo.centro] if voo.orbita else voo.alvos
    largada |= {k: getattr(voo, k) for k in ("onda", "orbita", "apagao")}
    largada |= {"vento": voo.vento.media, "rajada": voo.vento.rajada}
    teclas, caminho = [], []
    while not voo.fim:
        if humano:
            teclas.append(dedos(voo))
            voo.passo(*jogador.comandar(voo, **teclas[-1]))
        else:
            voo.passo(*ia.comandar(voo))
        caminho.append((f.x, f.y, f.psi))
    sopro = Vento(semente, 0, 0).rng
    ruido = sopro.normal(0, 1, size=(voo.passos + 1, 3))[:, :2].ravel().tolist()
    caso = {"chave": chave, "largada": largada, "ruido": ruido, "caminho": caminho}
    return caso | ({"teclas": teclas} if humano else {}), voo


@pytest.mark.skipif(not shutil.which("node"), reason="sem Node.js")
@pytest.mark.parametrize("humano", [False, True], ids=["ia", "jogador"])
def test_navegador_repete_o_voo_do_python(tmp_path, humano):
    """Mesma largada e mesmo vento: mesmo fim, no mesmo passo, pelo mesmo caminho."""
    chaves = [c for c in CHAVES if not (humano and POR_CHAVE[c].tipo == MISSAO)]
    pares = [gravar(c, s, humano) for c in chaves for s in SEMENTES]
    casos = tmp_path / "casos.json"
    casos.write_text(json.dumps([caso for caso, _ in pares]), encoding="utf-8")
    comando = ["node", str(AQUI / "comparar_web.mjs"), str(casos)]
    saida = subprocess.run(comando, capture_output=True, text=True, encoding="utf-8", check=True)
    feitos = json.loads(saida.stdout)
    assert len(feitos) == len(pares)
    for (caso, voo), feito in zip(pares, feitos):
        assert (feito["fim"], feito["passos"]) == (voo.fim, voo.passos), caso["chave"]
        assert feito["erro"] < 1e-3, caso["chave"]
    print("maior diferença (m):", np.max([f["erro"] for f in feitos]))
