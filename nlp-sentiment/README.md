# Análise de sentimento em notícias financeiras: contagem de termos e redes de linguagem pré-treinadas

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)](https://scikit-learn.org/)
[![Transformers](https://img.shields.io/badge/HuggingFace-Transformers-yellow)](https://huggingface.co/docs/transformers)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · dezembro de 2026

## Resumo

**Objetivo.** Medir quanto redes de linguagem pré-treinadas acrescentam à contagem de termos na classificação de notícias financeiras em negativas, neutras ou positivas. **Método.** Estudo com 3.453 frases do Financial PhraseBank. Sete modelos foram treinados em validação cruzada estratificada de 5 *folds* com 2.762 frases. As outras 691 formam a validação, e 11.931 textos do Twitter, a validação externa. O preparo do texto foi escolhido no teste, modelo a modelo. **Resultados.** Na validação, a acurácia foi de 93,52% ± 0,31% com o FinBERT, 93,43% ± 0,35% com o BERT e 85,96% ± 0,79% com o SVM sobre TF-IDF (média ± desvio-padrão entre 5 treinamentos). O preparo clássico, que apaga palavras como *up* e *down*, reduzia a acurácia do SVM no teste de 86,06% ± 1,52% para 82,22% ± 1,09%. Nos textos do Twitter, os três caíram para 75,20% ± 0,52%, 71,02% ± 0,46% e 65,68% ± 0,75%. **Conclusão.** As redes pré-treinadas superam a contagem de termos nas duas bases. O pré-treinamento em textos financeiros só fez diferença nos textos de outra fonte.

**Palavras-chave:** análise de sentimento; notícias financeiras; BERT; FinBERT; TF-IDF; preparo de texto.

## 1. Introdução

Notícias sobre empresas são publicadas em volume maior do que uma pessoa consegue ler. Classificá-las como negativas, neutras ou positivas para quem investe permite resumir esse volume em um indicador.

A tarefa tem particularidades. O vocabulário financeiro dá sentido próprio a palavras comuns [[3]](#ref-3), e o efeito de uma notícia costuma depender da combinação de termos: "o lucro subiu" e "o prejuízo subiu" têm o mesmo verbo e sentidos opostos [[1]](#ref-1). Redes de linguagem pré-treinadas, como o BERT [[8]](#ref-8), leem a frase inteira e tendem a resolver esses casos. Elas também custam mais: exigem GPU para o ajuste e têm mais de cem milhões de pesos.

São investigadas três questões:

1. **Q1.** Quanto as redes pré-treinadas acertam a mais que modelos baseados em contagem de termos?
2. **Q2.** O pré-treinamento em textos financeiros acrescenta algo ao BERT?
3. **Q3.** O resultado se mantém em textos de outra fonte?

## 2. Fundamentação teórica

A teoria está em capítulo à parte: **[2. Fundamentação teórica](capitulos/2-fundamentacao.md)**. Ele trata do sentimento em finanças, do TF-IDF, dos vetores de palavras, das redes pré-treinadas, do preparo do texto, das métricas e da comparação entre modelos.

<a id="sec-3"></a>

## 3. Dados

O estudo usa duas bases públicas, em inglês, e não envolveu coleta. O texto das frases não é republicado aqui; os arquivos de [`dados/`](dados/) trazem só medidas e previsões.

**Tabela 1.** Bases de dados.

| Característica | Financial PhraseBank [[1]](#ref-1) | Twitter Financial News Sentiment [[2]](#ref-2) |
|---|---|---|
| Uso no estudo | Treino, teste e validação | Validação externa |
| Origem | Notícias sobre empresas da bolsa de Helsinque | Publicações sobre finanças no Twitter |
| Textos | 3.453 | 11.931 |
| Negativos | 420 (12,2%) | 1.789 (15,0%) |
| Neutros | 2.146 (62,1%) | 7.744 (64,9%) |
| Positivos | 887 (25,7%) | 2.398 (20,1%) |
| Palavras por texto, mediana | 21 | 12 |
| Textos com endereço de internet | 0,0% | 47,0% |

**Rótulos.** No PhraseBank, cada frase foi lida por várias pessoas com conhecimento de finanças, que indicaram o efeito provável no preço da ação [[1]](#ref-1). O estudo usa a versão em que ao menos 75% delas concordam. Na base do Twitter, os rótulos *bearish*, *bullish* e *neutral* foram tratados como negativo, positivo e neutro.

**Desequilíbrio.** Quase dois terços dos textos são neutros nas duas bases. Um modelo que responde sempre "neutro" acerta 62,08% ± 0,00% da validação, e esse valor é a referência mínima.

## 4. Método

![Figura 1: fluxo da análise](figuras/fig-1-fluxo.png)

**Figura 1.** Fluxo da análise. Em roxo, as etapas feitas só com as frases de treino/teste; em preto, as que usam os dados de validação.

### 4.1 Separação dos dados

As 3.453 frases são divididas uma vez, com a mesma proporção de classes: 2.762 (80%) para treino e teste e 691 (20%) para a validação. A validação não participa do treino nem de nenhuma escolha, porque o teste que escolhe um modelo dá uma estimativa otimista do desempenho do escolhido [[21]](#ref-21).

As 2.762 frases passam por validação cruzada estratificada de 5 *folds*. Em cada rodada, o modelo é treinado em 4 *folds* (cerca de 2.210 frases) e testado no restante (cerca de 552). Os *folds* são os mesmos para todos os modelos. Foram adotados 5, e não os 10 usuais [[22]](#ref-22), porque cada um exige ajustar duas redes em GPU, e porque o teste precisa conter um número razoável de frases negativas: são 67 por *fold*.

Os cinco modelos resultantes são medidos também na validação e, sem novo ajuste, na validação externa.

### 4.2 Estudo das frases de entrada

Antes dos treinamentos, são examinados o tamanho dos textos, a presença de números e as palavras que indicam direção, como *rose*, *up*, *fell* e *down*. O tamanho define quantos termos as redes precisam ler. As palavras de direção mostram quanto do problema se resolve com vocabulário.

Os termos mais ligados a cada classe são identificados pela razão de chances com frequência de base [[15]](#ref-15), que evita destacar palavras raras. Tudo o que depende do rótulo é calculado só com as frases de treino/teste.

### 4.3 Preparo do texto

O preparo clássico retira números e pontuação, elimina as palavras comuns da lista em inglês da biblioteca NLTK, com exceção das negações, e reduz cada palavra à forma de dicionário. Ele diminui o vocabulário, mas pode descartar informação [[13]](#ref-13). O seu efeito é medido de duas formas. No SVM, cada etapa é retirada por vez. Nos cinco modelos que não são redes pré-treinadas, comparam-se quatro combinações: com e sem o preparo, com e sem pesos de classe [[14]](#ref-14).

Cada modelo fica com a combinação de maior acurácia média no teste. O BERT e o FinBERT recebem sempre o texto original, como no seu pré-treinamento.

### 4.4 Modelos

Os modelos vão da contagem de termos à rede pré-treinada na área, de modo que cada passo isole um ganho: vetores de palavras, contexto da frase e textos financeiros.

**Tabela 2.** Representações do texto e configuração dos modelos. Os parâmetros não citados ficam no padrão da biblioteca [[23]](#ref-23).

| Representação | Modelos | Configuração |
|---|---|---|
| TF-IDF [[4]](#ref-4) | SVM linear [[5]](#ref-5), regressão logística, Naive Bayes | Até 10.000 termos de 1 e 2 palavras, com contagem em escala logarítmica |
| Word2Vec [[6]](#ref-6) | Random Forest [[24]](#ref-24), XGBoost [[25]](#ref-25) | Vetores de 100 valores, aprendidos nas frases de treino em 30 passagens, e média por frase; 200 árvores |
| BERT [[8]](#ref-8) | [`bert-base-uncased`](https://huggingface.co/google-bert/bert-base-uncased) | Ajuste de todas as camadas, com saída de 3 classes |
| FinBERT [[9]](#ref-9) | [`yiyanghkust/finbert-pretrain`](https://huggingface.co/yiyanghkust/finbert-pretrain) | O mesmo ajuste do BERT |

As duas redes têm a mesma arquitetura e o mesmo ajuste: 3 passagens pelos dados, lotes de 32 frases, até 128 unidades de texto (*tokens*), *dropout* de 0,3 antes da saída e otimizador AdamW [[26]](#ref-26), com taxa de aprendizado 2·10⁻⁵ e aquecimento nos primeiros 10% dos passos. Os valores estão nas faixas indicadas pelos autores do BERT para esse tipo de ajuste [[8]](#ref-8) e não foram otimizados. Apenas 1 das 3.453 frases passa de 128 *tokens*. O ajuste foi feito em uma GPU Tesla T4, no Kaggle.

O FinBERT da Prosus [[27]](#ref-27), o mais usado com esse nome, ficou de fora. Ele foi ajustado no próprio Financial PhraseBank e já viu as respostas.

### 4.5 Modelo final

O modelo final é o de maior acurácia média no teste. Ele é treinado de novo com as 2.762 frases e medido na validação. O mesmo é feito com os demais, para comparação. Os modelos com sorteio no treinamento repetem o processo com 3 sementes [[12]](#ref-12).

### 4.6 Métricas e comparação

A acurácia é a métrica de escolha. O F1-macro [[16]](#ref-16) acompanha as comparações entre modelos, porque dá o mesmo peso às três classes e revela o modelo que acerta só os textos neutros.

O erro publicado é o desvio-padrão amostral entre os 5 treinamentos da validação cruzada e, no modelo final, entre as 3 sementes. Ele mede quanto o resultado varia de um treinamento para outro.

As diferenças no teste são calculadas *fold* a *fold* e avaliadas pelo teste *t* corrigido para reamostragem [[18]](#ref-18), com ajuste de Holm para as seis comparações [[19]](#ref-19). Os modelos finais são comparados nas mesmas 691 frases pelo teste de McNemar [[20]](#ref-20), e o valor *p* informado é o maior entre as sementes. O nível de significância é 0,05.

## 5. Resultados

### 5.1 As frases de entrada

![Figura 2: características dos textos](figuras/fig-2-dados.png)

**Figura 2.** (a) Proporção de cada classe nas duas bases. (b) Palavras por texto. (c) Frases de treino/teste com palavras de alta (como *rose* e *up*) e de queda (como *fell* e *down*).

As duas bases têm proporções de classe parecidas, mas textos diferentes: os do Twitter têm pouco mais da metade do tamanho, e quase metade deles traz um endereço de internet. A proporção de classes não explicará, portanto, uma eventual queda de desempenho entre as bases.

As palavras de direção separam bem as frases neutras, das quais 94,9% não têm nenhuma. Entre as negativas, 70,5% têm uma palavra de queda. Já 45,3% das positivas não têm palavra alguma dessas listas: tratam de contratos, aquisições ou planos, e exigem mais do que vocabulário de direção. Os números aparecem em 83,9% das negativas, 48,8% das neutras e 66,0% das positivas.

![Figura 3: termos que mais distinguem cada classe](figuras/fig-3-termos.png)

**Figura 3.** Os dez termos mais associados a cada classe, em relação às outras duas, nas frases de treino/teste. *Mn* e *eur* são milhões e euros.

Os termos confirmam essa leitura. *Down* é o mais ligado à classe negativa, e *rose*, à positiva. Os termos neutros são de descrição: *is*, *will be*, *the*. Várias dessas palavras fazem parte da lista de palavras comuns que o preparo clássico elimina.

<a id="sec-preparo"></a>

### 5.2 O preparo do texto

**Tabela 3.** SVM com TF-IDF sem cada etapa do preparo, no teste. Em negrito, o melhor valor de cada coluna.

| Texto | Acurácia | F1-macro |
|---|---|---|
| Preparo completo | 82,22% ± 1,09% | 0,746 ± 0,012 |
| Sem lematização | 82,22% ± 0,86% | 0,745 ± 0,017 |
| Com os números | 82,11% ± 1,46% | 0,747 ± 0,024 |
| Com as palavras comuns | 85,95% ± 1,62% | **0,805 ± 0,033** |
| Texto original | **86,06% ± 1,52%** | **0,805 ± 0,031** |

A perda vem de uma única etapa. Retirar a lematização ou manter os números não altera o resultado, e manter as palavras comuns recupera quase todo o desempenho do texto original. A lista da NLTK contém *up*, *down*, *from*, *to*, *above* e *below*. Sem elas, *profit went up from* (o lucro subiu de) e *profit went down from* (o lucro caiu de) ficam iguais. Resultado semelhante foi observado em bases do Twitter [[13]](#ref-13).

**Tabela 4.** Acurácia no teste com cada forma de preparo. Em negrito, o melhor valor de cada linha, que define a forma adotada em cada modelo.

| Modelo | Preparo | Preparo e pesos de classe | Texto original | Original e pesos de classe |
|---|---|---|---|---|
| TF-IDF + SVM | 82,22% ± 1,09% | 81,17% ± 1,72% | **86,06% ± 1,52%** | 85,73% ± 0,89% |
| TF-IDF + regressão logística | 77,91% ± 0,85% | 80,20% ± 1,42% | 80,74% ± 1,65% | **83,63% ± 1,90%** |
| TF-IDF + Naive Bayes | 73,61% ± 1,42% | 72,67% ± 2,27% | 74,29% ± 1,24% | **75,96% ± 2,41%** |
| Word2Vec + Random Forest | 71,25% ± 2,79% | 71,54% ± 1,75% | **73,57% ± 1,97%** | 73,35% ± 1,95% |
| Word2Vec + XGBoost | 71,22% ± 1,97% | 70,13% ± 2,10% | **74,30% ± 1,99%** | 72,92% ± 1,69% |

![Figura 4: preparo do texto e quantidade de frases](figuras/fig-4-tecnicas.png)

**Figura 4.** (a) Os mesmos valores da Tabela 4. (b) SVM treinado com partes crescentes das frases de treino.

O texto original supera o preparado nos cinco modelos. Os pesos de classe só elevam a acurácia da regressão logística e do Naive Bayes, que sem eles favorecem a classe neutra. Uma versão anterior deste estudo aplicava o preparo a todos os modelos e atribuía ao SVM 82,22% ± 1,09% no teste. O valor subestimava a contagem de termos e aumentava a vantagem das redes.

O tamanho dos termos pesa menos. Com 1 palavra, a acurácia do SVM é de 86,02% ± 1,86%; com 1 e 2, de 86,06% ± 1,52%; e com 1 a 3, de 85,37% ± 1,73%. Foram mantidas 1 e 2 palavras.

A curva da Figura 4 sobe cada vez menos: das últimas 20% de frases vem um ganho de 85,52% ± 1,48% para 86,06% ± 1,52% de acurácia. Mais frases do mesmo tipo dariam pouco ganho ao SVM.

### 5.3 Desempenho dos modelos

**Tabela 5.** Acurácia nos quatro conjuntos (média ± desvio-padrão entre 5 treinamentos). Em negrito, o melhor valor de cada coluna.

| Modelo | Treino | Teste | Validação | Validação externa |
|---|---|---|---|---|
| FinBERT | 98,01% ± 0,20% | **92,94% ± 0,88%** | **93,52% ± 0,31%** | **75,20% ± 0,52%** |
| BERT | 97,91% ± 0,26% | 92,69% ± 1,01% | 93,43% ± 0,35% | 71,02% ± 0,46% |
| TF-IDF + SVM | 99,97% ± 0,02% | 86,06% ± 1,52% | 85,96% ± 0,79% | 65,68% ± 0,75% |
| TF-IDF + regressão logística | 97,58% ± 0,25% | 83,63% ± 1,90% | 84,20% ± 0,57% | 64,59% ± 0,76% |
| TF-IDF + Naive Bayes | 90,01% ± 0,49% | 75,96% ± 2,41% | 78,35% ± 1,03% | 56,63% ± 1,65% |
| Word2Vec + Random Forest | **100,00% ± 0,00%** | 73,57% ± 1,97% | 75,37% ± 0,90% | 62,93% ± 0,68% |
| Word2Vec + XGBoost | **100,00% ± 0,00%** | 74,30% ± 1,99% | 75,31% ± 0,92% | 61,83% ± 0,51% |
| *Responder sempre "neutro"* | 62,17% ± 0,01% | 62,17% ± 0,04% | 62,08% ± 0,00% | 64,91% ± 0,00% |

**Tabela 6.** F1-macro nos quatro conjuntos.

| Modelo | Treino | Teste | Validação | Validação externa |
|---|---|---|---|---|
| FinBERT | 0,968 ± 0,003 | 0,906 ± 0,012 | 0,920 ± 0,004 | **0,655 ± 0,008** |
| BERT | 0,973 ± 0,005 | **0,908 ± 0,015** | **0,921 ± 0,004** | 0,627 ± 0,003 |
| TF-IDF + SVM | 0,999 ± 0,0005 | 0,805 ± 0,031 | 0,799 ± 0,010 | 0,428 ± 0,006 |
| TF-IDF + regressão logística | 0,970 ± 0,003 | 0,784 ± 0,034 | 0,789 ± 0,008 | 0,437 ± 0,005 |
| TF-IDF + Naive Bayes | 0,866 ± 0,006 | 0,699 ± 0,034 | 0,724 ± 0,012 | 0,466 ± 0,007 |
| Word2Vec + Random Forest | **1,000 ± 0,000** | 0,563 ± 0,039 | 0,591 ± 0,016 | 0,330 ± 0,006 |
| Word2Vec + XGBoost | **1,000 ± 0,000** | 0,588 ± 0,039 | 0,604 ± 0,017 | 0,340 ± 0,005 |
| *Responder sempre "neutro"* | 0,256 ± 0,00002 | 0,256 ± 0,0001 | 0,255 ± 0,000 | 0,262 ± 0,000 |

![Figura 5: desempenho nos quatro conjuntos](figuras/fig-5-desempenho.png)

**Figura 5.** Acurácia e F1-macro nos quatro conjuntos. Os pontos claros são os 5 treinamentos.

Teste e validação dão valores próximos em todos os modelos, sinal de que as escolhas feitas no teste não o tornaram otimista. A distância entre treino e teste é outra. O SVM e os modelos com Word2Vec acertam quase todo o treino e bem menos fora dele. Nas redes, a diferença é de cerca de cinco pontos.

Os vetores de palavras ficam abaixo da contagem de termos. Eles foram aprendidos com pouco mais de duas mil frases, e a média por frase mistura as poucas palavras decisivas com as demais.

**Tabela 7.** Diferenças entre os modelos, *fold* a *fold*, com o valor *p* do teste *t* corrigido e ajustado por Holm.

| Comparação | Medida | Teste | Validação | Validação externa | *p* (teste) |
|---|---|---|---|---|---|
| BERT − TF-IDF + SVM | Acurácia | +6,63 ± 1,61 p.p. | +7,47 ± 0,82 p.p. | +5,34 ± 0,37 p.p. | 0,014 |
| BERT − TF-IDF + SVM | F1-macro | +0,103 ± 0,032 | +0,122 ± 0,011 | +0,199 ± 0,007 | 0,026 |
| FinBERT − TF-IDF + SVM | Acurácia | +6,88 ± 1,25 p.p. | +7,55 ± 0,78 p.p. | +9,52 ± 0,37 p.p. | 0,007 |
| FinBERT − TF-IDF + SVM | F1-macro | +0,101 ± 0,023 | +0,122 ± 0,010 | +0,226 ± 0,013 | 0,014 |
| FinBERT − BERT | Acurácia | +0,25 ± 0,61 p.p. | +0,09 ± 0,33 p.p. | +4,18 ± 0,22 p.p. | 1,000 |
| FinBERT − BERT | F1-macro | −0,002 ± 0,012 | −0,001 ± 0,003 | +0,027 ± 0,007 | 1,000 |

**Q1.** As duas redes superam o SVM no teste, com diferença significativa nas duas medidas. A vantagem se repete na validação, com +7,55 ± 0,78 p.p. para o FinBERT.

**Q2.** Entre FinBERT e BERT, não há diferença detectável no PhraseBank. As frases dessa base são curtas e bem escritas, e o BERT já resolve a maioria. O pré-treinamento financeiro aparece só na validação externa ([seção 5.6](#sec-externa)).

![Figura 6: acerto em cada classe](figuras/fig-6-classes.png)

**Figura 6.** Proporção dos textos de cada classe que o modelo reconhece.

O ganho das redes está nas classes menores. Nas frases neutras, o SVM acerta tanto quanto elas. Nas negativas, ele reconhece 59,05% ± 1,36% na validação, contra 90,48% ± 1,19% do FinBERT.

### 5.4 Modelo final

O FinBERT teve a maior acurácia média no teste e é o modelo escolhido. A escolha entre ele e o BERT é, no PhraseBank, quase um empate.

**Tabela 8.** Modelos treinados com as 2.762 frases e medidos na validação. As três últimas colunas trazem a proporção reconhecida em cada classe. Os modelos sem sorteio têm um treinamento só, sem desvio.

| Modelo | Treinamentos | Acurácia | F1-macro | Negativas | Neutras | Positivas |
|---|---|---|---|---|---|---|
| FinBERT | 3 | **93,78% ± 0,14%** | **0,923 ± 0,001** | 90,87% ± 0,69% | **96,19% ± 0,54%** | 89,33% ± 0,56% |
| BERT | 3 | 93,54% ± 0,08% | **0,923 ± 0,001** | **91,67% ± 1,19%** | 94,72% ± 0,27% | **91,57% ± 0,00%** |
| TF-IDF + SVM | 1 | 86,11% | 0,804 | 59,52% | 96,04% | 74,72% |
| TF-IDF + regressão logística | 1 | 84,80% | 0,801 | 70,24% | 91,61% | 75,28% |
| TF-IDF + Naive Bayes | 1 | 79,59% | 0,737 | 80,95% | 84,38% | 67,42% |
| Word2Vec + Random Forest | 3 | 75,74% ± 0,51% | 0,594 ± 0,016 | 24,21% ± 3,00% | 95,96% ± 0,67% | 51,31% ± 1,30% |
| Word2Vec + XGBoost | 3 | 75,98% ± 1,40% | 0,613 ± 0,024 | 28,57% ± 3,15% | 93,24% ± 1,46% | 56,74% ± 3,42% |
| *Responder sempre "neutro"* | 1 | 62,08% | 0,255 | 0,00% | 100,00% | 0,00% |

Nas mesmas frases, FinBERT e BERT acertam mais que o SVM (McNemar, *p* < 0,001 nos dois casos). FinBERT e BERT não diferem (*p* ≥ 0,851 nas três sementes).

**Tabela 9.** Matriz de confusão do FinBERT na validação (média ± desvio-padrão de 3 sementes). O percentual é sobre as 691 frases.

| Classe real | Frases | Previu negativo | Previu neutro | Previu positivo |
|---|---|---|---|---|
| Negativo | 84 | 76,3 ± 0,6 (11,05% ± 0,08%) | 4,3 ± 0,6 (0,63% ± 0,08%) | 3,3 ± 0,6 (0,48% ± 0,08%) |
| Neutro | 429 | 2,3 ± 0,6 (0,34% ± 0,08%) | 412,7 ± 2,3 (59,72% ± 0,33%) | 14,0 ± 1,7 (2,03% ± 0,25%) |
| Positivo | 178 | 5,0 ± 0,0 (0,72% ± 0,00%) | 14,0 ± 1,0 (2,03% ± 0,14%) | 159,0 ± 1,0 (23,01% ± 0,14%) |

A troca entre neutro e positivo responde por 65,10% ± 0,81% dos erros. Inverter o sentido de uma notícia, de negativa para positiva ou o contrário, é mais raro.

### 5.5 Onde o modelo erra

![Figura 7: acertos por palavra de direção e por confiança](figuras/fig-7-erros.png)

**Figura 7.** Modelos finais na validação. (a) Acurácia conforme as palavras de direção na frase. (b) Acurácia do FinBERT e proporção de frases em cada faixa de probabilidade.

O SVM erra mais nas frases com palavra de queda, em que acerta 76,19%, contra 87,88% nas frases sem palavra de direção. Quase todo o erro está nas frases negativas: de 62, ele toma 12 por neutras e 5 por positivas. Uma explicação provável é que a palavra de queda seja um termo entre dezenas, com o seu peso diluído na soma. O FinBERT acerta 91,27% ± 1,37% das frases com queda.

A probabilidade informada pelo FinBERT serve para separar os casos duvidosos. Quando ela passa de 98%, o acerto é de cerca de 99%. Quando fica abaixo de 80%, o que ocorre em 7,48% ± 0,17% das frases, o acerto cai para 62,54% ± 4,96%. Uma pessoa poderia revisar só essas.

Os três treinamentos do FinBERT erram juntos 29 frases, e os três do BERT também erram 18 delas. Em 18 das 29, a troca é entre neutro e positivo. A leitura mostra dois tipos de caso. No primeiro, a frase relata um fato favorável, como uma encomenda ou uma aquisição, sem nenhum termo de avaliação. No segundo, a avaliação depende de comparar valores, como um prejuízo que diminuiu de um ano para o outro, ou de saber que a queda de um custo é boa notícia.

<a id="sec-externa"></a>

### 5.6 Validação externa

![Figura 8: mudança de fonte](figuras/fig-8-externa.png)

**Figura 8.** (a) Palavras do conjunto que não aparecem no treino. (b) Proporção de textos que cada modelo atribui a cada classe; o traço marca a proporção real.

**Q3.** Todos os modelos treinados perdem acurácia nos textos do Twitter, inclusive as redes, que continuam à frente. O FinBERT chega a 75,20% ± 0,52%, +4,18 ± 0,22 p.p. acima do BERT. O SVM fica em 65,68% ± 0,75%, quase o mesmo que responder sempre "neutro" (64,91% ± 0,00%).

Uma causa é o vocabulário. No teste, 8,32% ± 0,45% das palavras não aparecem no treino; nos textos do Twitter, 31,27% ± 0,20%. A contagem de termos ignora palavras desconhecidas, e sobra ao SVM pouca informação para sair da classe mais comum: atribui "neutro" a 85,19% ± 2,58% dos textos e reconhece só 10,24% ± 0,64% dos negativos.

As redes trazem vocabulário do pré-treinamento, mas não escapam da queda. O FinBERT também passa a responder "neutro" além da proporção real e reconhece 43,09% ± 2,94% dos textos negativos e 56,46% ± 3,05% dos positivos. A sua vantagem sobre o BERT vem dos textos neutros e positivos; nos negativos, o BERT reconhece mais, 58,09% ± 3,98%.

**Tabela 10.** Matriz de confusão do FinBERT na validação externa (média ± desvio-padrão de 5 treinamentos). O percentual é sobre os 11.931 textos.

| Classe real | Textos | Previu negativo | Previu neutro | Previu positivo |
|---|---|---|---|---|
| Negativo | 1.789 | 770,8 ± 52,5 (6,46% ± 0,44%) | 937,2 ± 50,8 (7,86% ± 0,43%) | 81,0 ± 27,3 (0,68% ± 0,23%) |
| Neutro | 7.744 | 301,4 ± 51,4 (2,53% ± 0,43%) | 6.847,0 ± 45,0 (57,39% ± 0,38%) | 595,6 ± 59,2 (4,99% ± 0,50%) |
| Positivo | 2.398 | 92,4 ± 29,1 (0,77% ± 0,24%) | 951,6 ± 61,2 (7,98% ± 0,51%) | 1.354,0 ± 73,2 (11,35% ± 0,61%) |

## 6. Discussão

A vantagem das redes pré-treinadas é real, mas menor do que a primeira medida deste estudo indicava. Parte da diferença vinha de um preparo que prejudicava o SVM. O caso ilustra um cuidado geral: em uma comparação, a referência merece o mesmo empenho que o modelo proposto.

O preparo clássico de texto surgiu para a busca de documentos, em que *down* e *from* pouco dizem sobre o assunto. Na análise de sentimento financeiro, são essas palavras que indicam para onde o valor foi.

A escolha entre FinBERT e BERT depende do uso. Em notícias escritas como as do PhraseBank, os dois se equivalem. Quando a fonte muda, o pré-treinamento em textos financeiros ajuda, o que concorda com estudos de adaptação de domínio [[11]](#ref-11).

Os autores do FinBERT também relatam que ele supera o BERT no PhraseBank [[9]](#ref-9). Aqui, a diferença nessa base não passou da variação entre treinamentos.

## 7. Limitações

- **Frases de consenso.** A base reúne só frases em que 75% ou mais das pessoas concordam. Os casos ambíguos ficaram de fora, e o desempenho em notícias quaisquer deve ser menor.
- **Frases quase repetidas.** 15 das 691 frases de validação repetem uma de treino/teste, com mudança só em números ou pontuação ([`split.json`](dados/split.json)). Sem elas, a acurácia do modelo final é de 93,64% ± 0,15%, e a do SVM, de 85,80%.
- **Mudança de fonte e de critério.** A base do Twitter difere da outra no tipo de texto e também na forma de rotular, que a sua página não descreve em detalhe [[2]](#ref-2). A medida não separa os dois efeitos.
- **Parâmetros não otimizados.** Os parâmetros dos modelos são fixos. Uma busca poderia alterar as diferenças, principalmente entre modelos próximos.
- **Idioma e uso.** Os textos são em inglês. O estudo mede a classificação das frases, e não a capacidade de prever preços.

## 8. Conclusão

Redes de linguagem pré-treinadas classificam o sentimento de notícias financeiras com mais acerto que a contagem de termos: 93,52% ± 0,31% com o FinBERT e 85,96% ± 0,79% com o SVM, na validação. O ganho está nas notícias negativas e positivas, que mais interessam a quem investe.

O pré-treinamento em textos financeiros não trouxe diferença nas frases do mesmo tipo das de treino, e trouxe em textos de outra fonte. Nesses, porém, todos os modelos caem, e o uso fora da base original exige novas frases rotuladas.

O estudo mostrou ainda que retirar palavras comuns, etapa habitual do preparo de texto, elimina a informação de direção e reduz em cerca de quatro pontos a acurácia do SVM.

## Disponibilidade

As medidas e as previsões de cada modelo estão em [`dados/`](dados/), e o código das figuras, em [`figuras.py`](figuras.py). As bases são públicas: [Financial PhraseBank](https://huggingface.co/datasets/takala/financial_phrasebank) e [Twitter Financial News Sentiment](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment). O *notebook* com a análise completa e o código de treinamento estão em repositório privado.

## Referências

1. <a id="ref-1"></a>Malo, P. et al. (2014). *Good debt or bad debt: detecting semantic orientations in economic texts*. Journal of the Association for Information Science and Technology, 65(4), 782–796. [doi:10.1002/asi.23062](https://doi.org/10.1002/asi.23062)
2. <a id="ref-2"></a>zeroshot (2022). *Twitter Financial News Sentiment*. Hugging Face, revisão `ccbe24de`. [Página da base](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment)
3. <a id="ref-3"></a>Loughran, T.; McDonald, B. (2011). *When is a liability not a liability? Textual analysis, dictionaries, and 10-Ks*. The Journal of Finance, 66(1), 35–65. [doi:10.1111/j.1540-6261.2010.01625.x](https://doi.org/10.1111/j.1540-6261.2010.01625.x)
4. <a id="ref-4"></a>Salton, G.; Buckley, C. (1988). *Term-weighting approaches in automatic text retrieval*. Information Processing & Management, 24(5), 513–523. [doi:10.1016/0306-4573(88)90021-0](https://doi.org/10.1016/0306-4573%2888%2990021-0)
5. <a id="ref-5"></a>Joachims, T. (1998). *Text categorization with support vector machines: learning with many relevant features*. ECML-98, 137–142. [doi:10.1007/BFb0026683](https://doi.org/10.1007/BFb0026683)
6. <a id="ref-6"></a>Mikolov, T. et al. (2013). *Efficient estimation of word representations in vector space*. [arXiv:1301.3781](https://arxiv.org/abs/1301.3781)
7. <a id="ref-7"></a>Vaswani, A. et al. (2017). *Attention is all you need*. NeurIPS 30. [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
8. <a id="ref-8"></a>Devlin, J. et al. (2019). *BERT: pre-training of deep bidirectional transformers for language understanding*. NAACL-HLT, 4171–4186. [doi:10.18653/v1/N19-1423](https://doi.org/10.18653/v1/N19-1423)
9. <a id="ref-9"></a>Yang, Y.; Uy, M. C. S.; Huang, A. (2020). *FinBERT: a pretrained language model for financial communications*. [arXiv:2006.08097](https://arxiv.org/abs/2006.08097)
10. <a id="ref-10"></a>Huang, A. H.; Wang, H.; Yang, Y. (2023). *FinBERT: a large language model for extracting information from financial text*. Contemporary Accounting Research, 40(2), 806–841. [doi:10.1111/1911-3846.12832](https://doi.org/10.1111/1911-3846.12832)
11. <a id="ref-11"></a>Gururangan, S. et al. (2020). *Don't stop pretraining: adapt language models to domains and tasks*. ACL, 8342–8360. [doi:10.18653/v1/2020.acl-main.740](https://doi.org/10.18653/v1/2020.acl-main.740)
12. <a id="ref-12"></a>Dodge, J. et al. (2020). *Fine-tuning pretrained language models: weight initializations, data orders, and early stopping*. [arXiv:2002.06305](https://arxiv.org/abs/2002.06305)
13. <a id="ref-13"></a>Saif, H. et al. (2014). *On stopwords, filtering and data sparsity for sentiment analysis of Twitter*. LREC, 810–817. [aclanthology.org/L14-1265](https://aclanthology.org/L14-1265/)
14. <a id="ref-14"></a>King, G.; Zeng, L. (2001). *Logistic regression in rare events data*. Political Analysis, 9(2), 137–163. [doi:10.1093/oxfordjournals.pan.a004868](https://doi.org/10.1093/oxfordjournals.pan.a004868)
15. <a id="ref-15"></a>Monroe, B. L.; Colaresi, M. P.; Quinn, K. M. (2008). *Fightin' words: lexical feature selection and evaluation for identifying the content of political conflict*. Political Analysis, 16(4), 372–403. [doi:10.1093/pan/mpn018](https://doi.org/10.1093/pan/mpn018)
16. <a id="ref-16"></a>Sokolova, M.; Lapalme, G. (2009). *A systematic analysis of performance measures for classification tasks*. Information Processing & Management, 45(4), 427–437. [doi:10.1016/j.ipm.2009.03.002](https://doi.org/10.1016/j.ipm.2009.03.002)
17. <a id="ref-17"></a>Guo, C. et al. (2017). *On calibration of modern neural networks*. ICML, PMLR 70, 1321–1330. [proceedings.mlr.press](https://proceedings.mlr.press/v70/guo17a.html)
18. <a id="ref-18"></a>Nadeau, C.; Bengio, Y. (2003). *Inference for the generalization error*. Machine Learning, 52(3), 239–281. [doi:10.1023/A:1024068626366](https://doi.org/10.1023/A:1024068626366)
19. <a id="ref-19"></a>Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org](https://www.jstor.org/stable/4615733)
20. <a id="ref-20"></a>McNemar, Q. (1947). *Note on the sampling error of the difference between correlated proportions or percentages*. Psychometrika, 12(2), 153–157. [doi:10.1007/BF02295996](https://doi.org/10.1007/BF02295996)
21. <a id="ref-21"></a>Cawley, G. C.; Talbot, N. L. C. (2010). *On over-fitting in model selection and subsequent selection bias in performance evaluation*. Journal of Machine Learning Research, 11, 2079–2107. [jmlr.org](https://jmlr.org/papers/v11/cawley10a.html)
22. <a id="ref-22"></a>Kohavi, R. (1995). *A study of cross-validation and bootstrap for accuracy estimation and model selection*. IJCAI-95, 1137–1144. [ijcai.org](https://www.ijcai.org/proceedings/1995/147)
23. <a id="ref-23"></a>Pedregosa, F. et al. (2011). *Scikit-learn: machine learning in Python*. Journal of Machine Learning Research, 12, 2825–2830. [jmlr.org](https://jmlr.org/papers/v12/pedregosa11a.html)
24. <a id="ref-24"></a>Breiman, L. (2001). *Random forests*. Machine Learning, 45(1), 5–32. [doi:10.1023/A:1010933404324](https://doi.org/10.1023/A:1010933404324)
25. <a id="ref-25"></a>Chen, T.; Guestrin, C. (2016). *XGBoost: a scalable tree boosting system*. KDD, 785–794. [doi:10.1145/2939672.2939785](https://doi.org/10.1145/2939672.2939785)
26. <a id="ref-26"></a>Loshchilov, I.; Hutter, F. (2019). *Decoupled weight decay regularization*. ICLR. [arXiv:1711.05101](https://arxiv.org/abs/1711.05101)
27. <a id="ref-27"></a>Araci, D. (2019). *FinBERT: financial sentiment analysis with pre-trained language models*. [arXiv:1908.10063](https://arxiv.org/abs/1908.10063)

---

> O código-fonte está em repositório privado. Para uma demonstração, entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandomarciano/).
