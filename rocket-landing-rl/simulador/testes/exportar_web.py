"""Gera web/dados.json, o que a versão de navegador lê: desafios, medidas e as duas redes.

python testes/exportar_web.py
"""

import json
import sys
from dataclasses import asdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from foguete.desafios import DIFICULDADES  # noqa: E402
from foguete.pilotos import AQUI as PASTA  # noqa: E402
from foguete.pilotos import REDES  # noqa: E402
from foguete.voo import FIM  # noqa: E402

DESTINO = AQUI.parent / "web" / "dados.json"


def exportar():
    dados = {
        "dificuldades": {n: [asdict(d) for d in lista] for n, lista in DIFICULDADES.items()},
        "fim": FIM,
        "redes": [json.loads((PASTA / nome).read_text(encoding="utf-8")) for nome in REDES],
    }
    return json.dumps(dados, ensure_ascii=False, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    DESTINO.write_text(exportar(), encoding="utf-8", newline="\n")
    print(DESTINO.name, DESTINO.stat().st_size // 1000, "kB")
