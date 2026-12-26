// A física, as regras, a IA e o jogador: a mesma conta de foguete/*.py, sem nada de tela.
// testes/test_web.py compara as duas versões passo a passo.

export const DT = 0.02;
const MASSA_SECA = 2000, COMBUSTIVEL_MAX = 18000;
export const ALTURA = 42.6, RAIO = 3.7 / 2;
const AREA = 10.75, EMPUXO_MAR = 3 * 98100, EMPUXO_VACUO = 3 * 113900;
const ISP_MAR = 282, ISP_VACUO = 311, MOTOR_MIN = 0.4;
const rad = (g) => (g * Math.PI) / 180;
const GIMBAL_MAX = rad(7), GIMBAL_TAXA = rad(100), GIMBAL_ATRASO = 0.05;
const TORQUE_RCS = 5e6, JATO_LATERAL = 5e4, JATO_LATERAL_TETO = 100;
const CD_CORPO = 0.4, CD_BASE = 0.2, CL_ALFA = 2, CENTRO_PRESSAO = 5;
const SOLO_ALTURA = 50, SOLO_GANHO = 1.03;
const SENSORES = [
  [0, 0.5, false], [-1, 0.2, false], [1, 0.2, false], [-1, -0.1, false], [1, -0.1, false],
  [-2.5, -0.5, true], [2.5, -0.5, true], [0, -0.5, true],
];
export const BARCA_LARGURA = 50, CONVES = 8, BORDA = 5, ALVO_RAIO = 8;
const CENTRO = 20;

export const limitar = (v, a, b) => Math.min(Math.max(v, a), b);
export const resto = (a, b) => ((a % b) + b) % b;
const gravidade = (y) => 9.80665 * (6371000 / (6371000 + y)) ** 2;

/** Sorteio com semente: a mesma semente dá o mesmo voo para o jogador e para a IA. */
export function sorteador(semente, fluxo = 0) {
  let a = (Math.imul(semente ^ (fluxo * 0x9e3779b9), 0x85ebca6b) ^ (semente >>> 13)) >>> 0;
  const um = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return {
    um,
    entre: (a_, b_) => a_ + (b_ - a_) * um(),
    normal: () => Math.sqrt(-2 * Math.log(1 - um())) * Math.cos(2 * Math.PI * um()),
  };
}

function alturaSegura(vy, psi, wz) {
  const inclinado = Math.abs(Math.atan2(Math.sin(psi), Math.cos(psi)));
  const contra = Math.max(Math.sin(psi) > 0 ? wz : -wz, 0);
  const t = inclinado / 0.7 + contra + 0.25, queda = Math.max(-vy, 0), v = queda + 9.81 * t;
  return 35 + queda * t + 0.5 * 9.81 * t * t + (v * v) / 20;
}

/** A largada de um voo: as mesmas faixas do jogo em Python, já espalhadas pelo mapa. */
export function largar(d, semente) {
  const r = sorteador(semente), u = (f) => r.entre(f[0], f[1]), sinal = () => (r.um() < 0.5 ? -1 : 1);
  const s = {
    barca_x: u(d.barca), barca_vx: sinal() * u(d.deriva),
    combustivel: u(d.tanque) * COMBUSTIVEL_MAX, vento: sinal() * u(d.vento), rajada: u(d.rajada),
  };
  if (d.tipo === "missao") {
    s.alvos = Array.from({ length: d.alvos }, () => [u([-150, 150]), u([100, 350])]);
    s.barca_x = r.entre(-150, 150);
    s.barca_vx = -Math.sign(s.barca_x) * Math.abs(s.barca_vx);
  } else {
    Object.assign(s, { vx: u(d.vx), vy: u(d.vy), psi: u(d.psi), wz: u(d.wz) });
    if (d.tipo === "alvo") s.alvos = [[s.barca_x + u([-150, 150]), u([100, 350])]];
  }
  const volta = 2 * Math.PI;
  if (d.onda[1]) s.onda = [u(d.onda), volta / u(d.onda_periodo), u([0, volta])];
  if (d.orbita[1]) s.orbita = [u(d.orbita), (sinal() * volta) / u(d.orbita_periodo), u([0, volta])];
  if (d.apagao[1]) {
    const cada = u(d.apagao_periodo);
    s.apagao = [u(d.apagao), cada, u([0, cada])];
  }
  if (d.tipo !== "missao") {
    const longe = (s.orbita ? s.orbita[0] : 0) + 80;
    let lado;
    do {
      lado = sinal();
      s.x = lado * u(d.solta_x);
      s.y = u(d.solta_y);
    } while (s.alvos && Math.hypot(s.x - s.alvos[0][0], s.y - s.alvos[0][1]) <= longe);
    if (d.para_a_barca) s.vx = -lado * Math.abs(s.vx);
    if (d.segura) s.y = Math.max(s.y, alturaSegura(s.vy, s.psi, s.wz));
  }
  return s;
}

