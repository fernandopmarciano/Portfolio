# Rocket Landing RL

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

> Uma rede neural de 20 mil parâmetros aprendeu do zero, em menos de uma hora num PC comum e sem GPU, a pousar um foguete numa barca, caçar alvos no ar e cumprir missões inteiras.

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![Algoritmo](https://img.shields.io/badge/PPO-multitarefa-ee4c2c)](#ficha-técnica)
[![Estatística](https://img.shields.io/badge/IC%2095%25-em%20toda%20medida-brightgreen)](#resultados)
[![Testes](https://img.shields.io/badge/testes-610-brightgreen)](#como-garanto-os-números)
[![Versão](https://img.shields.io/badge/vers%C3%A3o-0.12.0-informational)](#)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#licença)

| 99,68% [99,65; 99,71] | 99,42% ± 0,29 [98,69; 100,00] | 50 a 56 minutos | cerca de 1.600 vezes |
|:---:|:---:|:---:|:---:|
| dos voos concluídos, na média de 12 desafios (IC 95%) | na média de 3 treinos do zero: o resultado se repete (± desvio, IC 95%) | de treino, sem GPU | mais rápido que o simulador original, núcleo contra núcleo |

---

## Ficha técnica

| Item | O que usei |
|---|---|
| **Problema** | Controlar um foguete com física de 6 graus de liberdade: pousar, caçar alvos e cumprir missões |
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

A comparação é dura com a versão nova: em cada desafio, **uma única rede** enfrenta o melhor dos seis modelos da versão anterior. Na média, o melhor modelo antigo concluía 37,69% [36,83; 38,56] dos voos, e a rede atual conclui 99,68% [99,65; 99,71].

**Funciona no que nunca viu.** Três desafios têm combinações que não existem no treino:

| Desafio fora do treino | IA do jogo [IC 95%] | Três treinos: média ± desvio [IC 95%] |
|---|---|---|
| Tempestade: chegar de longe com vento forte e rajadas (no treino, vento forte só em descidas) | 100,00% [99,96; 100,00] | 100,00% ± 0,00 [99,99; 100,00] |
| Maratona: 10 alvos e o pouso, gastando combustível (no treino, no máximo 3 alvos) | 99,96% [99,90; 99,98] | 98,67% ± 1,86 [94,05; 100,00] |
| Missão impossível: 5 alvos com tempestade e barca à deriva (no treino, missões sem vento) | 100,00% [99,96; 100,00] | 99,35% ± 0,65 [97,74; 100,00] |

**O método repete.** Três treinos do zero, com sementes diferentes, chegam a 99,42% ± 0,29 [98,69; 100,00] na média dos 12 desafios (média ± desvio-padrão [IC 95%]). A IA do jogo é a melhor deles numa prova de seleção separada do teste.

![Curva de aprendizado de três treinos independentes](assets/treino_pt.png)

---

## Como cheguei aqui

A primeira versão usava um algoritmo genético e travou: na missão mais simples, com um alvo só, concluía 26,5% [23,9; 29,3] dos voos, e mais treino não ajudava. Em vez de insistir, medi por que ela falhava.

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
- **610 testes automáticos**, inclusive um que recusa percentual publicado sem erro ou sem dado de origem.

---

## O jogo

Dá para jogar os 12 desafios, assistir à IA ou duelar com ela em tela dividida.

![Missão impossível: cinco alvos no meio da tempestade e pouso numa barca à deriva](assets/impossivel.gif)

> **Missão impossível:** decolar, acertar cinco alvos na ordem no meio de uma tempestade e pousar numa barca à deriva. A IA nunca treinou essa combinação e conclui 100,00% [99,96; 100,00] dos voos.

![Tempestade, de cabeça para baixo, voo rasante e tanque no fim](assets/desafios.gif)

> **Quatro desafios:** tempestade, largada de cabeça para baixo, voo rasante e combustível para uma única frenagem. Primeiro voo de cada um, sem escolher o melhor.

![A mesma largada com a IA em momentos diferentes do treino](assets/evolucao.gif)

> **A IA aprendendo:** a mesma largada com a rede em momentos diferentes do treino.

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
