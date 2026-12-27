# Aprendizado semi-supervisionado para filtragem offline em uma região de baixa resolução para um calorímetro finamente segmentado

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

**Fernando Pereira Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/) · agosto de 2025

Dissertação de mestrado, Programa de Engenharia Elétrica (PEE), COPPE/UFRJ. Pesquisa realizada em colaboração com o experimento **ATLAS**, no **CERN**.

**Orientadores:** José Manoel de Seixas, D.Sc., e Marcia Begalli, Ph.D. **Banca:** Jorge Luís Machado do Amaral, Ph.D.; Mariane Rembold Petraglia, Ph.D.; Marisilvia Donadelli, D.Sc.; e João Victor Fonseca Pinto, D.Sc. **Apoio:** CAPES.

> Texto da dissertação, com a numeração original e revisão de digitação. Esta página traz o método, os resultados e a conclusão (capítulos 5 a 7). A introdução, a revisão da literatura e os apêndices estão em [capítulos à parte](#capitulos). Citações: **[n]**, [referências](#referencias).

## Perfil dos anéis de energia

<a id="fig-6-1"></a>

![Figura 6.1: Perfil médio dos 100 anéis dos dados de colisão do ano de 2017, para a região do ensemble em 30≤ ET<40 GeV e 2.37≤ |η| < 2.47](figuras/fig-6-1.png)

**Figura 6.1.** Perfil médio dos 100 anéis dos dados de colisão do ano de 2017, para a região do *ensemble* em $`30\leq E_T \lt 40`$ GeV e $`2\text{,}37\leq \lvert\eta\rvert \lt 2\text{,}47`$. Na figura, os dados em azul representam o sinal, enquanto os vermelhos representam o *background*. As regiões sombreadas indicam os valores da raiz quadrada da variância para os dois tipos de dados.

**Origem dos dados.** Colisões próton-próton do LHC registradas pelo ATLAS em 2017 (*Run 2*). Para cada candidato, a energia depositada em cada camada do calorímetro é somada em anéis concêntricos à célula mais energética ([seção 5.2](#sec-5-2)). **Comportamento.** O sinal (elétrons) concentra a energia em poucos anéis da camada EM2. O *background* (jatos) distribui a energia pelos anéis vizinhos e alcança as camadas hadrônicas. As faixas de desvio-padrão das duas classes se sobrepõem. **Redução de dimensão.** Os 100 anéis passam a 84 com a retirada das camadas PS e EM3. A sequência seguinte é **84 → 9 → 2**: 84 anéis, 9 componentes da PCA ([seção 5.4.1](#sec-5-4-1)) e 2 dimensões do mapa SOM ([seção 5.4.2](#sec-5-4-2)).

## Resumo

O experimento ATLAS, um dos principais detectores do LHC, está localizado no CERN e integra o maior acelerador de partículas do mundo. No LHC, colisões são geradas a cada 25 ns, atingindo uma energia de 13 TeV em 2018. Desde 2017, o experimento ATLAS passou a utilizar o algoritmo *NeuralRinger* na etapa rápida do segundo nível do *trigger* de elétrons. Esse algoritmo condensa as informações do sistema de calorimetria por meio da construção de anéis concêntricos ao redor da célula mais energética do chuveiro, que são então utilizados como entradas para um ensemble de redes neurais especializadas.

Atualmente, o *trigger* de elétrons opera exclusivamente na região central do detector ($`\lvert\eta\rvert \lt 2\text{,}5`$), sem contemplar a região *forward* ($`\lvert\eta\rvert \gt 2\text{,}5`$). No entanto, diversos processos físicos de interesse incluem elétrons em seus estados finais que são produzidos em regiões de alta pseudorapidez, ou seja, próximos ao feixe de partículas. Como o ATLAS possui pontos de operação que classificam amostras através de critérios restritivos de vários níveis, onde cada nível possui critérios mais restritivos que outros, um ponto de operação com critérios muito restritivos possui uma pureza maior, enquanto possui poucas amostras; já os critérios pouco restritivos possuem uma pureza menor, mas possuem uma alta quantidade de amostras.

Esse trabalho tem como objetivo estender a aplicação do *NeuralRinger* *offline* para a região *forward* do calorímetro, por meio da emulação das características dessa região, reajustando sua granularidade e da utilização de dados da área mais externa já coberta pelo *trigger*. Para isso, foi utilizado um modelo de clusterização, treinado com dados de colisão a fim de classificar se amostras classificadas em um critério menos restritivo podem ser incorporadas a critérios mais restritivos, aumentando sua estatística e mantendo sua pureza; com isso, cria-se um ponto de operação intermediário nomeado *medium+*, pois serão incrementadas ao *medium* amostras anteriormente rejeitadas, tornando-o mais robusto, mas mantendo sua pureza original.

**Palavras-chave:** *NeuralRinger*, CERN, aprendizado de máquina.

<a id="capitulos"></a>

## Capítulos

| Capítulo | Título |
|:---:|---|
| 1 | [Introdução](capitulos/1-introducao.md) |
| 2 | [Física de Partículas](capitulos/2-fisica-de-particulas.md) |
| 3 | [O CERN, o LHC e o Experimento ATLAS](capitulos/3-cern-lhc-atlas.md) |
| 4 | [Sistema de Identificação e Filtragem de Elétrons do ATLAS](capitulos/4-identificacao-de-eletrons.md) |
| 5 | [Método](#sec-5) |
| 6 | [Resultados](#sec-6) |
| 7 | [Conclusão](#sec-7) |
| A–D | [Apêndices: PCA, SOM, K-Means e Silhouette](capitulos/apendices.md) |

<a id="sec-5"></a>

## 5. Método

O método proposto nesse estudo usa um algoritmo de Clusterização; entretanto, os rótulos utilizados para o treinamento supervisionado serão criados artificialmente, aproveitando uma abordagem semi-supervisionada, contando com a rotulagem *offline*, seleção das amostras, pré-processamento, aplicação dos processos de treinamento de modelos neurais e sua avaliação. Uma representação do método pode ser observada na [Figura 5.1](#fig-5-1).

<a id="fig-5-1"></a>

![Figura 5.1: Representação do método aplicado nesse estudo](figuras/fig-5-1.png)

**Figura 5.1.** Representação do método aplicado nesse estudo.

Na [seção 5.1](#sec-5-1) apresentamos o método para a aplicação do paradigma semi-supervisionado e a etiquetagem offline dos dados de entrada. A seleção das amostras utilizadas no modelo é apresentada na [seção 5.2](#sec-5-2), já na [seção 5.3](#sec-5-3) é feita a normalização das amostras como pré-processamento. Na [seção 5.4](#sec-5-4), detalhamos como foi obtida a configuração ótima dos modelos utilizados, assim como as técnicas escolhidas. Vale lembrar que a programação desse estudo foi integralmente desenvolvida em Python.

<a id="sec-5-1"></a>

### 5.1 O Treinamento Semi-Supervisionado e o Método da Etiquetagem Offline

Como o ATLAS é um experimento de propósito geral, ou seja, busca estudar todo o espectro da física para a faixa de energia proporcionada pelo LHC, ele deve estar preparado para fornecer o máximo de informações possíveis para os mais diversos tipos de pesquisas em física de partículas na região de energia do LHC. É preciso que os dados tenham uma pureza elevada para que seja possível estudar eventos raros, tais como a produção do Bóson de Higgs, ou a procura de partículas candidatas a matéria escura, isso reduz a quantidade de amostras selecionadas. Entretanto, outras pesquisas priorizam maior estatística que puderem obter com um banco de dados mais robusto em detrimento de altíssima pureza.

Para atender às mais diversas necessidades impostas pelos grupos de pesquisa, o ATLAS assume critérios para a seleção e aquisição de dados, onde um critério é mais restritivo que o outro. Para a identificação de elétrons de forma *online* e *offline*, configurou-se o *NeuralRinger* para fornecer quatro desses critérios, chamados "Ponto de Operação" (OP) - *Tight*, *Medium*, *Loose* e *Very Loose* - onde o *Tight* é o critério mais restritivo, possuindo uma maior qualidade em detrimento do número de amostras, o *Medium* busca o equilíbrio entre qualidade e quantidade nas amostras, o *Loose* prioriza a quantidade de amostras em detrimento de sua qualidade e o *Very Loose* é o critério menos restritivo, onde a pureza dos elétrons é menos elevada, mas a quantidade de amostras é maior que do ponto anterior. Amostras que sejam classificadas como "recusadas pelo *Very Loose*" são rotuladas como *Background*.

Para utilizarmos a abordagem semi-supervisionada, será feita uma rotulagem adicional:

- Classe Positiva: Amostras aprovadas pelo critério *Medium* no *offline*.
- Classe Negativa: Amostras rejeitadas pelo critério menos restritivo *Very Loose* no *offline*.
- Sem Rotulagem: Amostras reprovadas pelo *Medium* e aprovadas pelo *Very Loose* no *offline*.

As amostras sem rótulo serão utilizadas, posteriormente, para serem classificadas pelo modelo de clusterização.

<a id="sec-5-2"></a>

### 5.2 Seleção das amostras

A etapa de seleção das amostras é através dos dados de colisões obtidas no ano de 2017 (*Run 2*), através do método T\&P [[1]](#ref-1) do bóson $`Z \to e^+ e^-`$.

Para o sinal, foram selecionadas amostras que cumpriram os requisitos do T\&P *offline* para o critério *medium*, que foi exigido para obter um equilíbrio entre a quantidade e a qualidade das amostras. Para selecionar os registros de *background* foram selecionadas amostras recusadas pelo requisito do T\&P *offline* para o critério *Very Loose*.

Como a identificação de elétrons de forma *online*, no ATLAS, ocorre apenas na região $`\lvert\eta\rvert \lt 2\text{,}5`$, este estudo se destina a criar um *trigger* de elétrons para a região do EMEC ($`2\text{,}5 \lt \lvert\eta\rvert \lt 3\text{,}16`$), emulando suas condições, utilizando a granularidade e resolução de energia do Barril ($`\lvert\eta\rvert \lt 2\text{,}5`$). Uma adaptação foi adotada [[2]](#ref-2), foram removidos os anéis referentes às camadas do PS e da EM3, camadas essas que não estão presentes na região do EMEC. Com isso, dos 100 anéis que estão presentes na região do Barril, foram removidos os 8 relacionados ao PS e 8 do EM3, totalizando 84 anéis remanescentes. A seguir, a [Tabela 5.1](#tab-5-1) mostra a configuração inicial da quantidade de anéis no sistema de calorimetria do ATLAS e, em seguida, a [Tabela 5.2](#tab-5-2) apresenta a quantidade de anéis no sistema de calorimetria após a remoção dos 16 anéis.

<a id="tab-5-1"></a>

**Tabela 5.1.** Quantidade de anéis em cada camada do sistema de calorimetria do ATLAS.

<table>
  <thead>
    <tr>
      <th>Seção</th>
      <th colspan="4" align="center">Eletromagnética</th>
      <th colspan="3" align="center">Hadrônica</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th align="left">Camada</th>
      <td align="center">PS</td>
      <td align="center">EM1</td>
      <td align="center">EM2</td>
      <td align="center">EM3</td>
      <td align="center">HAD1</td>
      <td align="center">HAD2</td>
      <td align="center">HAD3</td>
    </tr>
    <tr>
      <th align="left">Anéis</th>
      <td align="center">8</td>
      <td align="center">64</td>
      <td align="center">8</td>
      <td align="center">8</td>
      <td align="center">4</td>
      <td align="center">4</td>
      <td align="center">4</td>
    </tr>
  </tbody>
</table>

<a id="tab-5-2"></a>

**Tabela 5.2.** Quantidade de anéis em cada camada do sistema de calorimetria do ATLAS após a remoção dos 16 anéis.

<table>
  <thead>
    <tr>
      <th>Seção</th>
      <th colspan="2" align="center">Eletromagnética</th>
      <th colspan="3" align="center">Hadrônica</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th align="left">Camada</th>
      <td align="center">EM1</td>
      <td align="center">EM2</td>
      <td align="center">HAD1</td>
      <td align="center">HAD2</td>
      <td align="center">HAD3</td>
    </tr>
    <tr>
      <th align="left">Anéis</th>
      <td align="center">64</td>
      <td align="center">8</td>
      <td align="center">4</td>
      <td align="center">4</td>
      <td align="center">4</td>
    </tr>
  </tbody>
</table>

O *ensemble* de redes neurais no HLT do ATLAS divide o espaço de fase em 25 regiões, sendo 5 em $`\eta`$ e 5 em $`E_T`$. Em $`\eta`$ será escolhida a região com maior pseudorapidez na qual o ATLAS possui uma filtragem *online* em operação, a região $`2\text{,}37 \lt \lvert\eta\rvert \lt 2\text{,}47`$. Para $`E_T`$, foi selecionado o espaço de fase intermediário como passo inicial, para que a análise fosse posteriormente aplicada às outras faixas de energia; foi selecionado o espaço de fase de energia $`30\text{ GeV} \lt E_T \lt 40\text{ GeV}`$, totalizando 164.380 eventos de sinal e 24.980 eventos de background.

Com essa etiquetagem e seleção de amostras, é possível iniciar o Pré-Processamento, responsável por preparar os dados de entrada para as análises.

<a id="sec-5-3"></a>

### 5.3 Pré-processamento

Como o objetivo deste estudo é aplicar uma abordagem semi-supervisionada por meio de um modelo de clusterização, capaz de classificar amostras, é necessária a normalização dos dados de entrada, garantindo assim sua convergência e evitando mínimos locais.

Para normalizar os dados de entrada, e prepará-los para serem utilizados nos modelos descritos nesse estudo, foi utilizada a Normalização $`L1`$, dividindo a energia do anel pela energia total.

```math
r'_i = \frac{r_i}{\sum_{j=1}^{N} r_j} \quad \forall i = 1, 2, \dots, N
\qquad\text{(5.1)}
```

Com isso, os dados de entrada estão prontos para serem utilizados nos modelos neurais.

<a id="sec-5-4"></a>

### 5.4 Modelos Utilizados

É conhecido que algoritmos de clusterização possuem sua precisão comprometida quando o dado de entrada tem alta dimensionalidade, devido à conhecida Maldição da Dimensionalidade [[3]](#ref-3). Para contornar esse problema, foi aplicada uma redução de dimensão dos dados de entrada, pois, após a remoção dos anéis pertencentes às camadas do PS e da EM3, nosso dado de entrada possui dimensão 84; para isso, foi aplicada uma Redução da Dimensão com Análise de Componentes Principais (PCA). Para estimar a incerteza dos modelos, foi utilizado o método da Validação Cruzada Estratificada com 10 *folds*, que separa as amostras em 10 porções iguais, sendo 1 para teste e 9 para treino, sendo apropriado para o problema de classificação, pois esse método garante que a proporção de classes seja mantida entre os *folds*, evitando o problema de classes desbalanceadas. Foi utilizada uma *seed* = 512, a mesma utilizada no estudo [[4]](#ref-4) que faz a mesma adaptação de granularidade dessa região com as mesmas amostras de *sinal* e *background*, a fim de ter o mesmo embaralhamento das amostras através de nossos *folds*.

<a id="sec-5-4-1"></a>

#### 5.4.1 Redução da Dimensão com Análise de Componentes Principais (PCA)

A Análise de Componentes Principais (PCA) [[5]](#ref-5), utilizada em outros estudos no ATLAS [[6]](#ref-6), [[7]](#ref-7), [[8]](#ref-8), [[9]](#ref-9), [[10]](#ref-10), foi aplicada para redução de dimensionalidade, preservando 95% da variância total dos dados. A transformação foi realizada com branqueamento ativado, assegurando saídas não correlacionadas com variâncias unitárias por componente. Para a decomposição espectral, foi utilizada a abordagem *Singular Value Decomposition* (SVD) [[5]](#ref-5), garantindo uma extração exata dos autovalores e autovetores. O treinamento do modelo foi feito sobre os dados de treino rotulados e, depois de treinado, aplica-se a transformação separadamente ao grupo de treino, teste e dados não rotulados, trazendo uma representação acima do limiar estipulado para a variância explicada pelas componentes geradas. O algoritmo que define as componentes da PCA e a explicação sobre esse método podem ser vistos no [Apêndice A](capitulos/apendices.md#sec-a).

Após a redução da dimensionalidade dos dados de entrada de 84 para 9, com a finalidade de conseguir extrair informação útil e, ao mesmo tempo, compactar mais ainda a informação em dados de 2 dimensões, foi aplicado um Mapa Auto-Organizável de Kohonen (SOM).

<a id="sec-5-4-2"></a>

#### 5.4.2 Mapa Auto-Organizável de Kohonen (SOM)

A abordagem escolhida para explorar os dados, já normalizados e de 9 dimensões extraídos da PCA, o SOM [[11]](#ref-11), [[12]](#ref-12) é uma técnica não supervisionada baseada em aprendizado competitivo e consiste em um número de neurônios, onde cada um é representado por vetores pesos da mesma dimensão dos dados de entrada, criando um mapa de duas dimensões; então, o tamanho do mapa é determinado pela quantidade de neurônios que será utilizada. Para determinar o tamanho do mapa, foi utilizada uma abordagem conhecida [[6]](#ref-6), [[13]](#ref-13) que é baseada no número de amostras através da equação 5.2.

```math
n_x n_y = 5\sqrt{n_d}
\qquad\text{(5.2)}
```

Nesta equação, o $`n_x`$ e $`n_y`$ representam o tamanho (*grid*) desse mapa em duas dimensões, ou seja, o número de neurônios em $`X`$ e $`Y`$, enquanto o $`n_d`$ representa o número de amostras de entrada do dado. A proporção entre $`n_x`$ e $`n_y`$ é descrita pela diferença entre o quanto a segunda componente da PCA explica a variância, sobre o quanto a primeira componente da PCA explica a variância. Como a proporção desses valores é de 1 para 2, temos então a seguinte equação final.

```math
\left( \frac{2}{3} n_x , \frac{1}{3} n_y \right) = 5\sqrt{n_d}
\qquad\text{(5.3)}
```

Como os dados de entrada são compostos por 189.344 amostras, a aplicação desse número na equação 5.3 implica em:

```math
\begin{aligned}
n_x &= 33 \text{ neurônios} \\
n_y &= 66 \text{ neurônios}
\end{aligned}
\qquad\text{(5.4–5.5)}
```

Com isso, o mapa SOM foi configurado com um tamanho de $`(33\times66)`$. O $`\sigma`$, que é um parâmetro do mapa SOM, foi variado entre 0 e 1, a fim de avaliar sua influência no resultado do modelo. O *learning rate* também foi variado para a mesma avaliação. Também foi avaliado um método de decaimento desse parâmetro de forma exponencial, com a finalidade de escapar de mínimos locais e, ao final do treinamento, possibilitar um ajuste de mínimo no modelo. A [Figura 5.2](#fig-5-2) mostra o decaimento desse parâmetro ao longo das iterações.

<a id="fig-5-2"></a>

![Figura 5.2: Gráfico do decaimento do parâmetro learning rate no mapa SOM](figuras/fig-5-2.png)

**Figura 5.2.** Gráfico do decaimento do parâmetro *learning rate* no mapa SOM.

O número de iterações também foi avaliado nesse passo, chegando a um valor com baixo erro de reconstrução em 200.000 iterações. A função de vizinhança escolhida foi a Gaussiana, a topologia do mapa SOM é retangular e a *seed* = 512.

O SOM foi treinado nos dados das componentes criadas por meio da PCA, em cada *fold* de treino, e posteriormente aplicado, separadamente, sobre os dados de treino, teste e não rotulados. O método do SOM é explicado em mais detalhes no [Apêndice B](capitulos/apendices.md#sec-b).

Após o modelo treinar com as componentes criadas pela PCA, será utilizado o modelo neural não supervisionado **K-Means** no mapa SOM, dividindo-o em *clusters*.

<a id="sec-5-4-3"></a>

#### 5.4.3 K-Means

Com o mapa de distâncias entre os neurônios do SOM (U-Matrix), é possível utilizar algum modelo neural para rotular os neurônios desse mapa. Foi então selecionado o modelo *K-Means* [[14]](#ref-14), [[15]](#ref-15), explicado em mais detalhes no [Apêndice C](capitulos/apendices.md#sec-c), como uma abordagem não supervisionada para rotular os neurônios do SOM como pertencentes a um *cluster*.

Para saber o número ótimo de *clusters* a serem utilizados no modelo, foi utilizada a figura de mérito da silhueta [[15]](#ref-15), que é uma medida para determinar esse número ótimo. Esse método, utilizado para avaliar a qualidade dos *clusters*, é explicado em mais detalhes no [Apêndice D](capitulos/apendices.md#sec-d).

Foi aplicado o *K-means* de 2 a 10 *clusters* em um treinamento de 200.000 iterações em *mini-batches* de 10.000 iterações sobre os neurônios da *U-Matrix*. Cada configuração foi reiniciada 50 vezes para evitar mínimos locais e utilizando o algoritmo de inicialização *k-means++* [[16]](#ref-16).

Em todos os *folds*, o valor de 2 *clusters* foi obtido, com isso foi feita a avaliação de qual desses *clusters* se refere ao *sinal* e qual se refere ao *background*. O *K-Means* foi treinado sobre os dados de treino e depois foi aplicada a rotulagem dos dados de treino, teste e não rotulados. Com isso, é possível realizar a avaliação do modelo, utilizando os rótulos do treinamento supervisionado como rótulos verdadeiros.

Como todos os *folds* foram classificados em 2 clusters, entende-se que um é referente ao sinal e outro ao *background*, então foi feita uma avaliação da acurácia dos rótulos gerados pelo *K-Means* e os rótulos classificados pelo *offline* para determinar se cada *cluster* é sinal ou *background*. Para determinar se há uma subdivisão dos *clusters*, foi aplicada uma segunda vez o *K-Means* com as mesmas configurações no *cluster* referente ao *background*. Esse método é explicado em mais detalhes no [Apêndice C](capitulos/apendices.md#sec-c).

<a id="sec-6"></a>

## 6. Resultados

Neste capítulo serão apresentados os resultados obtidos através da aplicação do método apresentado no [Capítulo 5](#sec-5). Para a seleção de amostras, foram utilizados os dados de colisão do ano de 2017, na região do *ensemble* referente à energia, $`30\text{ GeV} \lt E_T \lt 40\text{ GeV}`$ e em $`\eta`$, $`2\text{,}37 \lt \lvert\eta\rvert \lt 2\text{,}47`$, como mencionados na [seção 5.2](#sec-5-2), utilizando a etiquetagem offline apresentada na [seção 5.1](#sec-5-1), a fim de utilizar o paradigma semi-supervisionado para incorporar dados, inicialmente sem rótulos, ao conjunto da Classe Positiva. A seleção empregada das amostras passou pela redução de granularidade conforme descrito na [seção 5.2](#sec-5-2), com a finalidade de emular as condições da região vizinha a $`\lvert\eta\rvert \gt 2\text{,}5`$. A [Figura 6.1](#fig-6-1) apresenta o perfil médio dos anéis, após a normalização, considerando a construção dos anéis apresentados na [Tabela 5.1](#tab-5-1), e a [Figura 6.2](#fig-6-2) apresenta o perfil médio dos anéis, após a normalização, considerando a redução de granularidade apresentada na [Tabela 5.2](#tab-5-2).

<a id="fig-6-2"></a>

![Figura 6.2: Perfil médio dos 84 anéis, após a redução de granularidade apontada na Tabela 5.2, para a região do ensemble em 30≤ ET<40 GeV e 2.37≤ |η| < 2.47](figuras/fig-6-2.png)

**Figura 6.2.** Perfil médio dos 84 anéis, após a redução de granularidade apontada na [Tabela 5.2](#tab-5-2), para a região do *ensemble* em $`30\leq E_T \lt 40`$ GeV e $`2\text{,}37\leq \lvert\eta\rvert \lt 2\text{,}47`$. Na figura, os dados em azul representam o sinal, enquanto os vermelhos representam o *background*. As regiões sombreadas indicam os valores da raiz quadrada da variância para os dois tipos de dados.

Os dados rotulados como *Classe Positiva* e *Classe Negativa* participarão do treinamento do modelo e serão submetidos ao método da Validação Cruzada, enquanto os dados não rotulados não participarão desse método. Ao final do método, serão esses os dados classificados.

<a id="sec-6-1"></a>

### 6.1 Validação Cruzada

Às amostras selecionadas, para o treinamento do modelo, é aplicado o método da Validação Cruzada do tipo estratificado adotando 10 *folds*, sendo 9 para treinamento e 1 para teste, com a finalidade de estimar a incerteza estatística dos modelos mencionados na [seção 5.4](#sec-5-4). Como algoritmos de clusterização não performam bem sobre dados de entrada com altas dimensões, o método escolhido para a redução da dimensão das amostras de entrada foi o da PCA, aplicado a cada *fold* de treinamento, separadamente, extraindo componentes até que as mesmas somem 95% da variância explicada dos dados de entrada. A [Figura 6.3](#fig-6-3) mostra a variância acumulada média e a variância média explicada para cada componente, com o desvio padrão entre os *folds* após cada componente extraída da PCA. Respeitando o limite de pelo menos 95% da variância explicada, um total de 9 componentes são extraídos em cada *fold*.

<a id="fig-6-3"></a>

![Figura 6.3: Variância acumulada média (em linha) e a variância média explicada por cada componente (em barras), assim como o desvio padrão para a variação da variância explicada em cada componente](figuras/fig-6-3.png)

**Figura 6.3.** Variância acumulada média (em linha) e a variância média explicada por cada componente (em barras), assim como o desvio padrão para a variação da variância explicada em cada componente. Mostra também que ultrapassa o limiar de 95% da variância explicada com 9 componentes.

O gráfico da [Figura 6.3](#fig-6-3) sugere que as componentes explicam variâncias muito próximas entre componentes semelhantes de *folds* distintos.

Após as 9 componentes serem extraídas, os mesmos pesos utilizados no modelo PCA para o treinamento são aplicados aos dados de teste e aos dados sem rótulo. Para garantir que as componentes foram extraídas corretamente, foi observada a covariância dos autovetores entre cada uma das 9 componentes, para cada *fold*, no conjunto de treino. A [Figura 6.4](#fig-6-4) mostra, para o *fold* 1, o mapa de calor da covariância entre os autovetores de cada componente extraída pela PCA, no conjunto de treino. O cálculo da Covariância está demonstrado na Equação 6.1. Como esperado, a covariância entre componentes distintas é zero, enquanto as iguais possuem uma variância não nula e positiva.

```math
\text{cov}(\text{PC}_i, \text{PC}_j) = 0, \quad \text{para } i \neq j
\qquad\text{(6.1)}
```

A correlação de Pearson entre as componentes $`X`$ e $`Y`$ é definida como:

```math
\rho(X, Y) = \frac{\text{cov}(X, Y)}{\sigma_X \sigma_Y}
\qquad\text{(6.2)}
```

Como a covariância entre diferentes componentes principais é zero:

```math
\text{cov}(\text{PC}_i, \text{PC}_j) = 0, \quad \text{para } i \neq j
\qquad\text{(6.3)}
```

Segue que a correlação entre as componentes principais também será:

```math
\rho(\text{PC}_i, \text{PC}_j) = 1, \quad \text{para } i = j
\qquad\text{(6.4)}
```

Com isso, a [Figura 6.5](#fig-6-5) mostra o mapa de calor da Correlação de Pearson entre os autovetores das 9 componentes.

<a id="fig-6-4"></a>

![Figura 6.4: Mapa de calor da covariância entre as 9 componentes extraídas pela PCA, para o fold 1](figuras/fig-6-4.png)

**Figura 6.4.** Mapa de calor da covariância entre as 9 componentes extraídas pela PCA, para o *fold* 1.

<a id="fig-6-5"></a>

![Figura 6.5: Mapa de calor da Correlação de Pearson entre os autovetores das 9 componentes extraídas pela PCA, para o fold 1](figuras/fig-6-5.png)

**Figura 6.5.** Mapa de calor da Correlação de Pearson entre os autovetores das 9 componentes extraídas pela PCA, para o *fold* 1.

Também foram avaliados os ângulos entre os vetores que compõem cada componente, entre os *folds*, visto na [Figura 6.6](#fig-6-6), mostra que os vetores de todas as componentes possuem ângulos, em graus, muito próximos de zero, confirmando que as mesmas componentes, entre diferentes *folds* são realmente semelhantes.

<a id="fig-6-6"></a>

![Figura 6.6: Para cada componente, o mapa de calor do ângulo formado pelo autovetor daquela componente, entre dois folds, extraída pela PCA](figuras/fig-6-6.png)

**Figura 6.6.** Para cada componente, o mapa de calor do ângulo formado pelo autovetor daquela componente, entre dois *folds*, extraída pela PCA.

Para garantir que todas as componentes são ortogonais entre si (exceto da componente com ela mesma), a [Figura 6.7](#fig-6-7) mostra, para cada *fold*, o mapa de calor do ângulo entre os autovetores de cada componente extraída pela PCA.

<a id="fig-6-7"></a>

![Figura 6.7: Mapa de calor do ângulo entre os autovetores das 9 componentes, em cada fold](figuras/fig-6-7.png)

**Figura 6.7.** Mapa de calor do ângulo entre os autovetores das 9 componentes, em cada *fold*.

Como todas as características da PCA parecem estar de acordo com a literatura, analisou-se então se os autovetores entre as componentes e os anéis possuem diferença entre os *folds*.

Para avaliar isso, foi feito o mapa de calor dos autovetores das componentes em relação aos anéis, no *fold* 1, mostrado na [Figura 6.8](#fig-6-8). Em seguida, foi feito o mesmo para o *fold* 2, mostrado na [Figura 6.9](#fig-6-9). Finalmente, foi feita a diferença entre os mapas de calor do *fold* 1 e do *fold* 2, como pode ser visto na [Figura 6.10](#fig-6-10), onde observamos que essa diferença é relativamente pequena, da ordem de $`10^{-3}`$ ou menor. As diferenças entre os demais *folds* seguem o mesmo comportamento.

<a id="fig-6-8"></a>

![Figura 6.8: Para o fold 1, o mapa de calor dos autovetores que compõem a transformação entre os 84 anéis e as 9 componentes da PCA](figuras/fig-6-8.png)

**Figura 6.8.** Para o *fold* 1, o mapa de calor dos autovetores que compõem a transformação entre os 84 anéis e as 9 componentes da PCA.

<a id="fig-6-9"></a>

![Figura 6.9: Para o fold 2, o mapa de calor dos autovetores que compõem a transformação entre os 84 anéis e as 9 componentes da PCA](figuras/fig-6-9.png)

**Figura 6.9.** Para o *fold* 2, o mapa de calor dos autovetores que compõem a transformação entre os 84 anéis e as 9 componentes da PCA.

<a id="fig-6-10"></a>

![Figura 6.10: O mapa de calor da diferença entre os autovetores, que compõem a transformação entre os 84 anéis e as 9 componentes da PCA, do fold 1 e do fold 2](figuras/fig-6-10.png)

**Figura 6.10.** O mapa de calor da diferença entre os autovetores, que compõem a transformação entre os 84 anéis e as 9 componentes da PCA, do *fold* 1 e do *fold* 2.

Após aplicar a transformação nos dados de treino, teste e não rotulados, foi aplicado o mapa SOM para reduzir a dimensão do dado, com a finalidade de visualizar as informações compactadas pela PCA e ser usado como dado de entrada do modelo de clusterização. Para isso foram criadas, U-Matrix, para cada *fold* com as configurações de tamanho do mapa $`(X \times Y)=(35 \times 70)`$, $`\sigma=1`$, *Learning Rate* (Lr) = 1, *seed*=512, sendo a função de vizinhança Gaussiana, sobre as extrações das componentes dos dados de treino. A seguir, foi analisado o impacto no mapa SOM, a cada 100.000 iterações, como mostra na [Figura 6.11](#fig-6-11). A [Figura 6.12](#fig-6-12) mostra o resultado para 1.000.000 de iterações.

<a id="fig-6-11"></a>

![Figura 6.11: Nos gráficos de cima, o mapa de calor de ativação dos neurônios do SOM, sendo da esquerda para a direita, 100.000 iterações, 200.000 iterações, 300.000 iterações e 400.000 iterações](figuras/fig-6-11.png)

**Figura 6.11.** Nos gráficos de cima, o mapa de calor de ativação dos neurônios do SOM, sendo da esquerda para a direita, 100.000 iterações, 200.000 iterações, 300.000 iterações e 400.000 iterações. Os gráficos de baixo são as respectivas U-Matrix geradas pelo SOM. Configurações do SOM: $`(X \times Y)=(35 \times 70)`$, $`\sigma=1`$, Lr = 1, *seed*=512 e função de vizinhança Gaussiana.

<a id="fig-6-12"></a>

![Figura 6.12: À esquerda, o mapa de calor de ativação dos neurônios do SOM e o da direita a respectiva U-Matrix, geradas pelo SOM](figuras/fig-6-12.png)

**Figura 6.12.** À esquerda, o mapa de calor de ativação dos neurônios do SOM e o da direita a respectiva U-Matrix, geradas pelo SOM. Configurações do SOM: 1.000.000 de iterações, $`(X \times Y)=(35 \times 70)`$, $`\sigma=1`$, Lr = 1, *seed*=512 e função de vizinhança Gaussiana.

Então, foi avaliado o impacto na variação do $`\sigma`$ e Lr. Obtivemos os mesmos gráficos para $`\sigma =0\text{,}5`$, como pode ser visto na [Figura 6.13](#fig-6-13). Já na [Figura 6.14](#fig-6-14) temos os respectivos gráficos para 1.000.000 de iterações.

<a id="fig-6-13"></a>

![Figura 6.13: Nos gráficos de cima, o mapa de calor de ativação dos neurônios do SOM, sendo da esquerda para a direita, 100.000 iterações, 200.000 iterações, 300.000 iterações e 400.000 iterações](figuras/fig-6-13.png)

**Figura 6.13.** Nos gráficos de cima, o mapa de calor de ativação dos neurônios do SOM, sendo da esquerda para a direita, 100.000 iterações, 200.000 iterações, 300.000 iterações e 400.000 iterações. Os gráficos de baixo são as respectivas U-Matrix geradas pelo SOM. Configurações do SOM: $`(X \times Y)=(35 \times 70)`$, $`\sigma=0\text{,}5`$, Lr = 1, *seed*=512 e função de vizinhança Gaussiana.

<a id="fig-6-14"></a>

![Figura 6.14: À esquerda, o mapa de calor de ativação dos neurônios do SOM e à direita a respectiva U-Matrix, gerada pelo SOM](figuras/fig-6-14.png)

**Figura 6.14.** À esquerda, o mapa de calor de ativação dos neurônios do SOM e à direita a respectiva U-Matrix, gerada pelo SOM. Configurações do SOM: 1.000.000 de iterações, $`(X \times Y)=(35 \times 70)`$, $`\sigma=0\text{,}5`$, Lr = 1, *seed*=512 e a função de vizinhança Gaussiana.

Como próximo passo, foi repetido o mesmo procedimento com o *learning rate* = 2, mostrado na [Figura 6.15](#fig-6-15).

<a id="fig-6-15"></a>

![Figura 6.15: Nos gráficos de cima, o mapa de calor de ativação dos neurônios do SOM, sendo da esquerda para a direita, 100.000 iterações, 200.000 iterações, 300.000 iterações e 400.000 iterações](figuras/fig-6-15.png)

**Figura 6.15.** Nos gráficos de cima, o mapa de calor de ativação dos neurônios do SOM, sendo da esquerda para a direita, 100.000 iterações, 200.000 iterações, 300.000 iterações e 400.000 iterações. Os gráficos de baixo são as respectivas U-Matrix geradas pelo SOM. Configurações do SOM: $`(X \times Y)=(35 \times 70)`$, $`\sigma=1`$, Lr = 2, *seed*=512 a função de vizinhança Gaussiana.

Três estratégias foram aplicadas para otimizar o resultado do mapa SOM, a primeira é o ajuste do tamanho do mapa para $`33 \times 66`$, a segunda, foi a implementação de um Lr que diminui exponencialmente para fugir de mínimos locais. E a terceira, foi o treinamento em *batches* de 10.000 amostras, por questões de capacidade de processamento.

Para cada *fold*, foi aplicado o método da *Silhouette* [[17]](#ref-17) para determinar o melhor número de *clusters* para então utilizar o *K-Means* na classificação dos neurônios do mapa como pertencentes a uma classe ou outra. A [Figura 6.16](#fig-6-16) mostra esse processo, da esquerda para a direita: A U-Matrix, método da *Silhouette* de 2 a 10 *clusters*, para um dos *folds* e a classificação feita pelo *K-Means*.

<a id="fig-6-16"></a>

![Figura 6.16: Da esquerda para a direita, U-Matrix extraída pelo SOM; o resultado do método da Silhouette; o resultado da classificação feita pelo K-Means para 2 clusters](figuras/fig-6-16.png)

**Figura 6.16.** Da esquerda para a direita, U-Matrix extraída pelo SOM; o resultado do método da *Silhouette*; o resultado da classificação feita pelo *K-Means* para 2 *clusters*. As configurações do SOM são: 300.000 iterações, $`(X \times Y)=(33 \times 66)`$, $`\sigma=1`$, Lr decresce exponencialmente, *seed*=512 e função de vizinhança Gaussiana.

Para verificar a representatividade de classes e garantir que os *clusters* foram separados corretamente, para cada rótulo do *offline* (Tight, Medium, Loose, Very Loose e Background) foi feito o mapa de calor ([Figura 6.17](#fig-6-17)) que mostra quantas vezes cada neurônio foi campeão durante o treinamento do SOM, para um *fold*.

<a id="fig-6-17"></a>

| (a) | (b) | (c) |
|:---:|:---:|:---:|
| ![Figura 6.17 (1): Para um fold: (a) U-Matrix criada pelo SOM, (b) representatividade de classe para tight = 1, (c) representatividade de classe para medium = 1, (d) representatividade de classe para loose = 1, (e) representatividade de cl](figuras/fig-6-17-a.png) | ![Figura 6.17 (2): Para um fold: (a) U-Matrix criada pelo SOM, (b) representatividade de classe para tight = 1, (c) representatividade de classe para medium = 1, (d) representatividade de classe para loose = 1, (e) representatividade de cl](figuras/fig-6-17-b.png) | ![Figura 6.17 (3): Para um fold: (a) U-Matrix criada pelo SOM, (b) representatividade de classe para tight = 1, (c) representatividade de classe para medium = 1, (d) representatividade de classe para loose = 1, (e) representatividade de cl](figuras/fig-6-17-c.png) |
| **(d)** | **(e)** | **(f)** |
| ![Figura 6.17 (4): Para um fold: (a) U-Matrix criada pelo SOM, (b) representatividade de classe para tight = 1, (c) representatividade de classe para medium = 1, (d) representatividade de classe para loose = 1, (e) representatividade de cl](figuras/fig-6-17-d.png) | ![Figura 6.17 (5): Para um fold: (a) U-Matrix criada pelo SOM, (b) representatividade de classe para tight = 1, (c) representatividade de classe para medium = 1, (d) representatividade de classe para loose = 1, (e) representatividade de cl](figuras/fig-6-17-e.png) | ![Figura 6.17 (6): Para um fold: (a) U-Matrix criada pelo SOM, (b) representatividade de classe para tight = 1, (c) representatividade de classe para medium = 1, (d) representatividade de classe para loose = 1, (e) representatividade de cl](figuras/fig-6-17-f.png) |

**Figura 6.17.** Para um *fold*: (a) U-Matrix criada pelo SOM, (b) representatividade de classe para *tight* = 1, (c) representatividade de classe para *medium* = 1, (d) representatividade de classe para *loose* = 1, (e) representatividade de classe para *very loose* = 1 e (f) representatividade de classe para *very loose* = 0 (jatos).

Outra análise pertinente de representatividade de classe é a classificação de cada neurônio do mapa dependendo da classe que mais venceu como neurônio vencedor, para aquele neurônio. A classificação do gráfico é feita da seguinte maneira:

- Azul: Tight = 1
- Verde: Tight = 0 e Medium = 1
- Amarelo: Medium = 0 e Loose = 1
- Laranja: Loose = 0 e Very Loose = 1
- Vermelho: Very Loose = 0

Tal análise pode ser observada nos gráficos para o conjunto de treino (d) e para o conjunto de teste (e) da [Figura 6.18](#fig-6-18), onde mostra que a distribuição de classes no mapa SOM está alinhada com a classificação do K-Means, e que os neurônios azuis no conjunto de treino estão bem mais concentrados, enquanto no conjunto de teste, o *cluster* referente ao *background* é bem mais diverso e, portanto, mais ruidoso de classificar. Para (a), (b) e (c) foi utilizado o mesmo método aplicado à [Figura 6.16](#fig-6-16).

<a id="fig-6-18"></a>

| (a) | (b) |   |
|:---:|:---:|:---:|
| ![Figura 6.18 (1): Para cada fold: (a) a U-Matrix criada pelo SOM, (b) a análise da Silhouette, (c) a classificação pelo K-Means, (d) a classificação dos neurônios pela representatividade de classe do mapa SOM do conjunto de treino e (e) a](figuras/fig-6-18-a.png) | ![Figura 6.18 (2): Para cada fold: (a) a U-Matrix criada pelo SOM, (b) a análise da Silhouette, (c) a classificação pelo K-Means, (d) a classificação dos neurônios pela representatividade de classe do mapa SOM do conjunto de treino e (e) a](figuras/fig-6-18-b.png) |  |
| **(c)** | **(d)** | **(e)** |
| ![Figura 6.18 (3): Para cada fold: (a) a U-Matrix criada pelo SOM, (b) a análise da Silhouette, (c) a classificação pelo K-Means, (d) a classificação dos neurônios pela representatividade de classe do mapa SOM do conjunto de treino e (e) a](figuras/fig-6-18-c.png) | ![Figura 6.18 (4): Para cada fold: (a) a U-Matrix criada pelo SOM, (b) a análise da Silhouette, (c) a classificação pelo K-Means, (d) a classificação dos neurônios pela representatividade de classe do mapa SOM do conjunto de treino e (e) a](figuras/fig-6-18-d.png) | ![Figura 6.18 (5): Para cada fold: (a) a U-Matrix criada pelo SOM, (b) a análise da Silhouette, (c) a classificação pelo K-Means, (d) a classificação dos neurônios pela representatividade de classe do mapa SOM do conjunto de treino e (e) a](figuras/fig-6-18-e.png) |

**Figura 6.18.** Para cada *fold*: (a) a U-Matrix criada pelo SOM, (b) a análise da *Silhouette*, (c) a classificação pelo *K-Means*, (d) a classificação dos neurônios pela representatividade de classe do mapa SOM do conjunto de treino e (e) a classificação dos neurônios pela representatividade de classe do mapa SOM do conjunto de teste.

Uma outra estratégia aplicada foi a de avaliar uma segunda aplicação do *K-Means* no mapa SOM, mas apenas no *cluster* referente ao *Background*. Esses resultados podem ser observados na [Figura 6.19](#fig-6-19).

<a id="fig-6-19"></a>

|  | U-Matrix | Silhouette 1 | K-Means 1 | Silhouette 2 | K-Means 2 |
|---|---|---|---|---|---|
| **Fold 1** | ![Figura 6.19 (1): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-11.png) | ![Figura 6.19 (2): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-12.png) | ![Figura 6.19 (3): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-13.png) | ![Figura 6.19 (4): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-14.png) | ![Figura 6.19 (5): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-15.png) |
| **Fold 2** | ![Figura 6.19 (6): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-21.png) | ![Figura 6.19 (7): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-22.png) | ![Figura 6.19 (8): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-23.png) | ![Figura 6.19 (9): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-24.png) | ![Figura 6.19 (10): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-25.png) |
| **Fold 3** | ![Figura 6.19 (11): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-31.png) | ![Figura 6.19 (12): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-32.png) | ![Figura 6.19 (13): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-33.png) | ![Figura 6.19 (14): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-34.png) | ![Figura 6.19 (15): Os gráficos da parte superior são referentes ao fold 1, enquanto os gráficos do meio são referentes ao fold 2 e os gráficos da parte inferior são referentes ao fold 3](figuras/fig-6-19-35.png) |

**Figura 6.19.** Os gráficos da parte superior são referentes ao *fold* 1, enquanto os gráficos do meio são referentes ao *fold* 2 e os gráficos da parte inferior são referentes ao *fold* 3. Da esquerda para a direita, a U-Matrix gerada pelo mapa SOM, o método da *Silhouette* para o primeiro *K-means*, a primeira classificação do *K-Means*, a segunda aplicação do método da *Silhouette* no *cluster* do primeiro *K-Means* referente ao *background* e o resultado da segunda aplicação do *K-Means* sobre o *cluster* de *background* da primeira aplicação.

Para garantir que o K-Means está classificando como sinal os dados com representatividade de classe referente ao sinal, foi aplicada uma avaliação desses rótulos através da acurácia.

```math
\text{Acc}(P, Q) = \sum_{i} \min(P_i, Q_i)
\qquad\text{(6.5)}
```

Caso a acurácia seja maior que 50% a classificação está correta, caso contrário, o rótulo é invertido.

Após esse método ser treinado no conjunto de treino e aplicado separadamente ao conjunto de treino, teste e dados não rotulados. É possível extrair as matrizes de confusão das classificações entre o *K-Means* e os rótulos do *offline* discutidos na [seção 5.1](#sec-5-1), que podem ser observadas na [Figura 6.20](#fig-6-20) para as amostras *tight*, [Figura 6.21](#fig-6-21) para as amostras *medium*, [Figura 6.22](#fig-6-22) para as amostras *loose*, [Figura 6.23](#fig-6-23) para as amostras *very loose* e [Figura 6.24](#fig-6-24) para as amostras não rotuladas.

<a id="fig-6-20"></a>

![Figura 6.20: Matrizes de confusão do conjunto de treino (à esquerda) e o conjunto de teste (à direita) entre a classificação do K-Means e o rótulo do offline, para as amostras tight=1](figuras/fig-6-20.png)

**Figura 6.20.** Matrizes de confusão do conjunto de treino (à esquerda) e o conjunto de teste (à direita) entre a classificação do *K-Means* e o rótulo do *offline*, para as amostras *tight*=1.

<a id="fig-6-21"></a>

![Figura 6.21: Matrizes de confusão do conjunto de treino (à esquerda) e o conjunto de teste (à direita) entre a classificação do K-Means e o rótulo do offline, para as amostras tight=0 e medium=1](figuras/fig-6-21.png)

**Figura 6.21.** Matrizes de confusão do conjunto de treino (à esquerda) e o conjunto de teste (à direita) entre a classificação do *K-Means* e o rótulo do *offline*, para as amostras *tight*=0 e *medium*=1.

<a id="fig-6-22"></a>

![Figura 6.22: Matrizes de confusão do conjunto de treino (à esquerda) e o conjunto de teste (à direita) entre a classificação do K-Means e o rótulo do offline, para as amostras medium=0 e loose=1](figuras/fig-6-22.png)

**Figura 6.22.** Matrizes de confusão do conjunto de treino (à esquerda) e o conjunto de teste (à direita) entre a classificação do *K-Means* e o rótulo do *offline*, para as amostras *medium*=0 e *loose*=1.

<a id="fig-6-23"></a>

![Figura 6.23: Matrizes de confusão do conjunto de treino (à esquerda) e o conjunto de teste (à direita) entre a classificação do K-Means e o rótulo do offline, para as amostras loose=0 e very loose=1](figuras/fig-6-23.png)

**Figura 6.23.** Matrizes de confusão do conjunto de treino (à esquerda) e o conjunto de teste (à direita) entre a classificação do *K-Means* e o rótulo do *offline*, para as amostras *loose*=0 e *very loose*=1.

<a id="fig-6-24"></a>

![Figura 6.24: Matriz de confusão entre a classificação do K-Means e o rótulo do offline, para as amostras não rotuladas](figuras/fig-6-24.png)

**Figura 6.24.** Matriz de confusão entre a classificação do *K-Means* e o rótulo do *offline*, para as amostras não rotuladas.

<a id="tab-6-1"></a>

**Tabela 6.1.** Matrizes de confusão entre o rótulo *offline* e a classificação do *K-Means*, no conjunto de teste e nas amostras não rotuladas. Média dos 10 *folds* ± margem do IC 95%; percentual sobre todas as amostras de cada matriz. Valores das Figuras 6.20 a 6.24, que trazem o desvio-padrão. A margem foi calculada para esta página (t de Student, 9 graus de liberdade: 0,715 × desvio) e é aproximada, porque os *folds* compartilham dados de treino. VN: verdadeiro negativo; FP: falso positivo; FN: falso negativo; VP: verdadeiro positivo; o sinal é a classe positiva.

<table>
  <thead>
    <tr>
      <th rowspan="3">Critério</th>
      <th colspan="2" align="center">Rótulo <em>offline</em>: <em>background</em></th>
      <th colspan="2" align="center">Rótulo <em>offline</em>: sinal</th>
    </tr>
    <tr>
      <th colspan="2" align="center">Classificação do <em>K-Means</em></th>
      <th colspan="2" align="center">Classificação do <em>K-Means</em></th>
    </tr>
    <tr>
      <th align="center"><em>Background</em> (VN)</th>
      <th align="center">Sinal (FP)</th>
      <th align="center"><em>Background</em> (FN)</th>
      <th align="center">Sinal (VP)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th align="left">Tight</th>
      <td align="center">6.244 ± 4.658<br>(32,97% ± 24,60%)</td>
      <td align="center">3.206 ± 878<br>(16,93% ± 4,64%)</td>
      <td align="center">6.265 ± 4.662<br>(33,09% ± 24,62%)</td>
      <td align="center">3.220 ± 874<br>(17,01% ± 4,62%)</td>
    </tr>
    <tr>
      <th align="left">Medium</th>
      <td align="center">6.913 ± 5.157<br>(36,51% ± 27,23%)</td>
      <td align="center">2.537 ± 380<br>(13,40% ± 2,01%)</td>
      <td align="center">6.944 ± 5.166<br>(36,68% ± 27,28%)</td>
      <td align="center">2.541 ± 372<br>(13,42% ± 1,97%)</td>
    </tr>
    <tr>
      <th align="left">Loose</th>
      <td align="center">7.304 ± 5.449<br>(38,57% ± 28,78%)</td>
      <td align="center">2.146 ± 92<br>(11,33% ± 0,49%)</td>
      <td align="center">7.339 ± 5.460<br>(38,76% ± 28,83%)</td>
      <td align="center">2.146 ± 87<br>(11,33% ± 0,46%)</td>
    </tr>
    <tr>
      <th align="left">Very Loose</th>
      <td align="center">8.202 ± 6.121<br>(43,32% ± 32,32%)</td>
      <td align="center">1.247 ± 586<br>(6,59% ± 3,10%)</td>
      <td align="center">8.234 ± 6.125<br>(43,49% ± 32,35%)</td>
      <td align="center">1.251 ± 591<br>(6,61% ± 3,12%)</td>
    </tr>
    <tr>
      <th align="left">Sem rótulo</th>
      <td align="center">4.592 ± 3.380<br>(49,50% ± 36,44%)</td>
      <td align="center">1,00 ± 0,75<br>(0,01% ± 0,01%)</td>
      <td align="center">4.683 ± 3.380<br>(50,48% ± 36,44%)</td>
      <td align="center">1,00 ± 0,75<br>(0,01% ± 0,01%)</td>
    </tr>
  </tbody>
</table>

As matrizes de confusão apontam uma grande variação do modelo entre os *folds*, mas na média, o modelo indica que a maioria das amostras não devem ser classificadas como *medium*, tanto para as amostras de treino, como para as de teste e as não rotuladas.

<a id="sec-7"></a>

## 7. Conclusão

A área de Física de Altas Energias caracteriza-se por um ambiente de elevada taxa de eventos e alta dimensionalidade, resultante da segmentação dos detectores. Além disso, a presença de um denso volume de ruído dificulta a identificação dos fenômenos físicos de interesse. Essas particularidades tornam essa área especialmente adequada para o desenvolvimento e a avaliação de técnicas de Inteligência Computacional. Este trabalho desenvolveu um modelo capaz de simular as condições de um *trigger* de elétrons na região de alta pseudorapidez do ATLAS, como uma possível extensão do *NeuralRinger* para a região de $`\lvert\eta\rvert \gt 2\text{,}5`$. Após essa simulação, o modelo foi capaz de classificar elétrons, já rotulados pelo modelo *offline*, através de uma abordagem semi-supervisionada por meio de um modelo de clusterização, criando um ponto de operação intermediário, nomeado *medium+*. Para isso, foram utilizados modelos de redução da dimensionalidade das amostras de entrada do modelo, visto que é conhecida a fragilidade de algoritmos de clusterização em dados de alta dimensão. Após isso, foi utilizado o modelo *K-Means* para classificar as amostras de entrada e verificar se devem ou não ser incorporadas ao ponto de operação *medium+*. Os resultados apontam que, apesar da alta variação do modelo, ele consegue classificar como sinal (para o ponto de operação *medium+*) uma pequena porção das amostras de *loose* e *very loose*, para atender às mais diversas demandas impostas pelo ATLAS.

<a id="sec-7-1"></a>

### 7.1 Trabalhos Futuros

Este é um trabalho em andamento. A ausência de seleção do L1Calo para a região com $`\lvert\eta\rvert \gt 2\text{,}5`$ é o maior impedimento para a construção dos anéis online e o desenvolvimento do Trigger para a região Forward; entretanto, a emulação desse método para uma região de baixa granularidade consegue incorporar amostras ao conjunto de treino, para que possa atender às mais diversas necessidades impostas no ATLAS, em uma região onde não há este *trigger* em atuação.

Uma outra alternativa para simular a granularidade da região *Forward* consiste na remoção das camadas do calorímetro PS e EM3, seguida do agrupamento dos anéis das demais camadas. Essa abordagem permite reproduzir não apenas a ausência de determinadas camadas dos calorímetros nessa região, em contraste com a região do barril, mas também a granularidade mais grosseira que caracteriza essa região de alta pseudorapidez.

Além da PCA, utilizada para a redução da dimensão dos dados de entrada, podem ser abordados outros métodos que possuem essa finalidade, tais como a ICA ou algum baseado em autoencoders ou não lineares.

Para o SOM, pode ser explorada a estrutura hexagonal que altera a forma com que o mapa é disposto, além da quantidade de vizinhos para cada neurônio.

O próximo passo é aplicar esse método a outras faixas de energia, a fim de explorar se há algum comportamento diferente quando alteramos as regiões do *ensemble*. Adicionalmente, expandir esse modelo para os dados do *Run 3*. Outra abordagem que pode ser aplicada é a criação de outros pontos de operação intermediários com a mesma finalidade, supostos *tight+*, *loose+* ou *very loose+* e avaliar se o comportamento dos métodos se mantém o mesmo.

## Disponibilidade dos dados

Os dados de colisão são privados do experimento ATLAS e não são distribuídos nesta página.

## Agradecimentos

Ao orientador, José Manoel de Seixas, à coorientadora, Marcia Begalli, e a Natanael Moura Junior, pela orientação e pelo apoio. À banca examinadora, pelas sugestões. À UFRJ, à COPPE e ao Programa de Engenharia Elétrica (PEE), pela formação e pela infraestrutura. À CAPES, pelo apoio financeiro. Aos colegas do experimento ATLAS, no CERN, pela colaboração científica e pelas discussões. Aos colegas e professores do LPS (COPPE/UFRJ).

## Como citar

MARCIANO, F. P. *Aprendizado semi-supervisionado para filtragem offline em uma região de baixa resolução para um calorímetro finamente segmentado*. Dissertação (Mestrado em Engenharia Elétrica) – COPPE, Universidade Federal do Rio de Janeiro, Rio de Janeiro, 2025.

<a id="referencias"></a>

## Referências

<a id="ref-1"></a>[1] ATLAS COLLABORATION. *Electron efficiency measurements with the ATLAS detector using the 2015 LHC proton-proton collision data*. ATLAS-CONF-2016-024. CERN, 2016. <https://cds.cern.ch/record/2157687>

<a id="ref-2"></a>[2] SCHEFER, M. *NeuralRinger: A Machine Learning-Based Electron Identification Algorithm in the Forward Region of the ATLAS Detector*. ATL-DAQ-PROC-2023-001. CERN, 2023. <https://cds.cern.ch/record/2851302/files/ATL-DAQ-PROC-2023-001.pdf>

<a id="ref-3"></a>[3] SARKAR, S.; GHOSH, A. K. On perfect clustering of high dimension, low sample size data. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, v. 42, n. 9, p. 2257–2272, 2020. <https://doi.org/10.1109/TPAMI.2019.2912599>

<a id="ref-4"></a>[4] FERREIRA, I. S. *Aprendizado profundo para filtragem online numa região de baixa resolução de um calorímetro finamente segmentado*. Dissertação (Mestrado) – COPPE/UFRJ, Rio de Janeiro, 2022.

<a id="ref-5"></a>[5] JOLLIFFE, I. T.; CADIMA, J. Principal component analysis: a review and recent developments. *Philosophical Transactions of the Royal Society A*, v. 374, n. 2065, 20150202, 2016. <https://doi.org/10.1098/rsta.2015.0202>

<a id="ref-6"></a>[6] FERREIRA, F. G. *Classificação de petróleo*. Tese (D.Sc.) – COPPE/UFRJ, Rio de Janeiro, 2018. <https://pantheon.ufrj.br/bitstream/11422/11354/1/887615.pdf>

<a id="ref-7"></a>[7] TORRES, R. C. *Sistema Online de Filtragem em um Ambiente com Alta Taxa de Eventos e Fina Granularidade*. Tese (D.Sc.) – COPPE/UFRJ, Rio de Janeiro, 2010.

<a id="ref-8"></a>[8] SOUZA, D. M.; MENEGUIN, C. A. D.; XAVIER, F. M. V.; NÓBREGA, R. A. Desenvolvimento de Algoritmos Computacionais para Identificação de Elétrons para o Experimento ATLAS. *Principia*, Juiz de Fora, v. 17, p. 107–116, 2013.

<a id="ref-9"></a>[9] ATLAS COLLABORATION. *ATLAS: Detector and physics performance technical design report*. CERN-LHCC-99-14. CERN, 1999. <https://cds.cern.ch/record/1213930>

<a id="ref-10"></a>[10] ATLAS COLLABORATION. *The new Fast Calorimeter Simulation in ATLAS*. ATL-SOFT-PUB-2018-002. CERN, 2018. <https://cds.cern.ch/record/2630434/files/ATL-SOFT-PUB-2018-002.pdf>

<a id="ref-11"></a>[11] KOHONEN, T. *Self-Organizing Maps*. 3. ed. Springer, 2001. (Springer Series in Information Sciences, v. 30). <https://doi.org/10.1007/978-3-642-56927-2>

<a id="ref-12"></a>[12] SIMAS FILHO, E. F. *Análise Não-Linear de Componentes Independentes para uma Filtragem Online Baseada em Calorimetria de Alta Energia e com Fina Segmentação*. Tese (D.Sc.) – COPPE/UFRJ, Rio de Janeiro, 2010.

<a id="ref-13"></a>[13] TIAN, J.; AZARIAN, M. H.; PECHT, M. Anomaly Detection Using Self-Organizing Maps-Based K-Nearest Neighbor Algorithm. *PHM Society European Conference*, v. 2, n. 1, 2014. <https://doi.org/10.36001/phme.2014.v2i1.1554>

<a id="ref-14"></a>[14] BISHOP, C. M. *Pattern Recognition and Machine Learning*. Springer, 2006. <https://www.springer.com/gp/book/9780387310732>

<a id="ref-15"></a>[15] LENSSEN, L.; SCHUBERT, E. Medoid Silhouette clustering with automatic cluster number selection. arXiv:2309.03751, 2023. <https://arxiv.org/abs/2309.03751>

<a id="ref-16"></a>[16] ARTHUR, D.; VASSILVITSKII, S. k-means++: The advantages of careful seeding. In: *Proceedings of the eighteenth annual ACM-SIAM symposium on Discrete algorithms*. SIAM, 2007, p. 1027–1035.

<a id="ref-17"></a>[17] ROUSSEEUW, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, v. 20, p. 53–65, 1987. <https://doi.org/10.1016/0377-0427%2887%2990125-7>

<a id="ref-18"></a>[18] ATLAS COLLABORATION. *ATLAS Experiment*. 2025. Acesso em: 17 fev. 2025. <https://atlas.cern>

<a id="ref-19"></a>[19] CERN. *The European Organization for Nuclear Research*. 2025. Acesso em: 17 fev. 2025. <https://home.cern>

<a id="ref-20"></a>[20] EVANS, L.; BRYANT, P. LHC Machine. *Journal of Instrumentation*, v. 3, S08001, 2008. <https://doi.org/10.1088/1748-0221/3/08/S08001>

<a id="ref-21"></a>[21] ATLAS COLLABORATION. *Technical Design Report for the Phase-II Upgrade of the ATLAS TDAQ System*. CERN-LHCC-2017-020, ATLAS-TDR-029. CERN, 2017. <https://cds.cern.ch/record/2285584>

<a id="ref-22"></a>[22] CERN SCIENTIFIC POLICY COMMITTEE. *The High-Luminosity LHC Project*. CERN, 2016. <https://cds.cern.ch/record/2199189>

<a id="ref-23"></a>[23] AIRAPETIAN, A. et al. *ATLAS Detector and Physics Performance: Technical Design Report, Volume 1*. CERN-LHCC-99-014. CERN, 1999. <https://cds.cern.ch/record/391176>

<a id="ref-24"></a>[24] AIRAPETIAN, A. et al. *ATLAS Detector and Physics Performance: Technical Design Report, Volume 2*. CERN-LHCC-99-015. CERN, 1999. <https://cds.cern.ch/record/391177>

<a id="ref-25"></a>[25] SEIXAS, J.; CALOBA, L. et al. Neural second-level trigger system based on calorimetry. *Computer Physics Communications*, v. 95, n. 2–3, p. 143–157, 1996. <https://doi.org/10.1016/0010-4655%2896%2900012-4>

<a id="ref-26"></a>[26] CARUSO, F.; OGURI, V. *Física moderna: origens clássicas e fundamentos quânticos*. Elsevier, 2006. ISBN 978-85-352-1613-5.

<a id="ref-27"></a>[27] ARBUZOV, A. Quantum Field Theory and the Electroweak Standard Model. *CERN Yellow Reports: School Proceedings*, v. 4, p. 1–34, 2018. <https://doi.org/10.23730/CYRSP-2017-004.1>

<a id="ref-28"></a>[28] BEACHAM, J. et al. Physics Beyond Colliders at CERN: Beyond the Standard Model Working Group Report. arXiv:1901.09966, 2019. <https://arxiv.org/abs/1901.09966>

<a id="ref-29"></a>[29] *Perspectives on LHC Physics*. Singapore: World Scientific, 2008. <https://doi.org/10.1142/6686>

<a id="ref-30"></a>[30] DOBRESCU, B. A.; LYKKEN, J. D. Semileptonic decays of the standard Higgs boson. *Journal of High Energy Physics*, v. 2010, n. 4, 083, 2010. <https://doi.org/10.1007/JHEP04%282010%29083>

<a id="ref-31"></a>[31] DAWSON, S.; GIARDINO, P. P.; ISMAIL, A. Standard model EFT and the Drell-Yan process at high energy. *Physical Review D*, v. 99, n. 3, 035044, 2019. <https://doi.org/10.1103/PhysRevD.99.035044>

<a id="ref-32"></a>[32] CMS COLLABORATION. Search for the Higgs boson decay to a pair of electrons in proton-proton collisions at √s = 13 TeV. *Physics Letters B*, v. 846, 137783, 2023. <https://doi.org/10.1016/j.physletb.2023.137783>

<a id="ref-33"></a>[33] CERN INDICO. *Os Detectores de Partículas*. 2018. Acesso em: 17 fev. 2025. <https://indico.cern.ch/event/675300/contributions/2813780/attachments/1709580/2755644/deJesusDamiaoDilsonDetectores.pdf>

<a id="ref-34"></a>[34] GRIFFITHS, D. J. *Introduction to Elementary Particles*. 2. ed. Wiley-VCH, 2008. ISBN 978-3-527-40601-2.

<a id="ref-35"></a>[35] GRUPEN, C. *Particle Detectors*. 2. ed. 2008. <https://doi.org/10.1017/CBO9780511534966>

<a id="ref-36"></a>[36] PEQUENAO, J. *Event Cross Section in a computer generated image of the ATLAS detector*. CERN, 2008. Acesso em: 17 fev. 2025. <https://cds.cern.ch/record/1096081>

<a id="ref-37"></a>[37] DESY. *Deutsches Elektronen-Synchrotron*. 2025. Acesso em: 17 fev. 2025. <https://www.desy.de>

<a id="ref-38"></a>[38] FERMILAB. *Fermi National Accelerator Laboratory*. 2025. Acesso em: 17 fev. 2025. <https://www.fnal.gov>

<a id="ref-39"></a>[39] CERN. *CERN welcomes Estonia as its 24th Member State*. 2024. Acesso em: 17 fev. 2025. <https://home.cern/news/press-release/cern/cern-welcomes-estonia-its-24th-member-state>

<a id="ref-40"></a>[40] CMS COLLABORATION. *CMS Experiment at the LHC*. 2025. Acesso em: 17 fev. 2025. <https://cms.cern>

<a id="ref-41"></a>[41] BAYATIAN, G. L. et al. CMS physics: Technical Design Report, Volume II: Physics Performance. *Journal of Physics G*, v. 34, p. 995–1579, 2007. <https://doi.org/10.1088/0954-3899/34/6/S01>

<a id="ref-42"></a>[42] ALICE COLLABORATION. *ALICE Experiment*. 2025. Acesso em: 17 fev. 2025. <https://alice.cern>

<a id="ref-43"></a>[43] ALICE COLLABORATION. *Upgrade of the ALICE Time Projection Chamber*. CERN-LHCC-2013-020. CERN, 2013. <https://cds.cern.ch/record/1622286/files/ALICE-TDR-016.pdf>

<a id="ref-44"></a>[44] LHCb COLLABORATION. *LHCb Experiment*. 2025. Acesso em: 17 fev. 2025. <https://home.cern/science/experiments/lhcb>

<a id="ref-45"></a>[45] LHCb COLLABORATION. *LHCb Detector at the LHC*. CERN-LHCC-2008-001, LHCb-TDR-9. CERN, 2008. <https://cds.cern.ch/record/1087474/files/LHCb-TDR-009.pdf>

<a id="ref-46"></a>[46] SCHOTT, M.; DUNFORD, M. Review of single vector boson production in pp collisions at √s = 7 TeV. *International Journal of Modern Physics A*, v. 29, n. 24, 1430042, 2014. <https://cds.cern.ch/record/1699952>

<a id="ref-47"></a>[47] ATLAS COLLABORATION. The ATLAS Experiment at the CERN Large Hadron Collider. *Journal of Instrumentation*, v. 3, S08003, 2008. <https://doi.org/10.1088/1748-0221/3/08/S08003>

<a id="ref-48"></a>[48] ATLAS COLLABORATION. *ATLAS Muon Spectrometer: Technical Design Report*. CERN-LHCC-97-022, ATLAS-TDR-010. CERN, 1997. <https://cds.cern.ch/record/331068>

<a id="ref-49"></a>[49] *CMS 3D Axis Diagram*. tikz.net, 2023. Acesso em: 12 jul. 2025. <https://tikz.net/axis3d_cms/>

<a id="ref-50"></a>[50] ATLAS COLLABORATION. *ATLAS Inner Detector: Technical Design Report, Volume I*. CERN-LHCC-97-016, ATLAS-TDR-4. CERN, 1997. <https://cds.cern.ch/record/331063>

<a id="ref-51"></a>[51] ATLAS COLLABORATION. *ATLAS Inner Detector: Technical Design Report, Volume II*. CERN-LHCC-97-017, ATLAS-TDR-5. CERN, 1997. <https://cds.cern.ch/record/331064>

<a id="ref-52"></a>[52] WERMES, N.; HALLEWEL, G.; ATLAS COLLABORATION. *ATLAS Pixel Detector: Technical Design Report*. CERN, 1998. <https://cds.cern.ch/record/381263>

<a id="ref-53"></a>[53] AHMAD, A. et al. The silicon microstrip sensors of the ATLAS semiconductor tracker. *Nuclear Instruments and Methods in Physics Research Section A*, v. 578, n. 1, p. 98–118, 2007. <https://doi.org/10.1016/j.nima.2007.04.157>

<a id="ref-54"></a>[54] ABAT, E. et al. The ATLAS TRT barrel detector. *Journal of Instrumentation*, v. 3, n. 2, P02014, 2008. <https://doi.org/10.1088/1748-0221/3/02/P02014>

<a id="ref-55"></a>[55] ATLAS COLLABORATION. *ATLAS Calorimeter Performance: Technical Design Report*. CERN-LHCC-96-040, ATLAS-TDR-001. CERN, 1996. <https://cds.cern.ch/record/331059>

<a id="ref-56"></a>[56] CHEN, K. et al. Design and Evaluation of LAr Trigger Digitizer Board in the ATLAS Phase-I Upgrade. arXiv:1806.08046, 2018. <https://arxiv.org/abs/1806.08046>

<a id="ref-57"></a>[57] ATLAS COLLABORATION. *Liquid Argon Calorimeter Technical Design Report*. CERN-LHCC-96-041. CERN, 1996. <https://cds.cern.ch/record/331061>

<a id="ref-58"></a>[58] GINGRICH, D. M. et al. Construction, assembly and testing of the ATLAS hadronic end-cap calorimeter. *Journal of Instrumentation*, v. 2, P05005, 2007. <https://doi.org/10.1088/1748-0221/2/05/P05005>

<a id="ref-59"></a>[59] ATLAS COLLABORATION. *Tile Calorimeter Technical Design Report*. CERN-LHCC-96-042. CERN, 1996. <https://cds.cern.ch/record/331062>

<a id="ref-60"></a>[60] ABDALLAH, J. et al. *Design, Construction, and Installation of the ATLAS Hadronic Barrel Scintillator-Tile Calorimeter*. ATL-TILECAL-PUB-2008-1. CERN, 2008. <https://cds.cern.ch/record/1071921>

<a id="ref-61"></a>[61] ORR, R. S.; ATLAS COLLABORATION. The ATLAS Forward Calorimeter. In: *Astroparticle, Particle, Space Physics and Detectors for Physics Applications*. World Scientific, 2012, p. 780–786.

<a id="ref-62"></a>[62] ORR, R. S. *The ATLAS Forward Calorimeter: Construction to Physics*. CERN, 2011. <https://cds.cern.ch/record/1393395>

<a id="ref-63"></a>[63] VAZQUEZ, W. P.; ATLAS COLLABORATION. The ATLAS data acquisition system in LHC run 2. *Journal of Physics: Conference Series*, v. 898, 032017, 2017. <https://doi.org/10.1088/1742-6596/898/3/032017>

<a id="ref-64"></a>[64] ATLAS COLLABORATION. Operation of the ATLAS trigger system in Run 2. *Journal of Instrumentation*, v. 15, n. 10, P10004, 2020. <https://doi.org/10.1088/1748-0221/15/10/P10004>

<a id="ref-65"></a>[65] RUIZ-MARTINEZ, A.; ATLAS COLLABORATION. *The Run-2 ATLAS Trigger System*. ATL-DAQ-PROC-2016-003. CERN, 2016. <https://cds.cern.ch/record/2133909>

<a id="ref-66"></a>[66] PINTO, J. V. F. Ring-shaped Calorimetry Information for a Neural Egamma Identification with ATLAS Detector. *Journal of Physics: Conference Series*, v. 762, n. 1, 012049, 2016. <https://doi.org/10.1088/1742-6596/762/1/012049>

<a id="ref-67"></a>[67] ATLAS COLLABORATION. Performance of the ATLAS Level-1 topological trigger in Run 2. arXiv:2105.01416, 2021. <https://arxiv.org/abs/2105.01416>

<a id="ref-68"></a>[68] BERNIUS, C. The ATLAS Trigger Algorithms Upgrade and Performance in Run-2. arXiv:1709.09427, 2017. <https://arxiv.org/abs/1709.09427>

<a id="ref-69"></a>[69] ACHENBACH, R. et al. The ATLAS level-1 calorimeter trigger. *Journal of Instrumentation*, v. 3, n. 3, P03001, 2008. <https://doi.org/10.1088/1748-0221/3/03/P03001>

<a id="ref-70"></a>[70] FREUND, W. *Identificação de Elétrons Baseada em um Calorímetro de Altas Energias Finamente Segmentado*. Tese (D.Sc.) – COPPE/UFRJ, Rio de Janeiro, 2018.

<a id="ref-71"></a>[71] RIEDMILLER, M.; BRAUN, H. A direct adaptive method for faster backpropagation learning: the RPROP algorithm. In: *IEEE International Conference on Neural Networks*, 1993, p. 586–591. <https://doi.org/10.1109/ICNN.1993.298623>

<a id="ref-72"></a>[72] HAYKIN, S. *Neural Networks: A Comprehensive Foundation*. Prentice Hall PTR, 2009.

<a id="ref-73"></a>[73] CIODARO, T. *Identificação online de sinais baseada em calorimetria de altas energias e fina segmentação*. Tese (D.Sc.) – COPPE/UFRJ, Rio de Janeiro, 2012. <https://cds.cern.ch/record/1626269/files/CERN-THESIS-2013-197.pdf>

<a id="ref-74"></a>[74] ANASTOPOULOS, C. et al. *Support Note for Electron ID: electron reconstruction and identification*. CERN, 2017. <https://cds.cern.ch/record/2273328>

<a id="ref-75"></a>[75] JOLLIFFE, I. T. *Principal Component Analysis*. 2. ed. Springer, 2002. <https://doi.org/10.1007/b98835>

<a id="ref-76"></a>[76] KOHONEN, T. The self-organizing map. *Proceedings of the IEEE*, v. 78, n. 9, p. 1464–1480, 1990. <https://doi.org/10.1109/5.58325>

<a id="ref-77"></a>[77] HAYKIN, S. *Neural Networks: A Comprehensive Foundation*. 2. ed. Prentice Hall, 1999.

<a id="ref-78"></a>[78] LLOYD, S. P. Least squares quantization in PCM. *IEEE Transactions on Information Theory*, v. 28, n. 2, p. 129–137, 1982. <https://doi.org/10.1109/TIT.1982.1056489>

<a id="ref-79"></a>[79] JAIN, A. K. Data clustering: 50 years beyond K-means. *Pattern Recognition Letters*, v. 31, n. 8, p. 651–666, 2010. <https://doi.org/10.1016/j.patrec.2009.09.011>

## Licença

**All Rights Reserved.** As figuras extraídas ou adaptadas de terceiros têm a fonte na legenda e pertencem aos seus autores.
