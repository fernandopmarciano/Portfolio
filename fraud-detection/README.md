# Detecção de fraude em pagamentos móveis simulados com algoritmos de Machine Learning

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)](https://scikit-learn.org/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · dezembro de 2026

> **Correção de dezembro de 2026.** Esta página publicava PR-AUC de 0,9987. O valor não se sustenta: os modelos usavam as colunas de saldo, que no PaySim revelam a fraude ([seção 5.7](#sec-saldos)).

## Resumo

**Objetivo.** Medir quanto da fraude em pagamentos móveis pode ser detectado só com o que se conhece no momento da transação e verificar se o aprendizado vale em outra base. **Método.** Estudo com dados públicos simulados: quatro modelos, validação cruzada de 10 *folds* sorteados por golpe no PaySim, validação nos 10% finais do período e validação externa no MoMTSim. O desempenho foi avaliado por PR-AUC, ROC-AUC, índice de Brier, coeficiente de Matthews e matriz de confusão. **Resultados.** O preparo das variáveis aumentou a PR-AUC da regressão logística, e os pesos de classe não melhoraram nenhum modelo no teste. O XGBoost foi escolhido, com PR-AUC de 0,465 ± 0,018 no teste e 0,501 ± 0,009 na validação (média ± desvio-padrão entre 10 treinos). Com a proporção de fraudes do teste, a PR-AUC da validação cai para 0,237 ± 0,013. No teste, ele encontra 40,39% ± 1,81% das fraudes, com precisão de 66,17% ± 1,81%. No MoMTSim, a sua ROC-AUC entre transferências é de 0,603 ± 0,018; a de um sorteio é 0,5. **Conclusão.** Sem as colunas de saldo, a detecção no PaySim é parcial, e o que foi aprendido não se transfere de forma útil à outra simulação.

**Palavras-chave:** detecção de fraude; classes desbalanceadas; vazamento de dados; validação cruzada; PaySim; MoMTSim.

## 1. Introdução

A detecção de fraude em pagamentos tem duas dificuldades que se somam. A fraude é rara, e um modelo que nunca a acusa acerta quase todas as transações. Além disso, os registros reais são sigilosos, e boa parte dos estudos usa bases simuladas, como o PaySim [[1]](#ref-1).

Uma versão anterior deste estudo obteve PR-AUC de 0,9987 nessa base. O valor vinha das colunas de saldo, que guardam o efeito da fraude e não estariam disponíveis no momento da decisão. É um caso de vazamento de dados [[4]](#ref-4). O estudo foi refeito sem elas, só com o que se conhece quando a transação é pedida.

São investigadas três questões:

1. **Q1.** Quanto da fraude pode ser detectado sem as colunas de saldo, e com quantos alertas falsos?
2. **Q2.** Quais informações sustentam a detecção?
3. **Q3.** O que os modelos aprendem no PaySim vale em outra base?

## 2. Fundamentação teórica

A teoria está em capítulo à parte: **[2. Fundamentação teórica](capitulos/2-fundamentacao.md)**. Ele trata das bases simuladas, do vazamento de dados, dos modelos, das classes desbalanceadas, da validação cruzada com grupos e das métricas.

<a id="sec-3"></a>

## 3. Dados

O estudo usa duas bases públicas e não envolveu coleta. As duas são simulações de serviços de dinheiro móvel, e nenhuma contém transações reais.

**Tabela 1.** Bases de dados.

| Característica | PaySim [[1]](#ref-1) [[2]](#ref-2) | MoMTSim [[3]](#ref-3) |
|---|---|---|
| Uso no estudo | Treino, teste e validação | Validação externa |
| Transações | 6.362.620 | 4.225.958 |
| Fraudes | 8.213 (0,13%) | 2.233.118 (52,84%) |
| Tipos com fraude | Transferência e saque | Transferência |

**Estrutura da fraude.** No PaySim, o fraudador transfere o saldo da vítima para outra conta e o saca em seguida. Cada golpe forma, assim, um par: uma transferência e um saque de mesmo valor, na mesma hora.

**Colunas excluídas.** A transação marcada como fraude é cancelada pelo simulador, e os saldos registram esse cancelamento. A descrição da base orienta a não usar as quatro colunas de saldo na detecção [[2]](#ref-2). Elas foram retiradas, e o seu efeito é medido à parte, na [seção 5.7](#sec-saldos).

**Tabela 2.** Variáveis de entrada. O passado da conta de destino considera só transações anteriores à avaliada.

| Variável | Descrição | Unidade |
|---|---|---|
| Valor | Valor da transação | unidade monetária da base |
| Tipo | Depósito, saque, débito, pagamento ou transferência | categoria |
| Hora do dia | Hora em que a transação ocorre | h |
| Transações já recebidas | Quantas a conta de destino recebeu antes | contagem |
| Valor já recebido | Quanto a conta de destino recebeu antes | unidade monetária da base |
| Horas desde a última | Tempo desde a última transação recebida | h |

## 4. Método

![Figura 1: fluxo da análise](figuras/fig-1-fluxo.png)

**Figura 1.** Fluxo da análise. Em roxo, as etapas feitas só com o período de treino/teste; em preto, as que usam os dados de validação.

### 4.1 Separação dos dados

Um sistema antifraude é treinado com o passado e usado no futuro. A separação imita essa situação: as transações são ordenadas no tempo, os primeiros 90% formam o período de treino/teste, e os últimos 10%, a validação. A validação não participa do treino nem de nenhuma escolha, porque o teste que escolhe um modelo dá uma estimativa otimista do desempenho do escolhido [[19]](#ref-19).

**Tabela 3.** Conjuntos do PaySim.

| Conjunto | Transações | Fraudes | Proporção de fraudes |
|---|---|---|---|
| Treino/teste | 5.725.897 | 4.449 | 0,08% |
| Validação | 636.723 | 3.764 | 0,59% |

A proporção de fraudes é 7,6 vezes maior na validação. O número de fraudes por hora é quase constante no PaySim, enquanto o de transações legítimas cai no período final. Essa diferença afeta a PR-AUC e é tratada na seção 4.6.

### 4.2 Validação cruzada

O período de treino/teste é dividido em 10 *folds* estratificados, número recomendado por Kohavi para a escolha de modelos [[11]](#ref-11). O sorteio comum, por transação, não serve aqui: a transferência de um golpe poderia ficar no treino, e o saque correspondente, no teste. O sorteio é feito por golpe, e transações de mesma hora e mesmo valor ficam sempre no mesmo *fold*.

Em cada uma das 10 rodadas, o modelo é treinado em 9 *folds* e testado no restante, que mantém a proporção original de fraudes. No treino entram todas as fraudes e 10% das transações legítimas. A subamostragem reduz o tempo de cálculo sem perder nenhuma fraude, e a escolha dos 10% é verificada na [seção 5.6](#sec-quantidade). Nas medidas de treino, cada legítima sorteada tem peso 10, para que a proporção volte à original.

### 4.3 Estudo das variáveis de entrada

Antes dos treinos, o estudo verifica o que cada variável informa. Ele usa só o período de treino/teste. As distribuições de fraudes e legítimas são comparadas, e a separação obtida por cada variável sozinha é medida pela ROC-AUC. Como só há fraude em transferências e saques, a medida é repetida dentro desses dois tipos; sem isso, uma variável poderia parecer útil apenas por distinguir o tipo. A redundância é avaliada pela correlação de Spearman, que não supõe relação linear.

Duas técnicas são então testadas. A primeira é o preparo das variáveis para a regressão logística: uma coluna para cada tipo e cada hora, logaritmo de valores e contagens, e padronização. Esse modelo só representa relações lineares, e os valores se estendem por várias ordens de grandeza. As árvores de decisão dependem apenas da ordem dos valores e dispensam o preparo.

A segunda são os pesos de classe, que fazem cada fraude contar mais no ajuste. Cada modelo é treinado com e sem eles. Uma técnica é adotada em um modelo se aumentar a sua PR-AUC média no teste.

### 4.4 Modelos

Os quatro modelos vão do mais simples ao mais flexível. A regressão logística serve de referência linear [[5]](#ref-5). O Random Forest combina árvores independentes [[6]](#ref-6). O XGBoost [[7]](#ref-7) e o LightGBM [[8]](#ref-8) somam árvores em sequência, com formas diferentes de crescimento.

**Tabela 4.** Configuração dos modelos. Os parâmetros não citados ficam no valor padrão das bibliotecas [[7]](#ref-7) [[8]](#ref-8) [[17]](#ref-17).

| Modelo | Configuração |
|---|---|
| Regressão logística | Regularização L2, C = 1, até 1.000 iterações |
| Random Forest | 100 árvores, sem limite de profundidade |
| XGBoost | 500 árvores, taxa de aprendizado 0,05, profundidade 6, peso mínimo de 5 por folha, 80% das linhas e das colunas por árvore |
| LightGBM | 500 árvores, taxa de aprendizado 0,05, até 63 folhas, mínimo de 50 por folha, 80% das colunas por árvore |

Os hiperparâmetros vêm da versão anterior do estudo e não foram ajustados de novo.

### 4.5 Probabilidades e corte de decisão

A subamostragem e os pesos aumentam a proporção de fraudes vista no treino, e as probabilidades saem infladas. Elas são corrigidas pelo fator conhecido dessa mudança [[9]](#ref-9) [[10]](#ref-10). A correção não altera a ordem das transações nem, portanto, a PR-AUC.

Para emitir alertas, é preciso um corte. O valor usual de 0,5 não tem significado especial com fraudes tão raras. O corte de cada treino é o de maior F1 nas previsões de teste dos outros nove *folds*. Assim, nenhum modelo tem o corte ajustado no *fold* em que é testado, e a validação não participa do ajuste.

### 4.6 Métricas

Com 0,08% de fraudes, a acurácia de quem nunca acusa fraude é de 99,92%. A métrica principal é a PR-AUC, que ignora os acertos em transações legítimas e é mais informativa que a ROC-AUC em classes desbalanceadas [[13]](#ref-13). A PR-AUC de um sorteio é igual à proporção de fraudes, e os valores de teste e de validação não se comparam diretamente. Por isso, a validação é medida também com a proporção do teste, dando peso maior às suas transações legítimas.

A ROC-AUC avalia a ordenação e não depende da proporção [[14]](#ref-14). O índice de Brier avalia as probabilidades em relação a prever sempre a proporção de fraudes [[16]](#ref-16). O coeficiente de Matthews (MCC) resume a matriz de confusão obtida com o corte [[15]](#ref-15). O *recall* com cota de revisão responde a uma pergunta prática: quantas fraudes são encontradas se só uma parte das transações puder ser revisada. As definições estão na [seção 2.6](capitulos/2-fundamentacao.md).

### 4.7 Medida da variação

O erro informado é o desvio-padrão amostral entre os 10 treinos de cada modelo. No teste, cada treino é medido em um *fold* diferente, e a variação das transações se soma à do modelo. Na validação, os 10 são medidos nas mesmas transações, e resta só a variação do modelo.

### 4.8 Escolha, modelo final e comparação

É escolhido o modelo de maior PR-AUC média no teste. O modelo final é treinado em todo o período de treino/teste e medido uma única vez na validação; como há um só treino, o resultado não tem erro.

A vantagem do escolhido sobre os demais é avaliada pela diferença em cada *fold*, com o teste *t* corrigido para reamostragem [[12]](#ref-12). São três comparações, e os valores-*p* recebem o ajuste de Holm [[18]](#ref-18). O nível de significância é de 5%.

A importância de cada variável no modelo escolhido é medida por permutação [[6]](#ref-6): os seus valores são embaralhados no teste, e registra-se a queda da PR-AUC. Como as três variáveis do passado da conta de destino são correlacionadas, elas são embaralhadas também em conjunto.

### 4.9 Validação externa

Os 10 treinos de cada modelo são aplicados ao MoMTSim sem novo treino e com o mesmo corte. Nessa base, mais da metade das transações é fraude, e a PR-AUC não se compara à do PaySim. A medida principal é a ROC-AUC.

No MoMTSim, toda fraude é uma transferência. Um modelo que só reconhecesse o tipo da transação já teria ROC-AUC alta, sem distinguir a transferência fraudulenta da legítima. Há, por isso, dois controles: a regra "toda transferência é fraude" e a ROC-AUC calculada só entre as transferências.

## 5. Resultados

### 5.1 Variáveis de entrada

![Figura 2: fraudes e transações legítimas nas variáveis de entrada](figuras/fig-2-variaveis.png)

**Figura 2.** Fraudes e transações legítimas no período de treino/teste. (a) Só transferências e saques têm fraude. (b) As fraudes são constantes ao longo do dia, enquanto as legítimas quase desaparecem de madrugada. (c) As fraudes têm valores maiores. (d) No PaySim, a transferência fraudulenta vai, em regra, para uma conta que nunca recebeu nada; no MoMTSim, isso não ocorre. No painel (d), a linha das fraudes do PaySim se reduz a um ponto porque os percentis de 5 a 95 são todos zero.

Entre 3h e 5h, quase uma em cada cinco transações é fraude. Das 2.215 transferências fraudulentas, 2.210 vão para uma conta sem passado; entre as legítimas, são 54.323 em 473.884. As três informações descrevem comportamentos do fraudador simulado.

![Figura 3: informação e redundância das variáveis](figuras/fig-3-relacoes.png)

**Figura 3.** (a) ROC-AUC de cada variável sozinha e (b) correlação entre as variáveis. O tipo é a variável que mais separa no conjunto todo. Entre transferências e saques, onde a decisão é difícil, o passado da conta de destino passa à frente. A quantidade e o valor já recebidos têm correlação de 0,98 e são quase a mesma informação.

**Tabela 5.** ROC-AUC de cada variável sozinha. Em negrito, o melhor valor de cada coluna.

| Variável | Todas as transações | Só transferências e saques |
|---|---|---|
| Valor | 0,783 | 0,674 |
| Tipo | **0,849** | 0,654 |
| Hora do dia | 0,733 | 0,747 |
| Transações já recebidas | 0,616 | 0,769 |
| Valor já recebido | 0,619 | **0,773** |
| Horas desde a última | 0,579 | 0,712 |

Fonte: [`variaveis.csv`](dados/variaveis.csv). A medida descreve os dados e não envolve treino; por isso não tem erro.

### 5.2 Técnicas de treino

![Figura 4: efeito de cada técnica no teste](figuras/fig-4-tecnicas.png)

**Figura 4.** Mudança na PR-AUC do teste com cada técnica. Ponto: média de 10 *folds*; barra: desvio-padrão. O preparo transforma a regressão logística. Retirar os pesos de classe aumenta a média dos quatro modelos, com ganho pequeno na regressão logística e no LightGBM.

**Tabela 6.** PR-AUC com cada técnica. Média ± desvio-padrão entre 10 treinos. Em negrito, o melhor valor de cada modelo.

| Modelo | Técnica | Treino | Teste | Validação |
|---|---|---|---|---|
| Regressão logística | Com pesos de classe | 0,013 ± 0,001 | 0,014 ± 0,004 | 0,149 ± 0,002 |
| Regressão logística | Com preparo e pesos | 0,230 ± 0,005 | 0,231 ± 0,025 | 0,371 ± 0,003 |
| Regressão logística | Com preparo, sem pesos | **0,235 ± 0,008** | **0,236 ± 0,023** | **0,392 ± 0,006** |
| Random Forest | Com pesos de classe | 0,925 ± 0,021 | 0,296 ± 0,019 | **0,428 ± 0,007** |
| Random Forest | Sem pesos | **0,999 ± 0,001** | **0,329 ± 0,017** | 0,413 ± 0,011 |
| XGBoost | Com pesos de classe | 0,451 ± 0,008 | 0,407 ± 0,019 | **0,561 ± 0,003** |
| XGBoost | Sem pesos | **0,519 ± 0,005** | **0,465 ± 0,018** | 0,501 ± 0,009 |
| LightGBM | Com pesos de classe | 0,518 ± 0,007 | 0,439 ± 0,022 | **0,508 ± 0,013** |
| LightGBM | Sem pesos | **0,649 ± 0,007** | **0,445 ± 0,021** | 0,452 ± 0,015 |

Fonte: [`medidas.csv`](dados/medidas.csv).

Sem o preparo, a regressão logística quase não detecta fraudes: a PR-AUC do teste é de 0,014 ± 0,004. A limitação estava na forma dos dados, e não só no modelo. Pela regra da seção 4.3, os quatro modelos seguem sem pesos de classe, e a regressão logística, com o preparo.

A validação nem sempre concorda com o teste. Nela, os três modelos de árvore têm média maior com os pesos. A escolha não foi alterada, porque a validação deixaria de ser independente. A diferença é discutida na seção 6.

### 5.3 Desempenho dos modelos

![Figura 5: desempenho dos modelos em treino, teste e validação](figuras/fig-5-modelos.png)

**Figura 5.** (a) PR-AUC, (b) ROC-AUC e (c) índice de Brier por modelo. Ponto: média de 10 treinos; barra: desvio-padrão, por vezes menor que o ponto. O Random Forest tem a maior distância entre treino e teste, sinal de sobreajuste.

**Tabela 7.** Desempenho no treino. Média ± desvio-padrão entre 10 treinos. Em negrito, o melhor valor de cada coluna.

| Modelo | PR-AUC | ROC-AUC | Índice de Brier | MCC |
|---|---|---|---|---|
| Regressão logística | 0,235 ± 0,008 | 0,950 ± 0,0003 | 0,143 ± 0,007 | 0,300 ± 0,012 |
| Random Forest | **0,999 ± 0,001** | **1,000 ± 0,000001** | **0,614 ± 0,002** | **0,677 ± 0,003** |
| XGBoost | 0,519 ± 0,005 | 0,988 ± 0,0002 | 0,368 ± 0,005 | 0,563 ± 0,007 |
| LightGBM | 0,649 ± 0,007 | 0,998 ± 0,0002 | 0,444 ± 0,005 | 0,615 ± 0,004 |

**Tabela 8.** Desempenho no teste (validação cruzada). Média ± desvio-padrão entre 10 treinos. Em negrito, o melhor valor de cada coluna.

| Modelo | PR-AUC | ROC-AUC | Índice de Brier | MCC |
|---|---|---|---|---|
| Regressão logística | 0,236 ± 0,023 | 0,949 ± 0,004 | 0,143 ± 0,019 | 0,308 ± 0,025 |
| Random Forest | 0,329 ± 0,017 | 0,892 ± 0,007 | 0,152 ± 0,033 | 0,444 ± 0,017 |
| XGBoost | **0,465 ± 0,018** | **0,973 ± 0,002** | **0,331 ± 0,015** | **0,517 ± 0,015** |
| LightGBM | 0,445 ± 0,021 | 0,970 ± 0,003 | 0,313 ± 0,021 | 0,502 ± 0,021 |

**Tabela 9.** Desempenho na validação. Média ± desvio-padrão entre 10 treinos. Em negrito, o melhor valor de cada coluna.

| Modelo | PR-AUC | PR-AUC, proporção do teste | ROC-AUC | Índice de Brier | MCC |
|---|---|---|---|---|---|
| Regressão logística | 0,392 ± 0,006 | 0,192 ± 0,009 | 0,952 ± 0,0002 | 0,197 ± 0,004 | 0,402 ± 0,007 |
| Random Forest | 0,413 ± 0,011 | 0,160 ± 0,013 | 0,903 ± 0,002 | 0,220 ± 0,013 | 0,433 ± 0,006 |
| XGBoost | **0,501 ± 0,009** | **0,237 ± 0,013** | **0,973 ± 0,0004** | **0,275 ± 0,013** | **0,456 ± 0,006** |
| LightGBM | 0,452 ± 0,015 | 0,185 ± 0,017 | 0,968 ± 0,001 | 0,157 ± 0,026 | 0,436 ± 0,006 |

Fonte das Tabelas 7 a 9: [`medidas.csv`](dados/medidas.csv). Um sorteio tem PR-AUC de 0,0008 no teste e de 0,0059 na validação.

O XGBoost tem a maior PR-AUC média no teste e é o modelo escolhido. A sua PR-AUC parece subir na validação, mas a comparação direta engana, porque a fraude é mais comum nela. Com a mesma proporção de fraudes, o valor cai de 0,465 ± 0,018 para 0,237 ± 0,013.

**Tabela 10.** Diferença de PR-AUC entre o XGBoost e os demais no teste. Média ± desvio-padrão entre 10 *folds*, e valor-*p* corrigido.

| Comparação | Diferença | *p* |
|---|---|---|
| XGBoost − Regressão logística | 0,230 ± 0,010 | < 0,001 |
| XGBoost − Random Forest | 0,137 ± 0,020 | < 0,001 |
| XGBoost − LightGBM | 0,020 ± 0,006 | < 0,001 |

Fonte: [`comparacao.csv`](dados/comparacao.csv). As três diferenças são significativas.

**Modelo final.** Treinado com os 10 *folds* e medido uma vez na validação, o XGBoost tem PR-AUC de 0,502 e ROC-AUC de 0,973. Ele encontra 1.609 das 3.764 fraudes, com 1.726 alertas falsos. É um único treino, e por isso o resultado não tem erro.

### 5.4 Alertas e erros

![Figura 6: precisão e recall para todos os cortes](figuras/fig-6-precisao-recall.png)

**Figura 6.** Precisão e *recall* em todos os cortes. Linha: média de 10 treinos; faixa: desvio-padrão. No teste, o XGBoost encontra cerca de 20% das fraudes quase sem alerta falso. A partir de 40% de *recall*, a precisão cai depressa.

**Tabela 11.** Precisão, *recall* e F1 no corte de cada treino. Média ± desvio-padrão entre 10 treinos. Em negrito, o melhor valor de cada coluna.

| Modelo, teste | Precisão | Recall | F1 |
|---|---|---|---|
| Regressão logística | 35,07% ± 3,01% | 27,18% ± 2,55% | 0,306 ± 0,025 |
| Random Forest | 53,99% ± 3,74% | 36,71% ± 1,53% | 0,436 ± 0,015 |
| XGBoost | **66,17% ± 1,81%** | **40,39% ± 1,81%** | **0,501 ± 0,016** |
| LightGBM | 65,06% ± 3,53% | 38,91% ± 2,58% | 0,486 ± 0,022 |

| Modelo, validação | Precisão | Recall | F1 |
|---|---|---|---|
| Regressão logística | **54,08% ± 2,14%** | 30,28% ± 0,54% | 0,388 ± 0,005 |
| Random Forest | 48,78% ± 1,14% | 39,04% ± 0,53% | 0,434 ± 0,005 |
| XGBoost | 49,14% ± 1,60% | **42,83% ± 0,59%** | **0,457 ± 0,005** |
| LightGBM | 46,24% ± 0,47% | 41,63% ± 0,97% | 0,438 ± 0,006 |

**Tabela 12.** Matriz de confusão no teste (um *fold*). Média ± desvio-padrão entre 10 treinos; percentual sobre todas as transações do conjunto.

| Modelo | VP | FN | FP | VN |
|---|---|---|---|---|
| Regressão logística | 120,9 ± 11,2 (0,021% ± 0,002%) | 324,0 ± 12,3 (0,057% ± 0,002%) | 224,8 ± 24,9 (0,039% ± 0,004%) | 571.920,0 ± 492,9 (99,883% ± 0,005%) |
| Random Forest | 163,3 ± 6,5 (0,029% ± 0,001%) | 281,6 ± 7,9 (0,049% ± 0,001%) | 140,6 ± 23,8 (0,025% ± 0,004%) | 572.004,2 ± 502,3 (99,898% ± 0,004%) |
| XGBoost | 179,7 ± 8,1 (0,031% ± 0,001%) | 265,2 ± 8,5 (0,046% ± 0,001%) | 92,0 ± 7,9 (0,016% ± 0,001%) | 572.052,8 ± 502,1 (99,906% ± 0,002%) |
| LightGBM | 173,1 ± 11,3 (0,030% ± 0,002%) | 271,8 ± 12,1 (0,047% ± 0,002%) | 93,8 ± 17,7 (0,016% ± 0,003%) | 572.051,0 ± 489,4 (99,906% ± 0,003%) |

**Tabela 13.** Matriz de confusão na validação. Média ± desvio-padrão entre 10 treinos; percentual sobre todas as transações do conjunto.

| Modelo | VP | FN | FP | VN |
|---|---|---|---|---|
| Regressão logística | 1.139,6 ± 20,3 (0,179% ± 0,003%) | 2.624,4 ± 20,3 (0,412% ± 0,003%) | 971,2 ± 91,0 (0,153% ± 0,014%) | 631.987,8 ± 91,0 (99,256% ± 0,014%) |
| Random Forest | 1.469,3 ± 20,1 (0,231% ± 0,003%) | 2.294,7 ± 20,1 (0,360% ± 0,003%) | 1.544,2 ± 76,0 (0,243% ± 0,012%) | 631.414,8 ± 76,0 (99,166% ± 0,012%) |
| XGBoost | 1.612,0 ± 22,3 (0,253% ± 0,004%) | 2.152,0 ± 22,3 (0,338% ± 0,004%) | 1.672,2 ± 118,4 (0,263% ± 0,019%) | 631.286,8 ± 118,4 (99,146% ± 0,019%) |
| LightGBM | 1.567,1 ± 36,6 (0,246% ± 0,006%) | 2.196,9 ± 36,6 (0,345% ± 0,006%) | 1.821,9 ± 45,7 (0,286% ± 0,007%) | 631.137,1 ± 45,7 (99,123% ± 0,007%) |

Fraude é o caso positivo. No teste, o XGBoost encontra 40,39% ± 1,81% das fraudes, com precisão de 66,17% ± 1,81%.

**Tabela 14.** *Recall* no teste quando só uma parte das transações é revisada, das mais suspeitas para as menos. Média ± desvio-padrão entre 10 treinos. Em negrito, o melhor valor de cada coluna.

| Modelo | 0,1% revisado | 0,5% revisado | 1% revisado |
|---|---|---|---|
| Regressão logística | 31,58% ± 1,92% | 48,28% ± 1,12% | 57,63% ± 1,59% |
| Random Forest | 43,88% ± 1,56% | 60,53% ± 1,21% | 67,46% ± 1,75% |
| XGBoost | **48,59% ± 1,86%** | **66,01% ± 1,96%** | **76,19% ± 1,21%** |
| LightGBM | 47,38% ± 1,77% | 64,71% ± 1,43% | 75,03% ± 1,64% |

Fonte das Tabelas 11 a 14: [`medidas.csv`](dados/medidas.csv). Os pontos da Figura 6 estão em [`curvas_pr.csv`](dados/curvas_pr.csv).

### 5.5 Importância das variáveis

![Figura 7: importância das variáveis no modelo escolhido](figuras/fig-7-importancia.png)

**Figura 7.** Queda da PR-AUC do teste quando os valores de uma variável são embaralhados. Barra: média de 10 treinos; traço: desvio-padrão. Sem o valor, o modelo perde quase toda a capacidade de detecção; sem o tipo, a maior parte dela.

**Tabela 15.** Queda da PR-AUC do XGBoost no teste. Média ± desvio-padrão entre 10 treinos.

| Variável embaralhada | Queda da PR-AUC |
|---|---|
| Valor | 0,445 ± 0,015 |
| Tipo | 0,400 ± 0,021 |
| Hora do dia | 0,330 ± 0,017 |
| As três do destino, juntas | 0,252 ± 0,012 |
| Horas desde a última | 0,118 ± 0,009 |
| Valor já recebido | 0,100 ± 0,013 |
| Transações já recebidas | 0,078 ± 0,009 |

Fonte: [`importancia.csv`](dados/importancia.csv). As três variáveis do destino parecem pouco importantes uma a uma, porque cada uma substitui em parte as outras. Juntas, a queda é de 0,252 ± 0,012.

<a id="sec-quantidade"></a>

### 5.6 Quantidade de transações legítimas no treino

![Figura 8: PR-AUC e quantidade de transações legítimas no treino](figuras/fig-8-quantidade-de-legitimas.png)

**Figura 8.** PR-AUC do XGBoost conforme a parcela de transações legítimas no treino. Linha: média de 10 treinos; faixa: desvio-padrão. Com mais legítimas, a média sobe no teste e cai na validação.

**Tabela 16.** PR-AUC do XGBoost por parcela de legítimas no treino. Média ± desvio-padrão entre 10 treinos. Em negrito, o melhor valor de cada coluna.

| Legítimas usadas | Treino | Teste | Validação |
|---|---|---|---|
| 1% | **0,527 ± 0,024** | 0,429 ± 0,023 | **0,548 ± 0,016** |
| 3% | 0,523 ± 0,011 | 0,454 ± 0,019 | 0,525 ± 0,008 |
| 10% | 0,519 ± 0,005 | 0,465 ± 0,018 | 0,501 ± 0,009 |
| 30% | 0,516 ± 0,003 | **0,473 ± 0,015** | 0,465 ± 0,008 |

Fonte: [`medidas.csv`](dados/medidas.csv). A parcela de 10% foi fixada antes dos treinos e não foi alterada por este resultado.

<a id="sec-saldos"></a>

### 5.7 Efeito das colunas de saldo

Uma regra de uma linha, sem modelo, mostra o vazamento: marcar como fraude toda transferência ou saque de valor igual ao saldo da conta de origem.

**Tabela 17.** Regra "valor igual ao saldo". Percentual sobre todas as transações do conjunto.

| Conjunto | VP | FN | FP | VN |
|---|---|---|---|---|
| Treino/teste | 4.361 (0,076%) | 88 (0,002%) | 0 (0,000%) | 5.721.448 (99,922%) |
| Validação | 3.673 (0,577%) | 91 (0,014%) | 0 (0,000%) | 632.959 (99,409%) |

Fonte: [`regra_do_saldo.csv`](dados/regra_do_saldo.csv). A regra encontra 8.034 das 8.213 fraudes, sem alerta falso. Não há treino, e por isso não há erro.

![Figura 9: PR-AUC por conjunto de variáveis](figuras/fig-9-conjuntos-de-variaveis.png)

**Figura 9.** PR-AUC por conjunto de variáveis. Ponto: média de 10 treinos; barra: desvio-padrão. Com os saldos, os três modelos de árvore chegam perto de 1, o que reproduz o resultado da versão anterior deste estudo.

**Tabela 18.** PR-AUC no teste por conjunto de variáveis. Média ± desvio-padrão entre 10 treinos.

| Conjunto | Regressão logística | Random Forest | XGBoost | LightGBM |
|---|---|---|---|---|
| Básico: valor e tipo | 0,011 ± 0,003 | 0,129 ± 0,016 | 0,007 ± 0,001 | 0,175 ± 0,012 |
| Histórico (principal) | 0,014 ± 0,004 | 0,296 ± 0,019 | 0,407 ± 0,019 | 0,439 ± 0,022 |
| Histórico e par do golpe | 0,328 ± 0,166 | 0,635 ± 0,052 | 0,751 ± 0,011 | 0,734 ± 0,009 |
| Com saldos (vazamento) | 0,509 ± 0,028 | 0,994 ± 0,004 | 0,995 ± 0,004 | 0,995 ± 0,004 |

Fonte: [`sem_saldos_cv10.csv`](dados/sem_saldos_cv10.csv). Este experimento foi feito antes do estudo das técnicas, com pesos de classe e sem o preparo; os seus valores se comparam entre si, e não com os da Tabela 8. O conjunto "par do golpe" acrescenta um indicador de que já houve, na mesma hora, uma transferência de valor igual. Ele ajuda muito, mas explora o modo como o simulador monta o golpe, e ficou fora do modelo principal.

### 5.8 Validação externa

![Figura 10: validação externa no MoMTSim](figuras/fig-10-validacao-externa.png)

**Figura 10.** ROC-AUC no MoMTSim. Ponto: média de 10 treinos; barra: desvio-padrão. Com todas as transações, nenhuma média alcança a da regra que marca toda transferência como fraude. Só entre transferências, os três modelos de árvore superam o sorteio por pouco.

**Tabela 19.** Desempenho no MoMTSim. Média ± desvio-padrão entre 10 treinos. Em negrito, o melhor valor de cada coluna.

| Modelo | ROC-AUC, todas | ROC-AUC, só transferências | PR-AUC | MCC |
|---|---|---|---|---|
| Regressão logística | 0,902 ± 0,001 | 0,352 ± 0,005 | 0,852 ± 0,002 | 0,072 ± 0,015 |
| Random Forest | 0,496 ± 0,049 | 0,571 ± 0,063 | 0,547 ± 0,043 | 0,033 ± 0,005 |
| XGBoost | 0,854 ± 0,021 | 0,603 ± 0,018 | 0,835 ± 0,023 | 0,046 ± 0,005 |
| LightGBM | 0,816 ± 0,059 | **0,638 ± 0,048** | 0,827 ± 0,044 | 0,034 ± 0,009 |
| *Regra "toda transferência é fraude"* | **0,930** | 0,500 | **0,889** | **0,875** |

**Tabela 20.** Matriz de confusão no MoMTSim. Média ± desvio-padrão entre 10 treinos; percentual sobre todas as transações.

| Modelo | VP | FN | FP | VN |
|---|---|---|---|---|
| Regressão logística | 29.494,1 ± 11.612,8 (0,698% ± 0,275%) | 2.203.623,9 ± 11.612,8 (52,145% ± 0,275%) | 1.463,6 ± 902,4 (0,035% ± 0,021%) | 1.991.376,4 ± 902,4 (47,122% ± 0,021%) |
| Random Forest | 6.383,6 ± 1.818,3 (0,151% ± 0,043%) | 2.226.734,4 ± 1.818,3 (52,692% ± 0,043%) | 431,8 ± 95,5 (0,010% ± 0,002%) | 1.992.408,2 ± 95,5 (47,147% ± 0,002%) |
| XGBoost | 11.757,4 ± 2.057,3 (0,278% ± 0,049%) | 2.221.360,6 ± 2.057,3 (52,565% ± 0,049%) | 476,4 ± 47,2 (0,011% ± 0,001%) | 1.992.363,6 ± 47,2 (47,146% ± 0,001%) |
| LightGBM | 7.013,1 ± 3.035,0 (0,166% ± 0,072%) | 2.226.104,9 ± 3.035,0 (52,677% ± 0,072%) | 397,8 ± 65,4 (0,009% ± 0,002%) | 1.992.442,2 ± 65,4 (47,148% ± 0,002%) |
| *Regra "toda transferência é fraude"* | 2.233.118 (52,843%) | 0 (0,000%) | 277.829 (6,574%) | 1.715.011 (40,583%) |

Fonte das Tabelas 19 e 20: [`validacao_externa.csv`](dados/validacao_externa.csv).

## 6. Discussão

A primeira questão era quanto da fraude pode ser detectado sem as colunas de saldo. A resposta é: uma parte. No corte escolhido, o XGBoost encontra 40,39% ± 1,81% das fraudes do teste, e a precisão de 66,17% ± 1,81% indica que cerca de um alerta em cada três é falso. Se 1% das transações puder ser revisado, o modelo coloca 76,19% ± 1,21% das fraudes nessa parcela. É um resultado muito acima do sorteio e muito abaixo do 0,9987 publicado antes.

A comparação entre períodos exige cuidado. A PR-AUC do XGBoost na validação, de 0,501 ± 0,009, sugere um modelo estável, mas esse valor se beneficia da proporção maior de fraudes. Com a proporção do teste, ela é de 0,237 ± 0,013, cerca de metade da obtida no teste. A ROC-AUC, por sua vez, não mudou. O modelo continua separando bem a maioria das transações, mas perde qualidade no topo da lista, onde estão os alertas.

Uma explicação possível está na hora do dia. No período de treino/teste, às 11h, 0,04% das transações são fraude; na validação, 1,23%. Às 4h, a proporção pouco muda: 20,60% e 23,99% ([`periodos.csv`](dados/periodos.csv)). O modelo aprende que o dia é seguro, e isso deixa de valer. A explicação é coerente com a Figura 8, em que mais transações legítimas no treino melhoram o teste e pioram a validação, e com o efeito dos pesos de classe na Tabela 6. O estudo não testou essa hipótese diretamente.

A segunda questão tratava das informações que sustentam a detecção. O valor e o tipo são as mais importantes, seguidos da hora e do passado da conta de destino (Tabela 15). O estudo das variáveis mostra a origem disso: a fraude simulada ocorre só em transferências e saques, tem ritmo constante durante a madrugada, quando quase não há outras transações, e usa contas de destino novas. São regras do simulador, que o modelo reconstrói a partir dos dados.

A terceira questão era se o aprendizado vale em outra base. Vale pouco. No MoMTSim, as ROC-AUC médias em todas as transações ficam abaixo dos 0,930 da regra fixa (Tabela 19). Entre transferências, a maior é a do LightGBM, 0,638 ± 0,048, e a do XGBoost é de 0,603 ± 0,018: acima do sorteio, mas longe dos valores obtidos no PaySim. A da regressão logística, de 0,352 ± 0,005, fica abaixo dele. A Figura 2(d) mostra uma causa: no PaySim, a conta que recebe a transferência fraudulenta é nova; no MoMTSim, ela já recebeu 68 transações, na mediana. O sinal aprendido em uma simulação não existe na outra.

## 7. Limitações

As duas bases são simulações, e nenhum resultado prevê o desempenho em pagamentos reais. A validação externa também não separa as causas da queda: as moedas não foram convertidas, a proporção de fraudes é cerca de 400 vezes maior e o comportamento do fraudador é outro.

A ordem das decisões tem ressalvas. O estudo das variáveis, as duas técnicas, o corte e parte das métricas foram definidos depois de conhecidos os resultados de uma primeira versão sem os saldos, inclusive os da validação. A regra de adoção usa só o teste e foi escrita antes dos novos treinos. A regra da validação externa foi escrita depois de observar a distribuição da base e antes de medir qualquer modelo nela.

O corte de cada treino vem das previsões dos outros nove *folds*, mas os modelos que as produziram usaram no treino o *fold* avaliado. Pode restar, por isso, uma pequena dependência nas medidas que usam o corte. A PR-AUC e a ROC-AUC não são afetadas.

Por fim, os hiperparâmetros foram escolhidos na versão anterior, com os saldos, e podem não ser os melhores aqui.

## 8. Conclusão

Sem as colunas que revelam a resposta, a detecção de fraude no PaySim é parcial. O XGBoost obtém PR-AUC de 0,465 ± 0,018 no teste e de 0,501 ± 0,009 na validação, e a segunda cai para 0,237 ± 0,013 quando a proporção de fraudes é igualada. O valor de 0,9987 publicado antes vinha dos saldos, que uma regra de uma linha explora sem modelo. Em outra simulação, com todas as transações, nenhum modelo supera, em média, a regra "toda transferência é fraude". O desempenho medido em uma base simulada descreve o simulador, e não a fraude real.

## Disponibilidade dos dados e do código

As medidas de cada treino estão em [`dados/`](dados/), e as figuras são geradas por [`figuras.py`](figuras.py). As duas bases são públicas [[2]](#ref-2) [[3]](#ref-3) e não são redistribuídas aqui. O *notebook* com a análise completa e o código de treinamento estão em repositório privado.

## Referências

1. <a id="ref-1"></a>Lopez-Rojas, E. A.; Elmir, A.; Axelsson, S. (2016). *PaySim: a financial mobile money simulator for fraud detection*. 28th European Modeling and Simulation Symposium (EMSS), 249–255. [msc-les.org](https://msc-les.org/proceedings/emss/emss2016/emss2016_249.html)
2. <a id="ref-2"></a>Lopez-Rojas, E. A. *Synthetic financial datasets for fraud detection* (PaySim). [Kaggle](https://www.kaggle.com/datasets/ealaxi/paysim1)
3. <a id="ref-3"></a>Azamuke, D.; Katarahweire, M.; Bainomugisha, E. (2025). *A labeled synthetic mobile money transaction dataset*. Data in Brief, 60, 111534. [doi:10.1016/j.dib.2025.111534](https://doi.org/10.1016/j.dib.2025.111534). Dados: [Mendeley Data, versão 2](https://data.mendeley.com/datasets/zhj366m53p/2)
4. <a id="ref-4"></a>Kaufman, S. et al. (2012). *Leakage in data mining: formulation, detection, and avoidance*. ACM Transactions on Knowledge Discovery from Data, 6(4), 15. [doi:10.1145/2382577.2382579](https://doi.org/10.1145/2382577.2382579)
5. <a id="ref-5"></a>Cox, D. R. (1958). *The regression analysis of binary sequences*. Journal of the Royal Statistical Society, Series B, 20(2), 215–232. [doi:10.1111/j.2517-6161.1958.tb00292.x](https://doi.org/10.1111/j.2517-6161.1958.tb00292.x)
6. <a id="ref-6"></a>Breiman, L. (2001). *Random forests*. Machine Learning, 45(1), 5–32. [doi:10.1023/A:1010933404324](https://doi.org/10.1023/A:1010933404324)
7. <a id="ref-7"></a>Chen, T.; Guestrin, C. (2016). *XGBoost: a scalable tree boosting system*. KDD 2016. [arXiv:1603.02754](https://arxiv.org/abs/1603.02754)
8. <a id="ref-8"></a>Ke, G. et al. (2017). *LightGBM: a highly efficient gradient boosting decision tree*. NeurIPS 30. [papers.nips.cc](https://papers.nips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree)
9. <a id="ref-9"></a>Elkan, C. (2001). *The foundations of cost-sensitive learning*. IJCAI-01, 973–977. [ijcai.org](https://www.ijcai.org/proceedings/2001/133)
10. <a id="ref-10"></a>Dal Pozzolo, A. et al. (2015). *Calibrating probability with undersampling for unbalanced classification*. IEEE Symposium Series on Computational Intelligence, 159–166. [doi:10.1109/SSCI.2015.33](https://doi.org/10.1109/SSCI.2015.33)
11. <a id="ref-11"></a>Kohavi, R. (1995). *A study of cross-validation and bootstrap for accuracy estimation and model selection*. IJCAI-95, 1137–1144. [ijcai.org](https://www.ijcai.org/proceedings/1995/147)
12. <a id="ref-12"></a>Nadeau, C.; Bengio, Y. (2003). *Inference for the generalization error*. Machine Learning, 52(3), 239–281. [doi:10.1023/A:1024068626366](https://doi.org/10.1023/A:1024068626366)
13. <a id="ref-13"></a>Saito, T.; Rehmsmeier, M. (2015). *The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets*. PLOS ONE, 10(3), e0118432. [doi:10.1371/journal.pone.0118432](https://doi.org/10.1371/journal.pone.0118432)
14. <a id="ref-14"></a>Fawcett, T. (2006). *An introduction to ROC analysis*. Pattern Recognition Letters, 27(8), 861–874. [doi:10.1016/j.patrec.2005.10.010](https://doi.org/10.1016/j.patrec.2005.10.010)
15. <a id="ref-15"></a>Chicco, D.; Jurman, G. (2020). *The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation*. BMC Genomics, 21, 6. [doi:10.1186/s12864-019-6413-7](https://doi.org/10.1186/s12864-019-6413-7)
16. <a id="ref-16"></a>Brier, G. W. (1950). *Verification of forecasts expressed in terms of probability*. Monthly Weather Review, 78(1), 1–3. [doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2](https://doi.org/10.1175/1520-0493%281950%29078%3C0001:VOFEIT%3E2.0.CO;2)
17. <a id="ref-17"></a>Pedregosa, F. et al. (2011). *Scikit-learn: machine learning in Python*. Journal of Machine Learning Research, 12, 2825–2830. [jmlr.org](https://jmlr.org/papers/v12/pedregosa11a.html)
18. <a id="ref-18"></a>Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org](https://www.jstor.org/stable/4615733)
19. <a id="ref-19"></a>Cawley, G. C.; Talbot, N. L. C. (2010). *On over-fitting in model selection and subsequent selection bias in performance evaluation*. Journal of Machine Learning Research, 11, 2079–2107. [jmlr.org](https://jmlr.org/papers/v11/cawley10a.html)

---

> O código-fonte está em repositório privado. Para uma demonstração, entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandomarciano/).
