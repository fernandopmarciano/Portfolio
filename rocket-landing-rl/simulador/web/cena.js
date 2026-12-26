// O voo na tela: o mapa inteiro, com zoom fixo. A tela não segue ninguém.
import { ALTURA, ALVO_RAIO, BARCA_LARGURA, BORDA, CONVES, DT, RAIO, resto } from "./nucleo.js";
import {
  AZUL, BRANCO, CINZA, ESCURO, HORIZONTE, OURO, PRETO, VERDE, VERMELHO, misturar, numero, rgb,
} from "./visual.js";

const entre = (a, b) => a + (b - a) * Math.random();

export class Cena {
  constructor(tela, voo, nivel) {
    const [meia, teto] = voo.desafio.mapa;
    Object.assign(this, { tela, nivel, t: 1, quadro: 0, ventou: 0, festa: 0, fumaca: [], explosoes: [] });
    this.mapa = [meia, Math.max(teto, voo.foguete.y + 60)];
    this.riscos = Array.from({ length: 26 }, () => [Math.random(), Math.random(), entre(0.6, 1.4)]);
  }
  get escala() {
    return Math.min(this.tela.w / (2 * this.mapa[0]), (HORIZONTE * this.tela.h) / this.mapa[1]);
  }
  ponto(x, y) {
    return [this.tela.w / 2 + x * this.escala, HORIZONTE * this.tela.h - y * this.escala];
  }
  static inteiro(voo) { return !voo.fim || voo.venceu || voo.fim === "tempo"; }

  /** Um passo do que só enfeita: fumaça, explosão, vento e confete. */
  passo(foguetes) {
    this.quadro += 1;
    const vivo = foguetes.map((f) => f.voo).reduce((a, b) => (b.passos > a.passos ? b : a));
    this.ventou += vivo.sopro[0] * DT * this.escala * 3;
    this.festa = foguetes.at(-1).voo.venceu ? this.festa + 1 : 0;
    for (const p of this.fumaca) { p.x += p.vx; p.y += p.vy; p.vida -= 1; }
    for (const p of this.explosoes) { p.x += p.vx; p.y += p.vy; p.vy -= 0.012; p.vida -= 1; }
    this.fumaca = this.fumaca.filter((p) => p.vida > 0);
    this.explosoes = this.explosoes.filter((p) => p.vida > 0);
    if (this.quadro % 2) return;
    for (const { voo, opacidade } of foguetes) {
      const f = voo.foguete;
      if (!f.motor || voo.fim) continue;
      const [x, y] = f.ponto(0, -ALTURA / 2 - 10 - 16 * f.motor);
      this.fumaca.push({ x, y: Math.max(y, voo.conves), vx: entre(-0.1, 0.1), vy: entre(-0.05, 0.1), vida: 30, alfa: opacidade / 3 });
    }
  }
  explodir(voo) {
    const { x } = voo.foguete, y = Math.max(voo.foguete.base_y, 0) + 6;
    for (let k = 0; k < 70; k++) {
      const a = entre(0, 2 * Math.PI), v = entre(0.1, 0.9);
      this.explosoes.push({ x, y, vx: v * Math.cos(a), vy: v * Math.sin(a) + 0.2, vida: entre(25, 60) });
    }
  }

  /** `foguetes`: [{voo, nome, cor, opacidade}], o jogador por último. `t`: quanto do passo passou. */
  desenhar(foguetes, t = 1) {
    this.t = t;
    this.vivo = foguetes.map((f) => f.voo).reduce((a, b) => (b.passos > a.passos ? b : a));
    this.tela.ceuComNuvens(this.nivel, this.quadro * 0.12 + this.ventou * 0.03);
    this.vento();
    this.tela.mar(this.nivel, this.quadro);
    this.barca();
    foguetes.forEach((f, k) => this.alvos(f, k === foguetes.length - 1));
    this.particulas();
    const inteiros = foguetes.filter((f) => Cena.inteiro(f.voo));
    for (const f of inteiros) this.foguete(f);
    this.marcadores(inteiros);
    this.confete();
  }

  /** Posição entre o passo anterior e o de agora: o movimento fica liso em qualquer tela. */
  pose(voo) {
    const f = voo.foguete, a = voo.antes, t = voo.fim ? 1 : this.t;
    let gira = f.psi - a.psi;
    if (Math.abs(gira) > Math.PI) gira -= Math.sign(gira) * 2 * Math.PI;
    const p = {
      x: a.x + (f.x - a.x) * t, y: a.y + (f.y - a.y) * t, psi: a.psi + gira * t, cg: f.cg,
      barca_x: a.barca_x + (voo.barca_x - a.barca_x) * t, conves: a.conves + (voo.conves - a.conves) * t,
    };
    if ((voo.fim === "pousou" || voo.fim === "missao") && this.vivo !== voo) {
      const b = this.pose(this.vivo); // pousado, anda junto com a barca
      p.x += b.barca_x - voo.barca_x;
      p.y += b.conves - voo.conves;
    }
    return p;
  }
  noCorpo(p, bx, by) {
    const c = Math.cos(p.psi), s = Math.sin(p.psi);
    return [p.x + c * bx - s * (by + p.cg), p.y + s * bx + c * (by + p.cg)];
  }

  alvos({ voo, cor, nome }, jogador) {
    if (!voo.cacando || voo.fim) return;
    const { tela } = this, fonte = voo.orbita ? this.vivo : voo;
    if (voo.orbita) tela.bola([120, 135, 175], ...this.ponto(...voo.centro), voo.orbita[0] * this.escala, { grosso: 1 });
    const r = Math.max(9, ALVO_RAIO * this.escala);
    if (jogador) {
      for (let k = voo.alvos.length - 1; k > voo.acertos; k--) {
        const [x, y] = this.ponto(...voo.alvos[k]);
        tela.bola([105, 115, 145], x, y, r, { grosso: 2 });
        tela.escrever(String(k + 1), 22, [165, 175, 200], x, y);
      }
    }
    const [x, y] = this.ponto(...fonte.alvos[voo.acertos]);
    if (jogador) [[1, VERMELHO], [0.68, BRANCO], [0.36, VERMELHO]].forEach(([p, tom]) => tela.bola(tom, x, y, r * p));
    if (nome) tela.bola(cor, x, y, r + (jogador ? 5 : 9), { grosso: 2 });
  }
  vento() {
    const { w, h, g } = this.tela, forca = Math.min(Math.abs(this.vivo.sopro[0]) / 14, 1);
    if (forca < 0.08) return;
    const comprido = 16 + 60 * forca;
    g.fillStyle = rgb(BRANCO, 0.16 + 0.35 * forca);
    for (const [x, y, ritmo] of this.riscos.slice(0, Math.round(6 + 20 * forca))) {
      g.fillRect(resto(x * w + this.ventou * ritmo, w + comprido) - comprido, y * HORIZONTE * h, comprido, 1.6);
    }
  }
  confete() {
    if (!this.festa || this.festa > 260) return;
    const { w, h, g } = this.tela;
    for (let k = 0; k < 70; k++) {
      const y = this.festa * (3 + (k % 4)) - 13 * ((k * 7) % 40);
      const x = ((k * 0.137) % 1) * w + 24 * Math.sin(this.festa / 14 + k);
      if (y < 0 || y > h) continue;
      g.fillStyle = rgb([OURO, VERDE, AZUL, VERMELHO, BRANCO][k % 5]);
      g.fillRect(x, y, 2 + Math.abs(7 * Math.sin(this.festa / 6 + k)), 7);
    }
  }
  barca() {
    const { tela } = this, { barca_x: x, conves: alto } = this.pose(this.vivo);
    const p = (a, b) => this.ponto(a, b), m = BARCA_LARGURA / 2, baixo = alto - CONVES - 3;
    const casco = [p(x - m, alto), p(x + m, alto), p(x + m - 5, baixo), p(x - m + 5, baixo)];
    tela.poligono([52, 58, 82], casco);
    tela.poligono([206, 74, 66], [p(x - m + 2, alto - 4.5), p(x + m - 2, alto - 4.5), p(x + m - 3, alto - 6.5), p(x - m + 3, alto - 6.5)]);
    tela.linha(ESCURO, [...casco, casco[0]], 1);
    const grosso = Math.max(3, 1.4 * this.escala);
    tela.linha([214, 220, 234], casco.slice(0, 2), grosso);
    for (const lado of [-1, 1]) { // as pontas, onde o toque não vale
      tela.linha(VERMELHO, [p(x + lado * m, alto), p(x + lado * (m - BORDA), alto)], grosso);
      if (Math.floor(this.quadro / 25) % 2) tela.luz(...p(x + lado * m, alto), 16, [255, 70, 60]);
    }
    tela.linha(OURO, [p(x - 6, alto), p(x + 6, alto)], grosso);
    tela.luz(...p(x, alto), 30, [90, 74, 26]);
  }
  particulas() {
    const e = this.escala, { tela } = this;
    for (const p of this.fumaca) {
      tela.bola([225, 228, 235], ...this.ponto(p.x, p.y), Math.max(2, (1 + (30 - p.vida) * 0.09) * e), { alfa: (p.alfa * p.vida) / 30 });
    }
    for (const p of this.explosoes) {
      const cor = p.vida > 35 ? OURO : p.vida > 15 ? [240, 110, 40] : [110, 100, 100], onde = this.ponto(p.x, p.y);
      tela.bola(cor, ...onde, Math.max(2, (e * p.vida) / 14));
      if (p.vida > 25) tela.luz(...onde, 22, [90, 45, 12]);
    }
  }

