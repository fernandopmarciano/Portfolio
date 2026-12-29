[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →

# 2. Fundamentação teórica

Este capítulo reúne os conceitos usados no artigo: as bases simuladas, o vazamento de dados, os modelos, o tratamento do desbalanceamento, a validação cruzada e as métricas.

## 2.1 Bases simuladas de pagamentos móveis

Registros reais de pagamento são sigilosos, e poucos podem ser publicados. O PaySim responde a essa falta com uma simulação: agentes que representam clientes, comerciantes e fraudadores geram transações com características agregadas de um serviço real de dinheiro móvel [[1]](../README.md#ref-1). O MoMTSim segue a mesma ideia, com outro simulador e outros cenários de fraude [[3]](../README.md#ref-3).

Nas duas bases, a fraude é uma regra de comportamento programada. Um modelo pode aprender a regra do simulador, e não um traço de fraudes reais. Por isso, um resultado obtido em uma única simulação diz pouco sobre outra, e menos ainda sobre pagamentos reais.

## 2.2 Vazamento de dados

Há vazamento quando o modelo recebe, no treino, uma informação sobre a resposta que não estaria disponível no uso real [[4]](../README.md#ref-4). O resultado medido fica alto, mas não se repete na prática. O vazamento pode estar em uma variável, quando ela é consequência do que se quer prever, ou na separação dos dados, quando registros ligados entre si caem no treino e no teste.

## 2.3 Modelos

**Regressão logística.** Modela o logaritmo da razão entre as probabilidades de fraude e de não fraude como uma combinação linear das variáveis [[5]](../README.md#ref-5). Só representa relações que as variáveis já tragam em forma linear.

**Random Forest.** Média de muitas árvores de decisão, cada uma treinada em uma amostra das transações e com um sorteio de variáveis em cada divisão [[6]](../README.md#ref-6). A média reduz a variação das árvores isoladas.

**XGBoost.** Soma de árvores treinadas em sequência, em que cada uma corrige os erros das anteriores, com penalidade para árvores complexas [[7]](../README.md#ref-7).

**LightGBM.** Também soma árvores em sequência. Agrupa os valores de cada variável em faixas e divide primeiro a folha de maior ganho, o que acelera o treino em bases grandes [[8]](../README.md#ref-8).

## 2.4 Classes desbalanceadas

Quando a fraude é rara, um modelo que nunca acusa fraude acerta quase tudo. Há duas formas comuns de lidar com isso no treino. A **subamostragem** descarta parte das transações legítimas. Os **pesos de classe** fazem cada fraude contar mais no ajuste. As duas mudam a proporção de fraudes vista pelo modelo, e as probabilidades saem infladas.

A distorção pode ser desfeita. Se a razão entre fraudes e legítimas foi multiplicada por um fator no treino, a razão entre as probabilidades previstas é dividida pelo mesmo fator [[9]](../README.md#ref-9). A correção não altera a ordem das transações, mas é necessária para ler a saída como probabilidade [[10]](../README.md#ref-10). Chamando de *p* a probabilidade prevista e de *β* o fator de correção:

```math
p' = \frac{\beta\,p}{\beta\,p + 1 - p}
```

## 2.5 Validação cruzada com grupos

Na validação cruzada de *k folds*, os dados são divididos em *k* partes, e cada uma é usada uma vez como teste. Kohavi recomenda 10 *folds* estratificados para a escolha de modelos [[11]](../README.md#ref-11). O método supõe que os registros são independentes. Quando há grupos de registros ligados, o grupo inteiro precisa ficar no mesmo *fold*.

Os treinos da validação cruzada compartilham a maior parte dos dados, e o teste *t* comum subestima a variação entre eles. A correção de Nadeau e Bengio aumenta a variância pela razão entre os tamanhos de teste e de treino [[12]](../README.md#ref-12).

## 2.6 Métricas

VP são as fraudes acusadas; FP, as legítimas acusadas; FN, as fraudes não acusadas; e VN, as legítimas não acusadas.

```math
\text{Precisão} = \frac{VP}{VP + FP} \qquad \text{Recall} = \frac{VP}{VP + FN} \qquad F_1 = \frac{2\,VP}{2\,VP + FP + FN}
```

**PR-AUC.** Resume a precisão em todos os níveis de *recall*. É calculada pela precisão média, em que cada corte pesa pelo *recall* que acrescenta. Um sorteio tem PR-AUC igual à proporção de fraudes, e por isso conjuntos com proporções diferentes não se comparam diretamente [[13]](../README.md#ref-13).

**ROC-AUC.** Probabilidade de uma fraude receber pontuação maior que uma transação legítima, quando as duas são sorteadas [[14]](../README.md#ref-14). Não depende da proporção de fraudes, e um sorteio vale 0,5.

**Coeficiente de Matthews (MCC).** Correlação entre a previsão e a classe, calculada com as quatro células da matriz de confusão. Vale 1 na previsão perfeita e 0 na previsão sem relação com a classe [[15]](../README.md#ref-15).

**Índice de Brier.** O escore de Brier é a média do quadrado da diferença entre a probabilidade prevista e o resultado [[16]](../README.md#ref-16). Com fraudes raras, ele é pequeno para qualquer modelo. O índice compara esse escore ao de quem prevê sempre a proporção de fraudes, *π*:

```math
\text{Índice} = 1 - \frac{\frac{1}{N}\sum_{i=1}^{N}(p_i - y_i)^2}{\pi\,(1 - \pi)}
```

Vale 1 na previsão perfeita, 0 quando o modelo não informa mais que a proporção e fica negativo quando as probabilidades são piores que ela.

**Recall com cota de revisão.** Parcela das fraudes entre as transações de maior pontuação, quando só uma fração fixa delas pode ser revisada.

---

[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →
