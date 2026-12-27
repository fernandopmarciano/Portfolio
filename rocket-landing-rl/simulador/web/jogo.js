// O menu, a escolha do desafio e a partida, no teclado, no mouse e no toque.
import { DT, IA, Jogador, Voo, vencedor } from "./nucleo.js";
import {
  AZUL, BRANCO, CINZA, CORES, ESCURO, OURO, Tela, VERDE, VERMELHO, misturar, numero,
} from "./visual.js";
import { Cena, painel } from "./cena.js";

const VELOCIDADES = [1, 1.5, 2];
const MENU = [
  ["Solo Play", "Treine voo e pouso, sozinho e sem limite de tempo.", VERDE],
  ["Vs I.A.", "Você contra a IA, no mesmo voo. A IA é o foguete transparente.", AZUL],
];
const TECLAS = {
  KeyW: "sobe", ArrowUp: "sobe", KeyS: "desce", ArrowDown: "desce",
  KeyA: "esquerda", ArrowLeft: "esquerda", KeyD: "direita", ArrowRight: "direita",
  Enter: "confirma", NumpadEnter: "confirma", Space: "confirma", KeyN: "novo",
  Escape: "volta", KeyT: "nivela", KeyV: "velocidade", KeyR: "repete", KeyF: "cheia",
};
const VOAR = ["sobe", "esquerda", "direita"];
const intervalo = (v, [a, b], unidade) => `${numero(v, 2)}${unidade === "%" ? "%" : ""} ± ${numero(Math.max(v - a, b - v), 2)}${unidade}`;
const sortear = () => Math.floor(Math.random() * 1e9);
const dentro = ([x, y, w, h], [px, py]) => px >= x && px < x + w && py >= y && py < y + h;

class Partida {
  constructor(jogo, desafio, nivel, duelo) {
    Object.assign(this, { jogo, desafio, nivel, duelo, placar: { P1: 0, IA: 0, EMPATE: 0 } });
    this.jogador = new Jogador();
    this.ia = duelo ? new IA(desafio, jogo.dados.redes) : null;
    this.novo();
  }
  novo() {
    this.semente = sortear();
    this.repetir();
  }
  repetir() {
    this.voo = Voo.sortear(this.desafio, this.semente, { jogador: true, tempoMax: this.duelo ? null : Infinity });
    this.vooIA = this.duelo ? Voo.sortear(this.desafio, this.semente) : null;
    this.ia?.recomecar();
    this.cena = new Cena(this.jogo.tela, this.voo, this.nivel);
    this.esperando = true;
    this.resultado = null;
    this.foguetes = [{ voo: this.voo, nome: "P1", cor: VERDE, opacidade: 1 }];
    if (this.duelo) this.foguetes.unshift({ voo: this.vooIA, nome: "IA", cor: AZUL, opacidade: 0.55 });
  }
  passo(apertadas) {
    this.cena.passo(this.foguetes);
    if (this.esperando) return;
    for (const [voo, piloto] of [[this.voo, this.jogador], [this.vooIA, this.ia]]) {
      if (!voo || voo.fim) continue;
      voo.passo(piloto.comandar(voo, apertadas));
      if (!Cena.inteiro(voo)) this.cena.explodir(voo);
    }
    if (this.voo.fim && !this.resultado && (!this.duelo || this.vooIA.fim)) {
      this.resultado = this.duelo ? vencedor(this.voo, this.vooIA) : this.voo.fim;
      if (this.duelo) this.placar[this.resultado] += 1;
    }
  }
  acao(nome) {
    if (VOAR.includes(nome)) this.esperando = false;
    else if (nome === "nivela") this.jogador.nivelar = !this.jogador.nivelar;
    else if (nome === "repete") this.repetir();
    else if ((nome === "novo" || nome === "confirma") && this.resultado) this.novo();
  }
  desenhar(t) {
    const { jogo } = this, { tela } = jogo, { w, h } = tela;
    this.cena.desenhar(this.foguetes, this.esperando ? 1 : t);
    painel(tela, this.voo);
    this.botoes();
    this.topo(w);
    if (this.voo.semMotor && !this.voo.fim && !this.esperando) {
      tela.escrever("MOTOR APAGOU!", 44, VERMELHO, w / 2, 84, { placa: true });
    }
    if (this.resultado) this.final(w, h);
    else {
      if (jogo.toque) this.controles(w, h);
      if (this.esperando) this.espera(w, h);
    }
  }
  espera(w, h) {
    const { tela, toque, tempo, botoes } = this.jogo;
    tela.escrever(this.desafio.frase, 32, OURO, w / 2, h - (toque ? 40 : 86), { placa: true });
    if (!toque) tela.teclas([["W", "segure: acelera"], ["A D", "inclina"], ["ESC", "volta", "volta"]], w / 2, h - 34, botoes);
    if (tempo % 1.2 < 0.8) tela.escrever(toque ? "Segure ▲ para começar" : "Aperte W para começar", 38, BRANCO, w / 2, h / 2, { placa: true });
  }
  /** Embaixo do painel: as ajudas, que também funcionam com o mouse e com o dedo. */
  botoes() {
    const { tela, botoes, velocidade } = this.jogo;
    [
      ["T", "nivela", "nivela", this.jogador.nivelar],
      ["V", `${numero(VELOCIDADES[velocidade])}x`, "velocidade", velocidade > 0],
      ["✕", "sai", "volta", false],
    ].forEach(([tecla, texto, acao, ligado], k) => {
      const area = [14 + 86 * k, 234, 80, 46];
      tela.caixa(area, { fundo: misturar(ESCURO, VERDE, ligado ? 0.4 : 0), borda: ligado ? VERDE : undefined });
      tela.escrever(tecla, 22, OURO, area[0] + 9, 257, { lado: "left" });
      tela.escrever(texto, 20, BRANCO, area[0] + 73, 257, { lado: "right" });
      botoes.push({ area, acao });
    });
  }
  controles(w, h) {
    const { tela, botoes, apertadas } = this.jogo, r = 62;
    for (const [nome, x, gira] of [["esquerda", 92, -Math.PI / 2], ["direita", 242, Math.PI / 2], ["sobe", w - 102, 0]]) {
      const y = h - 96, ligado = apertadas[nome];
      tela.bola(ligado ? VERDE : ESCURO, x, y, r, { alfa: 0.55 });
      tela.bola(ligado ? BRANCO : CINZA, x, y, r, { grosso: 3, alfa: 0.9 });
      const seta = [[0, -26], [24, 18], [-24, 18]].map(([a, b]) => [x + a * Math.cos(gira) - b * Math.sin(gira), y + a * Math.sin(gira) + b * Math.cos(gira)]);
      tela.poligono(BRANCO, seta);
      botoes.push({ area: [x - r - 13, y - r - 30, 2 * r + 26, 2 * r + 60], segura: nome });
    }
  }
  topo(w) {
    const { tela, dados } = this.jogo, cor = CORES[this.nivel];
    tela.caixa([w / 2 - 165, 12, 330, 44], { fundo: misturar(ESCURO, cor, 0.25), borda: cor });
    tela.escrever(this.desafio.titulo, 32, BRANCO, w / 2, 34);
    const linhas = [[this.voo, "P1", VERDE]];
    if (this.duelo) {
      linhas.push([this.vooIA, "IA", AZUL]);
      for (const [lado, nome, tom] of [[-1, "P1", VERDE], [1, "IA", AZUL]]) {
        const x = w / 2 + lado * 212;
        tela.caixa([x - 42, 12, 84, 44], { fundo: misturar(ESCURO, tom, 0.3), borda: tom });
        tela.escrever(`${nome} ${this.placar[nome]}`, 32, BRANCO, x, 34);
      }
    }
    linhas.forEach(([voo, nome, tom], k) => {
      const x = w - 224, y = 14 + 72 * k;
      tela.caixa([x, y, 210, 64], { fundo: misturar(ESCURO, tom, 0.12), borda: misturar(ESCURO, tom, 0.7) });
      tela.escrever(nome, 30, tom, x + 14, y + 21, { lado: "left" });
      tela.escrever(`${numero(voo.segundos)} s`, 30, BRANCO, x + 196, y + 21, { lado: "right" });
      if (voo.fim) tela.escrever(dados.fim[voo.fim], 20, voo.venceu ? VERDE : VERMELHO, x + 14, y + 47, { lado: "left" });
      else voo.alvos.forEach((_, j) => tela.bola(OURO, x + 22 + 20 * j, y + 47, j < voo.acertos ? 7 : 6, { grosso: j < voo.acertos ? 0 : 2 }));
    });
  }
  final(w, h) {
    const { tela, dados, botoes } = this.jogo, { voo } = this;
    const [texto, cor] = this.duelo
      ? { P1: ["P1 VENCEU!", VERDE], IA: ["A IA VENCEU!", AZUL], EMPATE: ["EMPATE", BRANCO] }[this.resultado]
      : [dados.fim[voo.fim], voo.venceu ? VERDE : VERMELHO];
    tela.titulo(texto, 82, w / 2, h / 3, cor);
    if (voo.fim === "forte") {
      const f = voo.foguete, vy = Math.abs(f.vy - voo.conves_vy);
      const [v, maximo] = vy >= voo.toque.vy ? [vy, voo.toque.vy] : [Math.hypot(f.vx, vy), voo.toque.v];
      tela.escrever(`Você tocou a ${numero(v)} m/s. O máximo é ${numero(maximo, 0)}.`, 30, OURO, w / 2, h / 3 + 66, { placa: true });
    }
    tela.teclas([["R", "repete este voo", "repete"], ["ENTER", "voo novo", "confirma"], ["ESC", "desafios", "volta"]], w / 2, h - 40, botoes, 28);
  }
}

class Jogo {
  constructor(canvas, dados) {
    this.tela = new Tela(canvas);
    this.dados = dados;
    this.niveis = Object.keys(dados.dificuldades);
    this.onde = "menu";
    this.opcao = this.coluna = this.linha = this.velocidade = 0;
    this.duelo = false;
    this.toque = matchMedia("(pointer: coarse)").matches;
    this.seguras = new Map(); // de cada dedo ou tecla para o comando que ela segura
    this.botoes = [];
    this.tempo = this.falta = 0;
    this.demonstrar();
    this.ouvir(canvas);
    this.antes = performance.now();
    requestAnimationFrame((agora) => this.quadro(agora));
  }
  get desafio() { return this.dados.dificuldades[this.niveis[this.coluna]][this.linha]; }
  get apertadas() {
    const ligadas = new Set(this.seguras.values());
    return Object.fromEntries(VOAR.map((nome) => [nome, ligadas.has(nome)]));
  }
  /** No menu, a IA voa ao fundo. */
  demonstrar() {
    const desafio = this.dados.dificuldades[this.niveis[0]][0];
    const voo = Voo.sortear(desafio, sortear());
    this.demo = {
      voo, ia: new IA(desafio, this.dados.redes), cena: new Cena(this.tela, voo, this.niveis[0]), parado: 0,
      foguetes: [{ voo, nome: "", cor: BRANCO, opacidade: 1 }],
    };
  }