  /** Desenhado numa folha à parte, para a transparência valer para o foguete inteiro. */
  foguete({ voo, cor, opacidade }) {
    const { tela } = this, f = voo.foguete, e = this.escala, p = this.pose(voo), lado = Math.max(30, 2.8 * ALTURA * e);
    if (this.papel?.lado !== lado || this.papel.k !== tela.k) {
      const [folha, g] = tela.folha(lado, lado);
      this.papel = { folha, g, lado, k: tela.k };
    }
    const { folha, g } = this.papel, c = Math.cos(p.psi), s = Math.sin(p.psi);
    g.clearRect(0, 0, lado, lado);
    const grossura = Math.max(1, 9 / (2 * RAIO * e)); // de longe, o foguete não some
    const q = (x, y) => [lado / 2 + (c * x * grossura - s * y) * e, lado / 2 - (s * x * grossura + c * y) * e];
    const pinta = (tom, pontos, alfa = 1) => tela.poligono(tom, pontos.map(([x, y]) => q(x, y)), alfa, g);
    const r = RAIO, h = ALTURA / 2, METAL = [64, 70, 92];
    if (f.motor > 0 && !voo.fim) {
      const tam = (10 + 16 * f.motor) * entre(0.85, 1.1);
      tela.luz(...this.ponto(...this.noCorpo(p, 0, -h - 6)), 48, misturar(PRETO, [150, 86, 30], opacidade));
      for (const [largo, parte, tom, alfa] of [[1, 1, [255, 120, 40], 0.67], [0.7, 0.72, [255, 185, 60], 0.86], [0.35, 0.42, [255, 245, 210], 1]]) {
        pinta(tom, [[-r * largo, -h], [r * largo, -h], [r * f.gimbal, -h - tam * parte]], alfa);
      }
    }
    for (const k of [-1, 1]) {
      pinta(METAL, [[k * r, -h + 9], [k * 2.5 * r, -h], [k * r, -h + 4]]);
      pinta(METAL, [[k * r, h - 9], [k * 1.9 * r, h - 10], [k * r, h - 11.5]]);
    }
    const corpo = [[-r, -h + 1.5], [-r, h - 6], [0, h], [r, h - 6], [r, -h + 1.5]];
    pinta([246, 248, 252], corpo);
    pinta([188, 197, 218], [[0.35 * r, -h + 1.5], [0.35 * r, h - 5], [r, h - 6], [r, -h + 1.5]]);
    for (const [a, b] of [[h - 13.5, h - 11.5], [-2, 1.5], [-h + 1.5, -h + 5]]) {
      pinta(misturar(cor, ESCURO, 0.25), [[-r, a], [-r, b], [r, b], [r, a]]);
    }
    pinta(misturar(cor, ESCURO, 0.1), [[-r, h - 6], [0, h], [r, h - 6]]);
    tela.linha(ESCURO, [...corpo, corpo[0]].map(([x, y]) => q(x, y)), 1, 1, g);
    pinta([80, 84, 98], [[-1.2, -h + 1.5], [1.2, -h + 1.5], [1.6, -h], [-1.6, -h]]);
    const [x, y] = this.ponto(...this.noCorpo(p, 0, 0));
    tela.g.globalAlpha = opacidade;
    tela.g.drawImage(folha, x - lado / 2, y - lado / 2, folha.width / tela.k, folha.height / tela.k);
    tela.g.globalAlpha = 1;
  }

