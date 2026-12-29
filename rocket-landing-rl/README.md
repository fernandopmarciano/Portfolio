# Aprendizado por reforço multitarefa para pouso de foguete em simulação: comparação com controle clássico

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · 29 de dezembro de 2026

**[Jogo no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)** · **[Simulador aberto](simulador/README.md)** · **[Dados](#dados)**

> Relatório técnico, sem revisão por pares. Citações: **[n]**, bibliografia; **[D]**, [arquivos de dados](#dados); **S**, [código do simulador](simulador/). Um método é apresentado como média ± desvio-padrão entre os seus treinos; uma rede, pela taxa de sucesso dela (seção 3.7).

## Resumo

**Contexto.** O pouso propulsivo de foguetes é resolvido, em geral, por otimização com um modelo do veículo.

**Objetivo.** Avaliar o desempenho de uma rede neural pequena, treinada sem placa de vídeo em um simulador de física simplificada, e compará-lo ao de um controlador clássico ajustado para as mesmas tarefas.

**Método.** Uma política de 20.490 parâmetros foi treinada com PPO em 23 cenários simultâneos (PPO-MT23). O treino foi repetido dez vezes, do zero, e cada rede foi avaliada em 11 desafios com 10.000 voos cada, em sementes não usadas no treino nem na escolha da rede.

**Resultados.** O método obteve taxa de sucesso de 99,60% ± 0,24%, e o controlador clássico CC-P, 99,96% ± 0,02% em três ajustes independentes. A rede escolhida para o jogo, PPO-MT23-t0, obteve 99,84%. Em três desafios com perturbação, ausentes do treino, ela obteve 27,85%; o PPO-MT26b-sel, treinado com eles, 91,42%; e o controlador CC-X, 98,19%.

**Conclusão.** A política aprendida fica próxima do controlador clássico nas condições de treino, mas não o supera em taxa de sucesso e perde desempenho sob perturbações não treinadas.

**Palavras-chave:** aprendizado por reforço; PPO; multitarefa; pouso de foguete; controle clássico; avaliação estatística.

![Método: treino, teste e validação](figuras/metodo_pt.png)

**Figura 1.** Método. (a) Treino: a política recebe 20 variáveis do simulador e escolhe a ação; a recompensa alimenta o PPO, que atualiza os pesos (seções 3.1 a 3.5). O peso de cada cenário depende da sua taxa de sucesso recente, p. (b) Escolha da rede do jogo nos voos de teste e medida final nos voos de validação, os mesmos para a rede e para o CC-P (seções 3.6 e 3.7). O PPO-MT26b-sel e o CC-X seguem fluxo semelhante, nos três desafios com perturbação.

## 1. Introdução

O pouso de um foguete com o próprio motor é um problema de controle com combustível escasso, empuxo limitado e uma única tentativa [[1]](#ref-1). A solução de referência é a orientação por otimização convexa, que calcula a trajetória a partir de um modelo do veículo [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4). No aprendizado por reforço profundo [[27]](#ref-27), a política é obtida por tentativa em simulação, abordagem já aplicada ao pouso planetário com seis graus de liberdade [[5]](#ref-5).

Este trabalho estuda uma versão simplificada do problema, em um simulador de jogo inspirado no primeiro estágio do Falcon 9 [[28]](#ref-28). Os parâmetros do veículo são valores do jogo, e não estimativas do foguete real. São investigadas três questões:

1. **Q1.** Uma única rede pequena aprende tarefas distintas (pouso, interceptação de alvos e missões)?
2. **Q2.** Seu desempenho supera o de um controlador clássico ajustado para as mesmas tarefas?
3. **Q3.** Como o desempenho varia sob perturbações ausentes do treino?

**Contribuições.** (i) Avaliação com 10.000 voos por desafio, dez treinos independentes do método principal e a variação entre eles; (ii) comparação com controladores clássicos nas mesmas condições iniciais; (iii) registro dos resultados negativos, julgados por critérios definidos antes de cada teste; (iv) [simulador aberto](simulador/) com os modelos avaliados.

## 2. Trabalhos relacionados

O estudo da literatura está em capítulo à parte: **[2. Trabalhos relacionados](capitulos/2-trabalhos-relacionados.md)**. Ele trata de orientação para o pouso, aprendizado por reforço no pouso, treino em muitos cenários, neuroevolução e avaliação.

<a id="sec-3"></a>

## 3. Método

### 3.1 Simulador

O estado é integrado com Runge-Kutta de quarta ordem [[29]](#ref-29) a cada 0,02 s. As equações originais têm seis graus de liberdade, e o jogo usa três: posição horizontal, altura e uma rotação. O foguete tem 42,6 m, 2 t de massa seca e até 18 t de combustível. O motor regula de 40% a 100% da força, ou fica apagado, e gasta massa. Há arrasto e sustentação, com densidade do ar que cai exponencialmente com a altura a partir do valor padrão ao nível do mar [[30]](#ref-30), vento médio com perfil logarítmico [[31]](#ref-31) e rajadas por um processo de Ornstein-Uhlenbeck [[13]](#ref-13). Todas as constantes estão no código [S: [fisica.py](simulador/foguete/fisica.py)].

Para o treino, o mesmo jogo foi compilado com Numba [[14]](#ref-14) e roda 1.024 foguetes em paralelo. Num núcleo só, faz 1.310 ± 101 vezes mais passos por segundo que o ambiente original (média ± desvio-padrão de 10 repetições) [[D23]](#dados). No ambiente original, com interface Gymnasium [[15]](#ref-15), o PPO-MT23-t0 concluiu 99,85% de 660 voos [[D9]](#dados), resultado próximo ao da Tabela 4.

### 3.2 Tarefas e critério de sucesso

A Tabela 1 apresenta os 11 desafios padrão e os três desafios com perturbação. As condições iniciais são sorteadas nas faixas indicadas.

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
| Mar agitado | 240–300 | 8–20 | 0 | 75–100 | convés ±3–4 m, a cada 4–5 s |
| Alvo em movimento | 60–120 | −5–5 | 0 | 70–100 | círculo de 60–80 m, volta em 10–14 s |
| Motor falhando | 150–350 | 12–35 | 0–3 + 0–1 | 70–100 | apagões de 0,3–0,5 s, a cada 3–5 s |

Um **pouso** vale quando pernas ou motor tocam a barca a menos de 5 m/s na vertical e de 8 m/s no total, com menos de 10° de inclinação e de 15°/s de rotação, a pelo menos 5 m da borda. Um **alvo** vale quando alguma parte do foguete chega a 8 m do centro dele. Uma **missão** exige todos os alvos, na ordem, e o pouso. Qualquer outro fim é falha, inclusive o tempo esgotado [S: [voo.py](simulador/foguete/voo.py)].

### 3.3 Rede, observação e ação

A política é uma rede de duas camadas ocultas de 128 neurônios com ativação tanh: 20 → 128 → 128 → 10, com 20.490 parâmetros. O crítico tem o mesmo tamanho (19.329 parâmetros) e só existe no treino. As 20 entradas são distâncias ao objetivo em duas escalas, velocidades em duas escalas, seno e cosseno da inclinação, rotação, relação entre peso e empuxo, motor atual, tipo de objetivo, posição do objetivo seguinte e um relógio de tempo sem descer. O relógio só funciona no começo do treino (seção 3.5). No teste, na validação e no jogo ele vale sempre zero, e a rede voa com 19 entradas úteis. As distâncias passam por arco-seno hiperbólico, que distingue bem os valores pequenos sem cortar os grandes. As 10 saídas escolhem um de cinco níveis de motor e um de cinco de rotação. A rede decide 10 vezes por segundo e, fora do treino, usa sempre a ação mais provável [S: [pilotos.py](simulador/foguete/pilotos.py)].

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

O fim do tempo não é punido: é tratado como interrupção, com o valor estimado pelo crítico [[32]](#ref-32).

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

O desconto de 0,998 dá um horizonte de $`1/(1-\gamma)`$ = 500 decisões [[27]](#ref-27), ou 50 s. O treino do PPO-MT23 combina 23 cenários; os do PPO-MT26a e do PPO-MT26b, 26. A cada cinco coletas, o peso de cada um passa a ser $`0{,}25 + 4p(1-p)`$, com $`p`$ a taxa de sucesso recente: recebe mais voos o que está sendo aprendido, e nada é abandonado. Durante os primeiros 30% do treino, ficar 3 s sem descer encerra o pouso, o que impede a rede de aprender só a pairar. Num processador Ryzen 5 5600G, sem placa de vídeo, três treinos do PPO-MT23 levaram 51,6 ± 3,4 minutos, e os seis com 26 cenários, 29,2 ± 2,0 minutos [[D4]](#dados). A causa dessa diferença não foi investigada. A duração dos dez treinos avaliados aqui não é reportada, porque eles dividiram o processador com outros programas.

### 3.6 Modelos avaliados

A Tabela 2 define o identificador de cada modelo, usado em todo o texto, nas tabelas, nas figuras e nos vídeos. O sufixo *-t0* a *-t9* indica o treino; sem sufixo, o identificador designa o método, com todos os seus treinos.

**Tabela 2.** Identificação dos modelos.

| Identificador | Método | Treino ou ajuste | Uso |
|---|---|---|---|
| **PPO-MT23** | PPO multitarefa, γ = 0,998 | 23 cenários, 10 treinos | Método principal |
| **PPO-MT23-t0** | Idem | Treino t0, o de maior nota no teste; é a rede do jogo | 11 desafios padrão |
| **PPO-MT26a** | PPO multitarefa, γ = 0,998 | 26 cenários (23 + 3 com perturbação), 3 treinos | Comparação |
| **PPO-MT26b** | PPO multitarefa, γ = 0,9995 | Os mesmos 26 cenários, 3 treinos | Comparação |
| **PPO-MT26b-sel** | Idem | Segundo treino, aos 27,5 milhões de decisões; selecionado entre 138 redes | 3 desafios com perturbação |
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

**Controle clássico (CC).** Calcula a velocidade máxima que ainda permite a frenagem, $`v=\sqrt{2ad}`$, converte o erro de velocidade em empuxo e orienta o foguete com um controlador proporcional-derivativo [[33]](#ref-33). Usa as mesmas 20 variáveis, as mesmas 25 ações e a mesma frequência de decisão da rede. Seus 38 ganhos foram ajustados com CMA-ES [[23]](#ref-23) em voos de treino. CC-P, CC-T e CC-X combinam os melhores ganhos de pouso e de interceptação de três ajustes independentes.

**Modelos de referência.** Seis modelos de uma versão anterior do projeto, cada um treinado uma única vez para um tipo de tarefa. Em cada desafio é reportado o melhor deles, escolhido na própria validação, o que os favorece [[34]](#ref-34).

### 3.7 Avaliação

**Treino, teste e validação.** Não há um conjunto fixo de dados: cada voo é gerado pelo simulador, e a semente define a sua condição inicial. As sementes foram divididas em três faixas sem repetição. O treino usa as menores que 1.000.000. O teste, de 1.000.000 a 1.999.999, serve para escolher a rede do jogo. A validação, a partir de 2.000.000, mede o resultado final e não escolhe nenhuma rede. Todos os resultados da seção 4 são de validação, exceto quando indicado.

**Variação do modelo.** Em conjuntos fixos de dados, a variação de um modelo costuma ser medida por validação cruzada, com o treino repetido em partições diferentes. Aqui os dados são gerados durante o treino, e a fonte de variação é a semente, que define os pesos iniciais, os sorteios e as condições iniciais dos voos. Resultados de aprendizado por reforço mudam bastante com ela [[11]](#ref-11), e por isso o treino completo foi repetido com dez sementes, com a mesma configuração. O número de treinos e a regra de escolha da rede foram fixados antes, e nenhum treino foi descartado.

**Escolha da rede do jogo.** Cada rede voou 1.000 vezes em cada um de 14 cenários de teste, e a nota é a média das taxas de sucesso. O PPO-MT23-t0 obteve a maior nota, 99,39%; as dos outros nove treinos vão de 99,01% a 99,23%. Uma rede de um treino anterior, então em uso no jogo, também concorreu e obteve 99,29% [[D3]](#dados). Ela não entra na média dos dez.

**Notação.** Um método é apresentado como **média ± desvio-padrão amostral** (divisor n − 1) entre os seus treinos ou ajustes independentes. O desvio indica quanto o resultado muda quando o treino é repetido. Uma rede sozinha é apresentada só pela sua taxa de sucesso, sem desvio, porque não há repetição. Diferenças são dadas em pontos percentuais (p.p.). Nas tabelas, o melhor resultado aparece em negrito, com todos os empates.

**Tempo de voo.** Média simples dos desafios, calculada sobre os voos concluídos.

**Duelo.** Dois modelos partem da mesma condição inicial. Vence o que conclui o desafio; se ambos concluem, o mais rápido. Diferenças menores que 0,1 s são empates.

**Critérios de adoção.** Cada mudança de método foi julgada por um critério definido antes da medida, com as sementes de validação (seção 6).

## 4. Resultados

### 4.1 Treino, teste e validação

**Tabela 3.** Taxa de sucesso do PPO-MT23 na média dos 11 desafios, com 10.000 voos por desafio e rede em cada etapa. Dados: [[D1]](#dados), [[D2]](#dados), [[D3]](#dados).

| Etapa | Sementes | PPO-MT23, 10 treinos | PPO-MT23-t0, no jogo |
| --- | --- | --- | --- |
| Treino | < 1.000.000 | 99,61% ± 0,24% | 99,84% |
| Teste | 1.000.000 a 1.999.999 | 99,60% ± 0,23% | 99,82% |
| Validação | ≥ 2.000.000 | 99,60% ± 0,24% | 99,84% |

As três etapas dão praticamente a mesma taxa. Não há sinal de que as redes tenham decorado as condições iniciais do treino.

![Taxa de sucesso durante o treinamento do PPO-MT23](figuras/treinamento_pt.png)

**Figura 2.** Taxa de sucesso durante o treinamento do PPO-MT23, em 14 cenários de teste com 200 voos cada. Faixa: média ± desvio-padrão dos dez treinos. Dados: [[D4]](#dados).

A variação entre treinos é grande no começo e diminui depois de cerca de 12 milhões de decisões (Figura 2).

### 4.2 Taxa de sucesso nos 11 desafios

**Tabela 4.** Taxa de sucesso por desafio. n = 10.000 voos por desafio e modelo (2.000 nos modelos de referência). Δ: PPO-MT23 − CC-P, em p.p. \* Combinação de condições ausente do treino do PPO-MT23. † Desafio ausente do treino dos modelos de referência. Dados: [[D1]](#dados), [[D2]](#dados), [[D7]](#dados), [[D20]](#dados).

| Desafio | Melhor referência | CC-P, 3 ajustes | PPO-MT23, 10 treinos | PPO-MT23-t0, no jogo | Δ (p.p.) |
| --- | --- | --- | --- | --- | --- |
| Pouso clássico | 59,80% (GA-L1) | **100,00% ± 0,00%** | 99,99% ± 0,01% | **100,00%** | −0,01 |
| Chegada veloz | 76,50% (GA-L1) | **100,00% ± 0,00%** | **100,00% ± 0,00%** | **100,00%** | 0,00 |
| Voo rasante | 82,95% (GA-L2) | **100,00% ± 0,00%** | 99,61% ± 0,25% | 99,92% | −0,39 |
| Tempestade \* † | 76,05% (GA-L1) | **100,00% ± 0,00%** | **100,00% ± 0,00%** | **100,00%** | 0,00 |
| De cabeça para baixo † | 13,30% (GA-L2) | **99,52% ± 0,18%** | 99,03% ± 0,35% | 99,48% | −0,49 |
| Barca à deriva † | 20,15% (GA-L2) | **100,00% ± 0,00%** | 99,99% ± 0,02% | **100,00%** | −0,01 |
| Tanque no fim † | 0,00% | 99,99% ± 0,01% | 99,98% ± 0,03% | **100,00%** | −0,01 |
| Caça ao alvo | 86,55% (GA-T1) | **100,00% ± 0,00%** | **100,00% ± 0,00%** | **100,00%** | 0,00 |
| Missão 3 alvos | 0,55% (GA-M1) | **100,00% ± 0,00%** | 99,58% ± 0,38% | 99,84% | −0,42 |
| Maratona 10 alvos \* † | 0,00% | **100,00% ± 0,00%** | 98,44% ± 1,49% | 99,33% | −1,56 |
| Missão impossível \* † | 0,00% | **100,00% ± 0,00%** | 98,95% ± 0,76% | 99,65% | −1,05 |
| **Média** | 37,80% | **99,96% ± 0,02%** | 99,60% ± 0,24% | 99,84% | −0,36 |

![Taxa de sucesso por desafio](figuras/sucesso_pt.png)

**Figura 3.** Taxa de sucesso por desafio: PPO-MT23, CC-P e o melhor modelo de referência. Barras: desvio-padrão entre dez treinos (PPO-MT23) e três ajustes (CC-P). Os modelos de referência foram treinados uma única vez. Dados: [[D2]](#dados), [[D7]](#dados), [[D20]](#dados).

O PPO-MT23 obteve 99,60% ± 0,24% na média, e o CC-P, 99,96% ± 0,02%. A diferença é de −0,36 p.p. O resultado se repete em todos os treinos: o melhor dos dez obteve 99,84%, e o pior dos três ajustes do CC-P, 99,94%. O PPO-MT23 não supera o CC-P em nenhum desafio, e a maior diferença ocorre na Maratona 10 alvos, −1,56 p.p. (Figura 4a).

![Diferença de taxa de sucesso entre PPO e controle clássico](figuras/diferenca_pt.png)

**Figura 4.** Diferença entre as médias de taxa de sucesso: (a) PPO-MT23 − CC-P nos 11 desafios; (b) PPO-MT26b − CC-X nos desafios com perturbação. Valores negativos favorecem o controle clássico. Barras: desvio-padrão entre os treinos da rede. Dados: [[D2]](#dados), [[D20]](#dados), [[D22]](#dados).

**Variação entre treinos.** A maior variação ocorreu na Maratona 10 alvos, 98,44% ± 1,49%, em que os treinos vão de 95,17% a 99,77%. Uma explicação possível é o acúmulo do risco: a missão exige dez alvos seguidos, e uma falha em qualquer um encerra o voo.

**Combinações ausentes do treino.** Nos três desafios marcados com \*, o PPO-MT23 obteve 100,00% ± 0,00% (Tempestade), 98,44% ± 1,49% (Maratona 10 alvos) e 98,95% ± 0,76% (Missão impossível) [[D2]](#dados). São combinações novas de condições já treinadas, no mesmo simulador.

**Modelos de referência.** O melhor em cada desafio obteve 37,80% na média [[D7]](#dados), mas seis dos 11 desafios não faziam parte do treino deles. Nos cinco restantes, com a massa de combustível constante, como no treino original em quatro deles, a comparação é de 66,18% contra 99,96% do PPO-MT23-t0 [[D8]](#dados). Como algoritmo, observação, frequência de decisão e recompensa mudaram em conjunto, o ganho não pode ser atribuído a um fator isolado.

### 4.3 Tempo de voo e duelos

**Tabela 5.** PPO-MT23-t0 e controladores clássicos, média dos 11 desafios. Dados: [[D1]](#dados), [[D5]](#dados), [[D6]](#dados).

| Modelo | Taxa de sucesso | Tempo de voo | PPO vence | PPO perde | Empate |
| --- | --- | --- | --- | --- | --- |
| PPO-MT23-t0 | 99,84% | **24,09 s** | – | – | – |
| CC-P | **99,97%** | 28,04 s | 90,70% | 7,41% | 1,89% |
| CC-T | 99,87% | 24,18 s | 39,80% | 55,67% | 4,53% |
| CC-0 | 99,93% | 31,27 s | 97,96% | 1,51% | 0,53% |

O PPO-MT23-t0 tem o menor tempo de voo, mas conclui menos voos que os três controladores. Ele vence a maioria dos duelos contra o CC-P e o CC-0 e perde a maioria contra o CC-T, que tem tempo médio quase igual.

### 4.4 Desafios com perturbação

Os três desafios repetem as condições iniciais da Chegada veloz, da Caça ao alvo e do Pouso clássico, com uma perturbação em cada (Tabela 1). A intensidade foi escolhida em voos de treino para diferenciar os modelos; portanto, a magnitude da queda do PPO-MT23 depende dessa escolha.

**Tabela 6.** Taxa de sucesso nos desafios com perturbação. n = 10.000 voos por desafio e modelo. Diferenças em p.p. Dados: [[D10]](#dados), [[D11]](#dados).

| Modelo | Mar agitado | Alvo em movimento | Motor falhando | Média |
| --- | --- | --- | --- | --- |
| PPO-MT26b-sel | 99,39% | 90,80% | 84,06% | 91,42% |
| PPO-MT23-t0 | 38,35% | 37,13% | 8,07% | 27,85% |
| CC-X | **100,00%** | **95,18%** | **99,38%** | **98,19%** |
| CC-0 | 94,95% | 49,09% | 90,19% | 78,08% |
| CC-P | 86,09% | 90,41% | 5,55% | 60,68% |
| CC-T | 17,58% | 90,41% | 2,25% | 36,75% |
| PPO-MT26b-sel − PPO-MT23-t0 | +61,04 | +53,67 | +75,99 | +63,57 |
| PPO-MT26b-sel − CC-X | −0,61 | −4,38 | −15,32 | −6,77 |

O PPO-MT23-t0 obteve 27,85%. A causa provável é a pequena reserva de frenagem: no instante mais exigente do Pouso clássico, ele usa uma fração média de 0,784 da desaceleração disponível, contra 0,238 do CC-X, em 1.000 pousos [[D15]](#dados).

O PPO-MT26b-sel supera o PPO-MT23-t0 nos três desafios e fica abaixo do CC-X em todos, com a maior diferença no Motor falhando. Nos duelos dos três desafios, vence o CC-X em 72,11% dos casos, por concluir em menos tempo [[D12]](#dados). No Motor falhando, 0,42% das condições iniciais não foram concluídas por nenhum modelo [[D13]](#dados).

### 4.5 Treinamento de uma rede única para os 14 desafios

Três configurações foram testadas para substituir as duas redes por uma, com três treinos cada. Elas foram comparadas aos três treinos do PPO-MT23 que existiam quando os critérios foram aplicados, com 99,65% ± 0,26% nos 11 desafios [[D21]](#dados). O critério exigia, entre outros itens, perda de no máximo 1 p.p. no pior caso. O pior caso é a diferença entre as médias menos uma margem de segurança, que cresce com o desvio-padrão e diminui com o número de treinos, calculada com a distribuição t de Student [[24]](#ref-24) e o método de Welch [[25]](#ref-25). Nas duas últimas configurações, exigia também tempo médio de voo menor que o do CC-0, 31,27 s.

**Tabela 7.** Configurações de rede única, com três treinos cada, avaliadas ao fim do treino. Δ: diferença para os três treinos anteriores do PPO-MT23. Dados: [[D16]](#dados), [[D21]](#dados).

| Configuração | 11 desafios | Δ (p.p.) | Pior caso (p.p.) | Tempo de voo | 3 com perturbação | Critério não atendido |
| --- | --- | --- | --- | --- | --- | --- |
| PPO-MT26a | 99,16% ± 0,24% | −0,49 | −1,15 | 33,9 ± 3,2 s | 87,76% ± 1,55% | Perda |
| PPO-MT26b | 98,19% ± 1,97% | −1,46 | −6,40 | 33,7 ± 2,8 s | 88,12% ± 1,15% | Perda e tempo |
| PPO-MT26b, ação amostrada | **99,51% ± 0,19%** | **−0,15** | **−0,74** | **31,4 ± 2,0 s** | **88,91% ± 0,83%** | Tempo |

Nenhuma configuração atendeu ao critério. Adotaram-se, então, duas redes: uma do PPO-MT23 nos 11 desafios padrão e o PPO-MT26b-sel nos três com perturbação. Este foi selecionado entre 138 redes salvas ao longo dos seis treinos com 26 cenários, em duas rodadas de voos de teste [[D17]](#dados). Nos 11 desafios padrão, ele obtém 95,18% [[D14]](#dados). A rede é escolhida pelo nome do desafio, pois nenhuma das 20 variáveis de entrada o informa.

### 4.6 Comparação entre métodos

As Tabelas 5 e 6 avaliam modelos individuais. Aqui, cada método é avaliado por todos os seus treinos ou ajustes, nas mesmas 10.000 condições iniciais por desafio.

**Tabela 8.** Média dos 11 desafios, por método. Δ: PPO-MT23 − controlador. Dados: [[D2]](#dados), [[D20]](#dados).

| Método | Taxa de sucesso | Tempo de voo | Δ (p.p.) |
| --- | --- | --- | --- |
| PPO-MT23, 10 treinos | 99,60% ± 0,24% | **24,33 ± 0,37 s** | – |
| CC-P, 3 ajustes | **99,96% ± 0,02%** | 30,18 ± 0,54 s | −0,36 |
| CC-T, 3 ajustes | 99,83% ± 0,04% | 24,62 ± 0,02 s | −0,23 |

O PPO-MT23 é o método mais rápido na média e o de menor taxa de sucesso dos três. O CC-0 não aparece por ter um único ajuste.

**Tabela 9.** Desafios com perturbação, por método. No PPO-MT26a e no PPO-MT26b, usa-se a rede de maior nota de teste de cada treino. Δ: método − CC-X. Dados: [[D10]](#dados), [[D20]](#dados), [[D22]](#dados).

| Método | Mar agitado | Alvo em movimento | Motor falhando | Média | Δ (p.p.) |
| --- | --- | --- | --- | --- | --- |
| PPO-MT26b, 3 treinos | 99,41% ± 0,91% | 84,12% ± 3,83% | 87,11% ± 4,67% | 90,21% ± 0,52% | −7,72 |
| PPO-MT26a, 3 treinos | **99,96% ± 0,07%** | 80,23% ± 5,60% | 89,73% ± 6,12% | 89,97% ± 0,99% | −7,96 |
| PPO-MT23, 10 treinos | 38,97% ± 3,74% | 45,41% ± 14,59% | 7,62% ± 3,28% | 30,67% ± 4,48% | −67,27 |
| CC-X, 3 ajustes | 99,95% ± 0,05% | **94,51% ± 0,59%** | **99,34% ± 0,06%** | **97,93% ± 0,18%** | – |

O CC-X tem a maior média. O PPO-MT26b-sel, com 91,42%, está acima da média do PPO-MT26b, o que é compatível com o viés de seleção entre 138 redes [[34]](#ref-34).

**Tabela 10.** Duelos do PPO-MT23 (dez treinos) contra os controladores nos 11 desafios. Dados: [[D21]](#dados).

| Controlador | PPO vence | PPO perde | Empate |
| --- | --- | --- | --- |
| CC-P | 85,51% ± 4,39% | 12,16% ± 4,04% | 2,32% ± 0,58% |
| CC-T | 35,84% ± 5,18% | 60,09% ± 5,67% | 4,07% ± 0,56% |
| CC-0 | 95,86% ± 2,12% | 3,36% ± 1,87% | 0,78% ± 0,32% |

### 4.7 Verificação no simulador aberto

O simulador publicado é uma reimplementação sem Numba, restrita aos três graus de liberdade usados. Em 258 voos de verificação nos 14 desafios e em um retirado do jogo, cada voo termina com o mesmo resultado e no mesmo passo do projeto original [S: [test_simulador.py](simulador/testes/test_simulador.py)]. Em 10.000 voos adicionais do Motor falhando, com sementes inéditas, o PPO-MT26b-sel obteve 83,94% [[D18]](#dados), valor próximo ao da Tabela 6. Comando: `python testes/medir_ia.py motor 10000 --original`.

O jogo publicado difere das condições de validação deste artigo; a opção `--original` restaura as condições da Tabela 1:

- posição inicial sorteada em uma área maior;
- desafios de alvo encerrados somente após o pouso;
- Missão 3 alvos e Maratona 10 alvos removidos, e Missão impossível renomeada para 5 alvos + pousar.

Nas regras do jogo, com 2.000 voos por desafio, o PPO-MT23-t0 obtém 98,35% no Tanque no fim, e o PPO-MT26b-sel, 80,00% no Motor falhando [[D19]](#dados).

### 4.8 Demonstrações

Voos de exemplo, que não representam médias. Os Vídeos 1 a 3 estão a 2x.

![Pouso clássico: GA-L1 (esquerda) e PPO-MT23-t0 (direita), nas três primeiras sementes de validação](assets/comparacao.gif)

**Vídeo 1.** Pouso clássico: GA-L1 (esquerda) e PPO-MT23-t0 (direita), nas três primeiras sementes de validação.

![Desafios com perturbação: CC-X (esquerda) e PPO-MT26b-sel (direita), na primeira semente de validação de cada desafio](assets/novos.gif)

**Vídeo 2.** Desafios com perturbação: CC-X (esquerda) e PPO-MT26b-sel (direita), na primeira semente de validação de cada desafio.

![Missão impossível: cinco alvos e pouso, com tempestade e barca em movimento (PPO-MT23-t0)](assets/impossivel.gif)

**Vídeo 3.** Missão impossível: cinco alvos e pouso, com tempestade e barca em movimento (PPO-MT23-t0).

![Simulador aberto, em velocidade real: seleção do desafio e duelo no Motor falhando](assets/simulador.gif)

**Vídeo 4.** Simulador aberto, em velocidade real: seleção do desafio e duelo no Motor falhando. O jogador (P1) é um piloto automático de teste; duelo escolhido entre os vencidos por ele.

## 5. Discussão

**Q1: tarefas distintas.** Sim. Uma única rede de 20.490 parâmetros concluiu pousos, interceptações e missões, e o resultado se repetiu nos dez treinos, de 99,05% a 99,84%.

**Q2: comparação com o controle clássico.** Não supera. O PPO-MT23 fica 0,36 p.p. abaixo do CC-P, com tempo de voo menor (Tabela 8). O controle clássico exigiu leis distintas para pouso e interceptação, corrigidas manualmente; a rede exigiu a definição de uma recompensa e de um conjunto de cenários. O esforço de projeto das duas abordagens não foi medido.

**Q3: perturbações ausentes do treino.** O desempenho cai. Com falhas de motor, a taxa de sucesso do PPO-MT23-t0 passa de 100,00% para 8,07%. A interpretação proposta é que a recompensa favorece voos rápidos e não remunera reserva de frenagem. CC-P e CC-T, ajustados nos mesmos cenários, apresentam queda semelhante no Motor falhando, o que sugere um efeito do objetivo de otimização, e não da rede.

**Rede única.** Uma hipótese para o resultado da seção 4.5 é o conflito entre tarefas, conhecido no aprendizado multitarefa [[26]](#ref-26): parte dos desafios favorece rapidez, e parte, cautela. Métodos que tratam esse conflito não foram testados.

## 6. Limitações

**Validade interna**

- **Número de modelos.** O PPO-MT23 tem dez treinos, mas os outros métodos têm três, e os modelos de referência, um. Com poucas repetições, o próprio desvio-padrão é incerto [[12]](#ref-12).
- **Viés de seleção.** Os resultados do PPO-MT23-t0 e do PPO-MT26b-sel descrevem essas redes, escolhidas entre várias, e não o desempenho esperado de um novo treino [[34]](#ref-34). Este é o do método (Tabelas 8 e 9).
- **Reutilização da validação.** As mesmas sementes de validação avaliaram as configurações da Tabela 7 e o PPO-MT26b-sel. Nenhuma rede foi selecionada por elas, mas as decisões de projeto consideraram esses resultados.
- **Desafio retirado.** Um desafio retirado do jogo foi medido e não entra nas médias; os dados estão [disponíveis](dados/). Ele fazia parte das médias quando os critérios da seção 4.5 foram definidos e aplicados; sem ele, as decisões são as mesmas.
- **Ausência de pré-registro público.** Os critérios foram registrados antes de cada medida em repositório privado [[35]](#ref-35).
- **Hiperparâmetros.** Definidos em testes curtos, com um treino cada, sem busca sistemática nem estudo de ablação completo.

**Validade estatística**

- **Amostras pareadas.** Os modelos usam as mesmas condições iniciais, e nenhum teste de hipótese foi aplicado às diferenças. As comparações se baseiam nas médias, nos desvios e nos resultados de cada treino.
- **Desvio perto do máximo.** Quando a média está próxima de 100%, a soma com o desvio-padrão pode passar do máximo da escala.

**Validade externa**

- **Simulação.** Física simplificada, voo no plano e observação sem ruído. Os resultados não se estendem a um veículo real.
- **Ruído de observação.** Foi avaliado como critério adicional nas duas últimas configurações da Tabela 7; a última não o atendeu. Os resultados não fazem parte deste artigo, e nenhuma robustez a ruído é afirmada.
- **Método de comparação.** Não houve comparação com orientação por otimização convexa [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4).
- **Dificuldade do jogo.** Os níveis do simulador aberto foram atribuídos pelo autor, sem teste com usuários.
- **Reprodutibilidade.** Redes, simulador e dados são públicos; o código de treino, não.

## 7. Conclusão

Uma única rede de 20.490 parâmetros, treinada em cerca de uma hora sem placa de vídeo, aprendeu pousos, interceptações e missões. Em dez treinos independentes, o método obteve 99,60% ± 0,24% de sucesso em 11 desafios simulados, contra 99,96% ± 0,02% do controlador clássico CC-P. A rede usada no jogo, PPO-MT23-t0, obteve 99,84% e vence o CC-P em 90,70% dos duelos, por ter menor tempo de voo. Sob perturbações ausentes do treino, seu desempenho cai para 27,85%, e uma segunda rede, treinada com elas, ainda fica abaixo do controle clássico ajustado.

**Trabalhos futuros:** informar o desafio à rede, para retomar a política única; aumentar o número de treinos dos outros métodos; comparar com orientação por otimização convexa; e avaliar a dificuldade com usuários.

## Disponibilidade de dados e código

- **Dados:** todos os arquivos citados com D estão em [dados/](dados/). O programa [conferir.py](conferir.py) recalcula e confere cada medida desta página e da do simulador. O programa [figuras.py](figuras.py) gera as Figuras 1 a 4.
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
| D1 | PPO-MT23-t0 nos 11 desafios, validação, 10.000 voos cada | [piloto_desafios.json](dados/piloto_desafios.json) |
| D2 | PPO-MT23, dez treinos, nos 11 desafios, validação | [treinos_validacao.json](dados/treinos_validacao.json) |
| D3 | PPO-MT23, dez treinos, nas sementes de treino e de teste, e a nota que escolhe a rede do jogo | [treinos_treino.json](dados/treinos_treino.json), [treinos_teste.json](dados/treinos_teste.json), [treinos_escolha.json](dados/treinos_escolha.json) |
| D4 | Curvas de treinamento do PPO-MT23 e duração de cada treino | [treinos_curva_t0.csv](dados/treinos_curva_t0.csv), [treinos_curva_t1.csv](dados/treinos_curva_t1.csv), [treinos_curva_t2.csv](dados/treinos_curva_t2.csv), [treinos_curva_t3.csv](dados/treinos_curva_t3.csv), [treinos_curva_t4.csv](dados/treinos_curva_t4.csv), [treinos_curva_t5.csv](dados/treinos_curva_t5.csv), [treinos_curva_t6.csv](dados/treinos_curva_t6.csv), [treinos_curva_t7.csv](dados/treinos_curva_t7.csv), [treinos_curva_t8.csv](dados/treinos_curva_t8.csv), [treinos_curva_t9.csv](dados/treinos_curva_t9.csv), [tempos_treino.csv](dados/tempos_treino.csv) |
| D5 | CC-P, CC-T e CC-0 nos 11 desafios | [controle_desafios.json](dados/controle_desafios.json), [controle_rapido_desafios.json](dados/controle_rapido_desafios.json), [controle_calmo_desafios.json](dados/controle_calmo_desafios.json) |
| D6 | Duelos do PPO-MT23-t0 contra CC-P, CC-T e CC-0 | [duelo_controle.json](dados/duelo_controle.json) |
| D7 | Modelos de referência nos 11 desafios, 2.000 voos cada | [ref_GA-L1.json](dados/ref_GA-L1.json), [ref_GA-L2.json](dados/ref_GA-L2.json), [ref_GA-T1.json](dados/ref_GA-T1.json), [ref_GA-M1.json](dados/ref_GA-M1.json), [ref_PPO-T1.json](dados/ref_PPO-T1.json), [ref_PPO-M3.json](dados/ref_PPO-M3.json) |
| D8 | PPO-MT23-t0 e modelos de referência com massa de combustível constante | [tanque_parado_piloto_desafios.json](dados/tanque_parado_piloto_desafios.json), [tanque_parado_ref_GA-L1.json](dados/tanque_parado_ref_GA-L1.json), [tanque_parado_ref_GA-L2.json](dados/tanque_parado_ref_GA-L2.json), [tanque_parado_ref_GA-T1.json](dados/tanque_parado_ref_GA-T1.json), [tanque_parado_ref_GA-M1.json](dados/tanque_parado_ref_GA-M1.json), [tanque_parado_ref_PPO-T1.json](dados/tanque_parado_ref_PPO-T1.json), [tanque_parado_ref_PPO-M3.json](dados/tanque_parado_ref_PPO-M3.json) |
| D9 | PPO-MT23-t0 no ambiente original | [jogo_desafios.json](dados/jogo_desafios.json) |
| D10 | PPO-MT26b-sel, PPO-MT23-t0 e os dez treinos do PPO-MT23 nos desafios com perturbação | [novos_piloto_provas.json](dados/novos_piloto_provas.json), [novos_piloto.json](dados/novos_piloto.json), [treinos_novos.json](dados/treinos_novos.json) |
| D11 | CC-P, CC-T, CC-0 e CC-X nos desafios com perturbação | [novos_controle.json](dados/novos_controle.json), [novos_controle_rapido.json](dados/novos_controle_rapido.json), [novos_controle_calmo.json](dados/novos_controle_calmo.json), [novos_controle_novos.json](dados/novos_controle_novos.json) |
| D12 | Duelos do PPO-MT26b-sel nos desafios com perturbação | [novos_duelo_provas.json](dados/novos_duelo_provas.json) |
| D13 | Condições iniciais não concluídas por nenhum modelo | [novos_sem_solucao.json](dados/novos_sem_solucao.json) |
| D14 | PPO-MT26b-sel nos 11 desafios | [novos_piloto_provas_nos_12.json](dados/novos_piloto_provas_nos_12.json) |
| D15 | Fração da desaceleração disponível usada por modelo | [novos_freada.csv](dados/novos_freada.csv) |
| D16 | PPO-MT26a, PPO-MT26b e PPO-MT26b com ação amostrada, três treinos cada | [regra_5_7_nova_12.json](dados/regra_5_7_nova_12.json), [regra_5_7_nova_provas.json](dados/regra_5_7_nova_provas.json), [regra_5_8_nova_12.json](dados/regra_5_8_nova_12.json), [regra_5_8_nova_provas.json](dados/regra_5_8_nova_provas.json), [regra_5_9_nova_12.json](dados/regra_5_9_nova_12.json), [regra_5_9_nova_provas.json](dados/regra_5_9_nova_provas.json) |
| D17 | Seleção do PPO-MT26b-sel entre 138 redes | [regra_5_10_rodada_1.csv](dados/regra_5_10_rodada_1.csv), [regra_5_10_rodada_2.json](dados/regra_5_10_rodada_2.json) |
| D18 | PPO-MT26b-sel no simulador aberto, Motor falhando, 10.000 voos | [simulador_aberto.json](dados/simulador_aberto.json) |
| D19 | PPO-MT23-t0 e PPO-MT26b-sel nas regras do jogo publicado, 2.000 voos por desafio | [simulador_jogo.json](dados/simulador_jogo.json) |
| D20 | Três ajustes independentes de CC-P, CC-T e CC-X | [controle_ajustes.json](dados/controle_ajustes.json), [controle_rapido_ajustes.json](dados/controle_rapido_ajustes.json), [novos_controle_ajustes.json](dados/novos_controle_ajustes.json) |
| D21 | Duelos do PPO-MT23 (dez treinos) contra CC-P, CC-T e CC-0, e os três treinos anteriores do PPO-MT23 | [treinos_duelo_preciso.json](dados/treinos_duelo_preciso.json), [treinos_duelo_rapido.json](dados/treinos_duelo_rapido.json), [treinos_duelo_calmo.json](dados/treinos_duelo_calmo.json), [treinos_anteriores.json](dados/treinos_anteriores.json) |
| D22 | Rede de maior nota de seleção de cada treino do PPO-MT26a e do PPO-MT26b | [novos_provas_treinos_0998.json](dados/novos_provas_treinos_0998.json), [novos_provas_treinos_09995.json](dados/novos_provas_treinos_09995.json) |
| D23 | Passos por segundo do ambiente original e do compilado, 10 repetições | [velocidade.json](dados/velocidade.json) |

Nos arquivos, `n` são os voos, `sucesso` é o percentual concluído, `segundos` é o tempo médio, os campos terminados em `_dp` são o desvio-padrão entre voos e `falhas` conta os motivos de falha. A pasta [dados/](dados/) traz a cópia dos arquivos do projeto; os dos modelos de referência foram renomeados com os identificadores da Tabela 2. D18 e D19 vêm do simulador aberto.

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

<a id="ref-24"></a>[24] STUDENT. The Probable Error of a Mean. *Biometrika*, v. 6, n. 1, p. 1–25, 1908. <https://doi.org/10.1093/biomet/6.1.1>

<a id="ref-25"></a>[25] WELCH, B. L. The Generalization of 'Student's' Problem when Several Different Population Variances are Involved. *Biometrika*, v. 34, p. 28–35, 1947. <https://doi.org/10.1093/biomet/34.1-2.28>

<a id="ref-26"></a>[26] YU, T. et al. Gradient Surgery for Multi-Task Learning. arXiv:2001.06782, 2020. <https://arxiv.org/abs/2001.06782>

<a id="ref-27"></a>[27] SUTTON, R. S.; BARTO, A. G. *Reinforcement Learning: An Introduction*. 2. ed. Cambridge: MIT Press, 2018. <https://mitpressbookstore.mit.edu/book/9780262039246>

<a id="ref-28"></a>[28] SPACEX. *Falcon User's Guide*. 2025. <https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf>

<a id="ref-29"></a>[29] HAIRER, E.; NØRSETT, S. P.; WANNER, G. *Solving Ordinary Differential Equations I: Nonstiff Problems*. 2. ed. Berlin: Springer, 1993. <https://doi.org/10.1007/978-3-540-78862-1>

<a id="ref-30"></a>[30] NOAA; NASA; USAF. *U.S. Standard Atmosphere, 1976*. NASA-TM-X-74335, 1976. <https://ntrs.nasa.gov/citations/19770009539>

<a id="ref-31"></a>[31] STULL, R. B. (ed.). *An Introduction to Boundary Layer Meteorology*. Dordrecht: Springer, 1988. <https://doi.org/10.1007/978-94-009-3027-8>

<a id="ref-32"></a>[32] PARDO, F. et al. Time Limits in Reinforcement Learning. In: *Proceedings of the 35th International Conference on Machine Learning (ICML)*, PMLR, v. 80, p. 4045–4054, 2018. <https://proceedings.mlr.press/v80/pardo18a.html>

<a id="ref-33"></a>[33] ÅSTRÖM, K. J.; MURRAY, R. M. *Feedback Systems: An Introduction for Scientists and Engineers*. Princeton: Princeton University Press, 2008. <https://www.degruyterbrill.com/document/doi/10.1515/9781400828739/html>

<a id="ref-34"></a>[34] CAWLEY, G. C.; TALBOT, N. L. C. On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. *Journal of Machine Learning Research*, v. 11, p. 2079–2107, 2010. <https://www.jmlr.org/papers/v11/cawley10a.html>

<a id="ref-35"></a>[35] NOSEK, B. A. et al. The preregistration revolution. *Proceedings of the National Academy of Sciences*, v. 115, n. 11, p. 2600–2606, 2018. <https://doi.org/10.1073/pnas.1708274114>

## Licença

**All Rights Reserved.** O código-fonte do projeto está em repositório privado. A pasta [simulador](simulador/) é código aberto, sob [licença MIT](simulador/LICENSE).
