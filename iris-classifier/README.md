# Iris Flower Classifier

> Classificacao de especies de flores Iris com 7 algoritmos e validacao cruzada estratificada.

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)](https://scikit-learn.org/)

---

## Sobre o Projeto

Projeto classico de Machine Learning sobre o dataset Iris (Fisher, 1936) para classificar tres especies — Setosa, Versicolor e Virginica — a partir de medidas de sepalas e petalas.

Foco em demonstrar o pipeline completo: analise exploratoria, comparacao de modelos com validacao cruzada e teste em flores que nenhum modelo viu.

---

## Resultados

### Analise Exploratoria e Visualizacao

Analise completa dos dados: histogramas, BoxPlot e Violin Plot por especie, PairPlot (dispersao entre todos os pares de atributos), matriz de correlacao e PCA em 2D e 3D. As visualizacoes revelam que Setosa e linearmente separavel, enquanto Versicolor e Virginica se sobrepoem em parte: e dai que vem os erros dos modelos.

### Comparacao de Modelos

Acuracia. Entre colchetes, o intervalo de confianca de 95%.

| Modelo | 10-fold, 120 flores (media ± desvio) | Teste, 30 flores |
|--------|--------------------------------------|------------------|
| **Linear Discriminant Analysis** | **97,5% ± 4,0%** [94,6; 100] | **30 de 30: 100%** [88,6; 100] |
| **SVM** | **97,5% ± 4,0%** [94,6; 100] | 29 de 30: 96,7% [83,3; 99,4] |
| KNN (k=5) | 96,7% ± 4,3% [93,6; 99,7] | 30 de 30: 100% [88,6; 100] |
| Logistic Regression | 95,8% ± 4,4% [92,7; 99,0] | 29 de 30: 96,7% [83,3; 99,4] |
| Naive Bayes | 95,8% ± 4,4% [92,7; 99,0] | 29 de 30: 96,7% [83,3; 99,4] |
| Decision Tree | 95,0% ± 4,3% [91,9; 98,1] | 28 de 30: 93,3% [78,7; 98,2] |
| K-Means (k=3) | 89,2% ± 5,6% [85,1; 93,2] | 27 de 30: 90,0% [74,4; 96,5] |

Os seis modelos supervisionados empatam dentro do erro: acertar 30 de 30 so garante que a acuracia esta entre 88,6% e 100%.

### Matriz de Confusao (LDA no 10-fold)

Cada uma das 120 flores foi prevista por um modelo que nao a viu no treino. O percentual e sobre todas as 120, entao a matriz inteira soma 100%; como cada especie tem 40 flores, 33,3% na diagonal e acerto total.

| | Previu Setosa | Previu Versicolor | Previu Virginica |
|---|---|---|---|
| **Setosa** (40) | **40 [36; 40] (33,3% [30,4; 33,3])** | 0 [0; 4] (0% [0; 2,9]) | 0 [0; 4] (0% [0; 2,9]) |
| **Versicolor** (40) | 0 [0; 4] (0% [0; 2,9]) | **38 [33; 39] (31,7% [27,8; 32,9])** | 2 [1; 7] (1,7% [0,5; 5,5]) |
| **Virginica** (40) | 0 [0; 4] (0% [0; 2,9]) | 1 [0; 5] (0,8% [0,1; 4,3]) | **39 [35; 40] (32,5% [29,0; 33,2])** |

Com tao poucos casos o erro nao e simetrico, e a celula traz [minimo; maximo] no lugar do ±. Os 3 erros sao todos entre Versicolor e Virginica.

### Observacao sobre K-Means

K-Means agrupa as flores sem usar os rotulos; so depois cada grupo recebe a especie mais comum nele. Fica em 89,2% ± 5,6%, abaixo do LDA e do SVM, com intervalos que nao se cruzam: usar os rotulos no treino faz diferenca.

---

## Metodologia

```
Dataset Iris (150 amostras, 4 atributos)
  |
  v
Analise Exploratoria (histogramas, BoxPlot, Violin, PairPlot, correlacao, PCA)
  |
  v
Divisao estratificada (80% treino = 120 flores, 20% teste = 30 flores)
  |
  v
10-Fold Cross-Validation no treino (7 modelos)
  |
  v
Teste nas 30 flores que nenhum modelo viu
  |
  v
Curva de aprendizado e importancia dos atributos
```

---

## Dataset

- **Nome:** Iris (UCI ML Repository)
- **Amostras:** 150 (50 por especie)
- **Atributos:** 4 (comprimento e largura de sepala e petala)
- **Classes:** 3 (Setosa, Versicolor, Virginica)
- **Referencia:** Fisher, R.A. (1936). *The Use of Multiple Measurements in Taxonomic Problems*

---

## Tecnologias

| Categoria | Tecnologias |
|-----------|-------------|
| ML | scikit-learn (SVM, KNN, NB, LDA, CART) |
| Clustering | K-Means |
| Visualizacao | Matplotlib, Seaborn |
| Dados | pandas, NumPy |

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

> Interessado no codigo-fonte ou em uma demonstracao? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
