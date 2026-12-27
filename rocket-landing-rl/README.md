# Aprendizado por reforço multitarefa para pouso de foguete em simulação: comparação com controle clássico

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/) · 26 de dezembro de 2026 · versão 0.18.0 do projeto

**[Jogo no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)** · **[Simulador aberto](simulador/README.md)** · **[Dados](#dados)**

> Relatório técnico, sem revisão por pares. Citações: **[n]**, bibliografia; **[D]**, [arquivos de dados](#dados); **S**, [código do simulador](simulador/). Toda medida é apresentada como estimativa ± margem do IC 95% (seção 3.7).

## Resumo

**Contexto.** O pouso propulsivo de foguetes é resolvido, em geral, por otimização com um modelo do veículo. 

**Objetivo.** Avaliar o desempenho de uma rede neural pequena, treinada sem placa de vídeo em um simulador de física simplificada, e compará-lo ao de um controlador clássico ajustado para as mesmas tarefas. 

**Método.** Uma política de 20.490 parâmetros foi treinada com PPO em 23 cenários simultâneos (PPO-MT23), em três treinos independentes, e avaliada em 12 desafios com 10.000 voos cada, em sementes não usadas no treino nem na seleção. 

**Resultados.** O modelo selecionado, PPO-MT23-s1, obteve taxa de sucesso de 99,72% ± 0,03%, e o controlador CC-P, 99,93% ± 0,02%. Entre três treinos e três ajustes do controlador, a diferença média foi de −0,40 ± 0,69 p.p., não significativa. Em três desafios com perturbação, ausentes do treino, o PPO-MT23-s1 obteve 34,55% ± 0,54%; o PPO-MT26b-sel, treinado com eles, 91,42% ± 0,32%; e o controlador CC-X, 98,19% ± 0,16%. **Conclusão.** A política aprendida tem desempenho próximo ao do controlador clássico nas condições de treino, mas não o supera em taxa de sucesso e perde desempenho sob perturbações não treinadas.

**Palavras-chave:** aprendizado por reforço; PPO; multitarefa; pouso de foguete; controle clássico; avaliação estatística.

![Método: treinamento, seleção e avaliação](figuras/metodo_pt.png)

**Figura 1.** Método. (a) Treinamento: a política recebe 20 variáveis do simulador e escolhe a ação; a recompensa alimenta o PPO, que atualiza os pesos (seções 3.1 a 3.5). O peso de cada cenário depende da sua taxa de sucesso recente, p. (b) Seleção e avaliação do PPO-MT23-s1 e do CC-P, com as mesmas faixas de sementes nos dois métodos (seções 3.6 e 3.7). O PPO-MT26b-sel e o CC-X seguem fluxo semelhante, nos três desafios com perturbação.

## 1. Introdução

O pouso de um foguete com o próprio motor é um problema de controle com combustível escasso, empuxo limitado e uma única tentativa [[1]](#ref-1). A solução de referência é a orientação por otimização convexa, que calcula a trajetória a partir de um modelo do veículo [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4). No aprendizado por reforço profundo [[30]](#ref-30), a política é obtida por tentativa em simulação, abordagem já aplicada ao pouso planetário com seis graus de liberdade [[5]](#ref-5).

Este trabalho estuda uma versão simplificada do problema, em um simulador de jogo inspirado no primeiro estágio do Falcon 9 [[31]](#ref-31). Os parâmetros do veículo são valores do jogo, e não estimativas do foguete real. São investigadas três questões:

1. **Q1.** Uma única rede pequena aprende tarefas distintas (pouso, interceptação de alvos e missões)?
2. **Q2.** Seu desempenho supera o de um controlador clássico ajustado para as mesmas tarefas?
3. **Q3.** Como o desempenho varia sob perturbações ausentes do treino?

**Contribuições.** (i) Avaliação com 10.000 voos por desafio, três treinos independentes e IC 95% em toda medida; (ii) comparação com controladores clássicos nas mesmas condições iniciais; (iii) registro dos resultados negativos, julgados por critérios definidos antes de cada teste; (iv) [simulador aberto](simulador/) com os modelos avaliados.

## 2. Trabalhos relacionados

**Orientação para o pouso.** Açıkmeşe e Ploen formularam a descida propulsada em Marte como programação convexa [[2]](#ref-2). A abordagem foi estendida para minimizar o erro de pouso [[3]](#ref-3) e para tratar limites não convexos do motor e da inclinação sem perda [[4]](#ref-4). O controle clássico deste trabalho não resolve otimização em voo; a comparação da seção 4 não se estende a esses métodos.

**Aprendizado por reforço no pouso.** Gaudet, Linares e Furfaro treinaram uma política para pouso planetário com seis graus de liberdade [[5]](#ref-5). Aqui o voo usa três graus, e as tarefas incluem alvos no ar e missões.

**Treino em muitos cenários.** Variar o simulador a cada voo é a ideia do *domain randomization*, proposto para levar redes da simulação ao mundo real [[6]](#ref-6). Escolher a ordem ou a frequência das tarefas é aprendizado por currículo [[7]](#ref-7), [[8]](#ref-8). Simular muitos agentes em paralelo encurta o treino de horas para minutos [[9]](#ref-9). Este trabalho combina as três técnicas, sem avaliar transferência para um veículo real.

**Neuroevolução.** Algoritmos genéticos podem treinar redes profundas em tarefas de reforço [[10]](#ref-10). Quatro dos modelos de referência deste trabalho foram obtidos assim.

**Avaliação.** Resultados de aprendizado por reforço variam muito com a semente e com detalhes de implementação [[11]](#ref-11), e poucas repetições pedem intervalos, além de médias [[12]](#ref-12). O protocolo da seção 3.7 segue essas recomendações.

## 3. Método

### 3.1 Simulador

O estado é integrado com Runge-Kutta de quarta ordem [[32]](#ref-32) a cada 0,02 s. As equações originais têm seis graus de liberdade, e o jogo usa três: posição horizontal, altura e uma rotação. O foguete tem 42,6 m, 2 t de massa seca e até 18 t de combustível. O motor regula de 40% a 100% da força, ou fica apagado, e gasta massa. Há arrasto e sustentação, com densidade do ar que cai exponencialmente com a altura a partir do valor padrão ao nível do mar [[33]](#ref-33), vento médio com perfil logarítmico [[34]](#ref-34) e rajadas por um processo de Ornstein-Uhlenbeck [[13]](#ref-13). Todas as constantes estão no código [S: [fisica.py](simulador/foguete/fisica.py)].

Para o treino, o mesmo jogo foi compilado com Numba [[14]](#ref-14) e roda 1.024 foguetes em paralelo. Num núcleo só, faz 1310 ± 72 vezes mais passos por segundo que o ambiente original (média de 10 repetições) [[D23]](#dados). No ambiente original, com interface Gymnasium [[15]](#ref-15), o PPO-MT23-s1 concluiu 99,58% ± 0,80% de 720 voos [[D9]](#dados), resultado compatível com o da Tabela 3.

### 3.2 Tarefas e critério de sucesso

A Tabela 1 apresenta os 12 desafios padrão e os três desafios com perturbação. As condições iniciais são sorteadas nas faixas indicadas.

**Tabela 1.** Condições iniciais por desafio. \* Combinação ausente do treino do PPO-MT23. Fonte: [S: [desafios.py](simulador/foguete/desafios.py)].

| Desafio | Altitude (m) | Queda (m/s) | Vento + rajada (m/s) | Tanque (% do cheio) | Particularidade |
|---|---|---|---|---|---|
| Pouso clássico | 150–350 | 12–35 | 0–3 + 0–1 | 70–100 | – |
| Chegada veloz | 240–300 | 8–20 | 0 | 75–100 | – |
| Voo rasante | 40–90 | 0–8 | 0 | 75–100 | – |
| Tempestade \* | 240–300 | 8–20 | 8–14 + 4–8 | 75–100 | – |
| De cabeça para baixo | 400–550 | 0–25 | 0 | 75–100 | invertido ±54° |
| Barca à deriva | 240–300 | 8–20 | 0 | 75–100 | barca a 2–4 m/s |
| Tanque no fim | 300–450 | 10–40 | 0 | 5–10 | – |
| Caça ao alvo | 60–120 | −5–5 | 0 | 70–100 | – |
| Missão 3 alvos | – | – | 0 | 85–100 | 3 alvos |
| Maratona 10 alvos \* | – | – | 0 | 100 | 10 alvos |
| Missão impossível \* | – | – | 8–14 + 4–8 | 85–100 | 5 alvos; barca a 1–3 m/s |
| Caos | 150–600 | −10–50 | 0–6 + 0–3 | 60–100 | qualquer atitude |
| Mar agitado | 240–300 | 8–20 | 0 | 75–100 | convés ±3–4 m, a cada 4–5 s |
| Alvo em movimento | 60–120 | −5–5 | 0 | 70–100 | círculo de 60–80 m, volta em 10–14 s |
| Motor falhando | 150–350 | 12–35 | 0–3 + 0–1 | 70–100 | apagões de 0,3–0,5 s, a cada 3–5 s |

Um **pouso** vale quando pernas ou motor tocam a barca a menos de 5 m/s na vertical e de 8 m/s no total, com menos de 10° de inclinação e de 15°/s de rotação, a pelo menos 5 m da borda. Um **alvo** vale quando alguma parte do foguete chega a 8 m do centro dele. Uma **missão** exige todos os alvos, na ordem, e o pouso. Qualquer outro fim é falha, inclusive o tempo esgotado [S: [voo.py](simulador/foguete/voo.py)].

### 3.3 Rede, observação e ação

A política é uma rede de duas camadas ocultas de 128 neurônios com ativação tanh: 20 → 128 → 128 → 10, com 20.490 parâmetros. O crítico tem o mesmo tamanho (19.329 parâmetros) e só existe no treino. As 20 entradas são distâncias ao objetivo em duas escalas, velocidades em duas escalas, seno e cosseno da inclinação, rotação, relação entre peso e empuxo, motor atual, tipo de objetivo, posição do objetivo seguinte e um relógio de tempo sem descer. O relógio só funciona no começo do treino (seção 3.5). Na seleção, no teste e no jogo ele vale sempre zero, e a rede voa com 19 entradas úteis. As distâncias passam por arco-seno hiperbólico, que distingue bem os valores pequenos sem cortar os grandes. As 10 saídas escolhem um de cinco níveis de motor e um de cinco de rotação. A rede decide 10 vezes por segundo e, no teste, usa sempre a ação mais provável [S: [pilotos.py](simulador/foguete/pilotos.py)].

### 3.4 Recompensa

A recompensa combina um termo de potencial, custos pequenos por decisão e um valor no fim do voo. O termo de potencial segue Ng, Harada e Russell, que provaram que essa forma não muda a política ótima [[16]](#ref-16). Nas missões, essa garantia é parcial, como descrito no fim da seção:

```math
r_t = \gamma\,\Phi(s_{t+1}) - \Phi(s_t) - 0{,}006 - 0{,}012\,|\omega| - 0{,}006\,n_t - 0{,}02\,c_t + R_{\mathrm{fim}}
```

em que $`\omega`$ é a rotação (rad/s), $`n_t`$ conta quantos dos dois comandos mudaram e $`c_t`$ vale 1 na caça a alvos e 0 no pouso. O potencial é

```math
\Phi = -\frac{4d}{d+100} - \frac{4d}{d+20} - \left[\,2\,\min\!\left(\max\!\left(\frac{v-1-\sqrt{5d}}{20},\,0\right),\,2\right) + \max\!\left(1-\frac{h}{60},\,0\right)\min(|\psi|,1)\right]_{\mathrm{pouso}}
```

com $`d`$ a distância ao objetivo (m), $`v`$ a velocidade em relação ao convés (m/s), $`h`$ a altura sobre ele (m) e $`\psi`$ a inclinação (rad). O termo entre colchetes só existe no pouso. No fim do voo, $`R_{\mathrm{fim}}`$ é:

- pouso ou missão: $`10 + 5q`$, em que $`q`$ vai de 0 a 1 e mede a suavidade, a centralização e o prumo;
- alvo: $`5`$, também para cada alvo intermediário de uma missão, sem encerrar o voo;
- batida: $`-(10 + 4\min(|\Delta x|/100,\,1) + 3\min(v/30,\,1))`$, para que errar por pouco custe menos;
- saída do campo de voo ou tanque vazio: $`-17`$;
- 3 s sem descer, regra que só vale no começo do treino: $`-14`$.

O fim do tempo não é punido: é tratado como interrupção, com o valor estimado pelo crítico [[35]](#ref-35).

**Limite da garantia.** Quando a rede acerta um alvo intermediário, o potencial dele é encerrado em zero, e o do objetivo seguinte começa a contar já do seu próprio valor. A fórmula acima perde, nesse passo, o termo $`\gamma\,\Phi(s_{t+1})`$. Como $`\Phi`$ é negativo, isso equivale a um prêmio extra por alvo, maior quanto mais longe estiver o próximo objetivo. Portanto, nas missões não há garantia de que a política ótima seja a mesma da recompensa sem o potencial. Esse efeito não foi medido.

### 3.5 Treino

O algoritmo é o PPO [[17]](#ref-17) com estimativa generalizada de vantagem [[18]](#ref-18) e otimizador Adam [[19]](#ref-19), na implementação do Stable-Baselines3 [[20]](#ref-20) sobre PyTorch [[21]](#ref-21) e NumPy [[22]](#ref-22).

| Hiperparâmetro | Valor | Hiperparâmetro | Valor |
|---|---|---|---|
| Decisões por treino | 40 milhões | Desconto γ | 0,998 (0,9995 no PPO-MT26b) |
| Foguetes em paralelo | 1.024 | λ do GAE | 0,95 |
| Decisões por coleta | 64 por foguete | Corte do PPO | 0,2 |
| Épocas por coleta | 4 | KL alvo | 0,03 |
| Minilote | 4.096 | Entropia | 0,01 → 0,0005 |
| Taxa de aprendizado | 5·10⁻⁴, queda linear | Norma máxima do gradiente | 0,5 |

O desconto de 0,998 dá um horizonte de $`1/(1-\gamma)`$ = 500 decisões [[30]](#ref-30), ou 50 s. O treino do PPO-MT23 combina 23 cenários; os do PPO-MT26a e do PPO-MT26b, 26. A cada cinco coletas, o peso de cada um passa a ser $`0{,}25 + 4p(1-p)`$, com $`p`$ a taxa de sucesso recente: recebe mais voos o que está sendo aprendido, e nada é abandonado. Durante os primeiros 30% do treino, ficar 3 s sem descer encerra o pouso, o que impede a rede de aprender só a pairar. Num processador Ryzen 5 5600G, sem placa de vídeo, os três treinos do PPO-MT23 levaram 51,6 ± 8,5 minutos, e os seis com 26 cenários, 29,2 ± 2,1 minutos [[D4]](#dados). A causa dessa diferença não foi investigada.

### 3.6 Modelos avaliados

A Tabela 2 define o identificador de cada modelo, usado em todo o texto, nas tabelas, nas figuras e nos vídeos. O sufixo *-s0*, *-s1* ou *-s2* indica o treino; sem sufixo, o identificador designa o método, com seus três treinos.

**Tabela 2.** Identificação dos modelos.

| Identificador | Método | Treino ou ajuste | Uso |
|---|---|---|---|
| **PPO-MT23** | PPO multitarefa, γ = 0,998 | 23 cenários, 3 treinos | Método principal |
| **PPO-MT23-s1** | Idem | Treino s1, o de maior nota de seleção | 12 desafios padrão |
| **PPO-MT26a** | PPO multitarefa, γ = 0,998 | 26 cenários (23 + 3 com perturbação), 3 treinos | Comparação |
| **PPO-MT26b** | PPO multitarefa, γ = 0,9995 | Os mesmos 26 cenários, 3 treinos | Comparação |
| **PPO-MT26b-sel** | Idem | Treino s1, aos 27,5 milhões de decisões; selecionado entre 138 redes | 3 desafios com perturbação |
| **CC-0** | Controle clássico | Ganhos iniciais, de um ajuste preliminar único | Comparação |
| **CC-P** | Controle clássico | Ajuste para taxa de sucesso | Comparação principal |
| **CC-T** | Controle clássico | Ajuste para taxa de sucesso e tempo de voo | Comparação |
| **CC-X** | Controle clássico | Ajuste nos 3 desafios com perturbação | Comparação principal |
| **GA-L1** | Algoritmo genético | Pouso com aproximação | Referência |
| **GA-L2** | Algoritmo genético | Pouso com posição inicial aleatória | Referência |
| **GA-T1** | Algoritmo genético | Interceptação de um alvo | Referência |
| **GA-M1** | Algoritmo genético | Missão com um alvo | Referência |
| **PPO-T1** | PPO de tarefa única | Interceptação de um alvo | Referência |
| **PPO-M3** | PPO de tarefa única | Missão com três alvos | Referência |

**Controle clássico (CC).** Calcula a velocidade máxima que ainda permite a frenagem, $`v=\sqrt{2ad}`$, converte o erro de velocidade em empuxo e orienta o foguete com um controlador proporcional-derivativo [[36]](#ref-36). Usa as mesmas 20 variáveis, as mesmas 25 ações e a mesma frequência de decisão da rede. Seus 38 ganhos foram ajustados com CMA-ES [[23]](#ref-23) em voos de treino. CC-P, CC-T e CC-X combinam os melhores ganhos de pouso e de interceptação de três ajustes independentes.

**Modelos de referência.** Seis modelos de uma versão anterior do projeto, cada um treinado uma única vez para um tipo de tarefa. Em cada desafio é reportado o melhor deles, escolhido no próprio teste, o que os favorece [[37]](#ref-37).

### 3.7 Avaliação

**Sementes.** Três faixas disjuntas: treino (menores que 1.000.000), seleção (1.000.000 a 1.999.999) e teste (a partir de 2.000.000). Na seleção, PPO-MT23-s0, -s1 e -s2 obtiveram 99,07% ± 0,17%, 99,29% ± 0,15% e 99,23% ± 0,16% [[D3]](#dados).

**Notação.** Toda medida é apresentada como **estimativa ± margem do IC 95%**. Quando o intervalo é assimétrico, a margem é a maior distância entre a estimativa e os seus limites; por isso, a soma pode exceder o máximo da escala. Diferenças são dadas em pontos percentuais (p.p.) e consideradas não significativas quando o IC 95% inclui o zero.

**Intervalos.** Para um modelo, a margem reflete a variação entre voos: intervalo de Wilson [[24]](#ref-24), com melhor cobertura para taxas próximas do máximo [[25]](#ref-25), e método de Newcombe para diferenças [[26]](#ref-26). Para um método, a margem reflete a variação entre os três treinos ou ajustes: intervalo t de Student [[27]](#ref-27) e método de Welch para diferenças [[28]](#ref-28). Quando os três treinos coincidem, usa-se o intervalo de Wilson dos voos somados.

**Tempo de voo.** Média simples dos desafios, calculada sobre os voos concluídos.

**Duelo.** Dois modelos partem da mesma condição inicial. Vence o que conclui o desafio; se ambos concluem, o mais rápido. Diferenças menores que 0,1 s são empates.

**Critérios de adoção.** Cada mudança de método foi julgada por um critério definido antes da medida, com as sementes de teste (seção 6).

## 4. Resultados

### 4.1 Taxa de sucesso nos 12 desafios

**Tabela 3.** Taxa de sucesso por desafio. n = 10.000 voos por desafio e modelo (2.000 nos modelos de referência). Δ: PPO-MT23-s1 − CC-P. \* Combinação de condições ausente do treino do PPO-MT23. † Desafio ausente do treino dos modelos de referência. Dados: [[D1]](#dados), [[D2]](#dados), [[D5]](#dados), [[D7]](#dados).

| Desafio | Melhor referência | CC-P | PPO-MT23-s1 | Δ (p.p.) | PPO-MT23, 3 treinos |
|---|---|---|---|---|---|
| Pouso clássico | 59,80% ± 2,17% (GA-L1) | 100,00% ± 0,04% | 100,00% ± 0,04% | 0,00 ± 0,04 | 100,00% ± 0,01% |
| Chegada veloz | 76,50% ± 1,91% (GA-L1) | 100,00% ± 0,04% | 100,00% ± 0,04% | 0,00 ± 0,04 | 100,00% ± 0,01% |
| Voo rasante | 82,95% ± 1,71% (GA-L2) | 100,00% ± 0,04% | 99,40% ± 0,17% | −0,60 ± 0,17 | 99,68% ± 0,62% |
| Tempestade \* † | 76,05% ± 1,92% (GA-L1) | 100,00% ± 0,04% | 100,00% ± 0,04% | 0,00 ± 0,04 | 100,00% ± 0,01% |
| De cabeça para baixo † | 13,30% ± 1,56% (GA-L2) | 99,67% ± 0,13% | 99,20% ± 0,19% | −0,47 ± 0,22 | 98,97% ± 0,68% |
| Barca à deriva † | 20,15% ± 1,81% (GA-L2) | 100,00% ± 0,04% | 100,00% ± 0,04% | 0,00 ± 0,04 | 100,00% ± 0,01% |
| Tanque no fim † | 0,00% ± 0,19% | 99,98% ± 0,05% | 99,84% ± 0,10% | −0,14 ± 0,10 | 99,94% ± 0,22% |
| Caça ao alvo | 86,55% ± 1,57% (GA-T1) | 100,00% ± 0,04% | 100,00% ± 0,04% | 0,00 ± 0,04 | 100,00% ± 0,01% |
| Missão 3 alvos | 0,55% ± 0,43% (GA-M1) | 100,00% ± 0,04% | 100,00% ± 0,04% | 0,00 ± 0,04 | 99,66% ± 0,90% |
| Maratona 10 alvos \* † | 0,00% ± 0,19% | 100,00% ± 0,04% | 99,96% ± 0,06% | −0,04 ± 0,06 | 98,67% ± 4,62% |
| Missão impossível \* † | 0,00% ± 0,19% | 100,00% ± 0,04% | 99,81% ± 0,11% | −0,19 ± 0,11 | 99,25% ± 1,68% |
| Caos † | 21,25% ± 1,85% (GA-L2) | 99,55% ± 0,15% | 98,45% ± 0,26% | −1,10 ± 0,28 | 97,74% ± 1,54% |
| **Média** | 36,43% ± 0,61% | 99,93% ± 0,02% | 99,72% ± 0,03% | −0,21 ± 0,03 | 99,49% ± 0,68% |

![Taxa de sucesso por desafio](figuras/sucesso_pt.png)

**Figura 2.** Taxa de sucesso por desafio: PPO-MT23-s1, CC-P e o melhor modelo de referência. Barras: IC 95%. Dados: [[D1]](#dados), [[D5]](#dados), [[D7]](#dados).

O PPO-MT23-s1 obteve 99,72% ± 0,03% na média [[D1]](#dados). A diferença para o CC-P não é significativa em sete desafios e favorece o CC-P nos outros cinco; a maior ocorre no Caos, −1,10 ± 0,28 p.p. (Figura 3a).

![Diferença de taxa de sucesso entre PPO e controle clássico](figuras/diferenca_pt.png)

**Figura 3.** Diferença de taxa de sucesso: (a) PPO-MT23-s1 − CC-P nos 12 desafios; (b) PPO-MT26b-sel − CC-X nos desafios com perturbação. Valores negativos favorecem o controle clássico. Barras: IC 95%. Dados: [[D1]](#dados), [[D5]](#dados), [[D10]](#dados), [[D11]](#dados).

**Variação entre treinos.** A média dos três treinos foi de 99,49% ± 0,68% [[D2]](#dados). A maior variação ocorreu na Maratona 10 alvos, em que o treino de menor desempenho obteve 96,54% ± 0,38%.

![Taxa de sucesso durante o treinamento do PPO-MT23](figuras/treinamento_pt.png)

**Figura 4.** Taxa de sucesso durante o treinamento do PPO-MT23, em 14 cenários de avaliação com 200 voos cada. Faixa: IC 95% da média de três treinos. Dados: [[D4]](#dados).

**Combinações ausentes do treino.** Nos três desafios marcados com \*, a média dos três treinos foi de 100,00% ± 0,01% (Tempestade), 98,67% ± 4,62% (Maratona 10 alvos) e 99,25% ± 1,68% (Missão impossível) [[D2]](#dados). São combinações novas de condições já treinadas, no mesmo simulador.

**Modelos de referência.** O melhor em cada desafio obteve 36,43% ± 0,61% na média [[D7]](#dados), mas sete dos 12 desafios não faziam parte do treino deles. Nos cinco restantes, com a massa de combustível constante, como no treino original em quatro deles, a comparação é de 66,18% ± 1,32% contra 99,98% ± 0,02% do PPO-MT23-s1 [[D8]](#dados). Como algoritmo, observação, frequência de decisão e recompensa mudaram em conjunto, o ganho não pode ser atribuído a um fator isolado.

### 4.2 Tempo de voo e duelos

**Tabela 4.** PPO-MT23-s1 e controladores clássicos, média dos 12 desafios. Δ: PPO-MT23-s1 − controlador. Dados: [[D1]](#dados), [[D5]](#dados), [[D6]](#dados).

| Modelo | Taxa de sucesso | Tempo de voo | Δ (p.p.) | PPO vence | PPO perde | Empate |
|---|---|---|---|---|---|---|
| PPO-MT23-s1 | 99,72% ± 0,03% | 24,41 ± 0,03 s | – | – | – | – |
| CC-P | 99,93% ± 0,02% | 27,35 ± 0,03 s | −0,21 ± 0,03 | 81,98% ± 0,22% | 15,23% ± 0,20% | 2,79% ± 0,09% |
| CC-T | 99,78% ± 0,03% | 23,56 ± 0,02 s | −0,06 ± 0,04 | 27,65% ± 0,25% | 68,71% ± 0,26% | 3,64% ± 0,11% |
| CC-0 | 99,79% ± 0,03% | 30,56 ± 0,03 s | −0,07 ± 0,04 | 95,51% ± 0,12% | 3,86% ± 0,11% | 0,63% ± 0,05% |

O PPO-MT23-s1 tem tempo de voo menor que CC-P e CC-0 e vence ambos na maioria dos duelos. O CC-T supera o PPO-MT23-s1 em taxa de sucesso e em tempo.

### 4.3 Desafios com perturbação

Os três desafios repetem as condições iniciais da Chegada veloz, da Caça ao alvo e do Pouso clássico, com uma perturbação em cada (Tabela 1). A intensidade foi escolhida em voos de treino para diferenciar os modelos; portanto, a magnitude da queda do PPO-MT23-s1 depende dessa escolha.

**Tabela 5.** Taxa de sucesso nos desafios com perturbação. n = 10.000 voos por desafio e modelo. Diferenças em p.p. Dados: [[D10]](#dados), [[D11]](#dados).

| Modelo | Mar agitado | Alvo em movimento | Motor falhando | Média |
|---|---|---|---|---|
| PPO-MT26b-sel | 99,39% ± 0,17% | 90,80% ± 0,58% | 84,06% ± 0,73% | 91,42% ± 0,32% |
| PPO-MT23-s1 | 49,67% ± 0,98% | 43,05% ± 0,97% | 10,93% ± 0,63% | 34,55% ± 0,54% |
| CC-X | 100,00% ± 0,04% | 95,18% ± 0,44% | 99,38% ± 0,17% | 98,19% ± 0,16% |
| CC-0 | 94,95% ± 0,45% | 49,09% ± 0,98% | 90,19% ± 0,60% | 78,08% ± 0,47% |
| CC-P | 86,09% ± 0,69% | 90,41% ± 0,59% | 5,55% ± 0,47% | 60,68% ± 0,55% |
| CC-T | 17,58% ± 0,76% | 90,41% ± 0,59% | 2,25% ± 0,31% | 36,75% ± 0,55% |
| PPO-MT26b-sel − PPO-MT23-s1 | +49,72 ± 1,00 | +47,75 ± 1,13 | +73,13 ± 0,96 | +56,87 ± 0,63 |
| PPO-MT26b-sel − CC-X | −0,61 ± 0,17 | −4,38 ± 0,71 | −15,32 ± 0,74 | −6,77 ± 0,35 |

O PPO-MT23-s1 obteve 34,55% ± 0,54%. A causa provável é a pequena reserva de frenagem: no instante mais exigente do Pouso clássico, ele usa uma fração de 0,757 ± 0,002 da desaceleração disponível, contra 0,238 ± 0,007 do CC-X (média de 1.000 pousos) [[D15]](#dados).

O PPO-MT26b-sel supera o PPO-MT23-s1 nos três desafios e fica abaixo do CC-X em todos, com a maior diferença no Motor falhando. Nos duelos dos três desafios, vence o CC-X em 72,11% ± 0,51% dos casos, por concluir em menos tempo [[D12]](#dados). No Motor falhando, 0,42% ± 0,15% das condições iniciais não foram concluídas por nenhum modelo [[D13]](#dados).

### 4.4 Treinamento de uma rede única para os 15 desafios

Três configurações foram testadas para substituir as duas redes por uma. O critério exigia, entre outros itens, perda de no máximo 1 p.p. nos 12 desafios, com o IC 95% inteiro acima desse limite. Nas duas últimas, exigia também tempo médio de voo menor que 30,6 s, o do CC-0.

**Tabela 6.** Configurações de rede única, com três treinos cada, avaliadas ao fim do treino. Δ: diferença para o PPO-MT23. Dados: [[D2]](#dados), [[D16]](#dados).

| Configuração | 12 desafios | Δ (p.p.) | Tempo de voo | 3 com perturbação | Critério não atendido |
|---|---|---|---|---|---|
| PPO-MT26a | 98,74% ± 0,51% | −0,75 ± 0,63 | 33,0 ± 7,6 s | 87,76% ± 3,86% | Perda |
| PPO-MT26b | 97,79% ± 4,97% | −1,70 ± 5,02 | 32,9 ± 6,5 s | 88,12% ± 2,86% | Perda e tempo |
| PPO-MT26b, ação amostrada | 99,29% ± 0,81% | −0,20 ± 0,78 | 30,8 ± 4,6 s | 88,91% ± 2,05% | Tempo |

Nenhuma configuração atendeu ao critério. O critério de tempo usa a média, e os intervalos incluem os 30,6 s. Adotaram-se, então, duas redes: PPO-MT23-s1 nos 12 desafios padrão e PPO-MT26b-sel nos três com perturbação. Esta foi selecionada entre 138 redes salvas ao longo dos seis treinos com 26 cenários, em duas rodadas de voos de seleção [[D17]](#dados). Nos 12 desafios padrão, ela obtém 93,82% ± 0,14% [[D14]](#dados). A rede é escolhida pelo nome do desafio, pois nenhuma das 20 variáveis de entrada o informa.

### 4.5 Variação entre modelos do mesmo método

As Tabelas 3 a 5 avaliam modelos individuais, e sua margem reflete a variação entre voos. Aqui, a margem reflete a variação entre três modelos obtidos de forma independente por método, todos avaliados nas mesmas 10.000 condições iniciais por desafio.

**Tabela 7.** Média dos 12 desafios, três modelos por método. Δ: PPO-MT23 − controlador. Dados: [[D2]](#dados), [[D20]](#dados).

| Método | Taxa de sucesso | Tempo de voo | Δ (p.p.) |
|---|---|---|---|
| PPO-MT23 | 99,49% ± 0,68% | 24,1 ± 0,9 s | – |
| CC-P | 99,89% ± 0,11% | 29,4 ± 1,3 s | −0,40 ± 0,69 |
| CC-T | 99,73% ± 0,13% | 23,99 ± 0,03 s | −0,24 ± 0,69 |

Entre métodos, as diferenças não são significativas. O CC-0 não aparece por ter um único ajuste.

**Tabela 8.** Desafios com perturbação, três modelos por método. No PPO-MT26a e no PPO-MT26b, usa-se a rede de maior nota de seleção de cada treino. Δ: método − CC-X. Dados: [[D10]](#dados), [[D20]](#dados), [[D22]](#dados).

| Método | Mar agitado | Alvo em movimento | Motor falhando | Média | Δ (p.p.) |
|---|---|---|---|---|---|
| PPO-MT26b | 99,41% ± 2,26% | 84,12% ± 9,50% | 87,11% ± 11,60% | 90,21% ± 1,28% | −7,72 ± 1,36 |
| PPO-MT26a | 99,96% ± 0,17% | 80,23% ± 13,92% | 89,73% ± 15,19% | 89,97% ± 2,46% | −7,96 ± 2,50 |
| PPO-MT23 | 43,70% ± 16,86% | 42,39% ± 32,54% | 9,86% ± 11,12% | 31,98% ± 6,57% | −65,95 ± 6,59 |
| CC-X | 99,95% ± 0,13% | 94,51% ± 1,46% | 99,34% ± 0,15% | 97,93% ± 0,46% | – |

A vantagem do CC-X é significativa em relação aos três métodos. O PPO-MT26b-sel, com 91,42% ± 0,32%, está acima da média do PPO-MT26b, o que é compatível com o viés de seleção entre 138 redes [[37]](#ref-37).

**Tabela 9.** Duelos do PPO-MT23 (três treinos) contra os controladores nos 12 desafios. Dados: [[D21]](#dados).

| Controlador | PPO vence | PPO perde | Empate |
|---|---|---|---|
| CC-P | 81,33% ± 13,49% | 16,12% ± 12,56% | 2,55% ± 1,13% |
| CC-T | 30,94% ± 17,92% | 65,62% ± 18,67% | 3,44% ± 1,07% |
| CC-0 | 93,57% ± 5,09% | 5,61% ± 4,57% | 0,83% ± 0,51% |

Os modelos de referência foram treinados uma única vez; para eles, só há a variação entre voos.

### 4.6 Verificação no simulador aberto

O simulador publicado é uma reimplementação sem Numba, restrita aos três graus de liberdade usados. Em 258 voos de verificação nos 15 desafios, cada voo termina com o mesmo resultado e no mesmo passo do projeto original [S: [test_simulador.py](simulador/testes/test_simulador.py)]. Em 10.000 voos adicionais do Motor falhando, com sementes inéditas, o PPO-MT26b-sel obteve 83,94% ± 0,73% [[D18]](#dados), valor compatível com o da Tabela 5. Comando: `python testes/medir_ia.py motor 10000 --original`.

O jogo publicado difere das condições de teste deste artigo; a opção `--original` restaura as condições da Tabela 1:

- posição inicial sorteada em uma área maior;
- desafios de alvo encerrados somente após o pouso;
- Caos, Missão 3 alvos e Maratona 10 alvos removidos, e Missão impossível renomeada para 5 alvos + pousar.

Nas regras do jogo, com 2.000 voos por desafio, o PPO-MT23-s1 obtém 96,50% ± 0,90% no Tanque no fim, e o PPO-MT26b-sel, 80,00% ± 1,81% no Motor falhando [[D19]](#dados).

### 4.7 Demonstrações

Voos de exemplo, que não representam médias. Os Vídeos 1 a 6 estão a 2x.

![Pouso clássico: GA-L1 (esquerda) e PPO-MT23-s1 (direita), nas três primeiras sementes de teste](assets/comparacao.gif)

**Vídeo 1.** Pouso clássico: GA-L1 (esquerda) e PPO-MT23-s1 (direita), nas três primeiras sementes de teste.

![Desafios com perturbação: CC-X (esquerda) e PPO-MT26b-sel (direita), na primeira semente de teste de cada desafio](assets/novos.gif)

**Vídeo 2.** Desafios com perturbação: CC-X (esquerda) e PPO-MT26b-sel (direita), na primeira semente de teste de cada desafio.

![Missão impossível: cinco alvos e pouso, com tempestade e barca em movimento (PPO-MT23-s1)](assets/impossivel.gif)

**Vídeo 3.** Missão impossível: cinco alvos e pouso, com tempestade e barca em movimento (PPO-MT23-s1).

![Tempestade, De cabeça para baixo, Voo rasante e Tanque no fim (PPO-MT23-s1)](assets/desafios.gif)

**Vídeo 4.** Tempestade, De cabeça para baixo, Voo rasante e Tanque no fim (PPO-MT23-s1).

![PPO-MT23-s1 após 1, 2 e 3 minutos de treinamento e ao final, na mesma condição inicial](assets/evolucao.gif)

**Vídeo 5.** PPO-MT23-s1 após 1, 2 e 3 minutos de treinamento e ao final, na mesma condição inicial.

![Falha do PPO-MT23-s1 no Caos: saída da área de voo](assets/falha.gif)

**Vídeo 6.** Falha do PPO-MT23-s1 no Caos: saída da área de voo.

![Simulador aberto, em velocidade real: seleção do desafio e duelo no Motor falhando](assets/simulador.gif)

**Vídeo 7.** Simulador aberto, em velocidade real: seleção do desafio e duelo no Motor falhando. O jogador (P1) é um piloto automático de teste; duelo escolhido entre os vencidos por ele.

## 5. Discussão

**Q1: tarefas distintas.** Uma única rede de 20.490 parâmetros concluiu pousos, interceptações e missões, com resultados semelhantes em três treinos independentes.

**Q2: comparação com o controle clássico.** O PPO-MT23-s1 fica 0,21 ± 0,03 p.p. abaixo do CC-P. Entre métodos, a diferença não é significativa (Tabela 7). O controle clássico exigiu leis distintas para pouso e interceptação, corrigidas manualmente; a rede exigiu a definição de uma recompensa e de um conjunto de cenários. O esforço de projeto das duas abordagens não foi medido.

**Q3: perturbações ausentes do treino.** Com falhas de motor, a taxa de sucesso do PPO-MT23-s1 cai de 100,00% ± 0,04% para 10,93% ± 0,63%. A interpretação proposta é que a recompensa favorece voos rápidos e não remunera reserva de frenagem. CC-P e CC-T, ajustados nos mesmos cenários, apresentam queda semelhante no Motor falhando, o que sugere um efeito do objetivo de otimização, e não da rede.

**Rede única.** Uma hipótese para o resultado da seção 4.4 é o conflito entre tarefas, conhecido no aprendizado multitarefa [[29]](#ref-29): parte dos desafios favorece rapidez, e parte, cautela. Métodos que tratam esse conflito não foram testados.

## 6. Limitações

**Validade interna**

- **Número de modelos.** Com três modelos por método, os intervalos são largos, e diferenças pequenas não são detectáveis [[12]](#ref-12).
- **Viés de seleção.** O resultado do PPO-MT26b-sel descreve essa rede, e não o desempenho esperado de um novo treino [[37]](#ref-37) (Tabela 8).
- **Reutilização do teste.** As mesmas sementes de teste avaliaram as configurações da Tabela 6 e o PPO-MT26b-sel. Nenhuma rede foi selecionada por elas, mas as decisões de projeto consideraram esses resultados.
- **Ausência de pré-registro público.** Os critérios foram registrados antes de cada medida em repositório privado [[40]](#ref-40).
- **Hiperparâmetros.** Definidos em testes curtos, com um treino cada, sem busca sistemática nem estudo de ablação completo.

**Validade estatística**

- **Amostras pareadas.** Os modelos usam as mesmas condições iniciais, mas o intervalo da diferença as trata como independentes [[38]](#ref-38). Quando os resultados são positivamente correlacionados, a margem é conservadora.
- **Comparações múltiplas.** Não há correção para os 15 desafios [[39]](#ref-39); as conclusões se baseiam nas médias.
- **Média entre desafios.** O intervalo trata os voos como uma única amostra, o que é conservador quando as taxas diferem [[41]](#ref-41).

**Validade externa**

- **Simulação.** Física simplificada, voo no plano e observação sem ruído. Os resultados não se estendem a um veículo real.
- **Ruído de observação.** Foi avaliado como critério adicional nas duas últimas configurações da Tabela 6; a última não o atendeu. Os resultados não fazem parte deste artigo, e nenhuma robustez a ruído é afirmada.
- **Método de comparação.** Não houve comparação com orientação por otimização convexa [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4).
- **Dificuldade do jogo.** Os níveis do simulador aberto foram atribuídos pelo autor, sem teste com usuários.
- **Reprodutibilidade.** Redes, simulador e dados são públicos; o código de treino, não.

## 7. Conclusão

O PPO-MT23-s1, treinado em cerca de uma hora sem placa de vídeo, obteve 99,72% ± 0,03% de sucesso em 12 desafios simulados, contra 99,93% ± 0,02% do CC-P. Considerada a variação entre modelos, a diferença entre os métodos é de −0,40 ± 0,69 p.p., não significativa. Nos duelos, o PPO-MT23-s1 vence o CC-P em 81,98% ± 0,22% dos casos, por ter menor tempo de voo. Sob perturbações ausentes do treino, seu desempenho cai para 34,55% ± 0,54%, e uma segunda rede, treinada com elas, ainda fica abaixo do controle clássico ajustado.

**Trabalhos futuros:** informar o desafio à rede, para retomar a política única; aumentar o número de treinos por método; comparar com orientação por otimização convexa; e avaliar a dificuldade com usuários.

## Disponibilidade de dados e código

- **Dados:** todos os arquivos citados com D estão em [dados/](dados/). O programa [conferir.py](conferir.py) recalcula e confere cada medida desta página e da do simulador, e rejeita percentuais sem margem de erro. O programa [figuras.py](figuras.py) gera as Figuras 1 a 4.
- **Simulador e redes:** [código aberto](simulador/), licença MIT, também [no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/).
- **Código de treino:** repositório privado, disponível sob pedido ao autor.

## Como citar

MARCIANO, F. *Aprendizado por reforço multitarefa para pouso de foguete em simulação: comparação com controle clássico*. Relatório técnico, 2026. <https://github.com/fernandopmarciano/Portfolio/tree/main/rocket-landing-rl>

## Declarações

**Uso de IA generativa.** O código, as análises e este texto foram feitos com assistência do Claude, da Anthropic. O autor definiu os objetivos e os critérios e responde pelo conteúdo. **Financiamento:** nenhum. **Conflito de interesses:** o autor é também o desenvolvedor do sistema avaliado. **Participantes humanos:** nenhum.

<a id="dados"></a>
## Dados

| Código | Conteúdo | Arquivos |
|---|---|---|
| D1 | PPO-MT23-s1 nos 12 desafios, 10.000 voos cada | [piloto_desafios.json](dados/piloto_desafios.json) |
| D2 | PPO-MT23-s0, -s1 e -s2 nos 12 desafios | [sementes_desafios.json](dados/sementes_desafios.json) |
| D3 | PPO-MT23-s0, -s1 e -s2 nas sementes de seleção | [sementes_selecao.json](dados/sementes_selecao.json) |
| D4 | Curvas de treinamento do PPO-MT23 e duração de cada treino | [curva_s0.csv](dados/curva_s0.csv), [curva_s1.csv](dados/curva_s1.csv), [curva_s2.csv](dados/curva_s2.csv), [tempos_treino.csv](dados/tempos_treino.csv) |
| D5 | CC-P, CC-T e CC-0 nos 12 desafios | [controle_desafios.json](dados/controle_desafios.json), [controle_rapido_desafios.json](dados/controle_rapido_desafios.json), [controle_calmo_desafios.json](dados/controle_calmo_desafios.json) |
| D6 | Duelos do PPO-MT23-s1 contra CC-P, CC-T e CC-0 | [duelo_controle.json](dados/duelo_controle.json) |
| D7 | Modelos de referência nos 12 desafios, 2.000 voos cada | [ref_GA-L1.json](dados/ref_GA-L1.json), [ref_GA-L2.json](dados/ref_GA-L2.json), [ref_GA-T1.json](dados/ref_GA-T1.json), [ref_GA-M1.json](dados/ref_GA-M1.json), [ref_PPO-T1.json](dados/ref_PPO-T1.json), [ref_PPO-M3.json](dados/ref_PPO-M3.json) |
| D8 | PPO-MT23-s1 e modelos de referência com massa de combustível constante | [tanque_parado_piloto_desafios.json](dados/tanque_parado_piloto_desafios.json), [tanque_parado_ref_GA-L1.json](dados/tanque_parado_ref_GA-L1.json), [tanque_parado_ref_GA-L2.json](dados/tanque_parado_ref_GA-L2.json), [tanque_parado_ref_GA-T1.json](dados/tanque_parado_ref_GA-T1.json), [tanque_parado_ref_GA-M1.json](dados/tanque_parado_ref_GA-M1.json), [tanque_parado_ref_PPO-T1.json](dados/tanque_parado_ref_PPO-T1.json), [tanque_parado_ref_PPO-M3.json](dados/tanque_parado_ref_PPO-M3.json) |
| D9 | PPO-MT23-s1 no ambiente original | [jogo_desafios.json](dados/jogo_desafios.json) |
| D10 | PPO-MT26b-sel, PPO-MT23-s1 e os três treinos do PPO-MT23 nos desafios com perturbação | [novos_piloto_provas.json](dados/novos_piloto_provas.json), [novos_piloto.json](dados/novos_piloto.json), [novos_sementes.json](dados/novos_sementes.json) |
| D11 | CC-P, CC-T, CC-0 e CC-X nos desafios com perturbação | [novos_controle.json](dados/novos_controle.json), [novos_controle_rapido.json](dados/novos_controle_rapido.json), [novos_controle_calmo.json](dados/novos_controle_calmo.json), [novos_controle_novos.json](dados/novos_controle_novos.json) |
| D12 | Duelos do PPO-MT26b-sel nos desafios com perturbação | [novos_duelo_provas.json](dados/novos_duelo_provas.json) |
| D13 | Condições iniciais não concluídas por nenhum modelo | [novos_sem_solucao.json](dados/novos_sem_solucao.json) |
| D14 | PPO-MT26b-sel nos 12 desafios | [novos_piloto_provas_nos_12.json](dados/novos_piloto_provas_nos_12.json) |
| D15 | Fração da desaceleração disponível usada por modelo | [novos_freada.csv](dados/novos_freada.csv) |
| D16 | PPO-MT26a, PPO-MT26b e PPO-MT26b com ação amostrada, três treinos cada | [regra_5_7_nova_12.json](dados/regra_5_7_nova_12.json), [regra_5_7_nova_provas.json](dados/regra_5_7_nova_provas.json), [regra_5_8_nova_12.json](dados/regra_5_8_nova_12.json), [regra_5_8_nova_provas.json](dados/regra_5_8_nova_provas.json), [regra_5_9_nova_12.json](dados/regra_5_9_nova_12.json), [regra_5_9_nova_provas.json](dados/regra_5_9_nova_provas.json) |
| D17 | Seleção do PPO-MT26b-sel entre 138 redes | [regra_5_10_rodada_1.csv](dados/regra_5_10_rodada_1.csv), [regra_5_10_rodada_2.json](dados/regra_5_10_rodada_2.json) |
| D18 | PPO-MT26b-sel no simulador aberto, Motor falhando, 10.000 voos | [simulador_aberto.json](dados/simulador_aberto.json) |
| D19 | PPO-MT23-s1 e PPO-MT26b-sel nas regras do jogo publicado, 2.000 voos por desafio | [simulador_jogo.json](dados/simulador_jogo.json) |
| D20 | Três ajustes independentes de CC-P, CC-T e CC-X | [controle_ajustes.json](dados/controle_ajustes.json), [controle_rapido_ajustes.json](dados/controle_rapido_ajustes.json), [novos_controle_ajustes.json](dados/novos_controle_ajustes.json) |
| D21 | Duelos do PPO-MT23 (três treinos) contra CC-P, CC-T e CC-0 | [duelo_treinos_preciso.json](dados/duelo_treinos_preciso.json), [duelo_treinos_rapido.json](dados/duelo_treinos_rapido.json), [duelo_treinos_calmo.json](dados/duelo_treinos_calmo.json) |
| D22 | Rede de maior nota de seleção de cada treino do PPO-MT26a e do PPO-MT26b | [novos_provas_treinos_0998.json](dados/novos_provas_treinos_0998.json), [novos_provas_treinos_09995.json](dados/novos_provas_treinos_09995.json) |
| D23 | Passos por segundo do ambiente original e do compilado, 10 repetições | [velocidade.json](dados/velocidade.json) |

Nos arquivos, `n` são os voos, `sucesso` é o percentual concluído, `ic95` é o intervalo de Wilson e `falhas` conta os motivos de falha. A pasta [dados/](dados/) traz a cópia dos arquivos do projeto, sem alteração de conteúdo; os dos modelos de referência foram renomeados com os identificadores da Tabela 2. D18 e D19 vêm do simulador aberto.

## Referências

<a id="ref-1"></a>[1] BLACKMORE, L. Autonomous Precision Landing of Space Rockets. In: *Frontiers of Engineering: Reports on Leading-Edge Engineering from the 2016 Symposium*. Washington: National Academies Press, 2017. <https://www.nap.edu/read/23659/chapter/10>

<a id="ref-2"></a>[2] AÇIKMEŞE, B.; PLOEN, S. R. Convex Programming Approach to Powered Descent Guidance for Mars Landing. *Journal of Guidance, Control, and Dynamics*, v. 30, n. 5, p. 1353–1366, 2007. <https://doi.org/10.2514/1.27553>

<a id="ref-3"></a>[3] BLACKMORE, L.; AÇIKMEŞE, B.; SCHARF, D. P. Minimum-Landing-Error Powered-Descent Guidance for Mars Landing Using Convex Optimization. *Journal of Guidance, Control, and Dynamics*, v. 33, n. 4, p. 1161–1171, 2010. <https://doi.org/10.2514/1.47202>

<a id="ref-4"></a>[4] AÇIKMEŞE, B.; CARSON, J. M.; BLACKMORE, L. Lossless Convexification of Nonconvex Control Bound and Pointing Constraints of the Soft Landing Optimal Control Problem. *IEEE Transactions on Control Systems Technology*, v. 21, n. 6, p. 2104–2113, 2013. <https://doi.org/10.1109/TCST.2012.2237346>

<a id="ref-5"></a>[5] GAUDET, B.; LINARES, R.; FURFARO, R. Deep reinforcement learning for six degree-of-freedom planetary landing. *Advances in Space Research*, v. 65, n. 7, p. 1723–1741, 2020. <https://doi.org/10.1016/j.asr.2019.12.030>

<a id="ref-6"></a>[6] TOBIN, J. et al. Domain randomization for transferring deep neural networks from simulation to the real world. In: *IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)*, 2017, p. 23–30. <https://doi.org/10.1109/IROS.2017.8202133>

<a id="ref-7"></a>[7] BENGIO, Y. et al. Curriculum learning. In: *Proceedings of the 26th Annual International Conference on Machine Learning (ICML)*, 2009, p. 41–48. <https://doi.org/10.1145/1553374.1553380>

<a id="ref-8"></a>[8] NARVEKAR, S. et al. Curriculum Learning for Reinforcement Learning Domains: A Framework and Survey. *Journal of Machine Learning Research*, v. 21, n. 181, p. 1–50, 2020. <https://jmlr.org/papers/v21/20-212.html>

<a id="ref-9"></a>[9] RUDIN, N. et al. Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning. arXiv:2109.11978, 2021. <https://arxiv.org/abs/2109.11978>

<a id="ref-10"></a>[10] SUCH, F. P. et al. Deep Neuroevolution: Genetic Algorithms Are a Competitive Alternative for Training Deep Neural Networks for Reinforcement Learning. arXiv:1712.06567, 2017. <https://arxiv.org/abs/1712.06567>

<a id="ref-11"></a>[11] HENDERSON, P. et al. Deep Reinforcement Learning That Matters. *Proceedings of the AAAI Conference on Artificial Intelligence*, v. 32, n. 1, 2018. <https://doi.org/10.1609/aaai.v32i1.11694>

<a id="ref-12"></a>[12] AGARWAL, R. et al. Deep Reinforcement Learning at the Edge of the Statistical Precipice. arXiv:2108.13264, 2021. <https://arxiv.org/abs/2108.13264>

<a id="ref-13"></a>[13] UHLENBECK, G. E.; ORNSTEIN, L. S. On the Theory of the Brownian Motion. *Physical Review*, v. 36, n. 5, p. 823–841, 1930. <https://doi.org/10.1103/PhysRev.36.823>

<a id="ref-14"></a>[14] LAM, S. K.; PITROU, A.; SEIBERT, S. Numba. In: *Proceedings of the Second Workshop on the LLVM Compiler Infrastructure in HPC*, 2015, p. 1–6. <https://doi.org/10.1145/2833157.2833162>

<a id="ref-15"></a>[15] TOWERS, M. et al. Gymnasium: A Standard Interface for Reinforcement Learning Environments. arXiv:2407.17032, 2024. <https://arxiv.org/abs/2407.17032>

<a id="ref-16"></a>[16] NG, A. Y.; HARADA, D.; RUSSELL, S. Policy Invariance Under Reward Transformations: Theory and Application to Reward Shaping. In: *International Conference on Machine Learning (ICML)*, 1999, p. 278–287. <https://mlanthology.org/icml/1999/ng1999icml-policy/>

<a id="ref-17"></a>[17] SCHULMAN, J. et al. Proximal Policy Optimization Algorithms. arXiv:1707.06347, 2017. <https://arxiv.org/abs/1707.06347>

<a id="ref-18"></a>[18] SCHULMAN, J. et al. High-Dimensional Continuous Control Using Generalized Advantage Estimation. arXiv:1506.02438, 2015. <https://arxiv.org/abs/1506.02438>

<a id="ref-19"></a>[19] KINGMA, D. P.; BA, J. Adam: A Method for Stochastic Optimization. arXiv:1412.6980, 2014. <https://arxiv.org/abs/1412.6980>

<a id="ref-20"></a>[20] RAFFIN, A. et al. Stable-Baselines3: Reliable Reinforcement Learning Implementations. *Journal of Machine Learning Research*, v. 22, n. 268, p. 1–8, 2021. <https://jmlr.org/papers/v22/20-1364.html>

<a id="ref-21"></a>[21] PASZKE, A. et al. PyTorch: An Imperative Style, High-Performance Deep Learning Library. arXiv:1912.01703, 2019. <https://arxiv.org/abs/1912.01703>

<a id="ref-22"></a>[22] HARRIS, C. R. et al. Array programming with NumPy. *Nature*, v. 585, n. 7825, p. 357–362, 2020. <https://doi.org/10.1038/s41586-020-2649-2>

<a id="ref-23"></a>[23] HANSEN, N.; OSTERMEIER, A. Completely Derandomized Self-Adaptation in Evolution Strategies. *Evolutionary Computation*, v. 9, n. 2, p. 159–195, 2001. <https://doi.org/10.1162/106365601750190398>

<a id="ref-24"></a>[24] WILSON, E. B. Probable Inference, the Law of Succession, and Statistical Inference. *Journal of the American Statistical Association*, v. 22, n. 158, p. 209–212, 1927. <https://doi.org/10.1080/01621459.1927.10502953>

<a id="ref-25"></a>[25] BROWN, L. D.; CAI, T. T.; DASGUPTA, A. Interval Estimation for a Binomial Proportion. *Statistical Science*, v. 16, n. 2, p. 101–133, 2001. <https://doi.org/10.1214/ss/1009213286>

<a id="ref-26"></a>[26] NEWCOMBE, R. G. Interval estimation for the difference between independent proportions: comparison of eleven methods. *Statistics in Medicine*, v. 17, n. 8, p. 873–890, 1998. [doi:10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I](https://doi.org/10.1002/%28SICI%291097-0258%2819980430%2917%3A8%3C873%3A%3AAID-SIM779%3E3.0.CO%3B2-I)

<a id="ref-27"></a>[27] STUDENT. The Probable Error of a Mean. *Biometrika*, v. 6, n. 1, p. 1–25, 1908. <https://doi.org/10.1093/biomet/6.1.1>

<a id="ref-28"></a>[28] WELCH, B. L. The Generalization of 'Student's' Problem when Several Different Population Variances are Involved. *Biometrika*, v. 34, p. 28–35, 1947. <https://doi.org/10.1093/biomet/34.1-2.28>

<a id="ref-29"></a>[29] YU, T. et al. Gradient Surgery for Multi-Task Learning. arXiv:2001.06782, 2020. <https://arxiv.org/abs/2001.06782>

<a id="ref-30"></a>[30] SUTTON, R. S.; BARTO, A. G. *Reinforcement Learning: An Introduction*. 2. ed. Cambridge: MIT Press, 2018. <https://mitpressbookstore.mit.edu/book/9780262039246>

<a id="ref-31"></a>[31] SPACEX. *Falcon User's Guide*. 2025. <https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf>

<a id="ref-32"></a>[32] HAIRER, E.; NØRSETT, S. P.; WANNER, G. *Solving Ordinary Differential Equations I: Nonstiff Problems*. 2. ed. Berlin: Springer, 1993. <https://doi.org/10.1007/978-3-540-78862-1>

<a id="ref-33"></a>[33] NOAA; NASA; USAF. *U.S. Standard Atmosphere, 1976*. NASA-TM-X-74335, 1976. <https://ntrs.nasa.gov/citations/19770009539>

<a id="ref-34"></a>[34] STULL, R. B. (ed.). *An Introduction to Boundary Layer Meteorology*. Dordrecht: Springer, 1988. <https://doi.org/10.1007/978-94-009-3027-8>

<a id="ref-35"></a>[35] PARDO, F. et al. Time Limits in Reinforcement Learning. In: *Proceedings of the 35th International Conference on Machine Learning (ICML)*, PMLR, v. 80, p. 4045–4054, 2018. <https://proceedings.mlr.press/v80/pardo18a.html>

<a id="ref-36"></a>[36] ÅSTRÖM, K. J.; MURRAY, R. M. *Feedback Systems: An Introduction for Scientists and Engineers*. Princeton: Princeton University Press, 2008. <https://www.degruyterbrill.com/document/doi/10.1515/9781400828739/html>

<a id="ref-37"></a>[37] CAWLEY, G. C.; TALBOT, N. L. C. On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. *Journal of Machine Learning Research*, v. 11, p. 2079–2107, 2010. <https://www.jmlr.org/papers/v11/cawley10a.html>

<a id="ref-38"></a>[38] McNEMAR, Q. Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, v. 12, n. 2, p. 153–157, 1947. <https://doi.org/10.1007/BF02295996>

<a id="ref-39"></a>[39] HOLM, S. A Simple Sequentially Rejective Multiple Test Procedure. *Scandinavian Journal of Statistics*, v. 6, n. 2, p. 65–70, 1979. <https://www.jstor.org/stable/4615733>

<a id="ref-40"></a>[40] NOSEK, B. A. et al. The preregistration revolution. *Proceedings of the National Academy of Sciences*, v. 115, n. 11, p. 2600–2606, 2018. <https://doi.org/10.1073/pnas.1708274114>

<a id="ref-41"></a>[41] HOEFFDING, W. On the Distribution of the Number of Successes in Independent Trials. *The Annals of Mathematical Statistics*, v. 27, n. 3, p. 713–721, 1956. <https://doi.org/10.1214/aoms/1177728178>

## Licença

**All Rights Reserved.** O código-fonte do projeto está em repositório privado. A pasta [simulador](simulador/) é código aberto, sob [licença MIT](simulador/LICENSE).
