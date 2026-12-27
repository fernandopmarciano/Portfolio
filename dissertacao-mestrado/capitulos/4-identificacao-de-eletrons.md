🇧🇷 **Português**  ·  🇬🇧 [English](4-identificacao-de-eletrons.en.md)

[Artigo](../README.md) · ← [Capítulo 3](3-cern-lhc-atlas.md) · [Método](../README.md#sec-5) →

<a id="sec-4"></a>

# 4. Sistema de Identificação e Filtragem de Elétrons do ATLAS

A detecção e identificação de elétrons é importante no estudo de diversos processos físicos no ATLAS, como citado na [seção 2.2](2-fisica-de-particulas.md#sec-2-2). Para isso, existem cadeias de computadores dedicadas a esse propósito e que cumprem os requisitos de tempo e processamento impostos sobre a taxa de dados que é gerada por seus detectores. As principais informações sobre as partículas com carga elétrica, são coletadas em seus calorímetros, e para isso, possuem dois níveis de filtragem específicos para a calorimetria do ATLAS. São eles, o primeiro nível de Filtragem para o Sistema de Calorimetria (*L1Calo*) e o *Trigger* de Alto Nível para o Sistema de Calorimetria (*HLTCalo*).

<a id="fig-4-1"></a>

![Figura 4.1: Representação do sistema de TDAQ, do ATLAS para a Run 2](../figuras/fig-4-1.png)

**Figura 4.1.** Representação do sistema de TDAQ, do ATLAS para a *Run 2* . Adaptado de [[66]](../README.md#ref-66).

<a id="sec-4-1"></a>

## 4.1 Primeiro Nível de Filtragem Baseado em Calorimetria (*L1Calo*)

O L1Calo [[67]](../README.md#ref-67), [[68]](../README.md#ref-68), [[69]](../README.md#ref-69), implementado em nível de *hardware* programável do tipo FPGA, capacita a implementação de algoritmos complexos através de circuitos integrados. O L1Calo realiza uma seleção inicial da alta taxa de dados produzida pelos diversos subconjuntos de detectores dentro da região $`\lvert\eta\rvert \lt 2\text{,}5`$, que devem atender aos requisitos de tempo e processamento. Para conseguir reduzir a taxa de eventos de 40 MHz para 100 kHz, o L1Calo coleta a informação de 6 células dos calorímetros para produzir um único sinal, resultado da soma analógica das 6 células, reduzindo assim a granularidade; além disso, esse sinal é comparado com os limiares de energia pré-definidos. Após isso, o L1Calo busca qual dessas células possui assinaturas distintas de eventos com canais de interesse, excluindo tais dados. Utilizando informações diretamente dos calorímetros Eletromagnético e Hadrônico e aplicando cortes em algumas variáveis da calorimetria, como a Energia Transversa ($`E_T`$) e os Perfis dos Chuveiros de partículas, tanto longitudinais quanto laterais, o L1Calo busca por Regiões de Interesse (RoI) nesse sistema, para que então sejam selecionados para a próxima etapa. Na calorimetria do ATLAS, o L1Calo faz uso de Torres de Filtragem (TT) que se expandem lateralmente em uma região com granularidade $`(\Delta\eta\times\Delta\phi)\approx0\text{,}1\times0\text{,}1`$ ao longo de todo o calorímetro, utilizando uma janela deslizante para selecionar os pontos com maior energia em uma região de $`2\times2`$, que está contida em uma janela de $`4\times4`$, para o ECAL e o HCA, como demonstrado na [Figura 4.2](#fig-4-2).

<a id="fig-4-2"></a>

![Figura 4.2: Representação das Torres de Filtragem, utilizadas no L1 do ATLAS, para a seleção de elétrons, na Run 2](../figuras/fig-4-2.png)

**Figura 4.2.** Representação das Torres de Filtragem, utilizadas no L1 do ATLAS, para a seleção de elétrons, na *Run 2*. Retirado de [[69]](../README.md#ref-69).

Após selecionar uma RoI, o L1Calo aplica um corte em $`\eta`$ e $`\phi`$ através de um algoritmo de dois critérios, onde o primeiro critério de hipótese determina possíveis Regiões de Interesse através de cálculos que envolvem a energia depositada em cada TT e em torres vizinhas. Além disso, o L1Calo possui outros três critérios para identificação de elétrons [[69]](../README.md#ref-69) no ATLAS: o Isolamento Eletromagnético ($`\text{EM}_{\text{isol}}`$), o Isolamento Hadrônico ($`\text{HAD}_{\text{isol}}`$) e o Núcleo Hadrônico ($`\text{HAD}_{\text{core}}`$). O $`\text{EM}_{\text{isol}}`$ é aprovado caso a soma da energia de 12 Torres Eletromagnéticas que estão localizadas ao redor de 4 *clusters* eletromagnéticos seja menor ou igual a um limiar de energia estabelecido para aquele corte. Já o $`\text{HAD}_{\text{isol}}`$ é aprovado caso a soma da energia de 12 Torres Hadrônicas que estão localizadas ao redor do Núcleo Hadrônico seja menor ou igual a um limiar de energia estabelecido para aquele corte. Por fim, o último critério $`\text{HAD}_{\text{core}}`$ é aprovado caso a soma da energia de 4 Torres Hadrônicas, que estejam posicionadas na parte traseira dos *clusters* Eletromagnéticos, seja menor ou igual a um limiar de energia estabelecido para aquele corte. Caso seja aprovada pelos critérios do L1Calo, a RoI é rotulada e enviada para o próximo nível de filtragem, o HLT.

<a id="sec-4-2"></a>

## 4.2 O Filtro de Alto Nível (HLT)

Diferente do L1, o HLT [[65]](../README.md#ref-65), [[68]](../README.md#ref-68) dispõe de mais latência, pela redução da taxa de dados que chega até ele, por isso é implementado a nível de *software* e utiliza computadores para processar as informações provenientes da RoI aprovada pelo primeiro nível de filtragem. O HLT é dividido em duas etapas principais, sendo a primeira nomeada como Etapa Rápida, enquanto a segunda é a Etapa Precisa. A [Figura 4.3](#fig-4-3) demonstra através de um fluxograma sobre as etapas do HLT.

<a id="fig-4-3"></a>

![Figura 4.3: A sequência de reconstrução e seleção empregada em cadeias de seleção de elétrons e fótons durante a Run-2](../figuras/fig-4-3.png)

**Figura 4.3.** A sequência de reconstrução e seleção empregada em cadeias de seleção de elétrons e fótons durante a Run-2. Retirado de [[66]](../README.md#ref-66).

<a id="sec-4-2-1"></a>

### 4.2.1 Reconstrução Rápida do Calorímetro e Pré-Seleção Rápida para Elétrons

Para cumprir as demandas de latência, o algoritmo recebe uma RoI aprovada pelo L1 e realiza a extração de características (FEX - Feature Extraction) e variáveis altamente discriminantes baseadas nas informações obtidas dos calorímetros. Tais informações são extraídas rapidamente e com um custo computacional relativamente baixo, com a finalidade de reconstruir o calorímetro de forma eficiente. A seguir, as principais grandezas físicas calculadas na etapa de Reconstrução Rápida do Calorímetro:

- $`E_{\text{ratio}}`$: Variável definida pela razão entre a diferença de energia, entre o maior depósito de energia e o segundo maior, e a soma de suas energias na EM1.

   ```math
   E_{\text{ratio}} = \frac{E^{\text{S1}}_{\text{max,1}} - E^{\text{S1}}_{\text{max,2}}}{E^{\text{S1}}_{\text{max,1}} + E^{\text{S1}}_{\text{max,2}}}
   \qquad\text{(4.1)}
   ```

- Vazamento em $`\eta`$ ($`R_\eta`$): Variável que utiliza a energia depositada na EM2 em uma região de $`m\times n`$ células em $`\eta`$ e $`\phi`$ ao redor da célula mais energética.

   ```math
   R_{\eta} = \frac{E_{3 \times 7}}{E_{7 \times 7}}
   \qquad\text{(4.2)}
   ```

- Energia Transversa Eletromagnética ($`R_{T,\text{EM}}`$): Variável definida como a soma da energia transversa depositada ao longo de cada camada do EM, em uma região de $`\eta\times\phi = 3\times 7`$ células, centrada na célula mais energética da EM2.
- Vazamento Hadrônico ($`R_{\text{had}}`$): Variável definida pela razão entre a energia transversa em HAD1 e a energia transversa eletromagnética.

   ```math
   E_{\text{had}} = \frac{E^{\text{had}}_{\text{T}}}{E^{\text{EM}}_{\text{T}}}
   \qquad\text{(4.3)}
   ```

- Anéis de Energia (*Rings*): Anéis construídos a partir do primeiro anel que é a célula com maior energia depositada na posição $`\eta\times\phi`$ do EM2. O próximo anel é montado a partir da soma da energia das células adjacentes ao anel anterior, e esse método se repete até que a condição de quantidade de anéis por camada do detector seja satisfeita.

Após a reconstrução das grandezas físicas descritas, o HLT inicializa seu sistema de filtragem através de um Algoritmo de Hipótese (HYPO) que possui dois tipos de estratégia, baseados em sua Energia transversa ($`E_T`$), definida como:

```math
E_T =\sqrt{m^2 + p_T^2}
\qquad\text{(4.4)}
```

- $`E_T \lt 15\text{ GeV}`$ $`\rightarrow`$ Cortes Lineares (*CutBased*): Para essa faixa de baixa energia transversa, o HLT aplica cortes sequenciais nas variáveis descritivas de calorimetria (vide [Tabela 4.3](#tab-4-3)).
- $`E_T \geq 15\text{ GeV}`$ $`\rightarrow`$ Redes Neurais (NeuralRinger): Para essa faixa de alta energia transversa é empregado um *ensemble* de redes neurais[^5] para a filtragem de elétrons (e fótons) através de uma abordagem multivariável chamada *NeuralRinger*.

<a id="sec-4-2-1-1"></a>

#### 4.2.1.1 *CutBased*

O Algoritmo *Cutbased* se baseia em cortes rígidos nas variáveis obtidas pelo calorímetro no HLT, descritas anteriormente: $`E_{\text{ratio}}`$, $`R_\eta`$, $`R_{T,\text{EM}}`$ e $`R_{\text{had}}`$, esses cortes dependem do tipo de objeto físico, região de energia, região do calorímetro e critérios previamente estabelecidos. Atualmente, os dados coletados pelos detectores são divididos em 3 regiões em $`E_T`$ e 9 em $`\eta`$, o que compõe um espaço de fase de 27 regiões. O *CutBased* atualmente é empregado para $`E_T \lt 15\text{ GeV}`$ no ATLAS com as seguintes regiões:

1) As regiões em $`E_T`$ são:

- $`E_T \lt 12`$ GeV;
- $`12 \leq E_T \lt 22`$ GeV; e
- $`E_T \geq 22`$ GeV.

2) As regiões de $`\eta`$ são definidas em fronteiras que definem as 9 regiões que definem a posição do candidato a elétron; para isso, as 10 fronteiras estão representadas na [Tabela 4.1](#tab-4-1).

<a id="tab-4-1"></a>

**Tabela 4.1.** Posição em $`\lvert\eta\rvert`$ das fronteiras que delimitam as 9 regiões adotadas para o *ensemble* de cortes, no ATLAS.

| $`\lvert\eta\rvert`$ | 0,0 | 0,6 | 0,8 | 1,15 | 1,37 | 1,52 | 1,81 | 2,01 | 2,37 | 2,47 |
|---|---|---|---|---|---|---|---|---|---|---|

<a id="sec-4-2-1-2"></a>

#### 4.2.1.2 O *NeuralRinger*

O NeuralRinger [[25]](../README.md#ref-25) é um algoritmo que emprega a soma de energia em anéis concêntricos à posição de incidência da partícula na célula mais energética, esses anéis apresentam formato retangular segmentado no plano $`\eta\times\phi`$ como mostra a [Figura 4.4](#fig-4-4).

Para $`E_T \geq 15`$ GeV, o HYPO seleciona o *NeuralRinger* [[70]](../README.md#ref-70), [[66]](../README.md#ref-66), [[25]](../README.md#ref-25), uma abordagem multivariada, baseada em aprendizado de máquina, que foi implementada em 2017 para a região $`\lvert\eta\rvert \lt 2\text{,}5`$. O *NeuralRinger* é mais eficiente e com alta rejeição de eventos não interessantes para todas as cadeias primárias[^6] do *menu* do *trigger*.

Esse algoritmo utiliza a informação do calorímetro através de anéis concêntricos de energia (Informação Anelada da Calorimetria) que, ao serem criados, reduzem drasticamente o espaço de entrada, sem perder a informação. Utilizando esse método, o HLT pode aplicar processamentos que tenham menor custo computacional e de forma mais eficiente.

<a id="sec-4-2-1-2-1"></a>

##### 4.2.1.2.1 Informação Anelada da Calorimetria

As características fundamentais dos Chuveiros de partículas, formados da interação das partículas provenientes das colisões $`p-p`$ com o material do detector, são bem conhecidas em análises de física de partículas [[25]](../README.md#ref-25); tais características são exploradas para que haja uma compactação da informação. Chuveiros de Partículas formados por Elétrons e Fótons possuem típico formato de cones estreitos, enquanto chuveiros formados por partículas hadrônicas como Prótons e Nêutrons formam cones com uma largura lateral. Esse efeito pode ser observado nas respectivas partículas da [Figura 2.3](2-fisica-de-particulas.md#fig-2-3).

Escolher o método de anéis concêntricos de deposição de energia é apropriado para esse experimento, pois mantém as informações principais desses chuveiros, como a Largura Lateral, Largura Longitudinal e podendo-se medir sua energia, através da soma dos anéis daquela camada do detector. Com isso há a compactação da informação a um patamar melhor de processamento, quando comparado com a informação disposta pelas células do detector, ainda mais com as imposições de tempo e processamento do ambiente *online* do ATLAS para a *Run 2*, reduzindo o espaço de entrada de mais de 1000 células por RoI ($`(\Delta\eta\times\Delta\phi)\approx0\text{,}4\times0\text{,}4`$) aprovada, para um espaço de entrada formado por 100 anéis. A quantidade de anéis por camada é configurada pelo algoritmo que cria os anéis e está descrito em [[70]](../README.md#ref-70).

<a id="fig-4-4"></a>

![Figura 4.4: Ilustração do processo de anelamento, no ATLAS, de uma região candidata nos calorímetros eletromagnéticos em (a) e para os calorímetros hadrônicos em (b)](../figuras/fig-4-4.png)

**Figura 4.4.** Ilustração do processo de anelamento, no ATLAS, de uma região candidata nos calorímetros eletromagnéticos em (a) e para os calorímetros hadrônicos em (b). Para cada camada, a célula mais energética é representada em vermelho, enquanto os anéis vizinhos são representados pelas células brancas ou pretas contidas na região delimitada. Retirado de [[66]](../README.md#ref-66).

<a id="sec-4-2-1-3"></a>

#### 4.2.1.3 Método para Tomada de decisão da filtragem *Online*

Para atender o requerimento de classificar os candidatos a elétrons com as restrições de tempo e processamento, o *NeuralRinger* emprega um *ensemble* de redes neurais classificadoras do tipo *Multilayer Perceptron* (MLP) totalmente conectada que classificam partículas, baseadas nas informações aneladas da calorimetria e em sua posição de $`\eta`$ e $`E_T`$ no detector, para isso, possui redes especialistas que totalizam 25 espaços de fase, sendo 5 para $`\eta`$ e 5 para o $`E_T`$. Esses 25 classificadores possuem em sua topologia, 1 camada escondida que possui 5 neurônios e na camada de saída apenas 1 neurônio, ambas com função de ativação do tipo $`tanh(x)`$. Seu ajuste é feito com o algoritmo *Resilient Backpropagation* [[71]](../README.md#ref-71), a validação cruzada foi aplicada pelo método *jack-knife* [[72]](../README.md#ref-72). Como pré-processamento, é feita uma normalização das entradas com a divisão do valor de cada anel pela soma de todos os anéis e depois são treinados por dados de sinal aprovados pelo método *Tag and Probe* (T\&P) [[1]](../README.md#ref-1), descrito em [[73]](../README.md#ref-73) e [[70]](../README.md#ref-70), como par elétron-pósitron decaídos de um bóson Z, e para o *background* foram selecionadas amostras de candidatos reprovados para o decaimento do bóson Z, pelo T\&P, além de terem sido realizadas 100 inicializações para evitar mínimos locais. Seu método e otimização podem ser observados em [[70]](../README.md#ref-70) e a [Tabela 4.2](#tab-4-2) mostra as regiões desse *ensemble*.

<a id="tab-4-2"></a>

**Tabela 4.2.** Representação das fronteiras das regiões em $`E_T`$ e $`\eta`$ para o *ensemble* de redes neurais utilizado na classificação de partículas com $`E_T \gt 15`$ GeV de energia transversa. Adaptado de [[73]](../README.md#ref-73).

| Fronteira | Regiões do *ensemble* |
|---|---|
| $`E_T`$ (GeV) | 15 · 20 · 30 · 40 · 50 · ∞ |
| $`0 \leq \lvert\eta\rvert \lt 0\text{,}8`$ | Barril |
| $`0\text{,}8 \leq \lvert\eta\rvert \lt 1\text{,}37`$ | Barril estendido |
| $`1\text{,}37 \leq \lvert\eta\rvert \lt 1\text{,}54`$ | *Crack* |
| $`1\text{,}54 \leq \lvert\eta\rvert \lt 2\text{,}37`$ | Tampa |
| $`2\text{,}37 \leq \lvert\eta\rvert \lt 2\text{,}5`$ | Final da tampa |

O ATLAS opera no *offline* com 4 critérios para seleção e aquisição de dados, nomeados Pontos de Operação (OP), que são bancos de dados rotulados, onde cada OP possui critérios mais restritivos que o anterior. Esses critérios serão abordados na [seção 5.1](../README.md#sec-5-1).

<a id="sec-4-2-2"></a>

### 4.2.2 Reconstrução Rápida do Traço e Pré-Seleção de Elétrons

Durante a etapa de reconstrução rápida de traços, o sistema Fast TracKer (FTK), em hardware, é utilizado para identificar candidatos a elétrons em um intervalo de tempo máximo de aproximadamente 70 µs. O FTK emprega técnicas avançadas de reconhecimento de padrões para determinar a trajetória das partículas candidatas dentro das RoI analisadas. O sistema opera com base em dados fornecidos pelo detector de traços e, ao identificar um conjunto de pontos que definem uma trajetória plausível, reconstrói os candidatos a elétron na RoI avaliada. Após essa reconstrução inicial, cada candidato a elétron identificado é submetido a um conjunto de critérios de seleção, que visam otimizar a precisão do sistema e garantir a adequação dos candidatos para as próximas etapas do processo de *trigger*. Esses critérios incluem:

- $`\Delta \eta`$: Representa a diferença entre a posição em pseudo-rapidez ($`\eta`$) do candidato e o valor refinado de $`\eta`$ da RoI, obtido na reconstrução rápida do calorímetro. Se o valor absoluto dessa diferença ultrapassar um limite pré-definido, o candidato é rejeitado.
- $`\Delta \phi`$: Similar ao critério anterior, essa variável mede a diferença entre a posição em coordenada azimutal ($`\phi`$) do candidato e o valor refinado de $`\phi`$ da RoI. Caso essa diferença ultrapasse um limiar estabelecido, o candidato é rejeitado.
- $`P_{T,\text{cut}}`$: Consiste em um corte no momento transverso do candidato, comparando-o com um limiar pré-determinado pela cadeia de seleção (*chain*). Se o valor do momento transverso for inferior ao limite definido, o candidato é rejeitado.
- $`\frac{E_T}{p_T}`$: Corresponde à razão entre a energia transversa da RoI, estimada na etapa rápida de reconstrução calorimétrica, e o momento transverso do candidato a elétron. Caso essa razão apresente um desvio significativo em relação ao valor esperado, o candidato é rejeitado.

Caso nenhum candidato atenda a todos os critérios mencionados, a RoI correspondente é descartada, encerrando a sequência de filtragem para essa região. Se pelo menos um candidato for aprovado, a etapa de reconstrução de precisão é iniciada, refinando ainda mais os parâmetros da trajetória e garantindo uma seleção eficiente para análises subsequentes.

<a id="sec-4-2-3"></a>

### 4.2.3 Etapa Precisa

A Etapa Precisa [[1]](../README.md#ref-1) do HLT do ATLAS é responsável por refinar a seleção de elétrons, otimizando a acurácia na reconstrução dos eventos de colisão. Diferente da etapa inicial, onde técnicas de baixa latência são empregadas para uma filtragem rápida, essa fase incorpora algoritmos sofisticados de calibração, reconstrução de traços e avaliação para diferenciar, de forma eficiente, elétrons verdadeiros do ruído de fundo. A primeira fase da Etapa Precisa consiste na calibração energética, um processo que corrige a energia das células calorimétricas associadas ao *cluster* identificado. Para isso, são utilizadas técnicas multivariadas que ajustam os valores medidos pela eletrônica do detector, aproximando-os da energia real depositada pelo chuveiro eletromagnético. Essa calibração é fundamental para mitigar os efeitos de não uniformidade na resposta do detector e garantir maior precisão na estimativa da $`E_T`$. Após a calibração, inicia-se a reconstrução precisa dos traços. Esse estágio busca estabelecer uma correspondência entre os candidatos a traço e os depósitos de energia no calorímetro eletromagnético, garantindo que a partícula em análise seja de fato um elétron. A correspondência é realizada pela extrapolação da trajetória do traço reconstruído até a segunda camada do calorímetro, onde ocorre a interação mais significativa. Essa relação é avaliada em termos das variações na pseudorapidez ($`\Delta \eta`$) e ângulo ($`\Delta \phi`$), garantindo um casamento geométrico entre as informações de traço e calorimetria. Além disso, diversas grandezas físicas discriminantes são extraídas para auxiliar na identificação dos elétrons. Algumas dessas grandezas incluem a razão de energia entre diferentes camadas do calorímetro, como $`E_{\text{ratio}}`$ e $`R_{\eta}`$, o vazamento hadrônico $`\frac{E_{\text{had}}}{E_{\text{EM}}}`$ e a fração de energia eletromagnética depositada na terceira camada $`f_3`$. A presença de *bremsstrahlung* [[34]](../README.md#ref-34), um fenômeno comum em elétrons de alta energia, também é considerada, embora a variável associada à perda de momento $`\frac{\Delta p}{p}`$ esteja disponível apenas na reconstrução offline.

A seleção final de elétrons na Etapa Precisa pode ser realizada por diferentes estratégias, dependendo da configuração adotada pelo sistema de *trigger*. Uma das abordagens mais robustas é baseada na técnica de *Likelihood* [[74]](../README.md#ref-74), que estima funções de densidade de probabilidade (PDF) para as variáveis discriminantes e calcula a razão de verossimilhança entre os modelos de elétron e de ruído (jato). Essa abordagem, inspirada na reconstrução offline, utiliza Estimação de Densidade por Kernel (KDE) gaussiano para modelar a distribuição dos dados.

```math
d_L = \frac{L_S}{L_S + L_B}, \quad
L_{S(B)}(\vec{x}) = \prod_{i=1}^{n} P_{S(B),i}(x_i)
\qquad\text{(4.5)}
```

Se um candidato a elétron for aprovado por essa análise, toda a informação do evento associado é armazenada para análise posterior em disco permanente. Caso contrário, a sequência é interrompida, garantindo eficiência computacional ao eliminar eventos não relevantes para a física de interesse.

<a id="sec-4-3"></a>

## 4.3 Grandezas Físicas para Discriminação de Elétrons

No ATLAS, a coleta de informações para diversas grandezas físicas é empregada na identificação e discriminação de elétrons. Essas grandezas possuem alto poder discriminante na distinção entre elétrons e hádrons, sendo derivadas de parâmetros relacionados às características dos chuveiros de partículas e das razões de energia obtidas a partir do Sistema de Calorimetria. Ao todo, são utilizadas sete grandezas que descrevem o formato e a largura desses chuveiros, enquanto outras seis são geradas a partir da informação de traços e do casamento dessas informações através da extrapolação do traço para o calorímetro. A [Tabela 4.3](#tab-4-3) apresenta um resumo dessas grandezas. A grandeza *eProbabilityHT* foi posteriormente adicionada ao conjunto de grandezas já existentes devido ao alto custo de manutenção. No entanto, essa alteração prejudicou a capacidade de discriminação entre elétrons e hádrons no TRT e, para mitigar essa perda, uma técnica de verossimilhança foi implementada utilizando informações do TRT para recuperar a eficácia do sistema.

<a id="fig-4-5"></a>

![Figura 4.5: Representação do sistema de mecanismos aplicados pelo ATLAS para se obter as grandezas físicas para discriminação de elétrons](../figuras/fig-4-5.png)

**Figura 4.5.** Representação do sistema de mecanismos aplicados pelo ATLAS para se obter as grandezas físicas para discriminação de elétrons. Retirado de [[70]](../README.md#ref-70).

Um exemplo prático dessa dependência estrutural pode ser observado na variável $`E_{ratio}`$, que expressa a razão entre a diferença de energia das células com maior depósito de energia na camada EM1 e sua soma total nas 3 camadas do calorímetro. Espera-se que um verdadeiro elétron concentre a maior parte de sua energia em uma única célula da EM1, pois o chuveiro de partículas ainda não se desenvolveu completamente. Por outro lado, eventos de ruído físico, associados a jatos hadrônicos, tendem a espalhar a energia em uma região maior, afastando o valor da grandeza $`E_{ratio}`$ da unidade.

<a id="tab-4-3"></a>

**Tabela 4.3.** Grandezas empregadas pelo ATLAS para discriminação de elétrons. Extraído de [[1]](../README.md#ref-1).

| Tipo | Descrição | Nome |
|---|---|---|
| **Vazamento hadrônico** | Razão de $`E_T`$ da 1ª camada do calorímetro hadrônico para o $`E_T`$ do *cluster* EM ($`\lvert\eta\rvert \lt 0\text{,}8`$ ou $`\lvert\eta\rvert \gt 1\text{,}37`$). | $`R_{had1}`$ |
|  | Razão de $`E_T`$ no calorímetro hadrônico para o $`E_T`$ do *cluster* EM ($`0\text{,}8 \lt \lvert\eta\rvert \lt 1\text{,}37`$). | $`R_{had}`$ |
| **Região traseira do calorímetro EM** | Razão de energia da camada traseira para a energia total do calorímetro EM (eficaz abaixo de 100 GeV). | $`f_3`$ |
| **Camada central do EM** | Largura lateral do chuveiro, calculada dentro de uma janela de $`3 \times 5`$ células. | $`w_{\eta}`$ |
|  | Razão de energia em $`3 \times 3`$ células para a energia em $`3 \times 7`$ células centradas no *cluster* do elétron. | $`R_{\eta}`$ |
|  | Razão de energia em $`3 \times 7`$ células para a energia em $`7 \times 7`$ células. | $`R_{h}`$ |
| **Camada de tiras do EM** | Largura do chuveiro medida em uma janela $`\Delta \eta \times \Delta \phi \approx 0\text{,}0625 \times 0\text{,}2`$. | $`w_{stot}`$ |
|  | Razão entre as duas maiores energias depositadas no *cluster*. | $`E_{ratio}`$ |
|  | Razão de energia na camada de tiras para a total de energia do EM. | $`f_1`$ |
| **Condições do traço** | Número de pontos na camada interna de pixel (discriminante contra conversões de fótons). | $`n_{blayer}`$ |
|  | Número total de pontos nos detectores de pixel e SCT. | $`n_{sct}`$ |
|  | Parâmetro transverso do ponto de impacto em relação ao feixe de colisão. | $`d_0`$ |
|  | Significância de $`d_0`$, definida como $`\frac{\lvert d_0\rvert}{\sigma(d_0)}`$. | $`\lvert d_0\rvert/\sigma(d_0)`$ |
|  | Perda de momento do traço entre perigeu e última medida, normalizada. | $`\Delta p / p`$ |
| **TRT** | Probabilidade de verossimilhança baseada na razão de transições no TRT. | eProbabilityHT |
|  | Transformação em eProbabilityHT: $`\text{TRT-PID} = \frac{1}{1+e^{-a(x-b)}}`$. | $`\text{TRT-PID}`$ |
| **Casamento cluster-traço** | $`\Delta \eta`$ entre o *cluster* na camada de tiras e o traço extrapolado. | $`\Delta \eta_{1}`$ |
|  | $`\Delta \phi`$ entre a posição do *cluster* na camada central e o traço extrapolado. | $`\Delta \phi_{2}`$ |
|  | Diferença do $`\Delta \phi_2`$, reescalada para a energia do *cluster*. | $`\Delta \phi_{res}`$ |
|  | Razão da energia do *cluster* para o momento do traço. | $`E / p`$ |

O perfil do sinal (elétrons) é mais suscetível à alteração de acordo com a mudança dessas grandezas. Isso é esperado, uma vez que distorções irão afetar o perfil registrado no calorímetro com maior impacto do que um perfil de jatos, que naturalmente afeta uma área mais abrangente do calorímetro.

Além disso, observa-se que elétrons possuem valores mais próximos à unidade na tampa, onde as tiras que formam a primeira camada do calorímetro (EMEC) possuem granularidade maior e, logo, permitindo uma maior resolução na medida da energia depositada nessa região. Mesmo assim, essa camada não possui grande poder de discriminação, já que os jatos hadrônicos, por possuírem muitas partículas de alta energia, tendem a depositar a maior parte de sua energia nas tiras/células próximas à tira/célula de maior energia, resultando em valores igualmente próximos à unidade para a grandeza $`E_{ratio}`$.

<a id="sec-4-4"></a>

## 4.4 Método para identificação e seleção de elétrons na Região *Forward* do ATLAS

A identificação de elétrons na região *Forward* do ATLAS apresenta desafios significativos devido à ausência do detector de traços nessa região, bem como à necessidade de se basear nas informações provenientes dos calorímetros. O sistema de filtragem online do ATLAS é restrito a $`\lvert\eta\rvert \lt 2\text{,}5`$, o que impede a seleção online de elétrons para a região *Forward*. Dessa forma, a identificação e reconstrução de elétrons nessa região são realizadas por meio de análises offline a partir de eventos salvos pelas cadeias de filtragem que operam na região central do detector e variáveis altamente discriminantes exclusivas para o *Forward*. O ATLAS adota dois conjuntos de critérios para a identificação de elétrons *Forward*: os chamados *Forward tight* e *Forward loose*. Esses critérios utilizam diferentes combinações de variáveis extraídas dos detectores para maximizar a eficiência da seleção de elétrons e minimizar a contaminação por hádrons. Não foram encontradas na literatura qualquer referência a uma filtragem *online* de elétrons em regiões de $`\lvert\eta\rvert \gt 2\text{,}5`$.

[^5]: Um *ensemble* de redes neurais é uma técnica em que múltiplos modelos independentes são treinados e combinados com o objetivo de melhorar sua performance.

[^6]: **Cadeias primárias (*Primary Trigger Chains*)** garantem que todas as assinaturas relevantes para o programa de física do ATLAS sejam cobertas. Isso significa que cada cadeia é projetada para selecionar eventos contendo partículas ou fenômenos específicos. Cada cadeia primária pode ser composta por múltiplos critérios de seleção, combinando informações de diferentes partes do detector para maximizar a eficiência e minimizar falsos positivos.

---

[Artigo](../README.md) · ← [Capítulo 3](3-cern-lhc-atlas.md) · [Método](../README.md#sec-5) →
