🇧🇷 **Português**  ·  🇬🇧 [English](3-cern-lhc-atlas.en.md)

[Artigo](../README.md) · ← [Capítulo 2](2-fisica-de-particulas.md) · [Capítulo 4](4-identificacao-de-eletrons.md) →

<a id="sec-3"></a>

# 3. O CERN, o LHC e o Experimento ATLAS

O estudo da Física de Partículas, cujo objetivo é a investigação dos constituintes fundamentais da matéria e das interações que os regem, é feito em experimentos com raios cósmicos e/ou em laboratórios que utilizam aceleradores de partículas. Alguns desses laboratórios são: *Organisation Européenne pour la Recherche* (CERN) [[19]](../README.md#ref-19), *Deutsches Elektronen-Synchrotron* (DESY) [[37]](../README.md#ref-37) e *Fermi National Accelerator Laboratory* (Fermilab) [[38]](../README.md#ref-38).

<a id="sec-3-1"></a>

## 3.1 O CERN e o LHC

O CERN [[19]](../README.md#ref-19), fundado em 1954, é o maior e mais moderno laboratório de Física de Partículas. Situado na divisa entre a França e a Suíça, conta com um complexo de aceleradores e detectores em uma colaboração científica de 24 estados-membros, além de outros 8 estados associados, da qual o Brasil faz parte [[39]](../README.md#ref-39). Para validar as teorias físicas, o CERN estuda processos físicos, que para serem observados experimentalmente, foi necessária a construção do maior acelerador de partículas do mundo, o *Large Hadron Collider* (LHC) [[20]](../README.md#ref-20), que está construído a 100 metros abaixo do solo, possui 27 km de circunferência e tem como objetivo acelerar partículas a velocidades próximas da luz e colidi-las em quatro pontos onde estão localizados seus detectores principais: ATLAS [[18]](../README.md#ref-18), CMS [[40]](../README.md#ref-40), [[41]](../README.md#ref-41), ALICE [[42]](../README.md#ref-42), [[43]](../README.md#ref-43) e LHCb [[44]](../README.md#ref-44), [[45]](../README.md#ref-45). O ATLAS e o CMS são os dois principais e são detectores de estudo geral da matéria, enquanto o ALICE e LHCb possuem estudos focados em partículas e interações específicas.

<a id="fig-3-1"></a>

![Figura 3.1: Complexo de aceleradores e experiências do CERN](../figuras/fig-3-1.png)

**Figura 3.1.** Complexo de aceleradores e experiências do CERN. Extraído de [[46]](../README.md#ref-46).

<a id="sec-3-2"></a>

## 3.2 O Experimento ATLAS

O ATLAS [[18]](../README.md#ref-18), [[47]](../README.md#ref-47) é um experimento de propósito geral, ou seja, amplia suas análises a todo o espectro da física conhecida, além da busca de sinais de "nova física". Possuindo 25 metros de altura e 44 metros de comprimento, tem um formato cilíndrico onde cada camada do Detector, que possui suas próprias características e especialidades, é externa e concêntrica à seguinte. O ATLAS possui uma colaboração internacional que conta com o apoio de diversos países que colaboram direta ou indiretamente para esse propósito, além de contar com mais de 170 laboratórios e instituições que estão envolvidas com esse experimento.

Na Calorimetria do ATLAS [[23]](../README.md#ref-23), [[24]](../README.md#ref-24), o detector é dividido em quatro partes concêntricas e subsequentes: Pré-Amostrador (PS), Calorímetro Eletromagnético de Argônio Líquido (LAr), Calorímetro Hadrônico de Telhas (*TileCal*), suas tampas (HEC) e o Calorímetro Dianteiro (FCAL). A região foco deste trabalho é a região do barril mais próxima do FCAL, que é a região com o ângulo mais agudo em relação ao eixo do feixe de partículas, e por isso, possui uma granularidade menor, pois poucas partículas são detectadas nessa região, quando comparadas com as demais. Na [Figura 3.5](#fig-3-5) há a representação do FCAL, do experimento ATLAS, e suas divisões e na [Tabela 3.1](#tab-3-1) mostra a segmentação do Calorímetro, a diferença de granularidade entre elas e sua cobertura. A região Forward, foco desse trabalho, é composta pela região do EMEC, HEC e pelos três detectores frontais FCAL1, FCAL2 e FCAL3. No ATLAS, essa região é uma extensão da tampa final e é projetada para receber uma grande quantidade de radiação devido à sua posição em relação ao centro da colisão, para isso, é formada de tubos rodeados por Argônio Líquido e algumas partes de Cobre e Tungstênio para preencher os requisitos impostos pelo detector, assim garantindo um detector hermético, de alta densidade e uniforme. Para fins de praticidade, sempre que a região Forward for mencionada neste trabalho, apenas a região do EMEC deve ser levada em consideração. Além disso, o ATLAS possui como camada mais externa o Espectrômetro de Múons, envolto por um campo magnético que permite detectar e medir o momento de Múons de forma mais precisa. Como os Múons não interagem com as demais camadas do Detector, ou interagem muito pouco, o ATLAS utiliza desse sistema para fazer as análises sobre esse tipo de partícula. O Espectrômetro de Múons [[48]](../README.md#ref-48) não possui relevância direta para essa dissertação, e por isso não haverá um estudo mais aprofundado sobre esse sistema.

<a id="sec-3-2-1"></a>

### 3.2.1 O Sistema de Coordenadas

O ATLAS dispõe de um formato cilíndrico, o que torna conveniente a utilização de coordenadas cilíndricas para orientação do detector [[46]](../README.md#ref-46). Tem-se como eixo-z orientado no feixe de partículas, onde o centro do eixo está no ponto mais ao centro do detector. O eixo-y parte de z=0, de forma vertical para cima, enquanto o eixo-x é perpendicular aos outros dois eixos. Para conseguir varrer as diversas camadas concêntricas que formam o detector, são utilizadas duas variáveis angulares, os ângulos $`\eta`$ e $`\phi`$, onde o $`\phi`$, chamado ângulo azimutal, é um ângulo radial, dado pela projeção da trajetória da partícula no plano perpendicular ao eixo formado pelo feixe de partículas no ponto de colisão. O $`\eta`$, chamado de Pseudorapidez, mapeia toda a extensão do detector, sendo definido pela equação 3.1, onde o $`\theta`$ é o ângulo entre a trajetória da partícula e o feixe de partículas. A [Figura 3.2](#fig-3-2) mostra a relação entre essas duas variáveis, enquanto a [Figura 3.3](#fig-3-3) mostra a representação do sistema de coordenadas do ATLAS.

```math
\eta = -\ln\left[\tan\left(\frac{\theta}{2}\right)\right]
\qquad\text{(3.1)}
```

<a id="fig-3-2"></a>

![Figura 3.2: Relação entre o ângulo polar θ e a pseudorapidez η](../figuras/fig-3-2.png)

**Figura 3.2.** Relação entre o ângulo polar $`\theta`$ e a pseudorapidez $`\eta`$. Valores baixos de $`\theta`$ (próximos ao eixo do feixe) correspondem a altos valores de $`\eta`$, enquanto $`\theta = 90`$° (perpendicular ao feixe) corresponde a $`\eta = 0`$. À medida que $`\theta`$ se aproxima de 0°, $`\eta`$ tende ao infinito.

<a id="fig-3-3"></a>

![Figura 3.3: Representação tridimensional esquemática do detector ATLAS, destacando os eixos cartesianos utilizados em sua descrição geométrica](../figuras/fig-3-3.png)

**Figura 3.3.** Representação tridimensional esquemática do detector ATLAS, destacando os eixos cartesianos utilizados em sua descrição geométrica. A imagem, embora não oficial, foi adaptada de uma visualização de alta qualidade disponível em [[49]](../README.md#ref-49).

<a id="sec-3-2-2"></a>

### 3.2.2 Detector Interno

O Detector Interno (ID) [[50]](../README.md#ref-50), [[51]](../README.md#ref-51), localizado na região mais próxima ao ponto de colisão, foi projetado para registrar a trajetória de partículas carregadas provenientes das colisões, além de outras características importantes como momento, vértice primário, entre outros. O ID é composto por três partes principais: o Detector de Pixels, Detector de Rastreamento por Semicondutores (SCT) e o Detector de Rastreamento por Radiação de Transição (TRT).

<a id="fig-3-4"></a>

![Figura 3.4: Seção transversal do Detector Interno e seus subsistemas](../figuras/fig-3-4.png)

**Figura 3.4.** Seção transversal do Detector Interno e seus subsistemas. Extraído de [[47]](../README.md#ref-47).

<a id="sec-3-2-2-1"></a>

#### 3.2.2.1 Detector de Traços

O Detector de Traços [[52]](../README.md#ref-52) varre a região compreendida em $`\lvert\eta\rvert \lt 2\text{,}5`$, possui a maior granularidade do detector para ser capaz de receber o enorme número de partículas provenientes das colisões, contando com cerca de 140 milhões de canais. Formado por pequenos sensores de silício que medem 50 × 400 µm cada. Esse sistema tem algumas responsabilidades, como obter a maior resolução possível e informações sobre as partículas, como seus vértices, além da identificação de jatos provenientes de partículas que decaem muito rapidamente. Esse detector é composto por três barris que estão a uma distância radial média de 5 cm, 10 cm e 13 cm, respectivamente, além de suas tampas. Pode ser observado na região *Tracking* na [Figura 2.3](2-fisica-de-particulas.md#fig-2-3).

<a id="sec-3-2-2-2"></a>

#### 3.2.2.2 Detector de Rastreamento por Semicondutores (SCT)

O SCT [[53]](../README.md#ref-53) é formado por microfibras de silicone e 768 canais de leitura com 80 µm de afastamento. Suas tampas são formadas por tiras cilíndricas de silício e cerca de 6,2 milhões de canais, distribuídas de forma radial, capazes de distinguir traços separados por uma distância de 200 µm. Projetado para fornecer maior precisão na região intermediária do ID, além de também coletar algumas informações em comum com o Detector de Traços.

<a id="sec-3-2-2-3"></a>

#### 3.2.2.3 Detector de Rastreamento por Transição de Radiação (TRT)

O TRT [[54]](../README.md#ref-54) é formado por fibras em formato de tubos cilíndricos que possuem sensores e gases em seu interior, com cerca de 50 mil canais que são divididos em dois em seu centro para reduzir sua ocupação e sua leitura em cada ponta, sendo possível a leitura do canal em forma de impulsos que dão uma resolução espacial de 170 µm por tubo. Sua tampa contém 320 mil tubos cilíndricos e 300 sensores radiais, com leitura em sua extremidade. A [Figura 3.4](#fig-3-4) mostra a disposição dos tubos do TRT no ID.

<a id="sec-3-2-3"></a>

### 3.2.3 O Sistema de Calorimetria

O Sistema de Calorimetria do ATLAS [[55]](../README.md#ref-55), [[23]](../README.md#ref-23), [[24]](../README.md#ref-24) é composto pelo Pré-Amostrador(PS), o Calorímetro Eletromagnético (ECAL), o Calorímetro Hadrônico (HCAL) e o Calorímetro Dianteiro (FCAL), e possui o objetivo de reconstruir o evento absorvido em seus detectores de forma concêntrica, para a utilização de um sistema de coordenadas mútuo para todas as camadas, e hermético, para que nenhuma partícula deixe de ser observada no experimento.

O Pré-Amostrador (PS) varre uma região de $`\lvert\eta\rvert \lt 1\text{,}52`$ para a região do Barril enquanto suas tampas estão localizadas em $`1\text{,}5 \lt \lvert\eta\rvert \lt 1\text{,}8`$, e possui uma granularidade de $`(\Delta\eta\times\Delta\phi)\approx0\text{,}025\times0\text{,}01`$ para ambas as regiões, que contam com mais de 9000 canais de leitura. É composto por uma fina camada de Argônio Líquido e não possui meio passivo como os demais calorímetros do ATLAS. Tem como objetivo absorver partículas que são provenientes de chuveiros que tenham sido formados em regiões anteriores a seus principais detectores. Para o *Run 3*, essa granularidade foi modificada para $`(\Delta\eta\times\Delta\phi)\approx0\text{,}1\times0\text{,}1`$, usando o conceito de Super Células (*Super-Cell*) [[56]](../README.md#ref-56), que subdividiu os componentes do EM em 10 Super Células.

<a id="fig-3-5"></a>

![Figura 3.5: Representação do sistema de calorimetria do Experimento ATLAS](../figuras/fig-3-5.jpg)

**Figura 3.5.** Representação do sistema de calorimetria do Experimento ATLAS. Extraído de [[55]](../README.md#ref-55).

O Calorímetro Eletromagnético (ECAL) é o detector posicionado na região externa ao PS, responsável por absorver elétrons e fótons, possui um calorímetro composto por Argônio Líquido e é dividido em três camadas: $`E_1`$, $`E_2`$ e $`E_3`$. O Calorímetro Hadrônico (HCAL) é o próximo no sistema de calorimetria do ATLAS, formado por duas camadas principais: o Calorímetro Hadrônico de Telhas (TileCal) e o Calorímetro Intermediário de Telhas Cintilantes (ITC), possui como finalidade absorver hádrons, como os píons. O Calorímetro Dianteiro (FCal) é o último da lista e possui como objetivo manter a hermeticidade do detector, utiliza Argônio Líquido como meio de amostragem e é responsável por absorver partículas em uma região próxima ao feixe de partículas, possui uma granularidade menor pela menor quantidade de partículas absorvidas nessa região, quando comparadas com a região central do detector. É dividido em quatro camadas: $`FCal1`$, $`FCal2`$, $`FCal3`$ e $`Plug3`$. A [Figura 3.5](#fig-3-5) mostra a posição de cada sub-sistema no ATLAS, enquanto a [Tabela 3.1](#tab-3-1) apresenta as principais informações sobre cada calorímetro e suas divisões, como: região de cobertura, quantidade de camadas, granularidade e quantidade de canais de leitura.

<a id="tab-3-1"></a>

**Tabela 3.1.** Representação do sistema de calorimetria do Experimento ATLAS. Extraído de [[55]](../README.md#ref-55).

| Subsistema | Barril | Tampa, extensão ou dianteiro | Região em $`\lvert\eta\rvert`$ |
|---|---|---|---|
| **Pré-amostrador (PS)** | **Barril** | **Tampa** |  |
| Cobertura | $`\lvert\eta\rvert \lt 1\text{,}52`$ | $`1\text{,}5 \lt \lvert\eta\rvert \lt 1\text{,}8`$ |  |
| Segmentação longitudinal | 1 camada | 1 camada |  |
| Granularidade ($`\Delta\eta\times\Delta\phi`$) | 0,025 × 0,1 | 0,025 × 0,1 |  |
| Canais de leitura | 7808 | 1536 (ambos os lados) |  |
| **Cal. Eletromagnéticos** | **Barril** | **Tampa (EMEC)** |  |
| Cobertura | $`\lvert\eta\rvert \lt 1\text{,}475`$ | $`1\text{,}375 \lt \lvert\eta\rvert \lt 3\text{,}2`$ |  |
| Segmentação longitudinal | 3 camadas | 3 camadas | $`1\text{,}5 \lt \lvert\eta\rvert \lt 2\text{,}5`$ |
|  |  | 2 camadas | $`1\text{,}375 \lt \lvert\eta\rvert \lt 1\text{,}5`$ |
|  |  | 2 camadas | $`2\text{,}5 \lt \lvert\eta\rvert \lt 3\text{,}2`$ |
| Granularidade, camada 1 | 0,003 × 0,1 | 0,025 × 0,1 | $`1\text{,}375 \lt \lvert\eta\rvert \lt 1\text{,}5`$ |
|  |  | 0,003 × 0,1 | $`1\text{,}5 \lt \lvert\eta\rvert \lt 1\text{,}8`$ |
|  |  | 0,004 × 0,1 | $`1\text{,}8 \lt \lvert\eta\rvert \lt 2\text{,}0`$ |
|  |  | 0,006 × 0,1 | $`2\text{,}0 \lt \lvert\eta\rvert \lt 2\text{,}5`$ |
|  |  | 0,1 × 0,1 | $`2\text{,}5 \lt \lvert\eta\rvert \lt 3\text{,}2`$ |
| Granularidade, camada 2 | 0,025 × 0,025 | 0,025 × 0,025 | $`1\text{,}375 \lt \lvert\eta\rvert \lt 1\text{,}425`$ |
|  |  | 0,025 × 0,025 | $`1\text{,}5 \lt \lvert\eta\rvert \lt 1\text{,}8`$ |
|  |  | 0,025 × 0,025 | $`2\text{,}0 \lt \lvert\eta\rvert \lt 2\text{,}5`$ |
| Granularidade, camada 3 | 0,050 × 0,025 | 0,050 × 0,025 | $`1\text{,}5 \lt \lvert\eta\rvert \lt 2\text{,}5`$ |
| Canais de leitura | 101760 | 62008 (ambos os lados) |  |
| **Tile-Cal** | **Barril** | **Barril estendido** |  |
| Cobertura | $`\lvert\eta\rvert \lt 1\text{,}0`$ | $`0\text{,}8 \lt \lvert\eta\rvert \lt 1\text{,}7`$ |  |
| Segmentação longitudinal | 3 camadas | 3 camadas |  |
| Granularidade, camadas 1 e 2 | 0,1 × 0,1 | 0,1 × 0,1 |  |
| Granularidade, camada 3 | 0,2 × 0,1 | 0,2 × 0,1 |  |
| Canais de leitura | 5760 | 4092 (ambos os lados) |  |
| **HEC** |  | **Tampa** |  |
| Cobertura |  | $`1\text{,}5 \lt \lvert\eta\rvert \lt 3\text{,}2`$ |  |
| Segmentação longitudinal |  | 4 camadas |  |
| Granularidade ($`\Delta\eta\times\Delta\phi`$) |  | 0,1 × 0,1 | $`1\text{,}5 \lt \lvert\eta\rvert \lt 2\text{,}5`$ |
|  |  | 0,2 × 0,2 | $`2\text{,}5 \lt \lvert\eta\rvert \lt 3\text{,}2`$ |
| Canais de leitura |  | 5632 (ambos os lados) |  |
| **FCal** |  | **Dianteiro** |  |
| Cobertura |  | $`3\text{,}1 \lt \lvert\eta\rvert \lt 4\text{,}9`$ |  |
| Segmentação longitudinal |  | 3 camadas |  |
| Granularidade ($`\Delta\eta\times\Delta\phi`$) |  | ~ 0,2 × 0,2 |  |
| Canais de leitura |  | 1762 (ambos os lados) |  |

<a id="sec-3-2-3-1"></a>

#### 3.2.3.1 Calorímetro Eletromagnético (ECAL)

O ECAL [[23]](../README.md#ref-23), [[24]](../README.md#ref-24) é formado pela região central, nomeada Barril (EMB) que fica localizada na região $`\lvert\eta\rvert \lt 1\text{,}475`$, e pelas Tampas (EMEC) que estão localizadas na região $`1\text{,}375 \lt \lvert\eta\rvert \lt 3\text{,}2`$. Possui como material ativo o Argônio Líquido, como meio passivo são utilizadas placas de chumbo e como material absorvedor são utilizados eletrodos de cobre. O ECAL é subdividido em duas regiões, Barril e Tampa, além de três camadas: EM1, EM2 e EM3. A primeira camada (EM1), também nomeada como camada de tiras, tem esse nome pois é formada por finas tiras com alta granularidade em $`\eta`$, mas ao longo que o $`\eta`$ aumenta, a granularidade diminui devido a uma limitação física nessa camada. Isso permite uma precisão maior na medição da posição das partículas, além da alta precisão na identificação de fótons, por ser a primeira camada do detector onde os fótons interagem com a matéria. A segunda camada (EM2), segmentada com uma camada com granularidade $`(\Delta\eta\times\Delta\phi)\approx0\text{,}025\times0\text{,}025`$, tanto na região do Barril quanto na Tampa, além de uma camada adicional no EMEC com uma granularidade $`(\Delta\eta\times\Delta\phi)\approx0\text{,}1\times0\text{,}1`$, permite uma boa contenção do perfil do chuveiro eletromagnético para a medição de energia, por isso, é depositada nele a maior porção de energia absorvida pelo ECAL. A terceira camada (EM3) é formada pela região do Barril e Tampas (EMEC) que possuem a mesma granularidade de $`(\Delta\eta\times\Delta\phi)\approx0\text{,}050\times0\text{,}025`$ e tem como objetivo realizar a separação de chuveiros de altas energias, assim como de elétron/jato e $`\gamma`$/jato.

<a id="fig-3-6"></a>

![Figura 3.6: Ilustração das camadas do barril do ECAL em |η|=0](../figuras/fig-3-6.png)

**Figura 3.6.** Ilustração das camadas do barril do ECAL em $`\lvert\eta\rvert=0`$. Retirado de [[55]](../README.md#ref-55).

<a id="sec-3-2-3-2"></a>

#### 3.2.3.2 Calorímetro Hadrônico (HCAL)

Na região exterior ao ECAL, no ATLAS, está localizado o Calorímetro Hadrônico (HCAL), que é segmentado em duas partes, o Barril, que possui duas regiões principais, sendo a primeira nomeada Calorímetro Hadrônico de Telhas (*TileCal*) e a segunda de Calorímetro Intermediário de Telhas Cintilantes (ITC) [[57]](../README.md#ref-57), além das Tampas do Calorímetro Hadrônico (HEC) [[58]](../README.md#ref-58).

O *TileCal* [[59]](../README.md#ref-59), [[60]](../README.md#ref-60), localizado na região $`\lvert\eta\rvert \lt 1\text{,}7`$ e com mais de 5700 canais de leitura, possui uma segmentação longitudinal em três camadas: H0, H1 e H2. Possui esse nome devido às telhas de cintiladores de plástico que são utilizadas como material ativo e possui como material passivo o aço. O H0 e H1 possuem uma granularidade de $`(\Delta\eta\times\Delta\phi)\approx0\text{,}1\times0\text{,}1`$, enquanto o H2 possui uma granularidade de $`(\Delta\eta\times\Delta\phi)\approx0\text{,}2\times0\text{,}1`$; com isso, dá-se a possibilidade de conseguir uma melhor resolução de energia com a calibração realizada pelo depósito de energia em cada uma das camadas.

O ITC [[57]](../README.md#ref-57), localizado na região $`0\text{,}8 \lt \lvert\eta\rvert \lt 1\text{,}7`$, possui mais de 4000 canais de leitura e atua como uma extensão do Barril. O ITC também possui 3 segmentações longitudinais que seguem a granularidade das respectivas camadas do *TileCal*. O ITC é composto por uma barra cintiladora de 4 células que não possui material passivo e duas células adicionais que possuem material passivo. Essa estrutura tem como objetivo garantir a hermeticidade no detector, além de permitir a melhoria na calibração de fótons, elétrons e jatos hadrônicos.

As Tampas do Calorímetro Hadrônico (HEC) [[58]](../README.md#ref-58) possuem 4 camadas e 2 segmentações longitudinais, onde estão localizadas nas regiões $`1\text{,}5 \lt \lvert\eta\rvert \lt 2\text{,}5`$ e $`2\text{,}5 \lt \lvert\eta\rvert \lt 3\text{,}2`$, respectivamente, além de suas relativas granularidades de $`(\Delta\eta\times\Delta\phi)\approx0\text{,}1\times0\text{,}1`$ e $`0\text{,}2\times0\text{,}2`$, contando com mais de 5600 canais de leitura, utiliza como material ativo o LAr e como material passivo é utilizado o cobre para suportar a enorme quantidade de radiação emitida nessa região. O HEC conta com 2 tampas de cada lado, onde cada tampa é composta por 32 módulos idênticos, onde cada módulo consiste em 24 chapas de cobre para a primeira tampa e 16 dessas chapas para a segunda tampa, separados por uma fissura de 8,5 mm contendo LAr e 3 eletrodos. Projetado para ser eficiente e menos custoso, o HEC consegue garantir a hermeticidade do detector e ainda deve atender aos requisitos de resolução de energia e linearidade do *TileCal*.

<a id="sec-3-2-3-3"></a>

#### 3.2.3.3 Calorímetro Dianteiro (FCAL)

O Calorímetro Dianteiro (FCAL - *Forward Calorimeter*) [[61]](../README.md#ref-61), [[62]](../README.md#ref-62) está posicionado na região $`3\text{,}1 \lt \lvert\eta\rvert \lt 4\text{,}9`$, que é a região mais próxima ao feixe de partículas, no Experimento ATLAS. Projetado para suportar altos níveis de radiação, devido à sua posição, tem como objetivo garantir hermeticidade para capturar partículas provenientes das colisões que tenham alto momento transverso, além de auxiliar na reconstrução de jatos. O FCAL utiliza como material ativo o LAr e possui uma segmentação longitudinal de 3 camadas: FCal1, FCal2 e FCal3.

<a id="fig-3-7"></a>

![Figura 3.7: Representação dos três subsistemas do FCAL, assim como sua posição após a tampa do EMEC e HEC](../figuras/fig-3-7.png)

**Figura 3.7.** Representação dos três subsistemas do FCAL, assim como sua posição após a tampa do EMEC e HEC. Retirado de [[47]](../README.md#ref-47).

<a id="fig-3-8"></a>

![Figura 3.8: A disposição geral do FCal e sua posição rente ao suporte do criostato](../figuras/fig-3-8.png)

**Figura 3.8.** A disposição geral do FCal e sua posição rente ao suporte do criostato. Retirado de [[62]](../README.md#ref-62).

O FCal1 utiliza uma matriz de cobre, como material absorvedor, que possui buracos igualmente espaçados e de mesmo tamanho onde são introduzidas hastes coaxiais e tubos de cobre que são separados por precisas fibras de plástico que possuem uma alta resistência à radiação. Esses buracos são então preenchidos com LAr, o meio de amostragem. Aqui ocorre o efeito capacitivo, através do LAr, visto que as hastes estão sujeitas a alta tensão e o tubo está aterrado.

Os FCal2 e FCal3 utilizam como material absorvedor, módulos densos de tungstênio que têm o objetivo de elevar a absorção de partículas hadrônicas. Os buracos preenchidos com LAr, no FCAL, possuem tamanhos diferentes, dependendo de qual camada ele se refere. O FCal1, FCal2 e FCal3 possuem um *gap* de 269 µm, 376 µm e 508 µm, respectivamente, e juntos contam com mais de 61000 eletrodos e 3500 canais de leitura.

<a id="fig-3-9"></a>

![Figura 3.9: Disposição dos buracos contidos nas matrizes de cobre do FCal1, assim como dos tubos de bronze e hastes](../figuras/fig-3-9.png)

**Figura 3.9.** Disposição dos buracos contidos nas matrizes de cobre do FCal1, assim como dos tubos de bronze e hastes. Retirado de [[47]](../README.md#ref-47).

<a id="sec-3-2-4"></a>

### 3.2.4 Sistema de Filtragem Online de Elétrons

O Experimento ATLAS produz um grande volume de dados contendo as informações importantes sobre as colisões realizadas, onde a taxa de eventos gerados é de 40 MHz. Como cada evento pode armazenar até um máximo de 1,5 MB de informação [[63]](../README.md#ref-63), logo, gera um fluxo de aproximadamente 60 TB/s de dados, quantidade essa impossível de ser processada ou armazenada por completo, por isso é essencial que haja um sistema de filtragem *online* que selecione apenas os eventos que contenham os melhores candidatos a elétrons, com isso, reduziria essa taxa de eventos a uma ordem de grandeza aceitável para serem analisados posteriormente de forma *offline*.

O *Trigger* e Sistema de Aquisição de Dados (TDAQ) [[21]](../README.md#ref-21), [[64]](../README.md#ref-64), [[65]](../README.md#ref-65) é o sistema responsável por diminuir essa taxa de dados com uma baixa probabilidade de erro, visto que esta classificação gera um grande impacto nos dados que serão selecionados para análises posteriores. O TDAQ é dividido em duas principais etapas, onde a primeira é a etapa rápida, nomeada de Primeiro Nível de Filtragem (L1) e a segunda é a etapa precisa do Sistema de Filtragem de Alto Nível (HLT). O L1 é implementado em *hardware* e, por isso, possui uma latência de 2,5 µs que é capaz de reduzir a taxa de dados de 40 MHz para 100 kHz, selecionando Regiões de Interesse (RoI) através de cortes em energia. O L1 é um sistema de *triggers* para o Calorímetro (L1Calo), múons (L1Muon), Processadores Centrais de Filtragem (CTP), e Módulos Topológicos (L1Topo). O HLT, implementado em *software*, é a etapa precisa da cadeia de filtragem do ATLAS, acessando as informações do evento com maior detalhe e, através de algoritmos rápidos, específicos e precisos, consegue baixar a taxa de eventos de 100 kHz para aproximadamente 1,5 kHz e possui uma latência de 200 ms, atuando como uma reconstrução *offline*, mas impondo os requisitos de processamento e tempo de forma *online*. O HLT também é formado por um sistema de *trigger* que reúne informações de várias regiões do detector, como da Calorimetria (HLTCalo), para tomada de decisão. Após o HLT selecionar os melhores candidatos a eventos de interesse, ele é armazenado para que posteriormente possa ser analisado de forma *offline*.

O sistema de filtragem *offline* do ATLAS não passa pelos requisitos de tempo e processamento do ambiente *online*, consegue aplicar algoritmos e cálculos que possuam um custo computacional mais elevado para que possa ser feita a reconstrução do evento da forma mais detalhada que o ATLAS consegue fornecer.

---

[Artigo](../README.md) · ← [Capítulo 2](2-fisica-de-particulas.md) · [Capítulo 4](4-identificacao-de-eletrons.md) →
