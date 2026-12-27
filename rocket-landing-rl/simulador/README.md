# Rocket Landing: simulador aberto

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

Pilote um foguete e pouse na barca, sozinho ou contra a IA do projeto [Rocket Landing RL](../README.md). Código aberto, licença MIT.

![A escolha do desafio e um duelo: o foguete marcado P1 é o do jogador, e o transparente, marcado IA, é o da rede](../assets/simulador.gif)

**Vídeo 1.** Duelo no Motor falhando, em velocidade real. O jogador (P1) é um piloto automático de teste; duelo escolhido entre os vencidos por ele.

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

**Tabela 1.** Taxa de sucesso e tempo médio da IA por desafio, em 2.000 voos cada. Valores em estimativa ± margem do IC 95%.

| Dificuldade | Desafio | O que acontece | Taxa de sucesso da IA | Tempo médio da IA |
|---|---|---|---|---|
| Fácil | Pouso clássico | Caia do céu e pouse de pé na barca. | 100,00% ± 0,19% | 13,17 ± 0,07 s |
| Fácil | Caça ao alvo | Acerte o alvo e pouse na barca. | 100,00% ± 0,19% | 21,61 ± 0,15 s |
| Fácil | Chegada veloz | Venha de longe, freie e pouse. | 100,00% ± 0,19% | 13,52 ± 0,06 s |
| Médio | Voo rasante | Baixo e longe: não toque na água. | 99,30% ± 0,47% | 10,52 ± 0,12 s |
| Médio | Barca à deriva | A barca anda: pouse nela em movimento. | 100,00% ± 0,19% | 13,53 ± 0,06 s |
| Médio | Tempestade | Pouse com vento forte e rajadas. | 100,00% ± 0,19% | 13,61 ± 0,06 s |
| Difícil | De cabeça para baixo | Desvire o foguete antes do mar. | 98,75% ± 0,59% | 17,55 ± 0,10 s |
| Difícil | Tanque no fim | Leve demais para pairar: freie em pulsos. | 96,50% ± 0,90% | 9,89 ± 0,04 s |
| Extremo | 5 alvos + pousar | Decole, acerte 5 alvos na tempestade e pouse. | 99,95% ± 0,23% | 53,81 ± 0,33 s |
| Extremo | Mar agitado | O convés sobe e desce: acerte a hora do toque. | 99,60% ± 0,39% | 22,85 ± 0,23 s |
| Extremo | Alvo em movimento | Ele voa em círculos: acerte e depois pouse. | 88,55% ± 1,47% | 40,94 ± 0,72 s |
| Extremo | Motor falhando | O motor apaga por um instante, sem avisar. | 80,00% ± 1,81% | 16,74 ± 0,12 s |

**A largada muda a cada voo.** No ar, o foguete aparece num lugar sorteado do mapa. Quando se decola da barca, quem muda de lugar é ela, sem ir para os cantos. No duelo, você e a IA saem juntos do mesmo ponto.

O tempo é a média dos voos completos. A tela do jogo mostra os mesmos valores, com a mesma notação. As redes não foram treinadas de novo. No projeto original o foguete larga em faixas mais estreitas, e os desafios de alvo acabam no alvo, sem pouso. Por isso os números do [artigo](../README.md) são outros. A divisão em dificuldades foi feita à mão, pensando em quem joga. Ela não foi medida com jogadores.

## A IA

O jogo usa dois modelos do projeto, sem treino adicional. Cada um tem 20.490 parâmetros e roda só com NumPy, a 10 decisões por segundo.

| Modelo | Arquivo | Desafios |
|---|---|---|
| **PPO-MT23-s1** | [ia.json](foguete/ia.json) | Todos, exceto os três da linha seguinte |
| **PPO-MT26b-sel** | [ia_dificeis.json](foguete/ia_dificeis.json) | Mar agitado, Alvo em movimento e Motor falhando |

No Alvo em movimento, o PPO-MT26b-sel persegue o alvo e, depois do acerto, o PPO-MT23-s1 pousa. O treinamento e a avaliação estão descritos no [artigo](../README.md).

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

Para medir a IA você mesmo, `python testes/medir_ia.py motor 1000` voa mil vezes e mostra o resultado com a margem do IC 95%. O primeiro nome é o do desafio em `desafios.py`. Com `--original`, as largadas e o fim do voo são os do projeto original, como no artigo.

## No navegador

A pasta [web](web/) tem o mesmo jogo, [no ar aqui](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/), em JavaScript, sem nenhuma biblioteca. Funciona no computador e no celular deitado, com botões de toque. Para abrir no seu computador:

```bash
python -m http.server 8000 --directory web
```

Depois é só entrar em `http://localhost:8000`. A IA roda dentro da página, que não guarda dados, não usa cookies e não fala com nenhum outro site.

Os desafios, os números da tela e as redes vêm do jogo em Python: mudou um deles, rode `python testes/exportar_web.py`. Com o [Node.js](https://nodejs.org) instalado, os testes repetem no JavaScript 138 voos do Python, da IA e de um jogador de teste. Cada um termina do mesmo jeito e no mesmo passo.

## Licença

[MIT](LICENSE), só para esta pasta. O resto do portfólio tem [licença própria](../../LICENSE).
