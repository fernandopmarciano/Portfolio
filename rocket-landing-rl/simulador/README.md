# Rocket Landing: simulador aberto

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

Pilote um foguete e pouse na barca, sozinho ou contra a IA do projeto [Rocket Landing RL](../README.md). Código aberto, licença MIT.

![A escolha do desafio e um duelo: o foguete marcado P1 é o do jogador, e o transparente, marcado IA, é o da rede](../assets/simulador.gif)

> Duelo no Motor falhando, em velocidade real. Neste vídeo, quem aperta as teclas do P1 é um piloto automático de teste. Escolhi um duelo que ele vence.

## Como jogar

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

**O duelo ajuda você em duas coisas.** No pouso, a IA segue os limites do projeto original, mais duros: 5 m/s na vertical, 8 m/s no total, 10° e 15°/s. E o motor: o seu é mais forte que o da IA. Com o tanque cheio, o dela empurra 1,5 vez o peso, e o seu, 3 vezes. A IA foi treinada com o motor original e voa com ele. Para uma pessoa, ele demorava demais a sair de uma queda: 6,7 s para parar um foguete cheio que cai a 35 m/s, contra 1,8 s agora.

**Como frear:** não há freio. Vire o foguete para o lado contrário ao do movimento e acelere.

**Como pousar:** toque a barca com as pernas a menos de 12 m/s na vertical e de 15 m/s no total, com menos de 15° de inclinação e de 30°/s de rotação, a pelo menos 5 m da borda. O guia no canto da tela mostra em verde o que já está dentro do limite. A velocidade do jogo só muda o ritmo na tela: a física, a IA e os segundos do relógio são os mesmos.

## Os desafios

| Dificuldade | Desafio | O que acontece | A IA completa [IC 95%] | Tempo da IA |
|---|---|---|---|---|
| Fácil | Pouso clássico | Caia do céu e pouse de pé na barca. | 100,00% [99,96; 100,00] | 10,5 s |
| Fácil | Caça ao alvo | Encoste o foguete no alvo. | 100,00% [99,96; 100,00] | 7,0 s |
| Fácil | Chegada veloz | Venha de longe, freie e pouse. | 100,00% [99,96; 100,00] | 12,4 s |
| Médio | Voo rasante | Baixo e longe: não toque na água. | 99,40% [99,23; 99,53] | 10,5 s |
| Médio | Barca à deriva | A barca anda: pouse nela em movimento. | 100,00% [99,96; 100,00] | 12,4 s |
| Médio | Tempestade | Pouse com vento forte e rajadas. | 100,00% [99,96; 100,00] | 12,4 s |
| Médio | Missão 3 alvos | Decole, acerte 3 alvos na ordem e pouse. | 100,00% [99,96; 100,00] | 38,1 s |
| Difícil | De cabeça para baixo | Desvire o foguete antes do mar. | 99,20% [99,01; 99,36] | 17,1 s |
| Difícil | Tanque no fim | Leve demais para pairar: freie em pulsos. | 99,84% [99,74; 99,90] | 9,7 s |
| Difícil | Caos | Qualquer lugar, velocidade, posição e vento. | 98,45% [98,19; 98,67] | 17,3 s |
| Difícil | Maratona 10 alvos | Dez alvos e o pouso com um tanque só. | 99,96% [99,90; 99,98] | 91,7 s |
| Extremo | Missão impossível | 5 alvos, tempestade e barca à deriva. | 99,81% [99,70; 99,88] | 53,8 s |
| Extremo | Mar agitado | O convés sobe e desce: acerte a hora do toque. | 99,39% [99,22; 99,52] | 21,3 s |
| Extremo | Alvo em movimento | Ele voa em círculos: persiga ou espere. | 90,80% [90,22; 91,35] | 22,1 s |
| Extremo | Motor falhando | O motor apaga por um instante, sem avisar. | 84,06% [83,33; 84,76] | 12,9 s |

Cada linha vem de 10.000 voos de teste no projeto original, e o tempo é a média dos voos completos. A divisão em dificuldades foi feita à mão, pensando em quem joga. Ela não foi medida com jogadores.

## A IA

São as duas redes do projeto, sem treino novo. Cada uma tem 20.490 parâmetros e roda só com NumPy, 10 decisões por segundo. O jogo usa em cada desafio a que se sai melhor nele: [ia.json](foguete/ia.json) nos 12 desafios principais e [ia_dificeis.json](foguete/ia_dificeis.json) no Mar agitado, no Alvo em movimento e no Motor falhando. O [artigo](../artigo/README.md) conta como elas foram treinadas e medidas.

## O código

| Arquivo | O que tem |
|---|---|
| [fisica.py](foguete/fisica.py) | Foguete e vento |
| [desafios.py](foguete/desafios.py) | As largadas e as dificuldades |
| [voo.py](foguete/voo.py) | As regras: pouso, alvo, missão e batida |
| [pilotos.py](foguete/pilotos.py) | A IA e o jogador |
| [desenho.py](foguete/desenho.py) | Tudo o que aparece na tela, desenhado por código |
| [jogo.py](foguete/jogo.py) | Menu, escolha e partida |

A física é a do projeto original, reescrita só para o plano da tela. Os testes repetem 258 voos dele, e cada um termina do mesmo jeito e no mesmo passo:

```bash
pip install pytest
python -m pytest testes
```

Para medir a IA você mesmo, `python testes/medir_ia.py motor 1000` voa mil vezes e mostra o resultado com a estimativa de erro. O primeiro nome é o do desafio em `desafios.py`.

## Licença

[MIT](LICENSE), só para esta pasta. O resto do portfólio tem [licença própria](../../LICENSE).