  // --- comandos -------------------------------------------------------------
  ouvir(canvas) {
    addEventListener("resize", () => this.tela.ajustar());
    addEventListener("blur", () => this.seguras.clear());
    document.addEventListener("visibilitychange", () => this.seguras.clear());
    addEventListener("keydown", (e) => {
      const nome = TECLAS[e.code];
      if (!nome || e.ctrlKey || e.metaKey || e.altKey) return;
      e.preventDefault();
      this.toque = false;
      if (e.repeat) return;
      if (VOAR.includes(nome)) this.seguras.set(e.code, nome);
      this.acao(nome);
    });
    addEventListener("keyup", (e) => this.seguras.delete(e.code));
    canvas.addEventListener("contextmenu", (e) => e.preventDefault());
    canvas.addEventListener("pointerdown", (e) => {
      if (e.button) return;
      this.toque = e.pointerType !== "mouse";
      const botao = this.botaoEm(e);
      if (botao?.segura) {
        this.seguras.set(e.pointerId, botao.segura);
        this.acao(botao.segura);
      } else if (botao) {
        botao.antes?.();
        this.acao(botao.acao);
      }
    });
    canvas.addEventListener("pointermove", (e) => {
      const botao = this.botaoEm(e);
      if (this.seguras.has(e.pointerId)) { // o dedo pode escorregar de uma seta para a outra
        if (botao?.segura) this.seguras.set(e.pointerId, botao.segura);
      } else if (e.pointerType === "mouse") {
        botao?.antes?.();
        canvas.style.cursor = botao ? "pointer" : "default";
      }
    });
    for (const fim of ["pointerup", "pointercancel"]) addEventListener(fim, (e) => this.seguras.delete(e.pointerId));
  }
  botaoEm(e) {
    const onde = this.tela.onde(e);
    return this.botoes.find((b) => dentro(b.area, onde));
  }
  acao(nome) {
    if (nome === "cheia") {
      const pedido = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.();
      pedido?.catch(() => {});
    } else if (nome === "volta") {
      this.onde = this.onde === "partida" ? "escolha" : "menu";
      this.partida = null;
      this.seguras.clear();
    } else if (this.onde === "partida") {
      if (nome === "velocidade") this.velocidade = (this.velocidade + 1) % VELOCIDADES.length;
      else this.partida.acao(nome);
    } else if (this.onde === "menu") {
      if (nome === "sobe" || nome === "desce") this.opcao = 1 - this.opcao;
      else if (nome === "confirma") {
        this.duelo = this.opcao === 1;
        this.onde = "escolha";
      }
    } else this.escolher(nome);
  }
  escolher(nome) {
    const gira = (v, passo, n) => (v + passo + n) % n;
    const passo = { sobe: -1, esquerda: -1, desce: 1, direita: 1 }[nome];
    if (nome === "esquerda" || nome === "direita") this.coluna = gira(this.coluna, passo, this.niveis.length);
    const n = this.dados.dificuldades[this.niveis[this.coluna]].length;
    this.linha = Math.min(this.linha, n - 1);
    if (nome === "sobe" || nome === "desce") this.linha = gira(this.linha, passo, n);
    if (nome === "confirma") {
      this.partida = new Partida(this, this.desafio, this.niveis[this.coluna], this.duelo);
      this.onde = "partida";
      this.seguras.clear();
    }
  }

  // --- relógio --------------------------------------------------------------
  /** A física anda sempre em passos de 0,02 s, seja a tela de 60 ou de 144 quadros por segundo. */
  quadro(agora) {
    const passou = Math.min(Math.max(agora - this.antes, 0) / 1000, 0.1); // aba escondida: o jogo espera
    this.antes = agora;
    this.tempo += passou;
    this.falta += passou * (this.onde === "partida" ? VELOCIDADES[this.velocidade] : 1);
    while (this.falta >= DT) {
      this.falta -= DT;
      this.passo();
    }
    this.desenhar(this.falta / DT);
    requestAnimationFrame((a) => this.quadro(a));
  }
  passo() {
    if (this.onde === "partida") this.partida.passo(this.apertadas);
    else if (this.onde === "menu") {
      const d = this.demo;
      d.voo.passo(d.ia.comandar(d.voo));
      d.cena.passo(d.foguetes);
      if (d.voo.fim && ++d.parado > 100) this.demonstrar();
    }
  }
  desenhar(t) {
    this.tela.limpar();
    this.botoes = [];
    if (this.onde === "partida") this.partida.desenhar(t);
    else if (this.onde === "menu") this.menu(t);
    else this.escolha();
  }

