🇧🇷 **Português**  ·  🇬🇧 [English](apendices.en.md)

[Artigo](../README.md) · ← [Capítulo 4](4-identificacao-de-eletrons.md)

# Apêndices

<a id="sec-a"></a>

## Apêndice A. Análise de Componentes Principais (PCA)

A Análise de Componentes Principais (PCA) [[75]](../README.md#ref-75) é uma técnica estatística de redução de dimensionalidade amplamente utilizada na área de inteligência computacional. Seu objetivo é transformar um conjunto de dados possivelmente correlacionados em um novo conjunto de variáveis ortogonais denominadas componentes principais, preservando ao máximo a variância dos dados originais.

Seja o conjunto de dados $`X \in \mathbb{R}^{n \times d}`$, centrado na média, o PCA busca uma matriz de projeção $`W \in \mathbb{R}^{d \times p}`$ tal que:

```math
Z = XW,
\qquad\text{(A.1)}
```

onde $`Z`$ representa a projeção dos dados em um subespaço de menor dimensionalidade $`p \leq d`$, maximizando a variância projetada:

```math
W = \underset{W^T W = I}{\text{argmax}}\ \text{tr} \left( W^T X^T X W \right).
\qquad\text{(A.2)}
```

#### Funcionamento do Algoritmo

O PCA pode ser executado conforme os seguintes passos:

1. Centralização: subtrair a média de cada atributo dos dados.
2. Cálculo da matriz de covariância:

   ```math
   C = \frac{1}{n-1} X^T X.
   \qquad\text{(A.3)}
   ```

3. Decomposição espectral: obter os autovalores e autovetores de $`C`$.
4. Seleção das componentes principais: escolher os $`p`$ autovetores correspondentes aos maiores autovalores.
5. Projeção dos dados: transformar os dados originais usando os autovetores selecionados.

O PCA produz componentes ortogonais, ordenados pela variância que explicam, o que facilita a interpretação e visualização de dados multidimensionais. Sua complexidade computacional está relacionada à decomposição espectral, sendo $`O(d^3)`$ para métodos exatos ou $`O(nd^2)`$ em aproximações baseadas em SVD.

<a id="sec-b"></a>

## Apêndice B. Mapas Auto-Organizáveis (SOM)

O Mapa Auto-Organizável (SOM) [[76]](../README.md#ref-76) é uma técnica de aprendizado não supervisionado baseada em redes neurais, utilizada para projeção de dados de alta dimensionalidade em um espaço geralmente bidimensional, preservando a topologia dos dados.

Dado um conjunto de dados $`\{ x_1, \dots, x_n \} \subset \mathbb{R}^d`$, a rede SOM consiste em uma grade regular de neurônios $`\{ w_i \in \mathbb{R}^d \}`$, onde cada $`w_i`$ representa um vetor de peso adaptado ao longo do treinamento.

#### Funcionamento do Algoritmo

O treinamento do SOM segue os seguintes passos iterativos:

1. Inicialização: atribuir pesos $`w_i`$ aleatórios para cada nó da grade.
2. Seleção do vetor de entrada: escolher aleatoriamente um $`x \in \mathbb{R}^d`$.
3. Identificação do Best Matching Unit (BMU): encontrar o neurônio cujo vetor de pesos mais se aproxima de $`x`$:

   ```math
   i^* = \arg\min_i \| x - w_i \|
   \qquad\text{(B.1)}
   ```

4. Atualização dos pesos: atualizar os pesos do BMU e de seus vizinhos:

   ```math
   w_i(t+1) = w_i(t) + \eta(t)\, h_{i,i^*}(t)\, \big(x - w_i(t)\big)
   \qquad\text{(B.2)}
   ```

   onde $`\eta(t)`$ é a taxa de aprendizagem e $`h_{i,i^*}(t)`$ é a função vizinhança que decresce com o tempo e a distância topológica entre os nós.

5. Repetição: repetir os passos 2–4 por um número fixo de iterações ou até convergência.

O SOM mapeia dados de alta dimensionalidade em grades de menor dimensão, preservando relações topológicas entre os dados. Sua complexidade é $`O(n \cdot m \cdot d)`$, onde $`n`$ é o número de amostras, $`m`$ é o número de nós na grade e $`d`$ é a dimensionalidade. É frequentemente aplicado em análise exploratória, compressão de dados e reconhecimento de padrões [[76]](../README.md#ref-76), [[77]](../README.md#ref-77).

<a id="sec-c"></a>

## Apêndice C. Algoritmo K-means

O algoritmo K-means é um método de aprendizado não supervisionado utilizado para particionar um conjunto de dados não rotulados em $`k`$ grupos distintos. O objetivo do algoritmo é minimizar a variância intra-cluster, isto é, a soma das distâncias quadráticas entre cada ponto e o centróide do seu grupo.

Seja o conjunto de dados $`\{\mathbf{x}_1, \mathbf{x}_2, \dots, \mathbf{x}_n\} \subset \mathbb{R}^d`$, o problema de otimização do K-means pode ser formulado da seguinte maneira:

```math
\underset{S}{\arg\min} \sum_{i=1}^{k} \sum_{\mathbf{x} \in S_i} \| \mathbf{x} - \boldsymbol{\mu}_i \|^2,
\qquad\text{(C.1)}
```

onde $`S = \{S_1, S_2, \dots, S_k\}`$ representa a partição dos dados e $`\boldsymbol{\mu}_i`$ é o centróide do cluster $`S_i`$, dado por:

```math
\boldsymbol{\mu}_i = \frac{1}{|S_i|} \sum_{\mathbf{x} \in S_i} \mathbf{x}.
\qquad\text{(C.2)}
```

Este critério é conhecido como *Within-Cluster Sum of Squares* (WCSS) e mede a compactação dos clusters formados.

#### Funcionamento do Algoritmo

O algoritmo pode ser descrito pelas seguintes etapas:

1. **Inicialização:** selecionar $`k`$ centróides iniciais (aleatórios ou através de métodos específicos).
2. **Atribuição:** cada ponto $`\mathbf{x}_j`$ é atribuído ao cluster com o centróide mais próximo:

   ```math
   S_i = \{ \mathbf{x}_j : \| \mathbf{x}_j - \boldsymbol{\mu}_i \|^2 \leq \| \mathbf{x}_j - \boldsymbol{\mu}_l \|^2, \forall l \}.
   \qquad\text{(C.3)}
   ```

3. **Atualização:** recalcular os centróides com base na nova partição:

   ```math
   \boldsymbol{\mu}_i = \frac{1}{|S_i|} \sum_{\mathbf{x}_j \in S_i} \mathbf{x}_j.
   \qquad\text{(C.4)}
   ```

4. **Repetição:** repetir as etapas 2 e 3 até convergência (quando os centróides não mudarem significativamente).

O K-means é um algoritmo heurístico com garantias apenas de convergência local [[78]](../README.md#ref-78). A complexidade de cada iteração é $`O(nkd)`$, onde $`n`$ é o número de amostras, $`k`$ o número de *clusters* e $`d`$ a dimensionalidade dos dados [[79]](../README.md#ref-79). O número total de iterações necessárias para a convergência depende da distribuição dos dados e da inicialização e algumas aplicações demonstram a flexibilidade do K-means na exploração de estruturas latentes em dados não rotulados [[79]](../README.md#ref-79), [[77]](../README.md#ref-77).

<a id="sec-d"></a>

## Apêndice D. Método Silhouette

O método *Silhouette Score* [[17]](../README.md#ref-17) é uma técnica utilizada para avaliar a qualidade dos *clusters* gerados por um algoritmo de agrupamento. Ele calcula uma medida para cada ponto de dados que reflete o quão bem ele se encaixa em seu próprio *cluster* em comparação com o próximo *cluster* mais próximo.

O cálculo do *Silhouette Score* para um ponto $`i`$ é feito através de duas etapas:

- Cálculo de $`a(i)`$: A distância média entre o ponto $`i`$ e todos os outros pontos dentro do mesmo *cluster*. Esse valor representa a coesão do ponto dentro de seu próprio *cluster*.
- Cálculo de $`b(i)`$: A menor distância média entre o ponto $`i`$ e todos os pontos de qualquer outro *cluster*. Esse valor reflete a separação do ponto em relação aos outros *clusters*.

O índice de *Silhouette* $`s(i)`$ para o ponto $`i`$ é dado pela seguinte fórmula:

```math
s(i) = \frac{b(i) - a(i)}{\max(a(i), b(i))}
\qquad\text{(D.1)}
```

onde:

- $`s(i)`$ é o *Silhouette Score* do ponto $`i`$.
- $`a(i)`$ é a distância média entre o ponto $`i`$ e todos os outros pontos dentro do mesmo *cluster*.
- $`b(i)`$ é a menor distância média entre o ponto $`i`$ e todos os pontos de qualquer outro *cluster*.

A interpretação do *Silhouette Score* é a seguinte:

- Se $`s(i)`$ for próximo de 1, significa que o ponto está bem posicionado dentro de seu próprio *cluster* e longe dos demais.
- Se $`s(i)`$ for próximo de 0, significa que o ponto está no limite entre dois *clusters* e pode estar mal classificado.
- Se $`s(i)`$ for negativo, significa que o ponto foi classificado no *cluster* errado, estando mais próximo de outros *clusters* do que do seu próprio.

A média do *Silhouette Score* de todos os pontos no conjunto de dados fornece uma visão geral da qualidade do agrupamento. Quanto maior esse valor, melhor é a definição e a separação dos *clusters*.

---

[Artigo](../README.md) · ← [Capítulo 4](4-identificacao-de-eletrons.md)
