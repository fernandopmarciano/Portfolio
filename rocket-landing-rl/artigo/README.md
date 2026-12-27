# Uma rede neural pequena pousa foguetes num jogo: aprendizado por reforço multitarefa contra um controle clássico

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/) · 26 de dezembro de 2026 · versão 0.18.0 do projeto

> Relatório técnico em formato de artigo. **Não passou por revisão por pares.** Os números em colchetes são a bibliografia, no fim da página. Os códigos **D** são os [arquivos de dados](#dados) de onde sai cada medida, e **S** é o [código aberto do simulador](../simulador/).

## Resumo

**Contexto.** O pouso propulsivo de foguetes costuma ser resolvido por otimização, com um modelo do veículo. **Objetivo.** Medir até onde vai uma rede neural pequena, treinada do zero e sem placa de vídeo, num simulador de jogo com física simplificada, e compará-la com um controle clássico ajustado para as mesmas tarefas. **Método.** Uma rede de 20.490 parâmetros foi treinada com PPO em 23 cenários ao mesmo tempo, três vezes, com sementes diferentes. O teste tem 12 desafios de 10.000 voos cada, em sementes que não participaram do treino nem da escolha. **Resultados.** A rede escolhida conclui 99,72% [99,69; 99,75] dos voos (IC 95%), e os três treinos, 99,49% ± 0,27 [98,82; 100,00] (média ± desvio-padrão [IC 95%]). O controle clássico conclui um pouco mais: 99,93% [99,92; 99,95], uma diferença de −0,21 [−0,25; −0,18] ponto. Entre três treinos e três ajustes do controle, porém, a diferença é −0,40 [−1,09; +0,28] e não se distingue de zero. Em três provas criadas para derrotar a rede, ela cai para 34,55% [34,01; 35,09]; uma segunda rede, dedicada a elas, chega a 91,42% [91,09; 91,73], ainda abaixo do controle ajustado, com 98,19% [98,03; 98,33]. **Conclusão.** A rede aprende sozinha um comportamento quase tão confiável quanto o do controle feito à mão, e mais rápido que duas das três versões dele. Mas não o supera em voos concluídos, e perde a confiabilidade quando a tarefa pede uma folga que o treino não cobrou.

**Palavras-chave:** aprendizado por reforço; PPO; multitarefa; pouso de foguete; controle clássico; avaliação estatística.

## 1. Introdução

Pousar um foguete com o próprio motor é um problema de controle com pouco combustível, motor limitado e uma única chance [[1]](#ref-1). A solução de referência é a orientação por otimização convexa, que calcula a trajetória a partir de um modelo do veículo [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4). O aprendizado por reforço [[30]](#ref-30) profundo segue outro caminho: a política é aprendida por tentativa em simulação, e já foi aplicada ao pouso planetário com seis graus de liberdade [[5]](#ref-5).

Este trabalho trata de uma versão de jogo desse problema. A física é inspirada no primeiro estágio do Falcon 9 [[31]](#ref-31), mas simplificada, e os números do veículo são valores do jogo, não estimativas do foguete real. O interesse está em três perguntas:

1. Uma única rede pequena, treinada em cerca de uma hora num computador comum, resolve tarefas diferentes, como pousar, caçar alvos e cumprir missões?
2. Ela faz melhor que um controle clássico ajustado com cuidado para as mesmas tarefas?
3. O que acontece quando a tarefa muda de um jeito que o treino não previu?

**Contribuições.** (i) Uma avaliação com 10.000 voos por desafio, três treinos independentes e intervalo de confiança em toda medida. (ii) Uma comparação com um adversário forte, nas mesmas largadas, que mostra onde a rede perde. (iii) O registro de tentativas que não deram certo, julgadas por regras escritas antes de cada teste. (iv) Um [simulador aberto](../simulador/) com as duas redes, para jogar e conferir.

## 2. Trabalhos relacionados

**Orientação para o pouso.** Açıkmeşe e Ploen formularam a descida propulsada em Marte como programação convexa [[2]](#ref-2). A abordagem foi estendida para minimizar o erro de pouso [[3]](#ref-3) e para tratar limites não convexos do motor e da inclinação sem perda [[4]](#ref-4). O controle clássico deste trabalho é mais simples que esses métodos: não resolve otimização em voo. A comparação da seção 4 não vale para eles.

**Aprendizado por reforço no pouso.** Gaudet, Linares e Furfaro treinaram uma política para pouso planetário com seis graus de liberdade [[5]](#ref-5). Aqui o voo usa três graus, e as tarefas incluem alvos no ar e missões.

**Treino em muitos cenários.** Variar o simulador a cada voo é a ideia do *domain randomization*, proposto para levar redes da simulação ao mundo real [[6]](#ref-6). Escolher a ordem ou a frequência das tarefas é aprendizado por currículo [[7]](#ref-7), [[8]](#ref-8). Simular muitos agentes em paralelo encurta o treino de horas para minutos [[9]](#ref-9). Este projeto usa as três ideias, sem alegar transferência para um veículo real.

**Neuroevolução.** Algoritmos genéticos podem treinar redes profundas em tarefas de reforço [[10]](#ref-10). A versão anterior deste projeto usava um, e seus modelos servem aqui de ponto de partida.

**Avaliação.** Resultados de aprendizado por reforço variam muito com a semente e com detalhes de implementação [[11]](#ref-11), e poucas repetições pedem intervalos, não só médias [[12]](#ref-12). As escolhas da seção 3.6 vêm daí.

## 3. Método

### 3.1 Simulador

O estado é integrado com Runge-Kutta de quarta ordem [[32]](#ref-32) a cada 0,02 s. As equações originais têm seis graus de liberdade, e o jogo usa três: posição horizontal, altura e uma rotação. O foguete tem 42,6 m, 2 t de massa seca e até 18 t de combustível. O motor regula de 40% a 100% da força, ou fica apagado, e gasta massa. Há arrasto e sustentação, com densidade do ar que cai exponencialmente com a altura a partir do valor padrão ao nível do mar [[33]](#ref-33), vento médio com perfil logarítmico [[34]](#ref-34) e rajadas por um processo de Ornstein-Uhlenbeck [[13]](#ref-13). Todas as constantes estão no código [S: [fisica.py](../simulador/foguete/fisica.py)].

Para o treino, o mesmo jogo foi compilado com Numba [[14]](#ref-14) e roda 1.024 foguetes em paralelo. Num núcleo só, faz 1,31 ± 0,10 mil [1,24; 1,38] vezes mais passos por segundo que o ambiente original (média ± desvio de 10 repetições [IC 95%]) [[D23]](#dados). No ambiente original, com interface Gymnasium [[15]](#ref-15), a rede escolhida concluiu 99,6% [98,8; 99,9] de 720 voos [[D9]](#dados), resultado compatível com o da Tabela 2.

### 3.2 Tarefas e critério de sucesso

A Tabela 1 traz os 12 desafios e as três provas difíceis. As largadas são sorteadas dentro das faixas indicadas.

**Tabela 1.** Condições de largada. \* Combinação que não existe no treino. Fonte: [S: [desafios.py](../simulador/foguete/desafios.py)].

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

Um **pouso** vale quando pernas ou motor tocam a barca a menos de 5 m/s na vertical e de 8 m/s no total, com menos de 10° de inclinação e de 15°/s de rotação, a pelo menos 5 m da borda. Um **alvo** vale quando alguma parte do foguete chega a 8 m do centro dele. Uma **missão** exige todos os alvos, na ordem, e o pouso. Qualquer outro fim é falha, inclusive o tempo esgotado [S: [voo.py](../simulador/foguete/voo.py)].

### 3.3 Rede, observação e ação

A política é uma rede de duas camadas ocultas de 128 neurônios com ativação tanh: 20 → 128 → 128 → 10, com 20.490 parâmetros. O crítico tem o mesmo tamanho (19.329 parâmetros) e só existe no treino. As 20 entradas são distâncias ao objetivo em duas escalas, velocidades em duas escalas, seno e cosseno da inclinação, rotação, relação entre peso e empuxo, motor atual, tipo de objetivo, posição do objetivo seguinte e um relógio de tempo sem descer. O relógio só funciona no começo do treino (seção 3.5). Na seleção, no teste e no jogo ele vale sempre zero, e a rede voa com 19 entradas úteis. As distâncias passam por arco-seno hiperbólico, que distingue bem os valores pequenos sem cortar os grandes. As 10 saídas escolhem um de cinco níveis de motor e um de cinco de rotação. A rede decide 10 vezes por segundo e, no teste, usa sempre a ação mais provável [S: [pilotos.py](../simulador/foguete/pilotos.py)].

### 3.4 Recompensa

A recompensa combina um termo de potencial, custos pequenos por decisão e um valor no fim do voo. O termo de potencial segue Ng, Harada e Russell, que provaram que essa forma não muda a política ótima [[16]](#ref-16). Nas missões a prova não se aplica por inteiro, como explico no fim desta seção:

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

**Onde a prova não vale.** Quando a rede acerta um alvo intermediário, o potencial dele é encerrado em zero, e o do objetivo seguinte começa a contar já do seu próprio valor. A fórmula acima perde, nesse passo, o termo $`\gamma\,\Phi(s_{t+1})`$. Como $`\Phi`$ é negativo, isso equivale a um prêmio extra por alvo, maior quanto mais longe estiver o próximo objetivo. Portanto, nas missões não há garantia de que a política ótima seja a mesma da recompensa sem o potencial. Não medi o efeito disso.

### 3.5 Treino

O algoritmo é o PPO [[17]](#ref-17) com estimativa generalizada de vantagem [[18]](#ref-18) e otimizador Adam [[19]](#ref-19), na implementação do Stable-Baselines3 [[20]](#ref-20) sobre PyTorch [[21]](#ref-21) e NumPy [[22]](#ref-22).

| Hiperparâmetro | Valor | Hiperparâmetro | Valor |
|---|---|---|---|
| Decisões por treino | 40 milhões | Desconto γ | 0,998 (0,9995 na rede 2) |
| Foguetes em paralelo | 1.024 | λ do GAE | 0,95 |
| Decisões por coleta | 64 por foguete | Corte do PPO | 0,2 |
| Épocas por coleta | 4 | KL alvo | 0,03 |
| Minilote | 4.096 | Entropia | 0,01 → 0,0005 |
| Taxa de aprendizado | 5·10⁻⁴, queda linear | Norma máxima do gradiente | 0,5 |

O desconto de 0,998 dá um horizonte de $`1/(1-\gamma)`$ = 500 decisões [[30]](#ref-30), ou 50 s. O treino mistura 23 cenários. A cada cinco coletas, o peso de cada um passa a ser $`0{,}25 + 4p(1-p)`$, com $`p`$ a taxa de sucesso recente: recebe mais voos o que está sendo aprendido, e nada é abandonado. Durante os primeiros 30% do treino, ficar 3 s sem descer encerra o pouso, o que impede a rede de aprender só a pairar. Num processador Ryzen 5 5600G, sem placa de vídeo, os três treinos da rede 1 levaram 51,6 ± 3,4 minutos [43,1; 60,1], e os seis com 26 cenários, 29,2 ± 2,0 minutos [27,1; 31,3] [[D4]](#dados). Não investiguei por que os últimos foram mais rápidos.

### 3.6 Avaliação

**Separação das sementes.** Há três faixas disjuntas: treino (menores que 1.000.000), seleção (de 1.000.000 a 1.999.999) e teste (a partir de 2.000.000). A rede do jogo é a de maior nota de seleção entre três treinos: 99,29% [99,14; 99,42], contra 99,07% [98,90; 99,22] e 99,23% [99,07; 99,36] das outras [[D3]](#dados). As três quase empatam nessa nota.

**Adversário.** O controle clássico calcula a velocidade com que ainda dá para frear, $`v=\sqrt{2ad}`$, transforma o erro de velocidade em empuxo e gira o foguete com um controlador proporcional-derivativo [[36]](#ref-36). Lê as mesmas 20 variáveis, escolhe entre as mesmas 25 ações e decide com a mesma frequência. Seus 38 ganhos foram ajustados com CMA-ES [[23]](#ref-23) em voos de treino. Há três versões: a *precisa* só conta voos perdidos, a *rápida* conta também o tempo, e a *calma* é o ponto de partida do ajuste. Uma quarta foi ajustada para as três provas difíceis.

**Modelos anteriores.** Seis modelos de julho de 2026, treinados com algoritmo genético ou PPO, um para cada estilo de voo. Em cada desafio vale o melhor deles, escolhido no próprio teste, o que os favorece [[37]](#ref-37).

**Estatística.** Proporções de voos trazem o intervalo de 95% de Wilson [[24]](#ref-24), que cobre melhor que o usual quando a proporção está perto de 100% [[25]](#ref-25). Diferenças entre pilotos usam o método de Newcombe a partir dos dois intervalos [[26]](#ref-26). As médias entre treinos trazem desvio-padrão e intervalo t [[27]](#ref-27), e a diferença entre dois métodos de treino, o de Welch [[28]](#ref-28). Se os três treinos empatam em 100%, vale o intervalo de Wilson dos voos somados.

**Tempos.** O tempo médio conta só os voos concluídos e é a média simples dos desafios. O intervalo de 95% vem do desvio-padrão dos voos em cada desafio. Entre treinos, valem o desvio-padrão e o intervalo t.

**Regras de adoção.** Cada mudança na IA do jogo foi julgada por um critério escrito antes da medida. O julgamento usou as sementes de teste. Portanto, o teste não escolheu nenhuma rede, mas decidiu se um método entrava no jogo (seção 6).

## 4. Resultados

### 4.1 Os 12 desafios

**Tabela 2.** Voos concluídos [IC 95%]: 10.000 por desafio e piloto, e 2.000 nos modelos anteriores. O controle é a versão precisa. Dados: [[D1]](#dados), [[D2]](#dados), [[D5]](#dados), [[D7]](#dados).

| Desafio | Melhor modelo anterior | Controle clássico | Rede 1 | Rede 1 − controle (pontos) | Três treinos, média ± DP |
|---|---|---|---|---|---|
| Pouso clássico | 59,8% [57,6; 61,9] | 100,00% [99,96; 100,00] | **100,00% [99,96; 100,00]** | 0,00 [−0,04; +0,04] | 100,00% ± 0,01 [99,98; 100,00] |
| Chegada veloz | 76,5% [74,6; 78,3] | 100,00% [99,96; 100,00] | **100,00% [99,96; 100,00]** | 0,00 [−0,04; +0,04] | 100,00% ± 0,00 [99,99; 100,00] |
| Voo rasante | 83,0% [81,2; 84,5] | 100,00% [99,96; 100,00] | **99,40% [99,23; 99,53]** | −0,60 [−0,77; −0,46] | 99,68% ± 0,25 [99,06; 100,00] |
| Tempestade | 76,0% [74,1; 77,9] | 100,00% [99,96; 100,00] | **100,00% [99,96; 100,00]** | 0,00 [−0,04; +0,04] | 100,00% ± 0,00 [99,99; 100,00] |
| De cabeça para baixo | 13,3% [11,9; 14,9] | 99,67% [99,54; 99,76] | **99,20% [99,01; 99,36]** | −0,47 [−0,68; −0,26] | 98,97% ± 0,27 [98,30; 99,64] |
| Barca à deriva | 20,1% [18,4; 22,0] | 100,00% [99,96; 100,00] | **100,00% [99,96; 100,00]** | 0,00 [−0,04; +0,04] | 100,00% ± 0,00 [99,99; 100,00] |
| Tanque no fim | 0,0% [0,0; 0,2] | 99,98% [99,93; 99,99] | **99,84% [99,74; 99,90]** | −0,14 [−0,24; −0,06] | 99,94% ± 0,09 [99,72; 100,00] |
| Caça ao alvo | 86,5% [85,0; 88,0] | 100,00% [99,96; 100,00] | **100,00% [99,96; 100,00]** | 0,00 [−0,04; +0,04] | 100,00% ± 0,00 [99,99; 100,00] |
| Missão 3 alvos | 0,6% [0,3; 1,0] | 100,00% [99,96; 100,00] | **100,00% [99,96; 100,00]** | 0,00 [−0,04; +0,04] | 99,66% ± 0,36 [98,76; 100,00] |
| Maratona 10 alvos | 0,0% [0,0; 0,2] | 100,00% [99,96; 100,00] | **99,96% [99,90; 99,98]** | −0,04 [−0,10; 0,00] | 98,67% ± 1,86 [94,05; 100,00] |
| Missão impossível | 0,0% [0,0; 0,2] | 100,00% [99,96; 100,00] | **99,81% [99,70; 99,88]** | −0,19 [−0,30; −0,11] | 99,25% ± 0,68 [97,57; 100,00] |
| Caos | 21,2% [19,5; 23,1] | 99,55% [99,40; 99,66] | **98,45% [98,19; 98,67]** | −1,10 [−1,38; −0,83] | 97,74% ± 0,62 [96,20; 99,28] |
| **Média** | 36,42% [35,82; 37,04] | 99,93% [99,92; 99,95] | **99,72% [99,69; 99,75]** | −0,21 [−0,25; −0,18] | 99,49% ± 0,27 [98,82; 100,00] |

![Diferença em pontos percentuais entre a rede e o controle clássico em cada desafio](figuras/diferenca_pt.png)

**Figura 1.** Rede menos controle em voos concluídos, com IC 95%: a rede 1 contra a versão precisa nos 12 desafios, e a rede 2 contra a versão ajustada nas três provas difíceis. À esquerda do zero, o controle vence. A escala muda entre os painéis. Dados: [[D1]](#dados), [[D5]](#dados), [[D10]](#dados), [[D11]](#dados).

A rede 1 conclui 99,72% [99,69; 99,75] dos voos na média [[D1]](#dados). Em sete desafios, a diferença para o controle cabe no erro. Nos outros cinco o controle conclui mais, e a maior distância está no Caos: −1,10 [−1,38; −0,83] ponto.

**O método repete, com uma ressalva.** A média dos três treinos é 99,49% ± 0,27 [98,82; 100,00] [[D2]](#dados). A variação se concentra na maratona, em que um dos treinos concluiu 96,54% [96,16; 96,88].

**Condições não vistas.** Nos três desafios marcados com \* na Tabela 1, os três treinos concluem 100,00% ± 0,00 [99,99; 100,00] (Tempestade), 98,67% ± 1,86 [94,05; 100,00] (Maratona) e 99,25% ± 0,68 [97,57; 100,00] (Missão impossível) [[D2]](#dados). São combinações novas de condições já vistas, no mesmo simulador.

![Curva de aprendizado dos três treinos](../assets/treino_pt.png)

**Figura 2.** Nota de seleção ao longo dos três treinos. Dados: [[D4]](#dados).

**Em relação aos modelos anteriores.** O melhor de seis em cada desafio conclui 36,42% [35,82; 37,04] na média [[D7]](#dados). Sete dos 12 desafios não existiam no treino deles. Nos cinco que existiam, e com o combustível parado como no treino original, a comparação é 66,18% [64,86; 67,48] contra 99,98% [99,97; 99,99] [[D8]](#dados). É a mais justa das duas. Mudaram ao mesmo tempo o algoritmo, a observação, a frequência de decisão e a recompensa, então o ganho não pode ser atribuído a um só deles.

### 4.2 Velocidade e duelos

**Tabela 3.** A rede 1 contra as três versões do controle, na média dos 12 desafios. A rede leva 24,41 s [24,38; 24,43] por voo. Tempos com IC 95%. No duelo, com a mesma largada, vence quem conclui e, se os dois concluem, quem chega antes; menos de 0,1 s é empate. Dados: [[D1]](#dados), [[D5]](#dados), [[D6]](#dados).

| Controle | Concluídos | Tempo médio | Rede 1 − controle | Rede 1 vence | Rede 1 perde | Empates |
|---|---|---|---|---|---|---|
| Preciso | 99,93% [99,92; 99,95] | 27,35 s [27,32; 27,38] | −0,21 [−0,25; −0,18] | 81,98% [81,76; 82,19] | 15,23% [15,03; 15,43] | 2,79% [2,70; 2,89] |
| Rápido | 99,78% [99,75; 99,80] | 23,56 s [23,54; 23,58] | −0,06 [−0,10; −0,02] | 27,65% [27,40; 27,91] | 68,71% [68,44; 68,97] | 3,64% [3,54; 3,75] |
| Calmo | 99,79% [99,76; 99,82] | 30,56 s [30,54; 30,59] | −0,07 [−0,11; −0,03] | 95,51% [95,39; 95,63] | 3,86% [3,75; 3,97] | 0,63% [0,59; 0,68] |

A rede é mais rápida que as versões precisa e calma e vence as duas na maioria dos duelos. A versão rápida é melhor nos dois critérios: conclui mais e chega antes.

### 4.3 Três provas feitas para a rede perder

As três provas repetem largadas conhecidas com uma novidade em cada. A dificuldade foi regulada em voos de treino até separar os pilotos, por isso o tamanho da queda da rede 1 é em parte escolha minha, e não uma propriedade geral.

**Tabela 4.** Voos concluídos [IC 95%], 10.000 por prova e piloto; nas duas últimas linhas, diferenças em pontos. Dados: [[D10]](#dados), [[D11]](#dados).

| Piloto | Mar agitado | Alvo em movimento | Motor falhando | Média |
|---|---|---|---|---|
| Rede 2 | 99,39% [99,22; 99,52] | 90,80% [90,22; 91,35] | 84,06% [83,33; 84,76] | 91,42% [91,09; 91,73] |
| Rede 1 | 49,67% [48,69; 50,65] | 43,05% [42,08; 44,02] | 10,93% [10,33; 11,56] | 34,55% [34,01; 35,09] |
| Controle ajustado | 100,00% [99,96; 100,00] | 95,18% [94,74; 95,58] | 99,38% [99,21; 99,52] | 98,19% [98,03; 98,33] |
| Controle calmo | 94,95% [94,50; 95,36] | 49,09% [48,11; 50,07] | 90,19% [89,59; 90,76] | 78,08% [77,60; 78,54] |
| Controle preciso | 86,09% [85,40; 86,75] | 90,41% [89,82; 90,97] | 5,55% [5,12; 6,02] | 60,68% [60,13; 61,23] |
| Controle rápido | 17,58% [16,85; 18,34] | 90,41% [89,82; 90,97] | 2,25% [1,98; 2,56] | 36,75% [36,20; 37,29] |
| Rede 2 − Rede 1 | +49,72 [+48,73; +50,71] | +47,75 [+46,62; +48,87] | +73,13 [+72,17; +74,05] | +56,87 [+56,24; +57,49] |
| Rede 2 − controle ajustado | −0,61 [−0,78; −0,47] | −4,38 [−5,08; −3,68] | −15,32 [−16,06; −14,60] | −6,77 [−7,12; −6,42] |

A rede 1, que não treinou nessas condições, conclui 34,55% [34,01; 35,09]. A explicação mais provável é a falta de folga. No pior momento da descida do Pouso clássico, ela usa 0,76 ± 0,04 da freada possível, e o controle ajustado, 0,24 ± 0,11 (média ± desvio entre pousos) [[D15]](#dados). Quem freia no limite não tem como compensar um motor que apaga por meio segundo.

O Motor falhando é a prova mais difícil para a rede 2: 84,06% [83,33; 84,76]. Pelo menos um dos pilotos testados venceu cada largada do mar e do alvo. Com o motor falhando, 0,42% [0,31; 0,57] das largadas não foram vencidas por nenhum, 42 em 10.000 [[D13]](#dados).

Nos duelos somados das três provas, a rede 2 vence o controle ajustado em 72,11% [71,60; 72,61] das vezes, embora conclua menos voos, porque chega antes no mar e no motor [[D12]](#dados).

### 4.4 Uma rede para tudo: três tentativas recusadas

Antes de usar duas redes, tentei três vezes treinar uma só para as 15 provas. A regra pedia, entre outros critérios, que a perda nos 12 desafios não passasse de 1 ponto, com o IC 95% inteiro acima desse limite. Nas duas últimas tentativas, pedia também um tempo médio por voo abaixo de 30,6 s, o do controle calmo. Nesse critério valia a média, e não o intervalo.

**Tabela 5.** Três treinos por tentativa, média ± desvio [IC 95%]. A diferença é para os três treinos da rede 1. A última coluna traz os critérios que bastaram para recusar. Dados: [[D16]](#dados), [[D2]](#dados).

| Tentativa | Os 12 desafios | Diferença (pontos) | Tempo por voo | As 3 provas difíceis | Por que foi recusada |
|---|---|---|---|---|---|
| 26 cenários, γ = 0,998 | 98,74% ± 0,21 [98,22; 99,25] | −0,75 [−1,38; −0,12] | 33,0 ± 3,1 s [25,4; 40,7] | 87,76% ± 1,55 [83,90; 91,62] | pode perder mais de 1 ponto |
| 26 cenários, γ = 0,9995 | 97,79% ± 2,00 [92,82; 100,00] | −1,70 [−6,72; +3,32] | 32,9 ± 2,6 s [26,4; 39,3] | 88,12% ± 1,15 [85,25; 90,98] | pode perder mais de 1 ponto; passa de 30,6 s |
| O mesmo, sorteando a ação | 99,29% ± 0,33 [98,48; 100,00] | −0,20 [−0,98; +0,58] | 30,8 ± 1,9 s [26,2; 35,4] | 88,91% ± 0,83 [86,86; 90,96] | passa de 30,6 s |

As três ganham muito nas provas difíceis e nenhuma passou na regra. No tempo, a recusa vem da média: com só três treinos, os intervalos são largos e incluem os 30,6 s. A saída foi usar duas redes, cada uma onde é boa. A segunda foi escolhida entre 138 redes guardadas ao longo de seis treinos, em duas rodadas de voos de seleção [[D17]](#dados). No teste, ela supera a rede 1 nas três provas (Tabela 4). Fora delas não serve: nos 12 desafios concluiria 93,82% [93,68; 93,96] [[D14]](#dados). Quem escolhe a rede é o jogo, pelo nome da prova, porque nenhuma das 20 variáveis informa isso.

### 4.5 Conferência no simulador aberto

O simulador publicado foi escrito de novo, sem Numba, só com os três graus de liberdade usados. Em 258 voos de referência, espalhados pelas 15 provas, cada voo termina do mesmo jeito e no mesmo passo que no projeto original [S: [test_simulador.py](../simulador/testes/test_simulador.py)]. Em 10.000 voos novos do Motor falhando, com sementes que nenhuma etapa anterior usou, a rede 2 conclui 83,94% [83,21; 84,65] [[D18]](#dados), compatível com os 84,06% [83,33; 84,76] da Tabela 4. Para repetir: `python testes/medir_ia.py motor 10000 --original`.

**O jogo publicado não é igual ao teste deste artigo.** Depois dessas medidas, ele mudou para ficar melhor de jogar. A opção `--original` desfaz as mudanças:

- a largada é sorteada numa área maior do mapa;
- os desafios de alvo só terminam depois do pouso;
- Caos, Missão 3 alvos e Maratona 10 alvos saíram do menu, e a Missão impossível se chama 5 alvos + pousar.

As redes são as mesmas, sem treino novo, mas os números mudam. Em 2.000 voos por desafio com as regras do jogo, a rede 1 conclui 96,5% [95,6; 97,2] no Tanque no fim, e a rede 2, 80,0% [78,2; 81,7] no Motor falhando [[D19]](#dados). Os valores deste artigo valem só para as condições da Tabela 1. O jogo também roda no [navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/), sem instalar nada.

### 4.6 Quanto varia de um modelo para outro

As tabelas 2 a 4 medem pilotos prontos: o erro delas é o de voo para voo. Um treino novo daria outra rede, e um ajuste novo, outro controle. Aqui cada método foi repetido três vezes do zero, com sementes diferentes, e todos voaram as mesmas 10.000 largadas de teste por prova. O número é a média ± desvio-padrão entre os modelos, com o IC 95% da média pela t de Student [[27]](#ref-27), e a diferença entre métodos usa Welch [[28]](#ref-28).

**Tabela 6.** Média dos 12 desafios, três modelos por método. A última coluna é a rede 1 menos o controle, em pontos. Dados: [[D2]](#dados), [[D20]](#dados).

| Método | Voos concluídos | Tempo por voo | Rede 1 − controle |
|---|---|---|---|
| Rede 1, três treinos | 99,49% ± 0,27 [98,82; 100,00] | 24,1 ± 0,3 s [23,3; 25,0] | – |
| Controle preciso, três ajustes | 99,89% ± 0,04 [99,79; 100,00] | 29,4 ± 0,5 s [28,1; 30,7] | −0,40 [−1,09; +0,28] |
| Controle rápido, três ajustes | 99,73% ± 0,05 [99,60; 99,86] | 23,99 ± 0,01 s [23,96; 24,01] | −0,24 [−0,93; +0,45] |

**A vantagem do controle não se confirma entre métodos.** Entre os dois pilotos da Tabela 2, o controle preciso conclui mais, com folga sobre o erro. Entre os métodos, a diferença é de −0,40 [−1,09; +0,28] ponto, e o intervalo inclui o zero: com três modelos de cada lado, não dá para dizer qual método conclui mais. Nestas amostras, a rede variou mais de um treino para outro que o controle de um ajuste para outro. O controle calmo não entra na tabela porque é o ponto de partida, sem ajuste nem sorteio.

**Tabela 7.** As três provas difíceis, três modelos por método. Na rede 2, vale a rede de maior nota de seleção em cada treino, e não a melhor de todas. A última coluna é a diferença da média para o controle ajustado, em pontos. Dados: [[D10]](#dados), [[D20]](#dados), [[D22]](#dados).

| Método | Mar agitado | Alvo em movimento | Motor falhando | Média | Menos o controle |
|---|---|---|---|---|---|
| Rede 2, γ = 0,9995 | 99,41% ± 0,91 [97,15; 100,00] | 84,12% ± 3,83 [74,62; 93,63] | 87,11% ± 4,67 [75,51; 98,71] | 90,21% ± 0,52 [88,93; 91,50] | −7,72 [−9,08; −6,36] |
| Rede 2, γ = 0,998 | 99,96% ± 0,07 [99,79; 100,00] | 80,23% ± 5,60 [66,31; 94,15] | 89,73% ± 6,12 [74,54; 100,00] | 89,97% ± 0,99 [87,51; 92,43] | −7,96 [−10,46; −5,46] |
| Rede 1 | 43,70% ± 6,79 [26,84; 60,56] | 42,39% ± 13,10 [9,85; 74,92] | 9,86% ± 4,48 [0,00; 20,98] | 31,98% ± 2,65 [25,41; 38,56] | −65,95 [−72,54; −59,36] |
| Controle ajustado | 99,95% ± 0,05 [99,83; 100,00] | 94,51% ± 0,59 [93,06; 95,97] | 99,34% ± 0,06 [99,19; 99,48] | 97,93% ± 0,18 [97,48; 98,39] | – |

**Aqui a vantagem do controle se confirma.** Ela é maior que a variação entre modelos nos dois descontos. Já a rede 2 do jogo conclui 91,42% [91,09; 91,73], acima da média dos treinos: parte desse número provavelmente vem de ela ter sido a escolhida entre 138 [[37]](#ref-37). De um treino novo, o que se espera é o valor da Tabela 7.

**Tabela 8.** Duelos nos 12 desafios, com cada um dos três treinos da rede 1 contra as versões do controle que estão no jogo. Dados: [[D21]](#dados).

| Controle | A rede vence | A rede perde | Empates |
|---|---|---|---|
| Preciso | 81,33% ± 5,43 [67,84; 94,82] | 16,12% ± 5,06 [3,55; 28,68] | 2,55% ± 0,45 [1,42; 3,68] |
| Rápido | 30,94% ± 7,21 [13,02; 48,86] | 65,62% ± 7,51 [46,95; 84,29] | 3,44% ± 0,43 [2,38; 4,51] |
| Calmo | 93,57% ± 2,05 [88,48; 98,65] | 5,61% ± 1,84 [1,03; 10,18] | 0,83% ± 0,21 [0,31; 1,34] |

**O que não tem variação entre modelos.** Cada modelo de julho foi treinado uma vez só, e a terceira tentativa da Tabela 5 reaproveita os treinos da segunda. Para julho, só existe o erro de voo para voo.

## 5. Discussão

**Pergunta 1: uma rede pequena resolve tarefas diferentes?** Sim, dentro deste simulador. Uma rede de 20 mil parâmetros conclui pousos, alvos e missões, e três treinos do zero chegam a resultados parecidos.

**Pergunta 2: ela é melhor que o controle clássico?** Não, em voos concluídos. Entre os dois pilotos do jogo, a diferença é pequena, −0,21 [−0,25; −0,18] ponto, mas maior que o erro de voo para voo. Entre os métodos, contando a variação de um modelo para outro, ela é −0,40 [−1,09; +0,28] e cabe no erro (Tabela 6). O que a rede oferece é outra coisa: ninguém escreveu como voar. O controle exigiu uma lei para pousar e outra para caçar alvos, corrigidas à mão. A rede exigiu uma recompensa e um conjunto de cenários, que também são trabalho humano. Não medi o esforço dos dois lados, então não afirmo qual custa menos.

**Pergunta 3: o que acontece quando a tarefa muda?** A rede 1 perde quase toda a confiabilidade no Motor falhando, de 100,00% [99,96; 100,00] no pouso equivalente para 10,93% [10,33; 11,56]. A leitura que faço é que ela aprendeu a voar no limite: a recompensa paga por chegar cedo, e nada no treino cobrava folga. O mesmo ocorre com as versões precisa e rápida do controle, ajustadas nos mesmos cenários (Tabela 4). O problema parece ser do objetivo, e não da rede.

**Por que uma rede só não bastou?** Uma hipótese é que as tarefas puxam a política para lados opostos: pressa numas, cautela noutras. Conflito entre tarefas é um problema conhecido do aprendizado multitarefa [[29]](#ref-29). Não testei métodos que o atacam, nem informei à rede em que prova ela está.

## 6. Limitações e ameaças à validade

**Validade interna**

- **Só três modelos por método.** Vale para os treinos e para os ajustes do controle (seção 4.6). O intervalo entre treinos é largo, e diferenças pequenas entre métodos não podem ser vistas [[12]](#ref-12).
- **A rede 2 é a melhor de 138.** O número dela foi medido em voos separados da escolha, mas descreve aquela rede, e não o que um treino novo daria [[37]](#ref-37). A seção 4.6 mede essa variação.
- **O teste foi consultado mais de uma vez.** As mesmas sementes de teste julgaram as tentativas da Tabela 5 e a rede 2. Nenhuma rede foi escolhida por elas, mas as decisões sobre o passo seguinte viram esses resultados.
- **Regras sem registro externo.** Os critérios foram escritos antes de cada medida, no repositório privado, e não num registro público [[40]](#ref-40).
- **Hiperparâmetros.** Vêm de testes curtos com um treino cada. Não houve busca sistemática nem estudo de ablação completo.

**Validade estatística**

- **Largadas pareadas tratadas como independentes.** Rede e controle voam as mesmas largadas, e o intervalo da diferença não usa isso, como faria um método para proporções pareadas [[38]](#ref-38). Com resultados que tendem a falhar juntos, ele fica mais largo que o necessário.
- **Sem correção para comparações múltiplas.** São 15 desafios, sem um ajuste como o de Holm [[39]](#ref-39). As conclusões se apoiam nas médias, e não em um desafio isolado perto do limite.
- **Médias de desafios diferentes.** O intervalo da média trata os voos como uma amostra só, o que é conservador quando as taxas diferem entre desafios [[41]](#ref-41).

**Validade externa**

- **É um jogo.** A física é simplificada, o voo é no plano e a leitura do estado é perfeita. Nada aqui permite concluir sobre um foguete real.
- **Não afirmo robustez a erro de leitura.** Fiz um teste com erro nos sensores, e ele foi um dos critérios da regra nas duas últimas tentativas da Tabela 5. A terceira também falhou nele. Os resultados ficaram fora deste artigo, que trata do jogo, onde a leitura é perfeita.
- **O adversário não é o estado da arte.** Não comparei com orientação por otimização convexa [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4).
- **Não houve teste com pessoas.** Os níveis de dificuldade do simulador aberto (Fácil a Extremo) foram atribuídos por mim, e não medidos com jogadores.
- **O treino não é público.** As redes, o simulador e os dados são; o código de treino, não. A seção 3 descreve o que é preciso para refazê-lo, mas uma repetição exata depende do autor.

## 7. Conclusão

Uma rede de 20 mil parâmetros, treinada em menos de uma hora sem placa de vídeo, conclui 99,72% [99,69; 99,75] dos voos em 12 desafios de um jogo de foguete. Um controle clássico bem ajustado conclui 99,93% [99,92; 99,95]. Contando a variação entre três modelos de cada método, a diferença é −0,40 [−1,09; +0,28] ponto, e não dá para dizer qual método conclui mais. A rede do jogo não o supera em confiabilidade, mas vence a versão precisa em 81,98% [81,76; 82,19] dos duelos, por chegar antes. Quando a tarefa passa a exigir folga, ela falha, e a correção custou uma segunda rede.

**Trabalhos futuros**, em ordem de utilidade: informar à rede em que prova ela está, para voltar a ter uma só; repetir cada método mais vezes, porque três modelos deixam os intervalos largos; comparar com orientação por otimização; e medir a dificuldade com jogadores.

## Disponibilidade de dados e código

- **Dados:** todos os arquivos citados com D estão em [dados/](dados/). O programa [conferir.py](conferir.py) refaz as contas e confere cada medida com intervalo desta página, da página do projeto e da do simulador. Também reprova percentual sem erro.
- **Simulador e redes:** [código aberto](../simulador/), licença MIT, também [no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/).
- **Código de treino:** repositório privado, disponível sob pedido ao autor.

## Como citar

MARCIANO, F. *Uma rede neural pequena pousa foguetes num jogo: aprendizado por reforço multitarefa contra um controle clássico*. Relatório técnico, 2026. <https://github.com/fernandopmarciano/Portfolio/tree/main/rocket-landing-rl/artigo>

## Declarações

**Uso de IA generativa.** O código, as análises e este texto foram feitos com assistência do Claude, da Anthropic. O autor definiu os objetivos e os critérios e responde pelo conteúdo. **Financiamento:** nenhum. **Conflito de interesses:** o autor é também o desenvolvedor do sistema avaliado. **Participantes humanos:** nenhum.

<a id="dados"></a>
## Dados

| Código | O que mede | Arquivos |
|---|---|---|
| D1 | A primeira rede nos 12 desafios, 10.000 voos cada | [piloto_desafios.json](dados/piloto_desafios.json) |
| D2 | Os três treinos nos mesmos 12 desafios | [sementes_desafios.json](dados/sementes_desafios.json) |
| D3 | Os três treinos na prova de seleção | [sementes_selecao.json](dados/sementes_selecao.json) |
| D4 | Curva de aprendizado e minutos de cada treino | [curva_s0.csv](dados/curva_s0.csv), [curva_s1.csv](dados/curva_s1.csv), [curva_s2.csv](dados/curva_s2.csv), [tempos_treino.csv](dados/tempos_treino.csv) |
| D5 | As três versões do controle clássico nos 12 desafios | [controle_desafios.json](dados/controle_desafios.json), [controle_rapido_desafios.json](dados/controle_rapido_desafios.json), [controle_calmo_desafios.json](dados/controle_calmo_desafios.json) |
| D6 | Duelos da primeira rede contra o controle, nas mesmas largadas | [duelo_controle.json](dados/duelo_controle.json) |
| D7 | Os seis modelos anteriores nos 12 desafios, 2.000 voos cada | [julho_ga_mission1_gen100.json](dados/julho_ga_mission1_gen100.json), [julho_ppo_mission3_best.json](dados/julho_ppo_mission3_best.json), [julho_ppo_target_best.json](dados/julho_ppo_target_best.json), [julho_realistic_best.json](dados/julho_realistic_best.json), [julho_realistic_general.json](dados/julho_realistic_general.json), [julho_target_best.json](dados/julho_target_best.json) |
| D8 | A IA e os modelos anteriores sem gasto de combustível | [tanque_parado_piloto_desafios.json](dados/tanque_parado_piloto_desafios.json), [tanque_parado_julho_ga_mission1_gen100.json](dados/tanque_parado_julho_ga_mission1_gen100.json), [tanque_parado_julho_ppo_mission3_best.json](dados/tanque_parado_julho_ppo_mission3_best.json), [tanque_parado_julho_ppo_target_best.json](dados/tanque_parado_julho_ppo_target_best.json), [tanque_parado_julho_realistic_best.json](dados/tanque_parado_julho_realistic_best.json), [tanque_parado_julho_realistic_general.json](dados/tanque_parado_julho_realistic_general.json), [tanque_parado_julho_target_best.json](dados/tanque_parado_julho_target_best.json) |
| D9 | A primeira rede no ambiente original do jogo | [jogo_desafios.json](dados/jogo_desafios.json) |
| D10 | As duas redes nas três provas difíceis, e os três treinos da rede 1 nelas | [novos_piloto_provas.json](dados/novos_piloto_provas.json), [novos_piloto.json](dados/novos_piloto.json), [novos_sementes.json](dados/novos_sementes.json) |
| D11 | As quatro versões do controle nas três provas difíceis | [novos_controle.json](dados/novos_controle.json), [novos_controle_rapido.json](dados/novos_controle_rapido.json), [novos_controle_calmo.json](dados/novos_controle_calmo.json), [novos_controle_novos.json](dados/novos_controle_novos.json) |
| D12 | Duelos da segunda rede nas três provas difíceis | [novos_duelo_provas.json](dados/novos_duelo_provas.json) |
| D13 | Largadas que ninguém venceu | [novos_sem_solucao.json](dados/novos_sem_solucao.json) |
| D14 | A segunda rede nos 12 desafios | [novos_piloto_provas_nos_12.json](dados/novos_piloto_provas_nos_12.json) |
| D15 | Quanto da freada possível cada piloto usa | [novos_freada.csv](dados/novos_freada.csv) |
| D16 | As três tentativas de rede única, três treinos cada | [regra_5_7_nova_12.json](dados/regra_5_7_nova_12.json), [regra_5_7_nova_provas.json](dados/regra_5_7_nova_provas.json), [regra_5_8_nova_12.json](dados/regra_5_8_nova_12.json), [regra_5_8_nova_provas.json](dados/regra_5_8_nova_provas.json), [regra_5_9_nova_12.json](dados/regra_5_9_nova_12.json), [regra_5_9_nova_provas.json](dados/regra_5_9_nova_provas.json) |
| D17 | A escolha da segunda rede entre 138 | [regra_5_10_rodada_1.csv](dados/regra_5_10_rodada_1.csv), [regra_5_10_rodada_2.json](dados/regra_5_10_rodada_2.json) |
| D18 | A segunda rede no simulador aberto, com as largadas originais, 10.000 voos novos no Motor falhando | [simulador_aberto.json](dados/simulador_aberto.json) |
| D19 | As duas redes no jogo publicado, com as largadas do jogo, 2.000 voos por desafio | [simulador_jogo.json](dados/simulador_jogo.json) |
| D20 | Três ajustes independentes do controle: preciso e rápido nos 12 desafios, e o das provas difíceis nelas | [controle_ajustes.json](dados/controle_ajustes.json), [controle_rapido_ajustes.json](dados/controle_rapido_ajustes.json), [novos_controle_ajustes.json](dados/novos_controle_ajustes.json) |
| D21 | Duelos dos três treinos da rede 1 contra cada controle | [duelo_treinos_preciso.json](dados/duelo_treinos_preciso.json), [duelo_treinos_rapido.json](dados/duelo_treinos_rapido.json), [duelo_treinos_calmo.json](dados/duelo_treinos_calmo.json) |
| D22 | A rede de maior nota de seleção em cada um dos seis treinos, nas três provas difíceis | [novos_provas_treinos_0998.json](dados/novos_provas_treinos_0998.json), [novos_provas_treinos_09995.json](dados/novos_provas_treinos_09995.json) |
| D23 | Passos por segundo do ambiente original e do compilado, 10 repetições | [velocidade.json](dados/velocidade.json) |

Nos arquivos, `n` são os voos, `sucesso` é o percentual concluído, `ic95` é o intervalo de Wilson e `falhas` conta os motivos de falha. A pasta [dados/](dados/) traz a cópia dos arquivos do projeto, sem alteração. D18 e D19 vêm do simulador aberto.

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
