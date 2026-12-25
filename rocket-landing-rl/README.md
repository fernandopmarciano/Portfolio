# Rocket Landing RL

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

> Uma rede neural de 20 mil parâmetros aprendeu do zero, em menos de uma hora num PC comum e sem GPU, a pousar um foguete numa barca, caçar alvos no ar e cumprir missões inteiras.

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![Algoritmo](https://img.shields.io/badge/PPO-multitarefa-ee4c2c)](#ficha-técnica)
[![Estatística](https://img.shields.io/badge/IC%2095%25-em%20toda%20medida-brightgreen)](#resultados)
[![Testes](https://img.shields.io/badge/testes-635-brightgreen)](#como-garanto-os-números)
[![Versão](https://img.shields.io/badge/vers%C3%A3o-0.12.1-informational)](#)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#licença)

| 99,72% [99,69; 99,75] | 99,49% ± 0,27 [98,82; 100,00] | 50 a 56 minutos | cerca de 1.600 vezes |
|:---:|:---:|:---:|:---:|
| dos voos concluídos, na média de 12 desafios (IC 95%) | na média de 3 treinos do zero: o resultado se repete (± desvio, IC 95%) | de treino, sem GPU | mais rápido que o simulador original, núcleo contra núcleo |

---

## Ficha técnica

| Item | O que usei |
|---|---|
| **Problema** | Controlar um foguete no plano da tela: pousar, caçar alvos e cumprir missões |
| **Física** | Corpo rígido com arrasto, vento e rajadas, motor que só regula de 0,4 a 1,0 da força e massa que cai com o combustível. As equações têm 6 graus de liberdade; o voo usa 3, dois de posição e um de rotação |
| **Tipo de treinamento** | Aprendizado por reforço profundo, *model-free*, *on-policy* e multitarefa: 23 cenários ao mesmo tempo |
| **Algoritmo** | PPO (*Proximal Policy Optimization*) com GAE, em PyTorch e Stable-Baselines3 |
| **Rede** | Ator-crítico, duas MLPs com ativação tanh. Ator 20 → 128 → 128 → 10, com 20.490 parâmetros. Crítico 20 → 128 → 128 → 1, com 19.329, usado só no treino |
| **Entrada** | 20 variáveis: distância e velocidade até o objetivo, atitude, rotação, relação empuxo/peso, objetivo atual e o seguinte |
| **Saída** | 5 níveis de motor × 5 níveis de inclinação, 10 decisões por segundo |
| **Otimização** | Adam, taxa de aprendizado de 5·10⁻⁴ com queda linear, minilotes de 4.096, 4 épocas por coleta, norma do gradiente limitada a 0,5 |
| **Hiperparâmetros** | clip 0,2 · λ 0,95 · γ 0,998 · KL alvo 0,03 · entropia de 0,01 a 0,0005 |
| **Recompensa** | *Shaping* por potencial (Ng et al., 1999), bônus por objetivo cumprido e multa proporcional à força da batida |
| **Generalização** | Currículo automático, com mais voos no que a IA está aprendendo, e *domain randomization* de vento, combustível, barca e largada |
| **Simulador** | Próprio, integrador RK4 a 50 Hz, compilado com Numba: 1.024 foguetes em paralelo, cerca de 5 milhões de passos por segundo |
| **Escala** | 40 milhões de decisões por treino, ou 46 dias de voo simulados em 50 a 56 minutos |
| **Hardware** | Um Ryzen 5 5600G, sem GPU |

---

## Resultados

![Voos concluídos em cada um dos 12 desafios: melhor modelo de julho contra a IA atual, com IC 95%](assets/resultados_pt.png)

**O que conta como voo concluído.** Pouso: as pernas ou o motor tocam a barca a menos de 5 m/s na vertical e de 8 m/s no total, com menos de 10° de inclinação e de 15°/s de rotação, a pelo menos 5 m da borda. Alvo: alguma parte do foguete chega a 8 m do centro dele. Missão: todos os alvos, na ordem, e o pouso. Qualquer outro fim é falha, inclusive o tempo esgotado.

Julho é a versão anterior: seis modelos, um para cada estilo de voo. A IA atual é **uma única rede** para tudo.

| Comparação, em voos concluídos | Julho | IA atual |
|---|---|---|
| Os 12 desafios, com o melhor de julho em cada um | 36,42% [35,82; 37,04] | **99,72% [99,69; 99,75]** |
| Só os 5 desafios que julho treinou, com o melhor de julho em cada um | 61,27% [60,31; 62,22] | **99,88% [99,85; 99,91]** |
| Os mesmos 5, nas condições do treino de julho: tanque parado em 4 deles | 66,18% [64,86; 67,48] | **99,98% [99,97; 99,99]** |
| Os 12 desafios, com um modelo só para tudo | 28,35% [27,79; 28,93] | **99,72% [99,69; 99,75]** |

O melhor de julho é escolhido no próprio teste, o que favorece julho. Já sete dos 12 desafios não existiam no treino dele, e nos outros ele quase sempre treinou sem gastar combustível: a terceira linha é a comparação mais justa.

**Funciona no que nunca treinou.** Três desafios têm combinações que não existem no treino da IA atual:

| Desafio fora do treino | IA do jogo [IC 95%] | Três treinos: média ± desvio [IC 95%] |
|---|---|---|
| Tempestade: chegar de longe com vento forte e rajadas (no treino, vento forte só em descidas) | 100,00% [99,96; 100,00] | 100,00% ± 0,00 [99,99; 100,00] |
| Maratona: 10 alvos e o pouso com um tanque só (no treino, no máximo 3 alvos) | 99,96% [99,90; 99,98] | 98,67% ± 1,86 [94,05; 100,00] |
| Missão impossível: 5 alvos com tempestade e barca à deriva (no treino, missões sem vento) | 99,81% [99,70; 99,88] | 99,25% ± 0,68 [97,57; 100,00] |

**O método repete.** Três treinos do zero, com sementes diferentes, chegam a 99,49% ± 0,27 [98,82; 100,00] na média dos 12 desafios (média ± desvio-padrão [IC 95%]). A IA do jogo é a melhor deles numa prova de seleção separada do teste.

![Curva de aprendizado de três treinos independentes](assets/treino_pt.png)

---

## Como cheguei aqui

A primeira versão usava um algoritmo genético e travou: na missão mais simples, com um alvo só, concluía 26,5% [23,9; 29,3] dos voos, e mais treino não ajudava. Em vez de insistir, medi por que ela falhava.

| O que a medição mostrou | O que mudei |
|---|---|
| Longe do alvo, a rede recebia sempre os mesmos números | Observação nova, de 20 variáveis, sem teto |
| A IA decidia 50 vezes por segundo, mas só "enxergava" 4 s à frente | 10 decisões por segundo e horizonte de cerca de 50 s |
| Nas fases mais altas, o vento empurrava num eixo que a IA não via nem controlava | Voo no plano da tela, e uma busca que mede quantas largadas têm solução |
| O simulador original era lento demais para experimentar | O mesmo jogo compilado e em lote, cerca de 1.600 vezes mais rápido |
| Com horizonte maior, a IA passou a pairar ao lado do alvo até o tempo acabar | Incentivo mais forte nos últimos metros |
| Cada tarefa tinha o seu modelo | Uma rede para tudo |

### Como garanto os números

- **Sementes separadas** para treinar, para escolher o modelo e para testar. O teste não participa de nenhuma escolha.
- **10.000 voos por desafio**, com intervalo de Wilson. Entre treinos, média, desvio-padrão e intervalo t de Student.
- **O simulador rápido é idêntico ao jogo**, passo a passo, e um teste automático reprova qualquer diferença.
- **635 testes automáticos**, inclusive um que recusa percentual publicado sem erro ou sem dado de origem.

---

## O jogo

Dá para jogar os 12 desafios, assistir à IA ou duelar com ela em tela dividida. Os vídeos rodam a 2x e mostram os primeiros voos do teste em cada prova, sem escolher os mais bonitos. Em todos os desafios o motor gasta combustível.

![A mesma largada com o melhor modelo de julho e com a IA atual](assets/julho_x_agora.gif)

> **Antes e depois:** os três primeiros voos do teste no pouso clássico. Mesma largada e mesmo vento; à esquerda, o melhor modelo de julho nessa prova; à direita, a IA atual. Julho pousa um, em 37,1 s, e perde dois. A IA atual pousa os três, entre 10,5 e 13,9 s.

![Missão impossível: cinco alvos no meio da tempestade e pouso numa barca à deriva](assets/impossivel.gif)

> **Missão impossível:** decolar, acertar cinco alvos na ordem no meio de uma tempestade e pousar numa barca à deriva. A IA nunca treinou essa combinação e conclui 99,81% [99,70; 99,88] dos voos.

![Tempestade, de cabeça para baixo, voo rasante e tanque no fim](assets/desafios.gif)

> **Quatro desafios:** tempestade, de cabeça para baixo, voo rasante e tanque no fim. No último, o difícil não é a falta de combustível: com um décimo do tanque ou menos, o foguete fica tão leve que o motor, no mínimo, empurra de 3 a 4 vezes o peso. Pairar é impossível. A IA desce em pulsos: acende o motor 13,0 ± 1,3 vezes por voo e gasta 9,41% ± 1,20 [9,39; 9,43] do que tinha.

![A mesma largada com a IA em quatro momentos do treino](assets/evolucao.gif)

> **A IA aprendendo:** a mesma largada com a rede aos 1, 2 e 3 minutos de treino e com ela pronta. Neste voo, as três primeiras pairam até o tempo acabar; a pronta pousa em 8,3 s.

![A primeira falha da IA no Caos](assets/falha.gif)

> **Quando ela falha:** a primeira falha no Caos é o voo 16 do teste. O foguete nasce quase de cabeça para baixo, caindo a 42 m/s e fugindo da barca a 29 m/s, e sai do campo de voo antes de conseguir voltar.

---

## Limites

- **O voo é no plano da tela.** As equações têm 6 graus de liberdade, o jogo usa 3.
- **A IA lê o estado exato do foguete**, sem ruído de sensor nem atraso.
- **"Nunca treinou" quer dizer combinação nova de condições**, no mesmo simulador. Não é outra física.
- **O desafio mais difícil é o Caos**, com 98,45% [98,19; 98,67]. São 155 falhas em 10.000 voos: 80 na água, 50 fora do campo de voo, 13 com o foguete inclinado, 6 na borda da barca e 6 por batida forte.
- **Nem todo treino sai igual.** Na maratona, as três sementes vão de 96,54% [96,16; 96,88] a 99,96% [99,90; 99,98].

---

## Arquitetura

```mermaid
flowchart LR
    A["23 cenários<br/>currículo automático"] --> B["Simulador em lote<br/>1.024 foguetes"]
    B -- "20 variáveis" --> C["Rede<br/>20-128-128-10"]
    C -- "motor e inclinação<br/>10 vezes por segundo" --> B
    B -- "recompensa" --> D["PPO + Adam"]
    D -- "atualiza" --> C
    C --> E["Seleção<br/>sementes próprias"]
    E --> F["Teste<br/>10.000 voos por desafio"]
    F --> G["Jogo"]
```

---

## Tecnologias

Python, PyTorch, Stable-Baselines3, Numba, NumPy, Gymnasium, pygame, Matplotlib, pytest.

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

## Licença

**All Rights Reserved** — código-fonte em repositório privado.

> Interessado no código ou em uma demonstração? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
