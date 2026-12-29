[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →

# 2. Fundamentação teórica

Este capítulo reúne os conceitos usados no artigo: o conjunto de dados, os algoritmos, o preparo das medidas, a validação cruzada e as métricas.

## 2.1 O conjunto Iris

As medidas foram publicadas por Fisher em 1936, no artigo que introduziu a função discriminante linear [[1]](../README.md#ref-1). Circulam cópias com valores diferentes dos originais [[2]](../README.md#ref-2). A cópia do scikit-learn segue o artigo de Fisher e difere da distribuída no repositório da UCI, que tem dois registros errados [[3]](../README.md#ref-3).

## 2.2 Algoritmos

**Análise discriminante linear (LDA).** Supõe que cada classe segue uma distribuição normal, com a mesma matriz de covariância em todas. A fronteira entre duas classes é, por isso, linear. As combinações de atributos que mais separam as classes são os discriminantes lineares, em número máximo de classes menos um [[1]](../README.md#ref-1).

**Naive Bayes gaussiano.** Também supõe distribuições normais, mas trata os atributos como independentes dentro de cada classe [[4]](../README.md#ref-4).

**Regressão logística.** Modela a probabilidade de cada classe por uma função logística de uma combinação linear dos atributos [[5]](../README.md#ref-5).

**Máquina de vetores de suporte (SVM).** Procura a fronteira de maior margem entre as classes. Com um núcleo, a fronteira pode ser não linear no espaço original [[6]](../README.md#ref-6).

**K vizinhos mais próximos (KNN).** Atribui a classe mais frequente entre os *k* exemplos de treino mais próximos [[7]](../README.md#ref-7).

**Árvore de decisão (CART).** Divide o espaço por cortes sucessivos em um atributo por vez. Sem limite de profundidade, a árvore cresce até acertar todo o treino [[8]](../README.md#ref-8).

**K-Means.** Agrupa os exemplos em *k* conjuntos, minimizando a distância ao centro de cada um, sem usar os rótulos [[9]](../README.md#ref-9).

## 2.3 Preparo das medidas

**Padronização.** Subtrai a média e divide pelo desvio-padrão de cada medida. Evita que a medida de maior variância domine os métodos baseados em distância.

**Análise de componentes principais (PCA).** Cria variáveis não correlacionadas, em ordem decrescente de variância [[23]](../README.md#ref-23). Ela não usa os rótulos: a direção de maior variância pode não ser a que separa as classes.

**Covariância por classe (QDA).** Variação do LDA em que cada classe tem a sua matriz de covariância. A fronteira deixa de ser linear, e há mais parâmetros a estimar [[24]](../README.md#ref-24).

**Fator de inflação da variância (VIF).** Mede quanto uma variável é explicada pelas demais. Vale 1 quando não há correlação e cresce com a redundância.

## 2.4 Validação cruzada

Na validação cruzada de *k folds*, os dados são divididos em *k* partes. Cada parte é usada uma vez como teste, e as demais, como treino. Na forma estratificada, cada parte mantém a proporção das classes. Kohavi recomenda a forma estratificada com 10 *folds* para a escolha de modelos [[18]](../README.md#ref-18).

Os *k* resultados não são independentes, porque dois treinamentos compartilham a maior parte dos exemplos. Um teste *t* comum subestima a variância da diferença entre modelos, e Nadeau e Bengio propõem uma correção [[10]](../README.md#ref-10).

Quando o mesmo teste serve para escolher o modelo e para informar o seu desempenho, a estimativa fica otimista [[11]](../README.md#ref-11). Um conjunto de validação, fora do treino e da escolha, evita esse viés.

## 2.5 Métricas

Para uma espécie, VP são as flores dela classificadas corretamente; FP, as flores de outras espécies atribuídas a ela; e FN, as flores dela atribuídas a outras [[12]](../README.md#ref-12).

```math
\text{Precisão} = \frac{VP}{VP + FP} \qquad \text{Revocação} = \frac{VP}{VP + FN} \qquad F_1 = \frac{2\,VP}{2\,VP + FP + FN}
```

**F1-macro.** Média do F1 das três espécies, com o mesmo peso para cada uma.

**Coeficiente de correlação de Matthews (MCC).** Usa todas as células da matriz de confusão. Vale 1 quando todas as previsões estão certas e 0 quando não há relação entre previsão e classe [[13]](../README.md#ref-13). Com três espécies, é usada a forma para várias classes [[20]](../README.md#ref-20).

**AUC-ROC.** Probabilidade de um exemplo da classe receber pontuação maior que um exemplo de fora dela [[14]](../README.md#ref-14). Com três espécies, é calculada para cada uma contra as demais, e a média é informada. Ela avalia a ordenação das probabilidades, e não a decisão final.

**Escore de Brier.** Média do quadrado da distância entre a probabilidade prevista e o resultado observado [[15]](../README.md#ref-15). Com três classes, vai de 0 a 2, e valores menores são melhores:

```math
\text{Brier} = \frac{1}{N} \sum_{i=1}^{N} \sum_{c=1}^{3} \left( p_{ic} - y_{ic} \right)^2
```

Nela, $`p_{ic}`$ é a probabilidade dada à espécie *c* para a flor *i*, e $`y_{ic}`$ vale 1 na espécie verdadeira e 0 nas outras. O escore é uma regra de pontuação estritamente própria: o melhor valor esperado só é obtido com as probabilidades verdadeiras [[19]](../README.md#ref-19). Ele penaliza o modelo que erra com muita certeza, o que a acurácia não registra.

---

[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →
