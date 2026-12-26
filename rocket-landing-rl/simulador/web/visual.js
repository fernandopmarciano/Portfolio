// As peças do visual, desenhadas num canvas: cores, letras, caixas, teclas e cenários.
import { resto, sorteador } from "./nucleo.js";

export const BRANCO = [245, 247, 255], CINZA = [176, 186, 212], AZUL = [96, 190, 255];
export const VERDE = [110, 235, 140], VERMELHO = [255, 104, 104], OURO = [255, 210, 74];
export const ESCURO = [13, 16, 40], BORDA_CAIXA = [92, 106, 160], PRETO = [0, 0, 0];
const AZUL_FUNDO = [30, 60, 140];
export const CORES = { "Fácil": VERDE, "Médio": AZUL, "Difícil": OURO, "Extremo": VERMELHO };
export const HORIZONTE = 0.83;
// Céu em cima, no meio e no horizonte; mar; montanhas; astro; altura do astro
const CENARIOS = {
  "Fácil": [[26, 96, 184], [84, 164, 226], [206, 234, 246], [24, 104, 158], [98, 146, 186], [255, 246, 206], 0.2],
  "Médio": [[42, 60, 140], [146, 122, 178], [255, 196, 138], [40, 82, 136], [102, 90, 140], [255, 226, 160], 0.62],
  "Difícil": [[30, 20, 72], [138, 46, 106], [255, 128, 84], [44, 40, 98], [68, 36, 86], [255, 178, 104], 0.66],
  "Extremo": [[6, 9, 28], [22, 28, 66], [66, 78, 128], [14, 28, 62], [22, 27, 58], [226, 232, 250], 0.2],
};

export const rgb = (c, alfa = 1) => `rgb(${c[0]} ${c[1]} ${c[2]} / ${alfa})`;
export const misturar = (a, b, t) => a.map((p, k) => Math.round(p + (b[k] - p) * t));
export const numero = (v, casas = 1) => v.toFixed(casas).replace(".", ",").replace("-", "−");
const fonte = (tamanho) => `700 ${tamanho * 0.74}px "Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif`;

/** A tela: um canvas com medidas próprias, iguais em qualquer aparelho. */
export class Tela {
  constructor(canvas) {
    this.canvas = canvas;
    this.g = canvas.getContext("2d", { alpha: false });
    this.ajustar();
  }
  ajustar() {
    const { innerWidth: iw, innerHeight: ih } = window, forma = iw / Math.max(ih, 1);
    this.w = Math.round(Math.min(Math.max(720 * forma, 1180), 1700));
    this.h = Math.round(this.w / forma);
    const k = Math.min(window.devicePixelRatio || 1, 2);
    this.canvas.width = Math.round(iw * k);
    this.canvas.height = Math.round(ih * k);
    this.k = this.canvas.width / this.w;
    this.fundos = new Map();
    this.nuvens = new Map();
  }
  /** Um ponto da janela, em medidas da tela. */
  onde(e) {
    return [(e.clientX * this.w) / window.innerWidth, (e.clientY * this.h) / window.innerHeight];
  }
  limpar() {
    this.g.setTransform(this.k, 0, 0, this.k, 0, 0);
  }
  folha(w, h) {
    const c = document.createElement("canvas");
    c.width = Math.ceil(w * this.k);
    c.height = Math.ceil(h * this.k);
    const g = c.getContext("2d");
    g.scale(this.k, this.k);
    return [c, g];
  }

  poligono(cor, pontos, alfa = 1, g = this.g) {
    g.beginPath();
    for (const [x, y] of pontos) g.lineTo(x, y);
    g.closePath();
    g.fillStyle = rgb(cor, alfa);
    g.fill();
  }
  linha(cor, pontos, grosso, alfa = 1, g = this.g) {
    g.beginPath();
    for (const [x, y] of pontos) g.lineTo(x, y);
    g.strokeStyle = rgb(cor, alfa);
    g.lineWidth = grosso;
    g.stroke();
  }
  bola(cor, x, y, r, { alfa = 1, grosso = 0, g = this.g } = {}) {
    g.beginPath();
    g.arc(x, y, r, 0, 2 * Math.PI);
    if (grosso) {
      g.strokeStyle = rgb(cor, alfa);
      g.lineWidth = grosso;
      g.stroke();
    } else {
      g.fillStyle = rgb(cor, alfa);
      g.fill();
    }
  }
  bloco(cor, x, y, w, h, raio, alfa = 1) {
    this.g.beginPath();
    this.g.roundRect(x, y, w, h, Math.max(0, Math.min(raio, w / 2, h / 2)));
    this.g.fillStyle = rgb(cor, alfa);
    this.g.fill();
  }

  largura(texto, tamanho) {
    this.g.font = fonte(tamanho);
    return this.g.measureText(texto).width;
  }
  /** Escreve com sombra. `lado`: "center", "left" ou "right"; y é o meio da linha. */
  escrever(texto, tamanho, cor, x, y, { lado = "center", placa = false } = {}) {
    const { g } = this;
    if (placa) {
      const w = this.largura(texto, tamanho) + 28, h = tamanho * 0.74 + 20;
      this.caixa([x - w / 2, y - h / 2, w, h]);
    }
    g.font = fonte(tamanho);
    g.textAlign = lado;
    g.textBaseline = "alphabetic";
    y += tamanho * 0.265;
    g.fillStyle = rgb(PRETO, 0.5);
    g.fillText(texto, x, y + Math.max(1, tamanho / 24));
    g.fillStyle = rgb(cor);
    g.fillText(texto, x, y);
  }
  titulo(texto, tamanho, x, y, cor = BRANCO) {
    const { g } = this, base = y + tamanho * 0.265, grosso = Math.max(5, tamanho / 9);
    g.font = fonte(tamanho).replace("700", "900");
    g.textAlign = "center";
    g.textBaseline = "alphabetic";
    g.lineJoin = "round";
    g.strokeStyle = rgb(ESCURO);
    g.lineWidth = grosso;
    g.strokeText(texto, x, base + grosso / 3);
    g.strokeText(texto, x, base);
    const tinta = g.createLinearGradient(0, y - 1, 0, y + 1);
    tinta.addColorStop(0, rgb(cor));
    tinta.addColorStop(1, rgb(cor === OURO ? misturar(cor, [255, 120, 60], 0.35) : misturar(cor, AZUL_FUNDO, 0.22)));
    g.fillStyle = tinta;
    g.fillText(texto, x, base);
  }
  caixa([x, y, w, h], { fundo = ESCURO, borda = BORDA_CAIXA, alfa = 0.8, raio = 11, grosso = 2 } = {}) {
    this.bloco(fundo, x, y, w, h, raio, alfa);
    this.bloco(misturar(fundo, BRANCO, 0.13), x + 4, y + 3, w - 8, Math.min(h / 3, 15), raio - 3, alfa);
    this.g.beginPath();
    this.g.roundRect(x + grosso / 2, y + grosso / 2, w - grosso, h - grosso, raio);
    this.g.strokeStyle = rgb(borda);
    this.g.lineWidth = grosso;
    this.g.stroke();
  }
  /** Uma linha de ajuda: [tecla, o que faz, ação]. Com ação, a tecla também é um botão. */
  teclas(itens, x, y, botoes, tamanho = 24) {
    const larguras = itens.map(([t, s]) => [Math.max(this.largura(t, tamanho) + 16, 30), this.largura(s, tamanho)]);
    const total = larguras.reduce((soma, [a, b]) => soma + a + b + 34, -26);
    x -= total / 2;
    this.caixa([x - 14, y - 22, total + 28, 44]);
    itens.forEach(([tecla, texto, acao], k) => {
      const [a, b] = larguras[k];
      this.bloco([150, 158, 184], x, y - 12, a, 28, 6);
      this.bloco(BRANCO, x, y - 15, a, 27, 6);
      this.g.font = fonte(tamanho);
      this.g.textAlign = "center";
      this.g.fillStyle = rgb(ESCURO);
      this.g.fillText(tecla, x + a / 2, y - 1.5 + tamanho * 0.265);
      this.escrever(texto, tamanho, BRANCO, x + a + 8, y, { lado: "left" });
      if (acao) botoes.push({ area: [x - 8, y - 26, a + b + 24, 52], acao });
      x += a + b + 34;
    });
  }
  barra(x, y, w, h, cheio, cor) {
    this.bloco([38, 44, 82], x, y, w, h, h / 2);
    const dentro = w * Math.min(Math.max(cheio, 0), 1);
    if (dentro > 2) {
      this.bloco(cor, x, y, dentro, h, h / 2);
      this.bloco(misturar(cor, BRANCO, 0.5), x + 3, y + 2, Math.max(dentro - 6, 1), h / 4, 2);
    }
  }
  /** Luz redonda que some para as bordas, somada ao que já está na tela. */
  luz(x, y, raio, cor, g = this.g) {
    const brilho = g.createRadialGradient(x, y, 0, x, y, raio);
    for (let t = 0; t <= 1; t += 0.125) brilho.addColorStop(t, rgb(cor, (1 - t) ** 2));
    g.globalCompositeOperation = "lighter";
    g.fillStyle = brilho;
    g.fillRect(x - raio, y - raio, 2 * raio, 2 * raio);
    g.globalCompositeOperation = "source-over";
  }

  /** Céu, astro e montanhas: a parte do cenário que não se mexe. */
  fundo(nivel) {
    if (!this.fundos.has(nivel)) this.fundos.set(nivel, this.pintarFundo(nivel));
    this.g.drawImage(this.fundos.get(nivel), 0, 0, this.w, this.h);
  }
  pintarFundo(nivel) {
    const { w, h } = this, [alto, meio, baixo, , montanha, astro, onde] = CENARIOS[nivel];
    const y0 = HORIZONTE * h, [folha, g] = this.folha(w, h), r = sorteador(nivel.length * 97, 5);
    const ceu = g.createLinearGradient(0, 0, 0, y0);
    [[0, alto], [0.6, meio], [1, baixo]].forEach(([t, cor]) => ceu.addColorStop(t, rgb(cor)));
    g.fillStyle = ceu;
    g.fillRect(0, 0, w, h);
    if (nivel === "Difícil" || nivel === "Extremo") {
      for (let k = 0; k < 150; k++) {
        this.bola(BRANCO, r.um() * w, r.um() ** 1.5 * 0.6 * h, r.um() < 0.75 ? 0.9 : 1.6, { alfa: r.entre(0.25, 0.9), g });
      }
    }
    const raio = Math.min(h, 800) / 15, x = 0.77 * w, y = onde * h;
    this.luz(x, y, 6 * raio, misturar(PRETO, astro, 0.5), g);
    this.bola(astro, x, y, raio, { g });
    if (nivel === "Extremo") {
      for (const [dx, dy, t] of [[-0.35, -0.2, 0.2], [0.3, 0.25, 0.26], [0.1, -0.45, 0.13]]) {
        this.bola(misturar(astro, meio, 0.25), x + dx * raio, y + dy * raio, t * raio, { g });
      }
    }
    [[0.15, 0.55], [0.08, 0.9]].forEach(([altura, perto], camada) => {
      const pontos = [[0, y0]];
      for (let px = -40; px < w + 120; px += r.entre(50, 130) / (camada + 1)) {
        pontos.push([px, y0 - h * altura * r.entre(0.25, 1)]);
      }
      this.poligono(misturar(baixo, montanha, perto), [...pontos, [w + 120, y0]], 1, g);
    });
    return folha;
  }
  nuvem(largura, cor, molde) {
    const chave = `${molde} ${cor}`;
    if (!this.nuvens.has(chave)) {
      const [folha, g] = this.folha(largura, largura / 2), r = sorteador(molde + 3, 9), chao = largura * 0.42;
      const bolas = Array.from({ length: 6 }, (_, k) => {
        const raio = largura * (0.055 + 0.11 * Math.sin((Math.PI * (k + 0.8)) / 6.6) * r.entre(0.75, 1.1));
        return [largura * (0.14 + (0.72 * k) / 5), chao - 0.75 * raio, raio];
      });
      g.beginPath();
      g.rect(0, 0, largura, chao);
      g.clip();
      for (const [desce, tom] of [[0, misturar(cor, ESCURO, 0.13)], [-largura / 40, cor]]) {
        for (const [x, y, raio] of bolas) this.bola(tom, x, y + desce, raio, { g });
        g.beginPath();
        g.roundRect(largura / 14, chao - largura / 11 + desce / 2, (largura * 6) / 7, largura / 11, largura / 22);
        g.fill();
      }
      this.nuvens.set(chave, folha);
    }
    return this.nuvens.get(chave);
  }
  ceuComNuvens(nivel, andou) {
    this.fundo(nivel);
    const { w, h, g } = this;
    const cor = nivel === "Extremo" ? [44, 50, 88] : misturar(CENARIOS[nivel][1], CENARIOS[nivel][2], 0.75);
    g.globalAlpha = 0.65;
    for (let k = 0; k < 6; k++) {
      const largura = w * (0.13 + 0.035 * (k % 3));
      const x = resto(k * 0.231 * w + andou * (0.5 + 0.25 * (k % 3)), w + largura) - largura;
      g.drawImage(this.nuvem(largura, cor, k), x, h * (0.07 + 0.085 * ((k * 5) % 6)), largura, largura / 2);
    }
    g.globalAlpha = 1;
  }
  mar(nivel, quadro) {
    const { w, h, g } = this, y0 = HORIZONTE * h, [, , longe, cor, , astro] = CENARIOS[nivel];
    g.fillStyle = rgb(misturar(cor, longe, 0.3));
    g.fillRect(0, y0, w, h - y0);
    for (let k = 0; k < 5; k++) {
      const y = y0 + (h - y0) * (0.1 + 0.19 * k), tom = misturar(cor, ESCURO, 0.16 * k);
      const alto = 1.6 * (2 + 1.1 * k), comprido = 30 + 13 * k, anda = (quadro / (30 - 3 * k)) * (-1) ** k;
      const onda = [];
      for (let x = 0; x < w + 8; x += 8) {
        onda.push([x, y - alto * (1 - Math.abs(Math.sin(x / comprido + anda + 1.7 * k)))]);
      }
      this.poligono(tom, [...onda, [w + 8, h], [0, h]]);
      this.linha(misturar(tom, BRANCO, 0.28), onda, 1.6);
    }
    for (let k = 0; k < 13; k++) {
      const y = y0 + 4 + (k * (h - y0)) / 14, x = 0.77 * w + 9 * Math.sin(quadro / 21 + k);
      const meia = (12 + 3 * k) * (0.6 + 0.4 * Math.sin(quadro / 13 + 2.4 * k));
      this.linha(misturar(cor, astro, 0.62 - 0.03 * k), [[x - meia, y], [x + meia, y]], 2);
    }
  }
}
