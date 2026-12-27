# Rocket Landing: simulador aberto

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

Pilote um foguete e pouse na barca, sozinho ou contra a IA do projeto [Rocket Landing RL](../README.md). Código aberto, licença MIT.

![A escolha do desafio e um duelo: o foguete marcado P1 é o do jogador, e o transparente, marcado IA, é o da rede](../assets/simulador.gif)

> Duelo no Motor falhando, em velocidade real. Neste vídeo, quem aperta as teclas do P1 é um piloto automático de teste. Escolhi um duelo que ele vence.

## Como jogar

**[▶ Jogar no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)**, sem instalar nada. No celular, jogue com ele deitado.

Para jogar a versão em Python, no seu computador:

Precisa de Python 3.10 ou mais novo.

```bash
git clone https://github.com/fernandopmarciano/Portfolio.git
cd Portfolio/rocket-landing-rl/simulador
pip install -r requirements.txt
python jogar.py
```

O menu tem três opções:

- **Solo Play:** treine voo e pouso, sem adversário e sem limite de tempo.
- **Vs I.A.:** você e a IA no mesmo voo, com a mesma largada, o mesmo vento e as mesmas falhas, mas com um motor mais forte e um pouso mais tolerante para você. A IA é o foguete um pouco transparente. **P1** é você e **IA** é ela.
- **Exit:** sai do simulador.

Nos dois modos você escolhe a dificuldade e o desafio. A tela fica parada e mostra o mapa inteiro. Se um foguete sair do quadro, uma seta na borda diz a que distância ele está.

| Tecla | O que faz |
|---|---|
| **W** ou ↑ | Segure para acelerar, com 3 vezes o peso do foguete. Soltou, o motor apaga e a gravidade leva |
| **A / D** ou ← / → | Inclina o foguete. Soltou, ele fica na inclinação em que está |
| **T** | Liga ou desliga o nivelamento automático, uma ajuda para começar |
| **V** | Muda a velocidade do jogo: 1x, 1,5x ou 2x |
| **R** | Repete o mesmo voo |
| **N** ou **ENTER** | Voo novo, depois do fim |
| **ESC** | Volta uma tela |

**Quem vence o duelo:** quem completa o desafio. Se os dois completam, quem chega antes; menos de 0,1 s de diferença é empate.

**O duelo ajuda você em duas coisas.** No pouso, a IA segue os limites do projeto original, mais duros: 5 m/s na vertical, 8 m/s no total, 10° e 15°/s. E o motor: o seu é mais forte que o da IA. Com o tanque cheio, o dela empurra 1,5 vez o peso, e o seu, 3 vezes. A IA foi treinada com o motor original e voa com ele. Para uma pessoa, ele demorava demais a sair de uma queda: 6,7 s para parar um foguete cheio que cai a 35 m/s, contra 1,8 s agora. São contas da física do jogo, sem sorteio, e por isso não têm margem de erro.

**Como frear:** não há freio. Vire o foguete para o lado contrário ao do movimento e acelere.

**Como pousar:** toque a barca com as pernas a menos de 12 m/s na vertical e de 15 m/s no total, com menos de 15° de inclinação e de 30°/s de rotação, a pelo menos 5 m da borda. O guia no canto da tela mostra em verde o que já está dentro do limite. A velocidade do jogo só muda o ritmo na tela: a física, a IA e os segundos do relógio são os mesmos.

## Os desafios

