# Rocket Landing RL

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

> Uma rede neural de 20 mil parâmetros aprendeu do zero, em menos de uma hora num PC comum e sem GPU, a pousar um foguete numa barca, caçar alvos no ar e cumprir missões inteiras.

**[▶ Jogue contra a IA no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)**

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![Algoritmo](https://img.shields.io/badge/PPO-multitarefa-ee4c2c)](#ficha-técnica)
[![Estatística](https://img.shields.io/badge/IC%2095%25-em%20toda%20medida-brightgreen)](#resultados)
[![Testes](https://img.shields.io/badge/testes-739-brightgreen)](#como-garanto-os-números)
[![Versão](https://img.shields.io/badge/vers%C3%A3o-0.18.0-informational)](#)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#licença)

| 99,72% [99,69; 99,75] | 99,49% ± 0,27 [98,82; 100,00] | 51,6 ± 3,4 minutos [43,1; 60,1] | 1,31 ± 0,10 mil [1,24; 1,38] vezes |
|:---:|:---:|:---:|:---:|
| dos voos concluídos, na média de 12 desafios (IC 95%) | na média de 3 treinos do zero: o resultado se repete (± desvio, IC 95%) | de treino, sem GPU (3 treinos, média ± desvio, IC 95%) | mais rápido que o simulador original, núcleo contra núcleo (10 repetições) |

Um controle clássico, feito à mão para estas provas, chega a 99,93% [99,92; 99,95]: [o que a IA faz a mais, e o que não faz](#um-controle-clássico-não-faria-o-mesmo).

Fora desses 12 há três provas feitas para a IA perder: mar agitado, alvo em movimento e motor falhando. A primeira rede concluía 34,55% [34,01; 35,09] desses voos. Hoje [uma segunda rede voa só essas três](#por-que-duas-redes) e conclui 91,42% [91,09; 91,73]. Um controle ajustado para elas ainda faz melhor: 98,19% [98,03; 98,33].

**Erro e fonte:** toda medida desta página traz o erro. Os códigos entre colchetes levam às [referências](artigo/README.md#referências) e aos [dados](artigo/README.md#dados) do artigo.

**Jogue e confira:** o [simulador aberto](simulador/README.md) traz Solo Play e Vs I.A. em 12 desafios, e o [artigo](artigo/README.md) traz método, resultados, limitações, referências e dados.

---

## Ficha técnica

As configurações estão explicadas no [método do artigo](artigo/README.md#3-método).

| Item | O que usei |
|---|---|
| **Problema** | Controlar um foguete no plano da tela: pousar, caçar alvos e cumprir missões |
| **Física** | Inspirada no Falcon 9 [[31]](artigo/README.md#ref-31). Corpo rígido com arrasto, vento e rajadas, motor que só regula de 0,4 a 1,0 da força e massa que cai com o combustível. As equações têm 6 graus de liberdade; o voo usa 3, dois de posição e um de rotação |
| **Tipo de treinamento** | Aprendizado por reforço profundo, *model-free*, *on-policy* e multitarefa: 23 cenários ao mesmo tempo (26 na segunda rede) |
| **Algoritmo** | PPO (*Proximal Policy Optimization*) [[17]](artigo/README.md#ref-17) com GAE [[18]](artigo/README.md#ref-18), em PyTorch [[21]](artigo/README.md#ref-21) e Stable-Baselines3 [[20]](artigo/README.md#ref-20) |
| **Rede** | Ator-crítico, duas MLPs com ativação tanh. Ator 20 → 128 → 128 → 10, com 20.490 parâmetros. Crítico 20 → 128 → 128 → 1, com 19.329, usado só no treino. O jogo tem duas redes desta forma: uma voa os 12 desafios, e a outra, [só as três provas difíceis](#por-que-duas-redes) |
| **Entrada** | 20 variáveis: distância e velocidade até o objetivo, atitude, rotação, relação empuxo/peso, objetivo atual e o seguinte. Uma delas é um relógio que só funciona no começo do treino: no jogo, 19 informam algo |
| **Saída** | 5 níveis de motor × 5 níveis de inclinação, 10 decisões por segundo |
| **Otimização** | Adam [[19]](artigo/README.md#ref-19), taxa de aprendizado de 5·10⁻⁴ com queda linear, minilotes de 4.096, 4 épocas por coleta, norma do gradiente limitada a 0,5 |
| **Hiperparâmetros** | clip 0,2 · λ 0,95 · γ 0,998 (0,9995 na segunda rede) · KL alvo 0,03 · entropia de 0,01 a 0,0005 |
| **Recompensa** | *Shaping* por potencial [[16]](artigo/README.md#ref-16), bônus por objetivo cumprido e multa proporcional à força da batida |
| **Generalização** | Currículo automático [[8]](artigo/README.md#ref-8), com mais voos no que a IA está aprendendo, e *domain randomization* [[6]](artigo/README.md#ref-6) de vento, combustível, barca e largada |
| **Simulador** | Próprio, integrador RK4 [[32]](artigo/README.md#ref-32) a 50 Hz, compilado com Numba [[14]](artigo/README.md#ref-14): 1.024 foguetes em paralelo, 5,49 ± 1,54 milhões [4,39; 6,59] de passos por segundo em 6 linhas de execução [[D23]](artigo/README.md#dados) |
| **Escala** | 40 milhões de decisões por treino, ou 46 dias de voo simulados em 51,6 ± 3,4 minutos [43,1; 60,1] [[D4]](artigo/README.md#dados) |
| **Hardware** | Um Ryzen 5 5600G, sem GPU |
| **Avaliação** | 3 treinos independentes, 10.000 voos por desafio, sementes separadas para treino, seleção e teste. Adversário: um controle clássico com ganhos ajustados por CMA-ES [[23]](artigo/README.md#ref-23) |

---

## Resultados

![Voos concluídos em cada um dos 12 desafios: melhor modelo de julho contra a IA atual, com IC 95%](assets/resultados_pt.png)

**O que conta como voo concluído.** Pouso: as pernas ou o motor tocam a barca a menos de 5 m/s na vertical e de 8 m/s no total, com menos de 10° de inclinação e de 15°/s de rotação, a pelo menos 5 m da borda. Alvo: alguma parte do foguete chega a 8 m do centro dele. Missão: todos os alvos, na ordem, e o pouso. Qualquer outro fim é falha, inclusive o tempo esgotado.

Julho é a versão anterior: seis modelos, um para cada estilo de voo. Nestes 12 desafios, a IA atual é **uma única rede**.

| Comparação, em voos concluídos | Julho | IA atual |
|---|---|---|
| Os 12 desafios, com o melhor de julho em cada um | 36,42% [35,82; 37,04] | **99,72% [99,69; 99,75]** |
| Só os 5 desafios que julho treinou, com o melhor de julho em cada um | 61,27% [60,31; 62,22] | **99,88% [99,85; 99,91]** |
| Os mesmos 5, nas condições do treino de julho: tanque parado em 4 deles | 66,18% [64,86; 67,48] | **99,98% [99,97; 99,99]** |
| Os 12 desafios, com um modelo só para tudo | 28,35% [27,79; 28,93] | **99,72% [99,69; 99,75]** |

O melhor de julho é escolhido no próprio teste, o que favorece julho. Já sete dos 12 desafios não existiam no treino dele, e nos outros ele quase sempre treinou sem gastar combustível: a terceira linha é a comparação mais justa. Dados: [[D1]](artigo/README.md#dados), [[D7]](artigo/README.md#dados), [[D8]](artigo/README.md#dados).

**Funciona no que nunca treinou.** Três desafios têm combinações que não existem no treino da IA atual:

| Desafio fora do treino | IA do jogo [IC 95%] | Três treinos: média ± desvio [IC 95%] |
|---|---|---|
| Tempestade: chegar de longe com vento forte e rajadas (no treino, vento forte só em descidas) | 100,00% [99,96; 100,00] | 100,00% ± 0,00 [99,99; 100,00] |
| Maratona: 10 alvos e o pouso com um tanque só (no treino, no máximo 3 alvos) | 99,96% [99,90; 99,98] | 98,67% ± 1,86 [94,05; 100,00] |
| Missão impossível: 5 alvos com tempestade e barca à deriva (no treino, missões sem vento) | 99,81% [99,70; 99,88] | 99,25% ± 0,68 [97,57; 100,00] |

**O método repete.** Três treinos do zero, com sementes diferentes, chegam a 99,49% ± 0,27 [98,82; 100,00] na média dos 12 desafios (média ± desvio-padrão [IC 95%]). A IA do jogo é a melhor deles numa prova de seleção separada do teste. Dados: [[D2]](artigo/README.md#dados), [[D3]](artigo/README.md#dados).

![Curva de aprendizado de três treinos independentes](assets/treino_pt.png)

### Um controle clássico não faria o mesmo?

**Faria, e o controle do jogo faz um pouco melhor.** Essa é a primeira pergunta de uma banca. Para responder, escrevi um adversário sem rede e sem aprendizado. Ele calcula a que velocidade dá para correr e ainda parar, transforma o erro de velocidade em força do motor e gira o foguete com um PD. Como a IA, lê as mesmas 20 variáveis, escolhe entre as mesmas 25 ações e decide 10 vezes por segundo. São três versões da mesma lei, cada uma com os seus 38 ganhos. Média dos 12 desafios:

| Piloto | Voos concluídos | Duração do voo | Duelos que a IA vence |
|---|---|---|---|
| **IA atual** | **99,72%<br>[99,69; 99,75]** | 24,41 s<br>[24,38; 24,43] | – |
| Controle preciso | 99,93%<br>[99,92; 99,95] | 27,35 s<br>[27,32; 27,38] | 81,98%<br>[81,76; 82,19] |
| Controle rápido | 99,78%<br>[99,75; 99,80] | 23,56 s<br>[23,54; 23,58] | 27,65%<br>[27,40; 27,91] |
| Controle calmo | 99,79%<br>[99,76; 99,82] | 30,56 s<br>[30,54; 30,59] | 95,51%<br>[95,39; 95,63] |

Duelo: as mesmas largadas; vence quem conclui e, se os dois concluem, quem chega antes. A IA desta tabela é a do jogo. A duração é a média dos voos concluídos. Entre colchetes, o IC 95%. Dados: [[D1]](artigo/README.md#dados), [[D5]](artigo/README.md#dados), [[D6]](artigo/README.md#dados).

- **O que a IA não faz a mais.** Não conclui mais voos: fica atrás das três versões. Da precisa, por 0,21 ponto [0,18; 0,25]: empata em 7 desafios, com diferença menor que o erro, e perde em 5 (Voo rasante, De cabeça para baixo, Tanque no fim, Missão impossível e Caos). Contra a rápida, perde também 68,71% [68,44; 68,97] dos duelos.
- **O que ela faz a mais.** Chega mais cedo que a precisa e a calma, 24,41 s [24,38; 24,43] por voo contra 27,35 s [27,32; 27,38] e 30,56 s [30,54; 30,59], e vence as duas na maioria dos duelos.
- **Como ela chegou lá.** Ninguém escreveu como voar. O controle precisou de uma lei feita à mão para este foguete e de outra para caçar alvos, corrigidas olhando voos. A IA partiu do zero, com uma recompensa e 23 cenários.

**E se treinar de novo?** Repeti cada método três vezes do zero. A rede conclui 99,49% ± 0,27 [98,82; 100,00] dos voos, e o controle preciso, 99,89% ± 0,04 [99,79; 100,00]. A diferença é −0,40 [−1,09; +0,28] ponto e inclui o zero: com três modelos de cada, não dá para dizer qual método conclui mais. A variação de um modelo para outro está na seção 4.6 do [artigo](artigo/README.md). Dados: [[D2]](artigo/README.md#dados), [[D20]](artigo/README.md#dados).

<details>
<summary><b>Os 12 desafios, um a um</b></summary>

| Desafio | Melhor de julho | Controle clássico | IA atual | IA menos controle, em pontos |
| --- | --- | --- | --- | --- |
| Pouso clássico | 59,8% [57,6; 61,9] | 100,00% [99,96; 100,00] | 100,00% [99,96; 100,00] | 0,00 [-0,04; +0,04] |
| Chegada veloz | 76,5% [74,6; 78,3] | 100,00% [99,96; 100,00] | 100,00% [99,96; 100,00] | 0,00 [-0,04; +0,04] |
| Voo rasante | 83,0% [81,2; 84,5] | 100,00% [99,96; 100,00] | 99,40% [99,23; 99,53] | -0,60 [-0,77; -0,46] |
| Tempestade \* † | 76,0% [74,1; 77,9] | 100,00% [99,96; 100,00] | 100,00% [99,96; 100,00] | 0,00 [-0,04; +0,04] |
| De cabeça para baixo † | 13,3% [11,9; 14,9] | 99,67% [99,54; 99,76] | 99,20% [99,01; 99,36] | -0,47 [-0,68; -0,26] |
| Barca à deriva † | 20,1% [18,4; 22,0] | 100,00% [99,96; 100,00] | 100,00% [99,96; 100,00] | 0,00 [-0,04; +0,04] |
| Tanque no fim † | 0,0% [0,0; 0,2] | 99,98% [99,93; 99,99] | 99,84% [99,74; 99,90] | -0,14 [-0,24; -0,06] |
| Caça ao alvo | 86,5% [85,0; 88,0] | 100,00% [99,96; 100,00] | 100,00% [99,96; 100,00] | 0,00 [-0,04; +0,04] |
| Missão 3 alvos | 0,6% [0,3; 1,0] | 100,00% [99,96; 100,00] | 100,00% [99,96; 100,00] | 0,00 [-0,04; +0,04] |
| Maratona 10 alvos \* † | 0,0% [0,0; 0,2] | 100,00% [99,96; 100,00] | 99,96% [99,90; 99,98] | -0,04 [-0,10; 0,00] |
| Missão impossível \* † | 0,0% [0,0; 0,2] | 100,00% [99,96; 100,00] | 99,81% [99,70; 99,88] | -0,19 [-0,30; -0,11] |
| Caos † | 21,2% [19,5; 23,1] | 99,55% [99,40; 99,66] | 98,45% [98,19; 98,67] | -1,10 [-1,38; -0,83] |
| **Média dos 12** | 36,42% [35,82; 37,04] | 99,93% [99,92; 99,95] | 99,72% [99,69; 99,75] | -0,21 [-0,25; -0,18] |
| **Média dos 5 que julho treinou** | 61,27% [60,31; 62,22] | 100,00% [99,99; 100,00] | 99,88% [99,85; 99,91] | -0,12 [-0,15; -0,09] |

\* Combinação que não existe no treino da IA atual. † Desafio que não existia no treino de julho. Controle clássico: a versão precisa. Onde a última coluna é negativa, ele ganha da IA.

</details>

### Três provas feitas para a IA perder

Os 12 desafios ficaram fáceis. Criei mais três, com as mesmas largadas da Chegada veloz, da Caça ao alvo e do Pouso clássico, e uma novidade em cada:

- **Mar agitado.** O convés sobe e desce até 4 m para cada lado, em ondas de 4 a 5 s.
- **Alvo em movimento.** Ele voa em círculos de 60 a 80 m de raio, entre 27 e 50 m/s.
- **Motor falhando.** A cada 3 a 5 s o motor apaga por 0,3 a 0,5 s, sem avisar.

![As três provas difíceis: à esquerda, o controle ajustado para elas; à direita, a IA do jogo](assets/novos.gif)

> O primeiro voo de teste de cada prova, a 2x, sem escolher. À esquerda, o controle ajustado para elas; à direita, a IA. Nos três, os dois concluem e a IA chega antes.

Em 10.000 voos por prova, quem mais conclui é o controle ajustado. Dados: [[D10]](artigo/README.md#dados), [[D11]](artigo/README.md#dados), [[D13]](artigo/README.md#dados).

| Piloto | Mar agitado | Alvo em movimento | Motor falhando |
| --- | --- | --- | --- |
| **IA do jogo nestas provas: a segunda rede** | 99,39% [99,22; 99,52] | 90,80% [90,22; 91,35] | 84,06% [83,33; 84,76] |
| A rede dos 12 desafios | 49,67% [48,69; 50,65] | 43,05% [42,08; 44,02] | 10,93% [10,33; 11,56] |
| **Controle ajustado para estas provas** | 100,00% [99,96; 100,00] | 95,18% [94,74; 95,58] | 99,38% [99,21; 99,52] |
| Controle calmo | 94,95% [94,50; 95,36] | 49,09% [48,11; 50,07] | 90,19% [89,59; 90,76] |
| Controle preciso | 86,09% [85,40; 86,75] | 90,41% [89,82; 90,97] | 5,55% [5,12; 6,02] |
| Controle rápido | 17,58% [16,85; 18,34] | 90,41% [89,82; 90,97] | 2,25% [1,98; 2,56] |
| Largadas que ninguém venceu | 0,00% [0,00; 0,04] | 0,00% [0,00; 0,04] | 0,42% [0,31; 0,57] |

- **As três dão para vencer.** O controle ajustado é a mesma lei, com os ganhos refeitos para elas, e lê as mesmas 20 variáveis que a IA.
- **No duelo, a IA vence mais.** Contra o controle ajustado, ela ganha 72,11% [71,60; 72,61] dos duelos nas três provas: no mar e no motor, chega antes.
- **Estas provas não entram na média dos 12.** Escolhi a dificuldade em voos de treino, de propósito, para separar os pilotos.

### Por que duas redes

Tentei três vezes ter uma rede só para tudo, e nenhuma passou nas regras que escrevi antes de cada teste. Quem aprende a ter cautela nas provas difíceis tem cautela em todas, e nos 12 desafios isso só custa tempo. A rede não sabe em que prova está, mas o jogo sabe. Então cada rede voa só onde é boa.

A segunda rede é a melhor de 138 guardadas ao longo de seis treinos, escolhida em voos separados do teste. O número é dela, e não do método: com a melhor de cada treino, a média de três treinos é 90,21% ± 0,52 [88,93; 91,50], contra 97,93% ± 0,18 [97,48; 98,39] de três ajustes do controle [[D22]](artigo/README.md#dados). E ela não serve para tudo: nos 12 desafios concluiria 93,82% [93,68; 93,96] dos voos, contra 99,72% [99,69; 99,75] da primeira.

---

## Como cheguei aqui

A primeira versão usava um algoritmo genético e travou: na missão mais simples, com um alvo só, concluía 26,5% [23,9; 29,3] dos voos, e mais treino não ajudava. Em vez de insistir, medi por que ela falhava.

| O que a medição mostrou | O que mudei |
|---|---|
| Longe do alvo, a rede recebia sempre os mesmos números | Observação nova, de 20 variáveis, sem teto |
| A IA decidia 50 vezes por segundo, mas só "enxergava" 4 s à frente | 10 decisões por segundo e horizonte de cerca de 50 s |
| Nas fases mais altas, o vento empurrava num eixo que a IA não via nem controlava | Voo no plano da tela, e uma busca que mede quantas largadas têm solução |
| O simulador original era lento demais para experimentar | O mesmo jogo compilado e em lote, 1,31 ± 0,10 mil [1,24; 1,38] vezes mais rápido [[D23]](artigo/README.md#dados) |
| Com horizonte maior, a IA passou a pairar ao lado do alvo até o tempo acabar | Incentivo mais forte nos últimos metros |
| Cada tarefa tinha o seu modelo | Uma rede para os 12 desafios |

### Como garanto os números

- **Sementes separadas** para treinar, para escolher o modelo e para testar. O teste não escolhe nenhuma rede. Mas ele julgou, por regras escritas antes, se cada método novo entrava no jogo, e por isso foi consultado mais de uma vez.
- **10.000 voos por desafio**, com intervalo de Wilson [[24]](artigo/README.md#ref-24). Entre treinos e entre ajustes do controle, média, desvio-padrão e intervalo t de Student [[27]](artigo/README.md#ref-27).
- **O simulador rápido é idêntico ao jogo**, passo a passo, e um teste automático reprova qualquer diferença.
- **739 testes automáticos**, inclusive um que recusa percentual publicado sem erro ou sem dado de origem. Para conferir esta página, rode `python artigo/conferir.py`.

---

## O jogo

### Jogue contra a IA

**[▶ Jogar agora no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)**, sem instalar nada, no computador ou no celular.

![A escolha do desafio e um duelo no simulador aberto](assets/simulador.gif)

> O [simulador aberto](simulador/README.md) tem três opções: Solo Play, Vs I.A. e Exit. Você escolhe a dificuldade e o desafio, e a IA voa ao seu lado, um pouco transparente. Neste vídeo, em velocidade real, quem aperta as teclas do P1 é um piloto automático de teste. Escolhi um duelo que ele vence.

### O jogo completo

Dá para jogar 15 provas, os 12 desafios e as três difíceis, assistir à IA ou duelar com ela em tela dividida. Os vídeos rodam a 2x e mostram os primeiros voos do teste em cada prova, sem escolher os mais bonitos. Em todos os desafios o motor gasta combustível.

![A mesma largada com o melhor modelo de julho e com a IA atual](assets/julho_x_agora.gif)

> **Antes e depois:** os três primeiros voos do teste no pouso clássico. Mesma largada e mesmo vento; à esquerda, o melhor modelo de julho nessa prova; à direita, a IA atual. Julho pousa um, em 37,1 s, e perde dois. A IA atual pousa os três, entre 10,5 e 13,9 s. São voos de exemplo, e não médias.

![Missão impossível: cinco alvos no meio da tempestade e pouso numa barca à deriva](assets/impossivel.gif)

> **Missão impossível:** decolar, acertar cinco alvos na ordem no meio de uma tempestade e pousar numa barca à deriva. A IA nunca treinou essa combinação e conclui 99,81% [99,70; 99,88] dos voos.

![Tempestade, de cabeça para baixo, voo rasante e tanque no fim](assets/desafios.gif)

> **Quatro desafios:** tempestade, de cabeça para baixo, voo rasante e tanque no fim. No último, o difícil não é a falta de combustível: com um décimo do tanque ou menos, o foguete fica tão leve que o motor, no mínimo, empurra de 3 a 4 vezes o peso. Pairar é impossível. A IA desce em pulsos: acende o motor 13,0 ± 1,3 vezes por voo e gasta 9,41% ± 1,20 [9,39; 9,43] do que tinha.

![A mesma largada com a IA em quatro momentos do treino](assets/evolucao.gif)

> **A IA aprendendo:** a mesma largada com a rede aos 1, 2 e 3 minutos de treino e com ela pronta. Neste voo, as três primeiras pairam até o tempo acabar; a pronta pousa em 8,3 s. É um voo de exemplo, e não uma média.

![A primeira falha da IA no Caos](assets/falha.gif)

> **Quando ela falha:** a primeira falha no Caos é o voo 16 do teste. O foguete nasce quase de cabeça para baixo, caindo a 42 m/s e fugindo da barca a 29 m/s, e sai do campo de voo antes de conseguir voltar.

---

## Limites

- **O voo é no plano da tela.** As equações têm 6 graus de liberdade, o jogo usa 3.
- **Os 12 desafios já não separam a IA de um bom controle clássico.** As três provas difíceis separam, e nelas o controle ajustado ainda ganha. A dificuldade delas foi escolhida para a primeira rede perder.
- **A IA do jogo são duas redes, e nenhuma sabe em que prova está.** Quem escolhe é o jogo, pelo nome da prova. Num foguete de verdade, alguém teria de saber antes que o motor vai falhar.
- **"Nunca treinou" quer dizer combinação nova de condições**, no mesmo simulador. Não é outra física.
- **O desafio mais difícil é o Caos**, com 98,45% [98,19; 98,67]. São 155 falhas em 10.000 voos: 80 na água, 50 fora do campo de voo, 13 com o foguete inclinado, 6 na borda da barca e 6 por batida forte. Em percentual: 0,80% [0,64; 0,99], 0,50% [0,38; 0,66], 0,13% [0,08; 0,22], 0,06% [0,03; 0,13] e 0,06% [0,03; 0,13] [[D1]](artigo/README.md#dados).
- **Nem todo treino sai igual.** Na maratona, as três sementes vão de 96,54% [96,16; 96,88] a 99,96% [99,90; 99,98].

---

## Arquitetura

```mermaid
flowchart LR
    A["23 ou 26 cenários<br/>currículo automático"] --> B["Simulador em lote<br/>1.024 foguetes"]
    B -- "20 variáveis" --> C["Rede<br/>20-128-128-10"]
    C -- "motor e inclinação<br/>10 vezes por segundo" --> B
    B -- "recompensa" --> D["PPO + Adam"]
    D -- "atualiza" --> C
    C --> E["Seleção<br/>sementes próprias"]
    E --> F["Teste<br/>10.000 voos por desafio"]
    F --> G["Jogo<br/>uma rede para os 12 desafios<br/>outra para as três provas difíceis"]
```

---

## Tecnologias

Python, PyTorch [[21]](artigo/README.md#ref-21), Stable-Baselines3 [[20]](artigo/README.md#ref-20), Numba [[14]](artigo/README.md#ref-14), NumPy [[22]](artigo/README.md#ref-22), Gymnasium [[15]](artigo/README.md#ref-15), pygame, Matplotlib, pytest.

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

## Licença

**All Rights Reserved** — código-fonte do projeto em repositório privado. A exceção é a pasta [simulador](simulador/), que é código aberto com [licença MIT](simulador/LICENSE).

> Interessado no código ou em uma demonstração? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
