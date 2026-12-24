# Fraud Detection

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

> Deteccao de fraudes em transacoes financeiras com Machine Learning, validacao cruzada estratificada e analise em 6,3 milhoes de transacoes.

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)](https://scikit-learn.org/)

---

## Sobre o Projeto

Sistema de deteccao de fraudes construido sobre o dataset **PaySim** (6,3 milhoes de transacoes financeiras simuladas). Aborda um dos maiores desafios de pagamentos digitais: identificar fraudes em cenario de extremo desbalanceamento de classes (apenas 0,13% de fraude).

### Contexto

- **R$ 1,8 bilhao** em perdas por fraude no PIX reportadas ate meados de 2022
- **50 mil+ casos mensais** de fraude em pagamentos instantaneos
- Sistemas baseados em regras nao acompanham o volume e a velocidade das transacoes

### Como o projeto evoluiu

1. **Baseline honesto** — comecei corrigindo os modelos de arvore para o desbalanceamento
   extremo (`class_weight` / `scale_pos_weight`); sem isso, "99,87% de acuracia" escondia
   deteccao praticamente zero.
2. **Metrica certa** — adotei a **PR-AUC** como metrica primaria (accuracy e ate ROC-AUC
   enganam com 0,13% de fraude).
3. **Analises de robustez** — concordancia entre modelos (quadrant), fila operacional
   (queue emulation) e sensibilidade da PR-AUC ao tamanho do split.
4. **Escala** — rodei o pipeline no **dataset completo (6,3M)** para numeros reais, nao de amostra.
5. **Eficiencia de dados** — a learning curve mostrou que o sinal e aprendivel com **~30 fraudes**;
   os 6,3M sao redundantes.

---

## Resultados

Executado no **dataset completo** (6.362.620 transacoes, 0,129% fraude; treino 5.090.096 /
teste 1.272.524) em 2026-04-06. Metrica primaria: **PR-AUC**. A repeticao no Kaggle em 2026-07-25 deu
o mesmo nos modelos de arvore, com diferenca de no maximo 0,0001 na PR-AUC.

Entre colchetes, o intervalo de confianca de 95%.

### Comparacao de Modelos (validacao cruzada 5-fold)

| Modelo | PR-AUC (media ± desvio) | IC 95% |
|--------|:-----------------------:|:------:|
| **Random Forest** | **0,9978 ± 0,0010** | [0,9965; 0,9990] |
| XGBoost | 0,9972 ± 0,0014 | [0,9954; 0,9990] |
| LightGBM | 0,9967 ± 0,0015 | [0,9949; 0,9985] |
| Logistic Regression | 0,5487 ± 0,0107 | [0,5353; 0,5620] |

Em PR-AUC, os tres modelos de arvore empatam dentro do erro.

### Teste hold-out (1.272.524 transacoes, 1.643 fraudes)

O **Random Forest** chega a PR-AUC **0,9987** [0,9950; 0,9997] e ROC-AUC 0,9998 [0,9978; 1,0000].
Com o limiar padrao de 0,5:

| Modelo | Precisao | Recall | F1 |
|--------|----------|--------|----|
| Random Forest | 96,24% [95,23; 97,05] | **99,82%** [99,46; 99,94] | 0,9800 [0,9746; 0,9842] |
| XGBoost | 97,91% [97,11; 98,49] | 99,76% [99,38; 99,91] | 0,9882 [0,9839; 0,9914] |
| LightGBM | **99,09%** [98,51; 99,45] | 99,76% [99,38; 99,91] | **0,9942** [0,9910; 0,9963] |
| Logistic Regression | 4,08% [3,89; 4,29] | 91,91% [90,49; 93,13] | 0,0782 [0,0746; 0,0820] |

**Matriz de confusao.** Fraude = positivo. O percentual e sobre todas as 1.272.524 transacoes do teste,
entao cada linha da tabela soma 100%.

| Modelo | TP | FN | FP | TN |
|--------|----|----|----|----|
| Random Forest | 1.640 [1.634; 1.642] (0,1289% [0,1284; 0,1290]) | 3 [1; 9] (0,0002% [0,0001; 0,0007]) | 64 ± 16 (0,005% ± 0,001%) | 1.270.817 ± 16 (99,866% ± 0,001%) |
| XGBoost | 1.639 [1.633; 1.641] (0,1288% [0,1283; 0,1290]) | 4 [2; 10] (0,0003% [0,0001; 0,0008]) | 35 ± 12 (0,0028% ± 0,0009%) | 1.270.846 ± 12 (99,8681% ± 0,0009%) |
| LightGBM | 1.639 [1.633; 1.641] (0,1288% [0,1283; 0,1290]) | 4 [2; 10] (0,0003% [0,0001; 0,0008]) | 15 ± 8 (0,0012% ± 0,0006%) | 1.270.866 ± 8 (99,8697% ± 0,0006%) |
| Logistic Regression | 1.510 ± 22 (0,119% ± 0,002%) | 133 ± 22 (0,010% ± 0,002%) | 35.463 ± 364 (2,79% ± 0,03%) | 1.235.418 ± 364 (97,08% ± 0,03%) |

Quando ha menos de 10 casos o erro nao e simetrico, e a celula traz [minimo; maximo] no lugar do ±.
Os modelos de arvore deixam passar 3 ou 4 fraudes; a diferenca esta nos alertas falsos, e nisso o
LightGBM e o melhor.

### Metricas de Destaque

- A **Logistic Regression** ilustra o ponto central: no 10-fold, ROC-AUC de 0,9839 ± 0,0070 mas PR-AUC
  de apenas **0,5510 ± 0,0164** — com 0,13% de fraude, accuracy e ate ROC-AUC enganam; so a PR-AUC
  revela a qualidade real.
- **Features engenheiradas dominam:** `amountRatioOrig`, `balanceDeltaOrig`, `errorBalanceOrig`
  (inconsistencia de saldo) pesam mais que os valores brutos.
- **Validacao cruzada estratificada** (5-fold e 10-fold) com media, desvio e intervalo de confianca de 95%.

### Eficiencia de dados — quantas fraudes o modelo realmente precisa?

Learning curve com **conjunto de teste fixo** (1,59M linhas): varia-se **apenas** o tamanho do
treino (subamostragem estratificada, 3 seeds) para isolar o efeito da quantidade de dados.
Resultado: treinando com apenas **31 fraudes**, o Random Forest ja chega a PR-AUC **0,9955 ± 0,0010**
[0,9930; 0,9980]; a partir de 154 fraudes ele fica entre 0,9971 e 0,9975, e o ganho cabe no erro. O
sinal e aprendivel com pouquissimos exemplos. As 8.213 fraudes / 6,3M linhas sao **massivamente
redundantes**, com impacto direto em custo e latencia de re-treino em producao.

Nos dois graficos, a linha e a media de 3 sementes e a faixa vai da menor a maior delas.

![Learning curve — PR-AUC vs numero de fraudes no treino](assets/learning_curve_vs_fraud.png)

![Learning curve — PR-AUC vs tamanho do treino](assets/learning_curve_pr_auc.png)

### Robustez — validacao cruzada 10-fold

| Modelo | PR-AUC | IC 95% | ROC-AUC |
|--------|:------:|:------:|:-------:|
| Random Forest | 0,9962 ± 0,0025 | [0,9944; 0,9980] | 0,9981 ± 0,0013 |
| XGBoost | 0,9977 ± 0,0021 | [0,9962; 0,9991] | 0,9993 ± 0,0006 |
| LightGBM | 0,9971 ± 0,0023 | [0,9955; 0,9988] | 0,9991 ± 0,0009 |
| Logistic Regression | 0,5510 ± 0,0164 | [0,5393; 0,5627] | 0,9839 ± 0,0070 |

O 10-fold confirma o 5-fold. A ordem entre os tres modelos de arvore muda de um para o outro, sinal
de que a diferenca entre eles cabe no erro.

![Comparacao 10-fold entre modelos, com barra de erro](assets/cv10_comparison.png)

*Barrinha = desvio entre os 10 folds.*

> Nota de rigor: com os hiperparametros padrao, XGBoost e LightGBM falhavam em alguns folds por causa
> do desbalanceamento extremo. Com a configuracao ajustada, os 40 treinos (4 modelos x 10 folds)
> terminaram sem falha.

### Validacao temporal — o modelo generaliza para o futuro?

Alem do split aleatorio, reservei o **ultimo periodo** do tempo como **validacao** — dados que
**nunca** entraram no treino nem no teste. Treinando so no passado e avaliando no futuro:

![Generalizacao temporal, com intervalo de confianca de 95%](assets/temporal_validation.png)

- **A fraude e nao-estacionaria:** ~46% das fraudes estao no ultimo decil de tempo (treino 0,08%
  vs validacao 0,33%). Ainda assim, **o sinal generaliza** — ROC-AUC 1,0000 [0,9991; 1,0000] no
  futuro nos tres modelos de arvore.
- **Cuidado metodologico:** PR-AUC **nao** e comparavel entre periodos com taxas base diferentes
  (cresce com a taxa de fraude); usei **ROC-AUC** e **PR-AUC normalizado** para a comparacao justa.
- **O que muda e a taxa, nao a mecanica da fraude:** medidas uma a uma no passado e no futuro, nenhuma
  das 11 features perde poder alem do erro. A mais forte sozinha, `balanceDeltaOrig`, tem ROC-AUC 0,962
  [0,961; 0,963] no passado e 0,969 [0,968; 0,970] no futuro. *(Corrige uma leitura anterior desta pagina,
  que via perda de poder em `errorBalanceOrig`.)*

### Analise de custo — qual threshold usar?

O melhor threshold nao e o de maior PR-AUC, e o de **menor custo esperado**: cada **falso negativo**
custa o **valor real** da fraude que passou (o `amount`); cada **falso positivo** custa a revisao de
um analista. Com custo de revisao de R$30, o ponto otimo pega 772 das 775 fraudes do teste sem nenhum
alerta falso: **recall 99,61%** [98,87; 99,87] e **precisao 100%** [99,50; 100]. O custo minimo e de
R$ 0,95 milhao [0,00; 2,19], e qualquer threshold entre 0,01 e 0,82 custa quase o mesmo: a escolha so e
critica nas pontas da curva (threshold baixo = afogado em falsos positivos; alto = fraude cara passa).

![Curva de custo operacional, com faixa de erro de 95%](assets/cost_curve.png)

### Por que PR-AUC e nao Acuracia?

Em datasets com 99,87% de transacoes legitimas, um modelo que classifica tudo como "nao-fraude" teria 99,87% de acuracia. A PR-AUC avalia especificamente a capacidade do modelo de encontrar fraudes reais (recall) sem gerar excesso de falsos alarmes (precision).

---

## Dataset — PaySim

| Caracteristica | Valor |
|----------------|-------|
| Transacoes | 6.362.620 |
| Atributos | 11 features no modelo (5 originais mantidas + 6 construidas) |
| Fraudes | 8.213 (0,13%) |
| Periodo | 30 dias simulados |
| Tipos | CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER |

**Descoberta relevante:** Fraudes concentram-se em apenas 2 tipos: TRANSFER (0,77%) e CASH_OUT (0,18%). Os demais tipos tem taxa de fraude zero.

---

## Arquitetura do Pipeline

```
Dados Brutos (6.362.620 transacoes, 11 colunas)
  |
  v
Engenharia de Atributos (6 construidas)
  |-- balanceDeltaOrig / balanceDeltaDest   (variacao de saldo origem/destino)
  |-- errorBalanceOrig / errorBalanceDest    (inconsistencia contabil do saldo)
  |-- amountRatioOrig                          (valor / saldo de origem)
  |-- type_encoded                             (tipo de transacao codificado)
  |   descarta: nameOrig, nameDest, step, type bruto, isFlaggedFraud
  |
  v
Split Estratificado Treino/Teste (80/20 -> 5,09M / 1,27M, preserva 0,13% de fraude)
  |
  v
5-Fold Stratified CV no TREINO   (comparacao de modelos por PR-AUC)
  |
  v
Melhor Modelo: Random Forest
  |
  v
Avaliacao no TESTE hold-out (1,27M)   ->   PR-AUC 0,9987 [0,9950; 0,9997]
```

---

## Destaques Tecnicos

- **Desbalanceamento extremo** tratado com metricas adequadas (PR-AUC, nao acuracia)
- **6 atributos construidos** a partir de padroes de saldo e tipo de transacao
- **Otimizacao de memoria** com dtypes ajustados para processar 6,3M de linhas
- **Divisao estratificada** que preserva a proporcao de fraude em treino/teste e em cada fold

---

## Analises Avancadas

### Quadrant Analysis (concordancia entre modelos)

Concordancia/discordancia entre os 4 modelos via predicoes out-of-fold (5-fold).
**Resultado:** os 4 modelos concordam em **96,8%** [96,7; 96,9] das 6.362.620 transacoes. Os
**3,2%** [3,1; 3,3] de discordancia tem mais fraude que a taxa base, e e ai que vale priorizar
revisao humana.

### Queue Emulation (latencia e throughput)

Mede a latencia de inferencia (p50/p95/p99) e o throughput por batch de cada modelo.
**Resultado — velocidade x acuracia:** os tres modelos de arvore empatam em PR-AUC, mas o
RandomForest e o **mais lento**: 19 mil (± menos de 3 mil) transacoes por segundo em lotes de 512, contra
**179 ± 15 mil** do XGBoost e **156 ± 14 mil** do LightGBM (8 a 10 vezes mais rapidos). Para
producao de **alto volume**, um GBDT e a escolha natural.

![Transacoes por segundo de cada modelo, com barra de erro](assets/queue_throughput_bar.png)

*Barrinha = desvio entre 3 repeticoes da medida.*

### PR-AUC Splits Analysis

Sensibilidade da PR-AUC a proporcao treino/teste (50-90%, 3 repeticoes).
**Resultado:** com 300 mil transacoes (388 fraudes), a PR-AUC do RandomForest nao fica abaixo de
**0,9998** em nenhuma das 15 repeticoes, de 50% a 90% dos dados no treino — insensivel ao tamanho do
split (reforca a eficiencia de dados da learning curve).

![PR-AUC vs tamanho do treino, com faixa de erro](assets/splits_prauc.png)

*Faixa = da menor a maior das 3 repeticoes.*

### Explicabilidade (SHAP) — por que cada alerta?

Cada predição é atribuída às features que a empurraram (auditabilidade — o analista precisa saber
*por que* um alerta disparou). Ex.: uma transação que **esvaziou uma conta de R$1,15M** é marcada
como fraude com f(x)=1,0, e o SHAP mostra exatamente quais sinais pesaram. A propriedade de
aditividade do SHAP foi validada por teste (soma dos SHAP + base = probabilidade, erro ~1e-14).

![Explicação individual (SHAP waterfall)](assets/shap_waterfall.png)

---

## Tecnologias

| Categoria | Tecnologias |
|-----------|-------------|
| ML | scikit-learn (LR, DT, RF, GBM), XGBoost, LightGBM |
| Dados | pandas, NumPy |
| Visualizacao | Matplotlib, Seaborn, UMAP |
| Avaliacao | StratifiedKFold (CV), holdout temporal, PR-AUC, ROC-AUC, Confusion Matrix |
| Qualidade | pytest (112 testes), black, isort, flake8, GitHub Actions |

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

> Interessado no codigo-fonte ou em uma demonstracao? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