| Dificuldade | Desafio | O que acontece | A IA completa [IC 95%] | Tempo médio da IA [IC 95%] |
|---|---|---|---|---|
| Fácil | Pouso clássico | Caia do céu e pouse de pé na barca. | 100,00% [99,81; 100,00] | 13,17 s [13,10; 13,23] |
| Fácil | Caça ao alvo | Acerte o alvo e pouse na barca. | 100,00% [99,81; 100,00] | 21,61 s [21,47; 21,76] |
| Fácil | Chegada veloz | Venha de longe, freie e pouse. | 100,00% [99,81; 100,00] | 13,52 s [13,46; 13,58] |
| Médio | Voo rasante | Baixo e longe: não toque na água. | 99,30% [98,83; 99,58] | 10,52 s [10,40; 10,64] |
| Médio | Barca à deriva | A barca anda: pouse nela em movimento. | 100,00% [99,81; 100,00] | 13,53 s [13,47; 13,59] |
| Médio | Tempestade | Pouse com vento forte e rajadas. | 100,00% [99,81; 100,00] | 13,61 s [13,55; 13,67] |
| Difícil | De cabeça para baixo | Desvire o foguete antes do mar. | 98,75% [98,16; 99,15] | 17,55 s [17,46; 17,65] |
| Difícil | Tanque no fim | Leve demais para pairar: freie em pulsos. | 96,50% [95,60; 97,22] | 9,89 s [9,85; 9,93] |
| Extremo | 5 alvos + pousar | Decole, acerte 5 alvos na tempestade e pouse. | 99,95% [99,72; 99,99] | 53,81 s [53,48; 54,14] |
| Extremo | Mar agitado | O convés sobe e desce: acerte a hora do toque. | 99,60% [99,21; 99,80] | 22,85 s [22,63; 23,08] |
| Extremo | Alvo em movimento | Ele voa em círculos: acerte e depois pouse. | 88,55% [87,08; 89,87] | 40,94 s [40,22; 41,65] |
| Extremo | Motor falhando | O motor apaga por um instante, sem avisar. | 80,00% [78,19; 81,69] | 16,74 s [16,62; 16,86] |

**A largada muda a cada voo.** No ar, o foguete aparece num lugar sorteado do mapa. Quando se decola da barca, quem muda de lugar é ela, sem ir para os cantos. No duelo, você e a IA saem juntos do mesmo ponto.

Cada linha vem de 2.000 voos da IA neste simulador, com essas largadas, e o tempo é a média dos voos completos. Os dois têm intervalo de confiança de 95%, também na tela do jogo. As redes não foram treinadas de novo. No projeto original o foguete larga em faixas mais estreitas, e os desafios de alvo acabam no alvo, sem pouso. Por isso os números do [artigo](../artigo/README.md) são outros. A divisão em dificuldades foi feita à mão, pensando em quem joga. Ela não foi medida com jogadores.

## A IA

São as duas redes do projeto, sem treino novo. Cada uma tem 20.490 parâmetros e roda só com NumPy, 10 decisões por segundo. O jogo usa [ia_dificeis.json](foguete/ia_dificeis.json) no Mar agitado, no Alvo em movimento e no Motor falhando, e [ia.json](foguete/ia.json) nos outros. No Alvo em movimento as duas se revezam: a primeira persegue o alvo e, depois do acerto, a outra pousa. O [artigo](../artigo/README.md) conta como elas foram treinadas e medidas.

## O código

| Arquivo | O que tem |
|---|---|
| [fisica.py](foguete/fisica.py) | Foguete e vento |
| [desafios.py](foguete/desafios.py) | As largadas e as dificuldades |
| [voo.py](foguete/voo.py) | As regras: pouso, alvo, missão e batida |
| [pilotos.py](foguete/pilotos.py) | A IA e o jogador |
| [visual.py](foguete/visual.py) | Cores, letras, caixas e o cenário de cada dificuldade |
| [desenho.py](foguete/desenho.py) | O voo na tela: foguetes, barca, vento e painel. Tudo desenhado por código |
| [jogo.py](foguete/jogo.py) | Menu, escolha e partida |

A física é a do projeto original, reescrita só para o plano da tela. Os testes repetem 258 voos dele, com as largadas dele, e cada um termina do mesmo jeito e no mesmo passo:

```bash
pip install pytest
python -m pytest testes
```

Para medir a IA você mesmo, `python testes/medir_ia.py motor 1000` voa mil vezes e mostra o resultado com a estimativa de erro. O primeiro nome é o do desafio em `desafios.py`. Com `--original`, as largadas e o fim do voo são os do projeto original, como no artigo.

## No navegador

A pasta [web](web/) tem o mesmo jogo, [no ar aqui](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/), em JavaScript, sem nenhuma biblioteca. Funciona no computador e no celular deitado, com botões de toque. Para abrir no seu computador:

```bash
python -m http.server 8000 --directory web
```

Depois é só entrar em `http://localhost:8000`. A IA roda dentro da página, que não guarda dados, não usa cookies e não fala com nenhum outro site.

Os desafios, os números da tela e as redes vêm do jogo em Python: mudou um deles, rode `python testes/exportar_web.py`. Com o [Node.js](https://nodejs.org) instalado, os testes repetem no JavaScript 138 voos do Python, da IA e de um jogador de teste. Cada um termina do mesmo jeito e no mesmo passo.

## Licença

[MIT](LICENSE), só para esta pasta. O resto do portfólio tem [licença própria](../../LICENSE).