  /** P1 e IA em cima de cada foguete; quem sai do quadro ganha uma seta com a distância. */
  marcadores(foguetes) {
    const { tela } = this, { w, h } = tela, e = this.escala;
    const pontas = foguetes.map(({ voo }) => {
      const p = this.pose(voo), a = this.noCorpo(p, 0, ALTURA / 2), b = this.noCorpo(p, 0, -ALTURA / 2);
      return this.ponto(...(a[1] > b[1] ? a : b));
    });
    let lados = [0, 0];
    if (pontas.length === 2 && Math.abs(pontas[0][0] - pontas[1][0]) < 56 && Math.abs(pontas[0][1] - pontas[1][1]) < 40) {
      lados = pontas[0][0] <= pontas[1][0] ? [-28, 28] : [28, -28];
    }
    foguetes.forEach(({ nome, cor }, k) => {
      if (!nome) return;
      let [x, y] = pontas[k];
      const fora = Math.max(-x, x - w, -y - ALTURA * e, 0) / e;
      if (fora) {
        const bx = Math.min(Math.max(x, 70), w - 70), by = Math.min(Math.max(y, 110), h - 60);
        const a = Math.atan2(y - by, x - bx);
        tela.poligono(cor, [[46, 0], [30, 0.4], [30, -0.4]].map(([r, d]) => [bx + r * Math.cos(a + d), by + r * Math.sin(a + d)]));
        tela.escrever(`${nome} ${numero(fora, 0)} m`, 24, cor, bx, by, { placa: true });
        return;
      }
      y = Math.max(y, 40);
      const lado = lados[k];
      tela.escrever(nome, 26, cor, x + lado, y - 37, { placa: true });
      tela.poligono(cor, [[x + lado - 6, y - 18], [x + lado + 6, y - 18], [x, y - 5]]);
    });
  }
}

/** O guia do jogador: a luz fica verde quando a medida já serve para tocar a barca. */
export function painel(tela, voo) {
  const f = voo.foguete, graus = (f.psi * 180) / Math.PI, cheio = f.combustivel / 180, direita = 14 + 252 - 16;
  tela.caixa([14, 14, 252, 212]);
  const vx = f.vx, vy = f.vy - (voo.cacando ? 0 : voo.conves_vy);
  let nome = "POUSE NA BARCA", linhas;
  if (voo.cacando) {
    const [ax, ay] = voo.alvos[voo.acertos];
    nome = "ACERTE O ALVO";
    linhas = [["Até o alvo", `${numero(Math.hypot(f.x - ax, f.y - ay), 0)} m`], ["Altura no mar", `${numero(Math.max(f.base_y, 0), 0)} m`]];
  } else {
    const desvio = f.x - voo.barca_x;
    linhas = [["Até o centro", `${numero(desvio, 0)} m`, Math.abs(desvio) < 15], ["Altura", `${numero(Math.max(f.base_y - voo.conves, 0), 0)} m`]];
  }
  linhas.push(
    ["Vertical", `${numero(vy)} m/s`, Math.abs(vy) < voo.toque.vy],
    ["De lado", `${numero(vx)} m/s`, Math.hypot(vx, vy) < voo.toque.v],
    ["Inclinação", `${numero(graus)}°`, Math.abs(graus) < voo.toque.inclinacao],
  );
  tela.escrever(nome, 26, OURO, 30, 36, { lado: "left" });
  linhas.forEach(([texto, valor, serve], k) => {
    const y = 64 + 25 * k, cor = serve === undefined || voo.cacando ? BRANCO : serve ? VERDE : VERMELHO;
    tela.bola(cor, 36, y, 5);
    tela.escrever(texto, 22, CINZA, 50, y, { lado: "left" });
    tela.escrever(valor, 25, cor, direita, y, { lado: "right" });
  });
  const cor = cheio > 25 ? VERDE : cheio > 8 ? OURO : VERMELHO;
  tela.escrever("Combustível", 22, CINZA, 30, 192, { lado: "left" });
  tela.escrever(`${cheio.toFixed(0)}%`, 22, cor, direita, 192, { lado: "right" });
  tela.barra(30, 205, 220, 11, cheio / 100, cor);
}
