# Classificação de flores de Iris das espécies Setosa, Versicolor e Virginica com algoritmos de Machine Learning

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)](https://scikit-learn.org/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · dezembro de 2026

## Resumo

**Objetivo.** Comparar sete algoritmos na identificação de três espécies de Iris a partir de quatro medidas da flor e verificar quanto o resultado depende da separação dos dados. **Método.** Estudo com dados públicos: validação cruzada estratificada de 10 *folds* em 120 flores e 30 flores separadas para a validação. O desempenho foi avaliado por F1-macro, coeficiente de Matthews, AUC-ROC, escore de Brier e matriz de confusão. O procedimento foi repetido com 100 outros sorteios das flores de validação. **Resultados.** Padronização, PCA, seleção de medidas e covariância por espécie não melhoraram o teste, e as medidas originais foram mantidas. O LDA foi escolhido, com F1-macro de 97,46% ± 4,09% no teste e 100,00% ± 0,00% na validação (média ± desvio-padrão entre 10 treinamentos). Nos 100 sorteios, a sua acurácia na validação foi de 97,47% ± 2,64%. **Conclusão.** O acerto total na validação depende da separação sorteada. O LDA lidera o teste em 92 dos 100 sorteios, mas, em uma única separação, a diferença para os outros modelos supervisionados não é significativa.

**Palavras-chave:** classificação; análise discriminante linear; validação cruzada; escore de Brier; Iris.

## 1. Introdução

A identificação de uma espécie a partir de medidas simples é um problema clássico de classificação. No conjunto Iris [[1]](#ref-1), uma das três espécies se separa com facilidade, e as outras duas se sobrepõem. A dificuldade está em poucas flores próximas da fronteira, e a acurácia sozinha não mostra onde nem com que certeza um modelo erra.

São investigadas três questões:

1. **Q1.** Algum algoritmo se distingue dos demais neste conjunto?
2. **Q2.** Em quais flores os erros ocorrem, e quais medidas separam as espécies?
3. **Q3.** Quanto o resultado da validação depende das 30 flores sorteadas para ela?

## 2. Fundamentação teórica

A teoria está em capítulo à parte: **[2. Fundamentação teórica](capitulos/2-fundamentacao.md)**. Ele trata do conjunto de dados, dos sete algoritmos, do preparo das medidas, da validação cruzada e das métricas.

<a id="sec-3"></a>

## 3. Dados

O estudo usa dados públicos e não envolveu coleta. O conjunto Iris reúne 150 flores, 50 de cada espécie (Setosa, Versicolor e Virginica), com quatro medidas em centímetros [[1]](#ref-1). Foi usada a cópia do scikit-learn, que segue o artigo original [[3]](#ref-3).

**Tabela 1.** Medidas por espécie, em centímetros. Média ± desvio-padrão entre as 50 flores.

| Medida | Setosa | Versicolor | Virginica |
|---|---|---|---|
| Comprimento da sépala | 5,01 ± 0,35 | 5,94 ± 0,52 | 6,59 ± 0,64 |
| Largura da sépala | 3,43 ± 0,38 | 2,77 ± 0,31 | 2,97 ± 0,32 |
| Comprimento da pétala | 1,46 ± 0,17 | 4,26 ± 0,47 | 5,55 ± 0,55 |
| Largura da pétala | 0,25 ± 0,11 | 1,33 ± 0,20 | 2,03 ± 0,27 |

**Qualidade dos dados.** Não há valores ausentes, e as classes têm o mesmo tamanho. Duas flores de Virginica têm as quatro medidas idênticas (registros 101 e 142, contados a partir de zero). As duas estão no conjunto de treino/teste, em *folds* diferentes. Sem uma delas, o LDA mantém os 3 erros no teste e os 30 acertos na validação.

## 4. Método

![Figura 1: fluxo da análise](figuras/fig-1-fluxo.png)

**Figura 1.** Fluxo da análise. Em roxo, as etapas feitas só com as flores de treino/teste; em preto, as que usam as flores de validação.

### 4.1 Separação dos dados

O estudo compara algoritmos e escolhe um deles. O teste que faz essa escolha dá uma estimativa otimista do desempenho do escolhido [[11]](#ref-11), e por isso uma parte das flores precisa ficar fora de todo o processo. As 150 flores foram separadas uma única vez, por sorteio estratificado: 120 para treino/teste e 30 para a validação, com a mesma proporção de espécies.

A fração de 20% é uma convenção. Ela deixa 10 flores de cada espécie na validação e 40 para treino/teste. Com tão poucas flores, o resultado pode depender de quais foram sorteadas, e esse efeito é medido na [seção 5.5](#sec-sorteios).

### 4.2 Validação cruzada

Separar mais um conjunto fixo de teste dentro das 120 flores deixaria poucas para treinar e poucas para testar. A validação cruzada contorna o problema, porque usa todas nas duas funções. As 120 flores foram divididas em 10 *folds* estratificados, forma recomendada por Kohavi para a escolha de modelos a partir de experimentos com dados reais [[18]](#ref-18).

Cada algoritmo é treinado 10 vezes, com 108 flores, e testado nas 12 restantes. Ao final, cada flor foi testada exatamente uma vez, por um modelo que não a usou no treino. Os *folds* são os mesmos para todos os algoritmos, de modo que as diferenças entre eles não vêm de flores diferentes.

### 4.3 Estudo das medidas de entrada

Antes de treinar, é preciso saber o que cada medida informa e se convém transformá-la. O estudo usa só as 120 flores de treino/teste, para que a validação não influencie o preparo dos dados.

A separação entre as espécies é medida pela parcela da variância de cada medida que se deve à espécie (η²). A redundância é avaliada pela correlação de Pearson e pelo fator de inflação da variância (VIF). A correlação é calculada de duas formas, entre todas as flores e dentro das espécies, pois a diferença entre as espécies pode mudar o seu sinal.

O LDA supõe que cada medida tem distribuição normal em cada espécie e que a covariância é a mesma nas três. A normalidade é verificada pelo teste de Shapiro-Wilk [[21]](#ref-21), com ajuste de Holm. A igualdade das variâncias é verificada pelo teste de Brown-Forsythe [[22]](#ref-22), que é robusto a desvios da normalidade.

Quatro formas de preparo são então comparadas ao uso direto das medidas. A primeira é a padronização, com média 0 e desvio 1: a variância do comprimento da pétala é 16 vezes a da largura da sépala, o que pesa em algoritmos baseados em distância, como o KNN. Como há medidas muito correlacionadas, a segunda reduz as quatro a dois componentes principais (PCA), após a padronização [[23]](#ref-23). A terceira mantém só as duas medidas da pétala, as de maior η². A última se aplica ao LDA e abandona a suposição de covariância comum, com uma matriz para cada espécie (QDA) [[24]](#ref-24).

Cada forma de preparo é ajustada só com as flores de treino de cada *fold*. Ela é adotada se aumentar a média de F1-macro no teste; sem ganho, são mantidas as medidas originais, que são a opção mais simples.

### 4.4 Algoritmos

Os sete algoritmos representam formas distintas de separar classes. O LDA é o ponto de partida, por ter sido proposto com este conjunto [[1]](#ref-1). A regressão logística também traça fronteiras lineares, mas não supõe distribuição normal [[5]](#ref-5). O Naive Bayes supõe medidas independentes dentro de cada espécie [[4]](#ref-4), o que aqui não ocorre, e mostra o custo dessa simplificação. O SVM [[6]](#ref-6), o KNN [[7]](#ref-7) e a árvore de decisão [[8]](#ref-8) admitem fronteiras não lineares, cada um a seu modo. O K-Means [[9]](#ref-9) agrupa as flores sem usar os rótulos e serve de referência: cada grupo recebe a espécie mais comum entre as suas flores de treino. Ele não concorre à escolha.

**Tabela 2.** Configuração dos algoritmos, com os hiperparâmetros padrão do scikit-learn [[16]](#ref-16).

| Algoritmo | Configuração |
|---|---|
| LDA [[1]](#ref-1) | Covariância comum às classes, sem regularização |
| SVM [[6]](#ref-6) | Núcleo RBF, C = 1, γ = 1/(nº de atributos × variância) |
| KNN [[7]](#ref-7) | k = 5, distância euclidiana |
| Regressão logística [[5]](#ref-5) | Regularização L2, C = 1, até 200 iterações |
| Naive Bayes [[4]](#ref-4) | Gaussiano |
| Árvore de decisão [[8]](#ref-8) | CART, índice de Gini, sem limite de profundidade |
| K-Means [[9]](#ref-9) | k = 3, 10 inicializações |

Os hiperparâmetros não foram ajustados. Ajustá-los com os mesmos *folds* que medem o modelo tornaria a estimativa otimista, e a validação cruzada aninhada, que evita esse problema [[11]](#ref-11), reduziria ainda mais as flores disponíveis em cada ajuste.

### 4.5 Métricas

As espécies têm o mesmo número de flores, e a acurácia não é distorcida por desbalanceamento. Ela não informa, porém, em qual espécie o modelo erra nem com que certeza. A métrica principal é, por isso, o F1-macro, que reúne precisão e revocação e dá o mesmo peso a cada espécie [[12]](#ref-12). Ele é acompanhado do coeficiente de Matthews (MCC), que só é alto quando todas as células da matriz de confusão são boas [[13]](#ref-13), na forma para várias classes [[20]](#ref-20).

Essas medidas avaliam a decisão final. Dois modelos com os mesmos acertos podem, no entanto, atribuir probabilidades muito diferentes às espécies, e é o que acontece com o LDA e o SVM no teste. A AUC-ROC avalia se as probabilidades ordenam bem as flores, sem depender do limite de decisão [[14]](#ref-14). O escore de Brier avalia as próprias probabilidades [[15]](#ref-15). Ele é uma regra de pontuação estritamente própria, isto é, o melhor valor esperado só é obtido quando o modelo informa as probabilidades verdadeiras [[19]](#ref-19).

A entropia cruzada (*log-loss*) tem a mesma propriedade, mas é infinita quando o modelo atribui probabilidade zero à espécie correta. Isso ocorre no teste com a árvore de decisão e com o KNN. O escore de Brier fica entre 0 e 2 e permite comparar os seis modelos que fornecem probabilidades. O K-Means não as fornece e fica sem as duas últimas métricas. As definições estão na [seção 2.5](capitulos/2-fundamentacao.md).

### 4.6 Medida da variação

Interessa saber quanto o modelo muda de um treinamento para outro. O erro informado é, por isso, o desvio-padrão entre os 10 treinamentos, na forma amostral (*n* − 1), já que eles são uma amostra dos treinamentos possíveis.

Esse desvio tem significado diferente em cada conjunto. No teste, cada modelo é medido em 12 flores diferentes, e a variação do modelo se soma à das flores. Na validação, os 10 modelos são medidos nas mesmas 30 flores, e resta só a variação do modelo. Em ambos os casos, os treinamentos compartilham a maior parte das flores e não são independentes [[10]](#ref-10). O desvio descreve a variação observada e não é um intervalo de confiança.

### 4.7 Escolha e modelo final

É escolhido o algoritmo supervisionado de maior média no teste. LDA e SVM empatam em acurácia, F1-macro e MCC. O empate é resolvido a favor do LDA, que não tem hiperparâmetro a ajustar, enquanto o SVM depende de dois (C e γ) que ficaram no valor padrão.

Feita a escolha, não é mais preciso reservar flores para o teste, e o modelo final é treinado com as 120. As 30 de validação continuam de fora, porque sem elas não restaria conjunto independente para avaliá-lo. O modelo final é medido nelas uma única vez. Como há um só treinamento, o resultado é dado em contagem, sem erro.

### 4.8 Comparação entre algoritmos

Para saber se a vantagem do LDA vai além do acaso, ele é comparado a cada modelo supervisionado pela diferença em cada *fold*. O teste *t* comum supõe amostras independentes, o que os treinamentos não são. É usado, então, o teste corrigido para reamostragem [[10]](#ref-10), que aumenta a variância pela razão entre flores de teste e de treino (12/108). Como são cinco comparações, os valores-*p* recebem o ajuste de Holm [[17]](#ref-17), que controla a chance de apontar ao menos uma diferença falsa. O nível de significância é de 5%.

### 4.9 Análises complementares

Com 30 flores na validação, um único erro altera a acurácia em 3,33 pontos percentuais. Para separar o desempenho do acaso do sorteio, as etapas das seções 4.1, 4.2 e 4.7 são repetidas com 100 outros sorteios. Esse número leva o erro-padrão da média do LDA a 0,26 ponto, menos de um décimo do efeito de um erro.

Duas análises completam o estudo. O LDA é treinado com subconjuntos das medidas, para comparar pétala e sépala, e com 12 a 108 flores de cada treino, para verificar se mais flores melhorariam o resultado. Nenhuma delas altera a escolha do modelo.

## 5. Resultados

### 5.1 Medidas de entrada

![Figura 2: distribuição das quatro medidas por espécie](figuras/fig-2-medidas.png)

**Figura 2.** Distribuição das quatro medidas por espécie, nas 120 flores de treino/teste. Cada ponto é uma flor; a caixa vai do primeiro ao terceiro quartil, com a mediana no centro. Nas pétalas, a Setosa não se sobrepõe às outras espécies, e Versicolor e Virginica se sobrepõem em parte. Nas sépalas, as três se sobrepõem.

**Tabela 3.** Separação, redundância e suposições por medida. η²: parcela da variância devida à espécie; DP: desvio-padrão, em centímetros; *p* da normalidade: o menor das três espécies, com ajuste de Holm.

| Medida | η² | VIF | DP Setosa | DP Versicolor | DP Virginica | *p*, variâncias iguais | *p*, normalidade |
|---|---|---|---|---|---|---|---|
| Comprimento da sépala | 63,3% | 7,5 | 0,31 | 0,48 | 0,68 | < 0,001 | 1,000 |
| Largura da sépala | 38,1% | 2,0 | 0,40 | 0,31 | 0,35 | 0,495 | 1,000 |
| Comprimento da pétala | 94,2% | 34,1 | 0,16 | 0,44 | 0,58 | < 0,001 | 0,282 |
| Largura da pétala | 93,2% | 17,2 | 0,12 | 0,19 | 0,27 | < 0,001 | 0,001 |

As medidas da pétala são as que mais separam as espécies, com η² acima de 93%. São também as mais redundantes, com correlação de 0,96 entre si. A largura da sépala é a que menos separa.

![Figura 3: relações entre as medidas](figuras/fig-3-relacoes.png)

**Figura 3.** Correlação entre as medidas (a) em todas as flores e (b) dentro das espécies, e (c) um dos pares em que o sinal muda. A mudança ocorre nos três pares que incluem a largura da sépala. Entre todas as flores, comprimento e largura da sépala têm correlação de −0,11. Dentro das espécies, ela é de +0,50. A correlação geral reflete a diferença entre as espécies, e não a relação entre as medidas em uma flor.

A Tabela 3 mostra também que as suposições do LDA não se cumprem por inteiro. A igualdade de variâncias é rejeitada em três das quatro medidas. A normalidade é rejeitada só na largura da pétala da Setosa. Resta saber se isso prejudica o modelo, o que a comparação com a covariância por espécie responde.

![Figura 4: efeito das técnicas de preparo](figuras/fig-4-tecnicas.png)

**Figura 4.** Mudança no F1-macro do teste com cada técnica, em relação às medidas originais. Ponto: média de 10 *folds*; barra: desvio-padrão. Nenhuma técnica aumenta a média de nenhum algoritmo.

**Tabela 4.** F1-macro com cada técnica de preparo. Média ± desvio-padrão entre 10 treinamentos. Em negrito, o melhor valor de cada algoritmo.

| Algoritmo | Técnica | Treino | Teste | Validação |
|---|---|---|---|---|
| LDA | Nenhuma | 97,50% ± 0,45% | **97,46% ± 4,09%** | **100,00% ± 0,00%** |
| LDA | Padronização | 97,50% ± 0,45% | **97,46% ± 4,09%** | **100,00% ± 0,00%** |
| LDA | PCA, 2 componentes | 93,52% ± 1,31% | 92,21% ± 6,53% | 89,97% ± 0,00% |
| LDA | Só as pétalas | 96,66% ± 0,48% | 96,61% ± 4,37% | 93,33% ± 0,00% |
| LDA | Covariância por espécie (QDA) | **97,59% ± 0,65%** | 96,61% ± 4,37% | **100,00% ± 0,00%** |
| SVM | Nenhuma | **97,78% ± 0,65%** | **97,46% ± 4,09%** | 95,99% ± 1,40% |
| SVM | Padronização | 97,41% ± 0,59% | 96,61% ± 4,37% | **96,99% ± 1,06%** |
| SVM | PCA, 2 componentes | 92,21% ± 0,90% | 89,61% ± 6,94% | 90,65% ± 1,42% |
| SVM | Só as pétalas | 96,57% ± 0,45% | 95,68% ± 6,19% | 95,00% ± 1,75% |
| KNN | Nenhuma | 96,94% ± 0,76% | **96,61% ± 4,37%** | **98,33% ± 1,76%** |
| KNN | Padronização | **97,13% ± 0,81%** | 95,79% ± 5,92% | 94,62% ± 1,75% |
| KNN | PCA, 2 componentes | 93,70% ± 0,85% | 91,39% ± 7,11% | 91,30% ± 1,72% |
| KNN | Só as pétalas | 96,20% ± 0,68% | 95,77% ± 4,46% | 96,66% ± 0,00% |
| Regressão logística | Nenhuma | **97,41% ± 0,39%** | **95,77% ± 4,46%** | **96,99% ± 1,06%** |
| Regressão logística | Padronização | 96,48% ± 0,85% | **95,77% ± 4,46%** | 94,00% ± 1,40% |
| Regressão logística | PCA, 2 componentes | 92,86% ± 0,62% | 91,28% ± 7,26% | 89,97% ± 0,00% |
| Regressão logística | Só as pétalas | 96,67% ± 0,48% | **95,77% ± 4,46%** | 96,66% ± 0,00% |
| Naive Bayes | Nenhuma | **96,02% ± 0,62%** | **95,77% ± 4,46%** | 95,33% ± 1,72% |
| Naive Bayes | Padronização | **96,02% ± 0,62%** | **95,77% ± 4,46%** | 95,33% ± 1,72% |
| Naive Bayes | PCA, 2 componentes | 89,79% ± 0,88% | 88,94% ± 7,03% | 86,88% ± 1,09% |
| Naive Bayes | Só as pétalas | 95,83% ± 0,49% | **95,77% ± 4,46%** | **96,66% ± 0,00%** |
| Árvore de decisão | Nenhuma | **100,00% ± 0,00%** | **94,92% ± 4,37%** | 93,33% ± 2,23% |
| Árvore de decisão | Padronização | **100,00% ± 0,00%** | **94,92% ± 4,37%** | 91,99% ± 2,34% |
| Árvore de decisão | PCA, 2 componentes | **100,00% ± 0,00%** | 89,78% ± 7,84% | 89,66% ± 3,68% |
| Árvore de decisão | Só as pétalas | 99,26% ± 0,39% | 93,99% ± 5,90% | **93,67% ± 1,05%** |

Fonte: [`tecnicas.csv`](dados/tecnicas.csv).

Nenhuma forma de preparo aumenta a média do teste. O PCA reduz a de todos os algoritmos: os componentes seguem a variância total, que não coincide com a separação entre as espécies. A padronização não altera o LDA e reduz pouco a média do SVM e do KNN. A covariância por espécie também não melhora o LDA, apesar da suposição não cumprida. Os algoritmos seguem, portanto, com as quatro medidas originais.

### 5.2 Desempenho dos algoritmos

![Figura 5: F1-macro e escore de Brier por algoritmo](figuras/fig-5-modelos.png)

**Figura 5.** (a) F1-macro e (b) escore de Brier por algoritmo, em treino, teste e validação. Ponto: média de 10 treinamentos; barra: desvio-padrão. No teste, as barras de todos os modelos supervisionados se sobrepõem. A árvore de decisão tem a maior distância entre treino e validação, sinal de sobreajuste.

**Tabela 5.** Desempenho no treino. Média ± desvio-padrão entre 10 treinamentos. Em negrito, o melhor valor de cada coluna.

| Algoritmo | Acurácia | F1-macro | MCC | AUC-ROC | Brier |
|---|---|---|---|---|---|
| LDA | 97,50% ± 0,45% | 97,50% ± 0,45% | 0,963 ± 0,007 | 0,999 ± 0,000 | 0,032 ± 0,007 |
| SVM | 97,78% ± 0,65% | 97,78% ± 0,65% | 0,967 ± 0,010 | 0,998 ± 0,000 | 0,044 ± 0,005 |
| KNN | 96,94% ± 0,76% | 96,94% ± 0,76% | 0,954 ± 0,011 | 0,998 ± 0,001 | 0,045 ± 0,007 |
| Regressão logística | 97,41% ± 0,39% | 97,41% ± 0,39% | 0,961 ± 0,006 | 0,998 ± 0,001 | 0,056 ± 0,003 |
| Naive Bayes | 96,02% ± 0,62% | 96,02% ± 0,62% | 0,940 ± 0,009 | 0,996 ± 0,001 | 0,062 ± 0,008 |
| Árvore de decisão | **100,00% ± 0,00%** | **100,00% ± 0,00%** | **1,000 ± 0,000** | **1,000 ± 0,000** | **0,000 ± 0,000** |
| K-Means | 89,07% ± 0,73% | 88,87% ± 0,75% | 0,847 ± 0,011 | não se aplica | não se aplica |

**Tabela 6.** Desempenho no teste (validação cruzada). Média ± desvio-padrão entre 10 treinamentos. Em negrito, o melhor valor de cada coluna.

| Algoritmo | Acurácia | F1-macro | MCC | AUC-ROC | Brier |
|---|---|---|---|---|---|
| LDA | **97,50% ± 4,03%** | **97,46% ± 4,09%** | **0,965 ± 0,056** | **1,000 ± 0,000** | **0,044 ± 0,060** |
| SVM | **97,50% ± 4,03%** | **97,46% ± 4,09%** | **0,965 ± 0,056** | **1,000 ± 0,000** | 0,056 ± 0,034 |
| KNN | 96,67% ± 4,30% | 96,61% ± 4,37% | 0,954 ± 0,060 | 0,992 ± 0,020 | 0,059 ± 0,055 |
| Regressão logística | 95,83% ± 4,39% | 95,77% ± 4,46% | 0,942 ± 0,061 | **1,000 ± 0,000** | 0,064 ± 0,022 |
| Naive Bayes | 95,83% ± 4,39% | 95,77% ± 4,46% | 0,942 ± 0,061 | **1,000 ± 0,000** | 0,073 ± 0,067 |
| Árvore de decisão | 95,00% ± 4,30% | 94,92% ± 4,37% | 0,931 ± 0,060 | 0,963 ± 0,032 | 0,100 ± 0,086 |
| K-Means | 89,17% ± 5,62% | 88,65% ± 6,75% | 0,852 ± 0,070 | não se aplica | não se aplica |

**Tabela 7.** Desempenho na validação. Média ± desvio-padrão entre 10 treinamentos. Em negrito, o melhor valor de cada coluna.

| Algoritmo | Acurácia | F1-macro | MCC | AUC-ROC | Brier |
|---|---|---|---|---|---|
| LDA | **100,00% ± 0,00%** | **100,00% ± 0,00%** | **1,000 ± 0,000** | **1,000 ± 0,000** | **0,011 ± 0,002** |
| SVM | 96,00% ± 1,41% | 95,99% ± 1,40% | 0,941 ± 0,022 | 0,996 ± 0,002 | 0,061 ± 0,003 |
| KNN | 98,33% ± 1,76% | 98,33% ± 1,76% | 0,976 ± 0,026 | 0,999 ± 0,001 | 0,043 ± 0,007 |
| Regressão logística | 97,00% ± 1,05% | 96,99% ± 1,06% | 0,956 ± 0,015 | 0,999 ± 0,001 | 0,076 ± 0,002 |
| Naive Bayes | 95,33% ± 1,72% | 95,33% ± 1,72% | 0,931 ± 0,027 | 0,990 ± 0,000 | 0,086 ± 0,006 |
| Árvore de decisão | 93,33% ± 2,22% | 93,33% ± 2,23% | 0,901 ± 0,033 | 0,950 ± 0,017 | 0,133 ± 0,044 |
| K-Means | 88,33% ± 1,76% | 88,25% ± 1,81% | 0,828 ± 0,024 | não se aplica | não se aplica |

Fonte das Tabelas 5 a 7: [`medidas.csv`](dados/medidas.csv).

**Tabela 8.** Modelo final de cada algoritmo, treinado nas 120 flores e medido nas 30 de validação. Em negrito, o melhor valor de cada coluna.

| Algoritmo | Acertos | F1-macro | MCC | Brier |
|---|---|---|---|---|
| LDA | **30 de 30** | **100,00%** | **1,000** | **0,010** |
| SVM | 29 de 30 | 96,66% | 0,952 | 0,056 |
| KNN | **30 de 30** | **100,00%** | **1,000** | 0,037 |
| Regressão logística | 29 de 30 | 96,66% | 0,952 | 0,073 |
| Naive Bayes | 29 de 30 | 96,66% | 0,952 | 0,085 |
| Árvore de decisão | 28 de 30 | 93,33% | 0,900 | 0,133 |
| K-Means | 27 de 30 | 89,97% | 0,851 | não se aplica |

Fonte: [`previsoes.csv`](dados/previsoes.csv) e [`medidas.csv`](dados/medidas.csv), linhas de *fold* 0. O modelo escolhido é o LDA; os demais aparecem para referência.

### 5.3 Comparação com o LDA

**Tabela 9.** Diferença entre o LDA e cada modelo no teste. Média ± desvio-padrão entre 10 *folds*, e valor-*p* corrigido.

| Comparação com o LDA | Diferença de F1-macro (p.p.) | *p* | Diferença de Brier | *p* |
|---|---|---|---|---|
| SVM | +0,00 ± 3,99 | 1,00 | −0,012 ± 0,052 | 1,00 |
| KNN | +0,85 ± 6,25 | 1,00 | −0,016 ± 0,076 | 1,00 |
| Regressão logística | +1,69 ± 3,57 | 1,00 | −0,020 ± 0,050 | 1,00 |
| Naive Bayes | +1,69 ± 5,35 | 1,00 | −0,030 ± 0,074 | 1,00 |
| Árvore de decisão | +2,54 ± 4,09 | 1,00 | −0,056 ± 0,070 | 0,58 |

Fonte: [`medidas.csv`](dados/medidas.csv). Diferença positiva de F1-macro e negativa de Brier favorecem o LDA. Nenhuma diferença é significativa.

### 5.4 Localização dos erros

![Figura 6: flores no plano dos discriminantes lineares](figuras/fig-6-discriminantes.png)

**Figura 6.** Flores projetadas nos dois discriminantes lineares do modelo final. A cor de fundo indica a espécie atribuída em cada região. O primeiro discriminante concentra quase toda a separação. Os três erros do teste, circulados em vermelho, estão junto à fronteira entre Versicolor e Virginica.

**Tabela 10.** Matriz de confusão do LDA no teste, com 12 flores por *fold*. Média ± desvio-padrão entre 10 treinamentos; percentual sobre todas as flores do conjunto.

| Espécie real | Previu Setosa | Previu Versicolor | Previu Virginica |
|---|---|---|---|
| **Setosa** | 4,0 ± 0,0 (33,33% ± 0,00%) | 0,0 ± 0,0 (0,00% ± 0,00%) | 0,0 ± 0,0 (0,00% ± 0,00%) |
| **Versicolor** | 0,0 ± 0,0 (0,00% ± 0,00%) | 3,8 ± 0,4 (31,67% ± 3,51%) | 0,2 ± 0,4 (1,67% ± 3,51%) |
| **Virginica** | 0,0 ± 0,0 (0,00% ± 0,00%) | 0,1 ± 0,3 (0,83% ± 2,64%) | 3,9 ± 0,3 (32,50% ± 2,64%) |

**Tabela 11.** Matriz de confusão do LDA na validação, com 30 flores. Média ± desvio-padrão entre 10 treinamentos; percentual sobre todas as flores do conjunto.

| Espécie real | Previu Setosa | Previu Versicolor | Previu Virginica |
|---|---|---|---|
| **Setosa** | 10,0 ± 0,0 (33,33% ± 0,00%) | 0,0 ± 0,0 (0,00% ± 0,00%) | 0,0 ± 0,0 (0,00% ± 0,00%) |
| **Versicolor** | 0,0 ± 0,0 (0,00% ± 0,00%) | 10,0 ± 0,0 (33,33% ± 0,00%) | 0,0 ± 0,0 (0,00% ± 0,00%) |
| **Virginica** | 0,0 ± 0,0 (0,00% ± 0,00%) | 0,0 ± 0,0 (0,00% ± 0,00%) | 10,0 ± 0,0 (33,33% ± 0,00%) |

**Tabela 12.** Precisão, revocação e F1 do LDA por espécie. Média ± desvio-padrão entre 10 treinamentos.

| Espécie | Conjunto | Precisão | Revocação | F1 |
|---|---|---|---|---|
| Setosa | Treino | 100,00% ± 0,00% | 100,00% ± 0,00% | 100,00% ± 0,00% |
| Setosa | Teste | 100,00% ± 0,00% | 100,00% ± 0,00% | 100,00% ± 0,00% |
| Setosa | Validação | 100,00% ± 0,00% | 100,00% ± 0,00% | 100,00% ± 0,00% |
| Versicolor | Treino | 97,44% ± 0,90% | 95,00% ± 1,17% | 96,20% ± 0,69% |
| Versicolor | Teste | 98,00% ± 6,32% | 95,00% ± 10,54% | 96,03% ± 6,45% |
| Versicolor | Validação | 100,00% ± 0,00% | 100,00% ± 0,00% | 100,00% ± 0,00% |
| Virginica | Treino | 95,13% ± 1,10% | 97,50% ± 0,88% | 96,30% ± 0,66% |
| Virginica | Teste | 96,00% ± 8,43% | 97,50% ± 7,91% | 96,35% ± 5,94% |
| Virginica | Validação | 100,00% ± 0,00% | 100,00% ± 0,00% | 100,00% ± 0,00% |

Fonte das Tabelas 10 a 12: [`previsoes.csv`](dados/previsoes.csv). Somados os 10 *folds*, são 3 erros em 120 flores: duas Versicolor classificadas como Virginica e uma Virginica classificada como Versicolor.

<a id="sec-sorteios"></a>

### 5.5 Sensibilidade à separação dos dados

![Figura 7: acertos na validação em 100 sorteios](figuras/fig-7-sorteios.png)

**Figura 7.** Acertos do modelo final nas 30 flores de validação, em 100 outros sorteios dessas flores. Cada célula é o número de sorteios. O LDA acerta as 30 em 44 sorteios e erra ao menos uma nos outros 56.

**Tabela 13.** Acurácia em 100 sorteios. Média ± desvio-padrão entre sorteios. No teste, cada sorteio entra com a média dos seus 10 *folds*. Em negrito, o melhor valor de cada coluna.

| Algoritmo | Teste | Validação, modelo final | Maior média no teste (com empates) |
|---|---|---|---|
| LDA | **97,92% ± 0,76%** | **97,47% ± 2,64%** | **92 de 100** |
| SVM | 96,40% ± 1,20% | 96,50% ± 3,23% | 14 de 100 |
| KNN | 96,31% ± 1,36% | 96,33% ± 2,98% | 12 de 100 |
| Regressão logística | 96,47% ± 1,04% | 96,50% ± 2,82% | 10 de 100 |
| Naive Bayes | 95,35% ± 0,99% | 95,27% ± 3,49% | 2 de 100 |
| Árvore de decisão | 94,33% ± 1,61% | 94,40% ± 3,38% | 2 de 100 |

Fonte: [`sorteios.csv`](dados/sorteios.csv).

### 5.6 Contribuição das medidas

![Figura 8: F1-macro do LDA por conjunto de medidas](figuras/fig-8-conjuntos-de-medidas.png)

**Figura 8.** F1-macro do LDA com subconjuntos das medidas. Ponto: média de 10 treinamentos; barra: desvio-padrão. A largura da pétala, sozinha, tem no teste o mesmo resultado das duas medidas da pétala juntas.

**Tabela 14.** F1-macro do LDA por conjunto de medidas. Média ± desvio-padrão entre 10 treinamentos. Em negrito, o melhor valor de cada coluna.

| Medidas usadas | Treino | Teste | Validação |
|---|---|---|---|
| Os quatro | **97,50% ± 0,45%** | **97,46% ± 4,09%** | **100,00% ± 0,00%** |
| Pétala: comprimento e largura | 96,66% ± 0,48% | 96,61% ± 4,37% | 93,33% ± 0,00% |
| Sépala: comprimento e largura | 82,77% ± 1,67% | 80,26% ± 6,53% | 74,48% ± 1,83% |
| Comprimento da pétala | 95,92% ± 0,48% | 94,92% ± 4,37% | 90,98% ± 1,62% |
| Largura da pétala | 96,66% ± 0,48% | 96,61% ± 4,37% | 93,33% ± 0,00% |
| Comprimento da sépala | 78,82% ± 1,20% | 77,98% ± 9,74% | 54,88% ± 1,35% |
| Largura da sépala | 52,25% ± 1,55% | 52,21% ± 8,83% | 63,24% ± 1,14% |

Fonte: [`atributos.csv`](dados/atributos.csv).

### 5.7 Quantidade de flores no treino

![Figura 9: curva de aprendizado do LDA](figuras/fig-9-curva-de-aprendizado.png)

**Figura 9.** F1-macro do LDA conforme o número de flores no treino. Linha: média de 10 treinamentos; faixa: desvio-padrão. No teste, a média com 36 flores, 97,46% ± 4,09%, é igual à obtida com 108. Dados: [`curva.csv`](dados/curva.csv).

## 6. Discussão

A primeira questão era se algum algoritmo se distingue dos demais. Em uma única separação, a resposta é não: nenhuma diferença entre o LDA e os outros modelos supervisionados é significativa (Tabela 9). O teste tem, porém, pouco poder, porque com 12 flores por *fold* um só erro altera a acurácia em 8,33 pontos percentuais. A repetição com outros sorteios acrescenta informação: o LDA tem a maior média no teste em 92 dos 100, com ou sem empate, o que indica uma vantagem pequena e consistente. Os sorteios reutilizam as mesmas 150 flores, e essa contagem não equivale a um teste de significância.

A segunda questão tratava da origem dos erros. A Setosa é identificada sem erro nos três conjuntos, e os erros do LDA ocorrem só entre Versicolor e Virginica, junto à fronteira. O estudo das medidas já indicava esse resultado, pois só essas duas espécies se sobrepõem nas pétalas. As medidas da pétala bastam para 96,61% ± 4,37% de F1-macro no teste, contra 80,26% ± 6,53% com as da sépala. A AUC-ROC de 1,000 ± 0,000 convive com 3 erros porque avalia a ordenação das flores dentro de cada *fold*, e não o limite de decisão.

A terceira questão era quanto a validação depende das flores sorteadas. O modelo final acerta as 30, mas isso acontece em 44 de 100 sorteios. O desvio de 0,00% entre os 10 treinamentos mostra que o modelo é estável nessas 30 flores, e não que ele acerte qualquer flor. A média de 97,47% ± 2,64% nos 100 sorteios descreve melhor o desempenho esperado.

## 7. Limitações

As 30 flores de validação não participam do treino nem da escolha, mas vêm do mesmo conjunto, e não houve validação com flores de outra coleta. Elas também não eram inéditas: uma versão anterior deste estudo já mostrava o acerto dos algoritmos nessas flores, embora a regra de escolha use só o teste.

As métricas além da acurácia, o estudo das medidas de entrada, as formas de preparo e os sorteios foram definidos depois de conhecido o primeiro resultado. Os hiperparâmetros ficaram nos valores padrão, e com ajuste a ordem entre os algoritmos poderia mudar.

Por fim, são 150 flores de três espécies. As conclusões não se estendem a outras espécies nem a conjuntos com medidas ausentes ou classes desiguais.

## 8. Conclusão

O LDA identifica as três espécies com F1-macro de 97,46% ± 4,09% no teste, e os seus erros se restringem à fronteira entre Versicolor e Virginica. As medidas da pétala respondem pela maior parte da separação. O acerto total na validação não deve ser lido como desempenho esperado: com outros sorteios, a acurácia é de 97,47% ± 2,64%. O conjunto permite apontar uma vantagem pequena do LDA, mas não demonstrar diferença significativa em uma única separação.

## Disponibilidade dos dados e do código

As previsões e medidas de cada treinamento estão em [`dados/`](dados/), e as figuras são geradas por [`figuras.py`](figuras.py). O conjunto Iris é público [[3]](#ref-3). O *notebook* com a análise completa e o código de treinamento estão em repositório privado.

## Referências

1. <a id="ref-1"></a>Fisher, R. A. (1936). *The use of multiple measurements in taxonomic problems*. Annals of Eugenics, 7(2), 179–188. [doi:10.1111/j.1469-1809.1936.tb02137.x](https://doi.org/10.1111/j.1469-1809.1936.tb02137.x)
2. <a id="ref-2"></a>Bezdek, J. C. et al. (1999). *Will the real iris data please stand up?* IEEE Transactions on Fuzzy Systems, 7(3), 368–369. [doi:10.1109/91.771092](https://doi.org/10.1109/91.771092)
3. <a id="ref-3"></a>scikit-learn. *Iris plants dataset*. [scikit-learn.org](https://scikit-learn.org/stable/datasets/toy_dataset.html#iris-plants-dataset)
4. <a id="ref-4"></a>scikit-learn. *Naive Bayes*. [scikit-learn.org](https://scikit-learn.org/stable/modules/naive_bayes.html)
5. <a id="ref-5"></a>Cox, D. R. (1958). *The regression analysis of binary sequences*. Journal of the Royal Statistical Society, Series B, 20(2), 215–232. [doi:10.1111/j.2517-6161.1958.tb00292.x](https://doi.org/10.1111/j.2517-6161.1958.tb00292.x)
6. <a id="ref-6"></a>Cortes, C.; Vapnik, V. (1995). *Support-vector networks*. Machine Learning, 20(3), 273–297. [doi:10.1007/BF00994018](https://doi.org/10.1007/BF00994018)
7. <a id="ref-7"></a>Cover, T.; Hart, P. (1967). *Nearest neighbor pattern classification*. IEEE Transactions on Information Theory, 13(1), 21–27. [doi:10.1109/TIT.1967.1053964](https://doi.org/10.1109/TIT.1967.1053964)
8. <a id="ref-8"></a>Breiman, L. et al. (2017). *Classification and Regression Trees*. Routledge. [doi:10.1201/9781315139470](https://doi.org/10.1201/9781315139470)
9. <a id="ref-9"></a>Lloyd, S. (1982). *Least squares quantization in PCM*. IEEE Transactions on Information Theory, 28(2), 129–137. [doi:10.1109/TIT.1982.1056489](https://doi.org/10.1109/TIT.1982.1056489)
10. <a id="ref-10"></a>Nadeau, C.; Bengio, Y. (2003). *Inference for the generalization error*. Machine Learning, 52(3), 239–281. [doi:10.1023/A:1024068626366](https://doi.org/10.1023/A:1024068626366)
11. <a id="ref-11"></a>Varma, S.; Simon, R. (2006). *Bias in error estimation when using cross-validation for model selection*. BMC Bioinformatics, 7, 91. [doi:10.1186/1471-2105-7-91](https://doi.org/10.1186/1471-2105-7-91)
12. <a id="ref-12"></a>Sokolova, M.; Lapalme, G. (2009). *A systematic analysis of performance measures for classification tasks*. Information Processing & Management, 45(4), 427–437. [doi:10.1016/j.ipm.2009.03.002](https://doi.org/10.1016/j.ipm.2009.03.002)
13. <a id="ref-13"></a>Chicco, D.; Jurman, G. (2020). *The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation*. BMC Genomics, 21, 6. [doi:10.1186/s12864-019-6413-7](https://doi.org/10.1186/s12864-019-6413-7)
14. <a id="ref-14"></a>Fawcett, T. (2006). *An introduction to ROC analysis*. Pattern Recognition Letters, 27(8), 861–874. [doi:10.1016/j.patrec.2005.10.010](https://doi.org/10.1016/j.patrec.2005.10.010)
15. <a id="ref-15"></a>Brier, G. W. (1950). *Verification of forecasts expressed in terms of probability*. Monthly Weather Review, 78(1), 1–3. [doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2](https://doi.org/10.1175/1520-0493%281950%29078%3C0001:VOFEIT%3E2.0.CO;2)
16. <a id="ref-16"></a>Pedregosa, F. et al. (2011). *Scikit-learn: machine learning in Python*. Journal of Machine Learning Research, 12, 2825–2830. [jmlr.org](https://jmlr.org/papers/v12/pedregosa11a.html)
17. <a id="ref-17"></a>Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org](https://www.jstor.org/stable/4615733)
18. <a id="ref-18"></a>Kohavi, R. (1995). *A study of cross-validation and bootstrap for accuracy estimation and model selection*. IJCAI-95, 1137–1144. [ijcai.org](https://www.ijcai.org/proceedings/1995/147)
19. <a id="ref-19"></a>Gneiting, T.; Raftery, A. E. (2007). *Strictly proper scoring rules, prediction, and estimation*. Journal of the American Statistical Association, 102(477), 359–378. [doi:10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437)
20. <a id="ref-20"></a>Gorodkin, J. (2004). *Comparing two K-category assignments by a K-category correlation coefficient*. Computational Biology and Chemistry, 28(5–6), 367–374. [doi:10.1016/j.compbiolchem.2004.09.006](https://doi.org/10.1016/j.compbiolchem.2004.09.006)
21. <a id="ref-21"></a>Shapiro, S. S.; Wilk, M. B. (1965). *An analysis of variance test for normality (complete samples)*. Biometrika, 52(3–4), 591–611. [doi:10.1093/biomet/52.3-4.591](https://doi.org/10.1093/biomet/52.3-4.591)
22. <a id="ref-22"></a>Brown, M. B.; Forsythe, A. B. (1974). *Robust tests for the equality of variances*. Journal of the American Statistical Association, 69(346), 364–367. [doi:10.1080/01621459.1974.10482955](https://doi.org/10.1080/01621459.1974.10482955)
23. <a id="ref-23"></a>Jolliffe, I. T.; Cadima, J. (2016). *Principal component analysis: a review and recent developments*. Philosophical Transactions of the Royal Society A, 374(2065), 20150202. [doi:10.1098/rsta.2015.0202](https://doi.org/10.1098/rsta.2015.0202)
24. <a id="ref-24"></a>scikit-learn. *Linear and quadratic discriminant analysis*. [scikit-learn.org](https://scikit-learn.org/stable/modules/lda_qda.html)

---

> O código-fonte está em repositório privado. Para uma demonstração, entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandomarciano/).