class Vento {
  constructor(media, rajada, ruido) {
    Object.assign(this, { media, rajada, ruido, gx: 0, gy: 0 });
  }
  soprar(y) {
    const perfil = limitar(Math.log(Math.max(y, 0.1) / 0.1) / Math.log(100), 0, 3);
    const queda = Math.exp(-DT / 5), forca = this.rajada * Math.sqrt(1 - queda ** 2);
    this.gx = queda * this.gx + forca * this.ruido();
    this.gy = queda * this.gy + forca * this.ruido();
    return [this.media * perfil + this.gx, 0.3 * this.gy];
  }
}

class Foguete {
  constructor(largada) {
    Object.assign(this, { x: 0, y: 200, vx: 0, vy: 0, psi: 0, wz: 0, gimbal: 0, motor: 0, reforco: 1 }, largada);
  }
  get massa() { return MASSA_SECA + this.combustivel; }
  get peso() { return this.massa * gravidade(this.y); }
  get cg() { return -5 + 3 * (1 - this.combustivel / COMBUSTIVEL_MAX); }
  get base_y() { return this.y + Math.cos(this.psi) * (this.cg - ALTURA / 2); }
  ponto(bx, by) {
    const c = Math.cos(this.psi), s = Math.sin(this.psi);
    by += this.cg;
    return [this.x + c * bx - s * by, this.y + s * bx + c * by];
  }
  passo(acelerador, giro, vento) {
    const c = Math.cos(this.psi), s = Math.sin(this.psi);
    const pedido = 0.5 * limitar(acelerador, -1, 1) + 0.5;
    this.motor = pedido < MOTOR_MIN ? 0 : Math.min(pedido, 1);
    giro = limitar(giro, -1, 1);
    const max = GIMBAL_TAXA * DT;
    const alvo = limitar(this.gimbal + limitar(giro * GIMBAL_MAX - this.gimbal, -max, max), -GIMBAL_MAX, GIMBAL_MAX);
    this.gimbal += (1 - Math.exp(-DT / GIMBAL_ATRASO)) * (alvo - this.gimbal);

    let lado = 0, eixo = 0, consumo = 0;
    if (this.combustivel > 0) {
      const ar = limitar(this.y / 70000, 0, 1);
      let empuxo = this.reforco * this.motor * (EMPUXO_MAR + (EMPUXO_VACUO - EMPUXO_MAR) * ar);
      if (this.y < SOLO_ALTURA) empuxo *= 1 + (SOLO_GANHO - 1) * (1 - this.y / SOLO_ALTURA);
      lado = empuxo * Math.sin(this.gimbal);
      eixo = empuxo * Math.cos(this.gimbal);
      consumo = empuxo / ((ISP_MAR + (ISP_VACUO - ISP_MAR) * ar) * 9.80665);
    }

    const ux = this.vx - vento[0], uy = this.vy - vento[1], v = Math.hypot(ux, uy);
    let arX = 0, arY = 0;
    if (v > 0.1) {
      const alfa = Math.atan2(Math.abs(c * ux + s * uy), Math.abs(-s * ux + c * uy));
      const q = 0.5 * 1.225 * Math.exp(-Math.max(this.y, 0) / 8500) * v * v * AREA;
      const arrasto = q * (CD_CORPO + CD_BASE * Math.sin(alfa) ** 2);
      arX = (-arrasto * ux) / v;
      arY = (-arrasto * uy) / v;
      const aoLongo = (-s * ux + c * uy) / v;
      const nx = -s - (aoLongo * ux) / v, ny = c - (aoLongo * uy) / v, norma = Math.hypot(nx, ny);
      if (alfa > 0.001 && norma > 1e-6) {
        const sustentacao = q * CL_ALFA * Math.sin(alfa) * Math.cos(alfa);
        arX += (sustentacao * nx) / norma;
        arY += (sustentacao * ny) / norma;
      }
    }
    let fx = c * lado - s * eixo + arX;
    const fy = s * lado + c * eixo + arY - this.peso;
    if (this.y < JATO_LATERAL_TETO) fx += giro * JATO_LATERAL * (1 - this.y / JATO_LATERAL_TETO);
    const torque = lado * (ALTURA / 2 + this.cg) - (c * arX + s * arY) * (CENTRO_PRESSAO + this.cg)
      + giro * TORQUE_RCS - 50 * this.wz;

    this.combustivel = Math.max(0, this.combustivel - consumo * DT);
    const inercia = this.massa * (0.08 * ALTURA ** 2 + this.cg ** 2);
    const ax = fx / this.massa, ay = fy / this.massa, aw = torque / inercia;
    this.x += DT * (this.vx + 0.5 * DT * ax);
    this.y += DT * (this.vy + 0.5 * DT * ay);
    this.psi += DT * (this.wz + 0.5 * DT * aw);
    this.psi = resto(this.psi + Math.PI, 2 * Math.PI) - Math.PI;
    this.vx += DT * ax;
    this.vy += DT * ay;
    this.wz += DT * aw;
  }
}

const TOQUE_IA = { vy: 5, v: 8, inclinacao: 10, rotacao: 15 };
const TOQUE_JOGADOR = { vy: 12, v: 15, inclinacao: 15, rotacao: 30 };
const SUCESSO = ["pousou", "missao", "alvo"];

function vaivem(t, [tamanho, ritmo, fase]) {
  const a = fase + ritmo * t;
  return [tamanho * Math.sin(a), tamanho * ritmo * Math.cos(a)];
}

export class Voo {
  /** `largada` vem de largar(); `ruido` dá os números do vento, um por chamada. */
  constructor(desafio, largada, ruido, { tempoMax = null, jogador = false } = {}) {
    const s = largada;
    this.desafio = desafio;
    this.missao = desafio.tipo === "missao";
    const extra = desafio.tipo === "alvo";
    this.pousaDepois = this.missao || extra;
    this.tempoMax = tempoMax ?? desafio.tempo + (extra ? 30 : 0);
    this.barca_x = s.barca_x;
    this.barca_vx = s.barca_vx;
    this.conves = CONVES;
    this.conves_vy = 0;
    this.alvos = s.alvos ?? [];
    this.acertos = 0;
    this.alvoV = [0, 0];
    this.onda = s.onda;
    this.orbita = s.orbita;
    this.apagao = s.apagao;
    this.centro = this.orbita ? this.alvos[0] : null;
    this.foguete = new Foguete(this.missao
      ? { x: s.barca_x, y: CONVES + 31.3, vy: 5, combustivel: s.combustivel }
      : { x: s.x, y: s.y, vx: s.vx, vy: s.vy, psi: s.psi, wz: s.wz, combustivel: s.combustivel });
    this.toque = jogador ? TOQUE_JOGADOR : TOQUE_IA;
    this.vento = new Vento(s.vento, s.rajada, ruido);
    this.sopro = this.vento.soprar(this.foguete.y);
    this.passos = 0;
    this.fim = null;
    this.mover();
    this.guardar();
  }
  static sortear(desafio, semente, opcoes) {
    return new Voo(desafio, largar(desafio, semente), sorteador(semente, 1).normal, opcoes);
  }
  get segundos() { return this.passos * DT; }
  get venceu() { return SUCESSO.includes(this.fim); }
  get cacando() { return this.acertos < this.alvos.length; }
  get semMotor() {
    if (!this.apagao) return false;
    const [dura, cada, primeiro] = this.apagao, t = this.segundos;
    return t >= primeiro && (t - primeiro) % cada < dura;
  }
  get decolando() { return this.missao && this.passos <= 100; }
  /** Onde tudo estava no passo anterior: a tela usa para desenhar o movimento liso. */
  guardar() {
    const f = this.foguete;
    this.antes = { x: f.x, y: f.y, psi: f.psi, barca_x: this.barca_x, conves: this.conves };
  }
  mover() {
    const t = this.segundos;
    if (this.onda) {
      const [sobe, vy] = vaivem(t, this.onda);
      this.conves = CONVES + sobe;
      this.conves_vy = vy;
    }
    if (this.orbita) {
      const [tamanho, ritmo, fase] = this.orbita;
      const [x, vx] = vaivem(t, [tamanho, ritmo, fase + 0.5 * Math.PI]);
      const [y, vy] = vaivem(t, this.orbita);
      this.alvos = [[this.centro[0] + x, this.centro[1] + y]];
      this.alvoV = [vx, vy];
    }
  }
  passo([acelerador, giro]) {
    if (this.fim) return;
    this.guardar();
    this.sopro = this.vento.soprar(this.foguete.y);
    this.foguete.passo(this.semMotor ? -1 : acelerador, giro, this.sopro);
    this.passos += 1;
    this.barca_x += this.barca_vx * DT;
    this.mover();
    this.fim = this.regras();
    if (this.pousaDepois && this.fim === "alvo") {
      this.acertos += 1;
      this.fim = null;
    } else if (this.pousaDepois && this.fim === "pousou") this.fim = "missao";
  }
  regras() {
    const f = this.foguete;
    if (this.segundos >= this.tempoMax - 1e-9) return "tempo";
    const sensores = SENSORES.map(([fx, fy, apoio]) => [...f.ponto(fx * RAIO, fy * ALTURA), apoio]);
    if (this.cacando) {
      const [ax, ay] = this.alvos[this.acertos];
      if (sensores.some(([x, y]) => Math.hypot(x - ax, y - ay) <= ALVO_RAIO)) return "alvo";
    }
    let corpo = false;
    for (const [x, y, apoio] of sensores) {
      const naBarca = Math.abs(x - this.barca_x) < BARCA_LARGURA / 2;
      if (y > (naBarca ? this.conves : 0)) continue;
      const vy = f.vy - this.conves_vy;
      if (!apoio) corpo = true;
      else if (!naBarca) return "agua";
      else if (BARCA_LARGURA / 2 - Math.abs(x - this.barca_x) < BORDA) return "borda";
      else if (this.cacando) {
        if (!this.decolando) return "cedo";
      } else if (Math.abs(vy) >= this.toque.vy || Math.hypot(f.vx, vy) >= this.toque.v) return "forte";
      else if (Math.abs(f.psi) >= rad(this.toque.inclinacao)) return "inclinado";
      else if (Math.abs(f.wz) >= rad(this.toque.rotacao)) return "girando";
      else return Math.abs(f.x - this.barca_x) < CENTRO ? "pousou" : "longe";
    }
    if (corpo) return "corpo";
    if (Math.abs(f.x) > 500 || f.y > 5000) return "fora";
    if (f.combustivel <= 0 && f.y > 50) return "seco";
    return null;
  }
  /** As 20 variáveis que a rede lê. */
  observar() {
    const f = this.foguete, base = f.base_y;
    let v, dx, dh, depoisX = 0, depoisY = 0, temDepois = 0;
    if (this.cacando) {
      const alvo = this.alvos[this.acertos];
      v = this.alvoV;
      dx = f.x - alvo[0];
      dh = f.y - alvo[1];
      if (this.missao) {
        const seguinte = this.alvos[this.acertos + 1] ?? [this.barca_x, this.conves];
        depoisX = seguinte[0] - alvo[0];
        depoisY = seguinte[1] - alvo[1];
        temDepois = 1;
      }
    } else {
      v = [this.barca_vx, this.conves_vy];
      dx = f.x - this.barca_x;
      dh = base - this.conves;
    }
    const vx = f.vx - v[0], vy = f.vy - v[1], perto = Math.sqrt(dx * dx + dh * dh) + 1e-6;
    return Float32Array.of(
      Math.asinh(dx / 10) / 4, Math.asinh(dh / 10) / 4, Math.asinh(base / 10) / 4,
      limitar(dx / 20, -1, 1), limitar(dh / 30, -1, 1),
      limitar(vx / 40, -2, 2), limitar(vy / 40, -3, 3), limitar(vx / 6, -1, 1), limitar(vy / 6, -1, 1),
      Math.sin(f.psi), Math.cos(f.psi), limitar(f.wz, -2, 2),
      limitar(4 * (f.peso / EMPUXO_MAR - 0.5), -2, 2), 2 * f.motor - 1, this.cacando ? -1 : 1,
      limitar(-(dx * vx + dh * vy) / perto / 40, -2, 2), 0,
      Math.asinh(depoisX / 10) / 4, Math.asinh(depoisY / 10) / 4, temDepois,
    );
  }
}

const GANHO_GIRO = 4, TAXA_MAX = rad(40);

function camadasDe(rede) {
  const pesos = Float64Array.from(rede.pesos), saida = [];
  let i = 0;
  for (let k = 0; k + 1 < rede.camadas.length; k++) {
    const n = rede.camadas[k], m = rede.camadas[k + 1];
    saida.push({ n, m, w: pesos.subarray(i, i + n * m), b: pesos.subarray(i + n * m, i + n * m + m) });
    i += n * m + m;
  }
  if (i !== pesos.length) throw new Error("a rede não tem o tamanho esperado");
  return saida;
}

/** Rede 20 → 128 → 128 → 10. Decide 10 vezes por segundo. */
export class IA {
  static MOTOR = [-1, 0, 0.25, 0.5, 1];
  static GIRO = [0, TAXA_MAX, -TAXA_MAX, rad(12), -rad(12)];
  constructor(desafio, redes) {
    for (const r of redes) r.prontas ??= camadasDe(r);
    const [principal, ...outras] = redes;
    const dona = outras.find((r) => desafio.chave in r.medidas) ?? principal;
    this.antes = dona.prontas;
    this.depois = desafio.tipo === "alvo" ? principal.prontas : this.antes;
    this.medida = dona.medidas[desafio.chave];
    this.recomecar();
  }
  recomecar() { this.faltam = 0; }
  decidir(x, camadas) {
    camadas.forEach(({ n, m, w, b }, k) => {
      const y = Float64Array.from(b);
      for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) y[j] += x[i] * w[i * m + j];
      x = k < camadas.length - 1 ? y.map(Math.tanh) : y;
    });
    const maior = (a) => a.indexOf(Math.max(...a));
    return [maior(x.subarray(0, 5)), maior(x.subarray(5))];
  }
  comandar(voo) {
    if (this.faltam === 0) {
      this.decisao = this.decidir(voo.observar(), voo.cacando ? this.antes : this.depois);
      this.faltam = 5;
    }
    this.faltam -= 1;
    return [IA.MOTOR[this.decisao[0]], GANHO_GIRO * (IA.GIRO[this.decisao[1]] - voo.foguete.wz)];
  }
}

/** Segurar acelera com 3 vezes o peso; soltar apaga o motor. Não há freio. */
export class Jogador {
  static TAXA = rad(60);
  static FORCA = 3;
  static DECOLAR = 1.2;
  constructor() { this.nivelar = false; }
  comandar(voo, { sobe = false, esquerda = false, direita = false } = {}) {
    const f = voo.foguete, { TAXA, FORCA, DECOLAR } = Jogador;
    const twr = sobe ? FORCA : voo.decolando ? DECOLAR : 0;
    f.reforco = (FORCA * f.peso) / EMPUXO_MAR;
    const motor = twr ? Math.max(twr / FORCA, MOTOR_MIN) : 0;
    let taxa = TAXA * (esquerda - direita);
    if (this.nivelar && esquerda === direita) taxa = limitar(-3 * f.psi, -TAXA, TAXA);
    return [2 * motor - 1, GANHO_GIRO * (taxa - f.wz)];
  }
}

export function vencedor(p1, ia) {
  if (p1.venceu !== ia.venceu) return p1.venceu ? "P1" : "IA";
  if (!p1.venceu || Math.abs(p1.segundos - ia.segundos) < 0.1) return "EMPATE";
  return p1.segundos < ia.segundos ? "P1" : "IA";
}