  // --- telas ----------------------------------------------------------------
  menu(t) {
    const { tela } = this, { w, h } = tela, balanco = 5 * Math.sin(this.tempo * 1.8);
    this.demo.cena.desenhar(this.demo.foguetes, t);
    tela.titulo("ROCKET LANDING", Math.min(w / 9, 150), w / 2, h / 5 + balanco, OURO);
    tela.escrever("pouse na barca antes da IA", 32, BRANCO, w / 2, h * 0.32);
    MENU.forEach(([nome, , cor], k) => {
      const ligado = k === this.opcao, largura = ligado ? 400 : 350, x = w / 2, y = h * 0.45 + 96 * k;
      const area = [x - largura / 2, y - 38, largura, 76];
      tela.caixa(area, { fundo: misturar(ESCURO, cor, ligado ? 0.42 : 0.1), borda: ligado ? cor : misturar(ESCURO, cor, 0.5), alfa: 0.92, raio: 18, grosso: 3 });
      tela.escrever(nome, 48, ligado ? BRANCO : CINZA, x, y);
      if (ligado) {
        for (const lado of [-1, 1]) {
          const px = x + lado * (largura / 2 + 20 + balanco);
          tela.poligono(cor, [[px, y - 12], [px, y + 12], [px - lado * 14, y]]);
        }
      }
      this.botoes.push({ area, acao: "confirma", antes: () => { this.opcao = k; } });
    });
    tela.escrever(MENU[this.opcao][1], 28, BRANCO, w / 2, h * 0.45 + 180, { placa: true });
    const ajuda = this.toque ? [] : [["W S", "escolhe"], ["ENTER", "confirma", "confirma"]];
    if (document.fullscreenEnabled) ajuda.push([this.toque ? "[ ]" : "F", "tela cheia", "cheia"]);
    if (ajuda.length) tela.teclas(ajuda, w / 2, h - 34, this.botoes);
  }
  escolha() {
    const { tela, niveis, dados } = this, { w, h } = tela, nivel = niveis[this.coluna], quadro = this.tempo * 50;
    tela.ceuComNuvens(nivel, quadro * 0.3);
    tela.mar(nivel, quadro);
    tela.titulo(this.duelo ? "Vs I.A." : "Solo Play", 62, w / 2, 44);
    const largura = (w - 40) / niveis.length, alto = Math.min((h - 262) / 4, 122);
    niveis.forEach((nome, c) => {
      const x = 20 + c * largura, cor = CORES[nome];
      tela.caixa([x + 6, 84, largura - 12, 40], { fundo: misturar(ESCURO, cor, c === this.coluna ? 0.5 : 0.15), borda: cor, alfa: 0.88 });
      tela.escrever(nome.toUpperCase(), 30, BRANCO, x + largura / 2, 104);
      dados.dificuldades[nome].forEach((desafio, k) => {
        const area = [x + 6, 132 + k * alto, largura - 12, alto - 8];
        this.cartao(area, desafio, cor, c === this.coluna && k === this.linha);
        this.botoes.push({ area, acao: "confirma", antes: () => { this.coluna = c; this.linha = k; } });
      });
    });
    tela.escrever(this.desafio.frase, 34, OURO, w / 2, h - 104, { placa: true });
    tela.escrever("Os números são da IA: voos completos e tempo médio, com a margem de erro (IC 95%)", 21, BRANCO, w / 2, h - 69);
    const ajuda = this.toque ? [["✕", "volta ao menu", "volta"]] : [["W A S D", "escolhe"], ["ENTER", "voa", "confirma"], ["ESC", "volta", "volta"]];
    tela.teclas(ajuda, w / 2, h - 30, this.botoes);
  }
  cartao([x, y, w, h], desafio, cor, ligado) {
    const { tela } = this;
    tela.caixa([x, y, w, h], { fundo: misturar(ESCURO, cor, ligado ? 0.3 : 0.05), borda: ligado ? cor : misturar(ESCURO, cor, 0.4), alfa: 0.9, raio: 12, grosso: 3 });
    tela.escrever(desafio.titulo, 30, ligado ? BRANCO : misturar(CINZA, BRANCO, 0.5), x + w / 2, y + h * 0.27);
    this.medidas ??= {};
    const m = (this.medidas[desafio.chave] ??= new IA(desafio, this.dados.redes).medida);
    [["completa", intervalo(m.sucesso, m.ic95, "%"), VERDE], ["tempo", intervalo(m.segundos, m.segundos_ic95, " s"), AZUL]].forEach(([nome, valor, tinta], k) => {
      const meio = y + h * (0.57 + 0.22 * k);
      tela.escrever(nome, 21, CINZA, x + 12, meio, { lado: "left" });
      tela.escrever(valor, 21, tinta, x + w - 12, meio, { lado: "right" });
    });
  }
}

const aviso = document.getElementById("aviso");
try {
  const resposta = await fetch("dados.json");
  if (!resposta.ok) throw new Error(resposta.status);
  new Jogo(document.getElementById("tela"), await resposta.json());
  aviso.hidden = true;
} catch (erro) {
  aviso.textContent = "O jogo não carregou. Atualize a página para tentar de novo.";
  throw erro;
}
