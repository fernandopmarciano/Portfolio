// node comparar_web.mjs casos.json      repete em JavaScript os voos gravados pelo Python
// node comparar_web.mjs medir chave N   mede a IA do navegador em N largadas sorteadas
import { readFileSync } from "node:fs";
import { IA, Jogador, Voo } from "../web/nucleo.js";

const dados = JSON.parse(readFileSync(new URL("../web/dados.json", import.meta.url), "utf8"));
const desafios = Object.fromEntries(Object.values(dados.dificuldades).flat().map((d) => [d.chave, d]));
const [, , que, chave, n] = process.argv;

if (que === "medir") {
  const ia = new IA(desafios[chave], dados.redes), tempos = [];
  for (let k = 0; k < Number(n); k++) {
    const voo = Voo.sortear(desafios[chave], 3000000 + k);
    ia.recomecar();
    while (!voo.fim) voo.passo(ia.comandar(voo));
    if (voo.venceu) tempos.push(voo.segundos);
  }
  console.log(JSON.stringify({ chave, voos: Number(n), tempos }));
} else {
  const saida = JSON.parse(readFileSync(que, "utf8")).map((caso) => {
    const d = desafios[caso.chave], ia = new IA(d, dados.redes), jogador = new Jogador();
    let i = 0, erro = 0;
    const voo = new Voo(d, caso.largada, () => caso.ruido[i++], { jogador: Boolean(caso.teclas) });
    while (!voo.fim) {
      const t = caso.teclas?.[voo.passos];
      voo.passo(caso.teclas ? jogador.comandar(voo, t) : ia.comandar(voo));
      const certo = caso.caminho[voo.passos - 1], f = voo.foguete;
      if (!certo) break;
      erro = Math.max(erro, Math.hypot(f.x - certo[0], f.y - certo[1]), Math.abs(f.psi - certo[2]));
    }
    return { fim: voo.fim, passos: voo.passos, erro };
  });
  console.log(JSON.stringify(saida));
}
