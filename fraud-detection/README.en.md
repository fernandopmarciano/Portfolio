# Fraud detection in simulated mobile payments with Machine Learning algorithms

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)](https://scikit-learn.org/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · December 2026

> **Correction, December 2026.** This page used to report a PR-AUC of 0.9987. That value does not hold: the models used the balance columns, which reveal the fraud in PaySim ([section 5.7](#sec-saldos)).

## Abstract

**Objective.** To measure how much mobile payment fraud can be detected using only what is known at transaction time, and to check whether what is learned holds on another dataset. **Method.** Study with public simulated data: four models, 10-fold cross-validation with folds drawn by fraud scheme on PaySim, validation on the final 10% of the period and external validation on MoMTSim. Performance was assessed by PR-AUC, ROC-AUC, Brier skill score, Matthews correlation coefficient and confusion matrix. **Results.** Preparing the variables increased the PR-AUC of logistic regression, and class weights did not improve any model in the test. XGBoost was chosen, with a PR-AUC of 0.465 ± 0.018 in the test and 0.501 ± 0.009 in the validation (mean ± standard deviation across 10 trainings). At the fraud proportion of the test, the validation PR-AUC falls to 0.237 ± 0.013. In the test, it finds 40.39% ± 1.81% of the frauds, with a precision of 66.17% ± 1.81%. On MoMTSim, its ROC-AUC among transfers is 0.603 ± 0.018; that of a random draw is 0.5. **Conclusion.** Without the balance columns, detection on PaySim is partial, and what is learned does not transfer usefully to the other simulation.

**Keywords:** fraud detection; imbalanced classes; data leakage; cross-validation; PaySim; MoMTSim.

## 1. Introduction

Payment fraud detection combines two difficulties. Fraud is rare, and a model that never flags it is right about almost every transaction. In addition, real records are confidential, and many studies rely on simulated datasets such as PaySim [[1]](#ref-1).

An earlier version of this study obtained a PR-AUC of 0.9987 on that dataset. The value came from the balance columns, which store the effect of the fraud and would not be available at decision time. This is a case of data leakage [[4]](#ref-4). The study was redone without them, using only what is known when the transaction is requested.

Three questions are investigated:

1. **Q1.** How much of the fraud can be detected without the balance columns, and with how many false alerts?
2. **Q2.** Which information supports the detection?
3. **Q3.** Does what the models learn on PaySim hold on another dataset?

## 2. Theoretical background

The theory is in a separate chapter: **[2. Theoretical background](capitulos/2-fundamentacao.en.md)**. It covers the simulated datasets, data leakage, the models, imbalanced classes, grouped cross-validation and the metrics.

<a id="sec-3"></a>

## 3. Data

The study uses two public datasets and involved no data collection. Both are simulations of mobile money services, and neither contains real transactions.

**Table 1.** Datasets.

| Characteristic | PaySim [[1]](#ref-1) [[2]](#ref-2) | MoMTSim [[3]](#ref-3) |
|---|---|---|
| Use in the study | Training, test and validation | External validation |
| Transactions | 6,362,620 | 4,225,958 |
| Frauds | 8,213 (0.13%) | 2,233,118 (52.84%) |
| Types with fraud | Transfer and cash out | Transfer |

**Structure of the fraud.** In PaySim, the fraudster transfers the victim's balance to another account and then cashes it out. Each scheme therefore forms a pair: a transfer and a cash out of the same amount, in the same hour.

**Excluded columns.** A transaction marked as fraud is cancelled by the simulator, and the balances record that cancellation. The dataset description advises against using the four balance columns for detection [[2]](#ref-2). They were removed, and their effect is measured separately in [section 5.7](#sec-saldos).

**Table 2.** Input variables. The history of the recipient account considers only transactions prior to the one being assessed.

| Variable | Description | Unit |
|---|---|---|
| Amount | Transaction amount | currency unit of the dataset |
| Type | Cash in, cash out, debit, payment or transfer | category |
| Hour of day | Hour at which the transaction takes place | h |
| Transactions received | How many the recipient account received before | count |
| Amount received | How much the recipient account received before | currency unit of the dataset |
| Hours since the last | Time since the last transaction received | h |

## 4. Method

![Figure 1: analysis flow](figuras/en/fig-1-fluxo.png)

**Figure 1.** Analysis flow. In purple, the steps carried out only with the training/test period; in black, those that use the validation data.

### 4.1 Data split

An anti-fraud system is trained on the past and used in the future. The split mimics that situation: transactions are sorted in time, the first 90% form the training/test period, and the last 10%, the validation. The validation takes no part in training or in any choice, because the test that chooses a model gives an optimistic estimate of the performance of the chosen one [[19]](#ref-19).

**Table 3.** PaySim sets.

| Set | Transactions | Frauds | Proportion of frauds |
|---|---|---|---|
| Training/test | 5,725,897 | 4,449 | 0.08% |
| Validation | 636,723 | 3,764 | 0.59% |

The proportion of frauds is 7.6 times higher in the validation. The number of frauds per hour is almost constant in PaySim, whereas that of legitimate transactions drops in the final period. This difference affects PR-AUC and is addressed in section 4.6.

### 4.2 Cross-validation

The training/test period is divided into 10 stratified folds, the number recommended by Kohavi for model selection [[11]](#ref-11). The usual draw, by transaction, is not suitable here: the transfer of a scheme could end up in training, and the corresponding cash out, in the test. The draw is made by scheme, and transactions of the same hour and the same amount always stay in the same fold.

In each of the 10 rounds, the model is trained on 9 folds and tested on the remaining one, which keeps the original proportion of frauds. Training includes all the frauds and 10% of the legitimate transactions. Undersampling reduces computing time without losing any fraud, and the choice of 10% is checked in [section 5.6](#sec-quantidade). In the training measurements, each legitimate transaction drawn has a weight of 10, so that the proportion returns to the original one.

### 4.3 Study of the input variables

Before the trainings, the study examines what each variable informs. It uses only the training/test period. The distributions of frauds and legitimate transactions are compared, and the separation obtained by each variable alone is measured by ROC-AUC. Since fraud occurs only in transfers and cash outs, the measurement is repeated within those two types; otherwise, a variable could seem useful merely for distinguishing the type. Redundancy is assessed by the Spearman correlation, which does not assume a linear relationship.

Two techniques are then tested. The first is the preparation of the variables for logistic regression: one column for each type and each hour, logarithm of amounts and counts, and standardization. This model represents only linear relationships, and the amounts span several orders of magnitude. Decision trees depend only on the order of the values and do not need the preparation.

The second is class weights, which make each fraud count more in the fit. Each model is trained with and without them. A technique is adopted in a model if it increases its mean test PR-AUC.

### 4.4 Models

The four models range from the simplest to the most flexible. Logistic regression serves as the linear reference [[5]](#ref-5). Random Forest combines independent trees [[6]](#ref-6). XGBoost [[7]](#ref-7) and LightGBM [[8]](#ref-8) add trees in sequence, with different ways of growing them.

**Table 4.** Model configuration. Parameters not mentioned keep the default values of the libraries [[7]](#ref-7) [[8]](#ref-8) [[17]](#ref-17).

| Model | Configuration |
|---|---|
| Logistic regression | L2 regularization, C = 1, up to 1,000 iterations |
| Random Forest | 100 trees, no depth limit |
| XGBoost | 500 trees, learning rate 0.05, depth 6, minimum weight of 5 per leaf, 80% of the rows and columns per tree |
| LightGBM | 500 trees, learning rate 0.05, up to 63 leaves, minimum of 50 per leaf, 80% of the columns per tree |

The hyperparameters come from the earlier version of the study and were not tuned again.

### 4.5 Probabilities and decision threshold

Undersampling and weights increase the proportion of frauds seen in training, and the probabilities come out inflated. They are corrected by the known factor of that change [[9]](#ref-9) [[10]](#ref-10). The correction does not alter the order of the transactions nor, therefore, PR-AUC.

Issuing alerts requires a threshold. The usual value of 0.5 has no special meaning with frauds this rare. The threshold of each training is the one with the highest F1 on the test predictions of the other nine folds. Thus, no model has its threshold adjusted on the fold on which it is tested, and the validation takes no part in the adjustment.

### 4.6 Metrics

With 0.08% of frauds, the accuracy of never flagging fraud is 99.92%. The main metric is PR-AUC, which ignores the correct decisions on legitimate transactions and is more informative than ROC-AUC for imbalanced classes [[13]](#ref-13). The PR-AUC of a random draw equals the proportion of frauds, and the test and validation values are not directly comparable. For this reason, the validation is also measured at the proportion of the test, by giving more weight to its legitimate transactions.

ROC-AUC assesses the ranking and does not depend on the proportion [[14]](#ref-14). The Brier skill score assesses the probabilities relative to always predicting the proportion of frauds [[16]](#ref-16). The Matthews correlation coefficient (MCC) summarizes the confusion matrix obtained with the threshold [[15]](#ref-15). Recall under a review quota answers a practical question: how many frauds are found if only part of the transactions can be reviewed. The definitions are in [section 2.6](capitulos/2-fundamentacao.en.md).

### 4.7 Measuring the variation

The error reported is the sample standard deviation across the 10 trainings of each model. In the test, each training is measured on a different fold, and the variation of the transactions adds to that of the model. In the validation, all 10 are measured on the same transactions, and only the variation of the model remains.

### 4.8 Choice, final model and comparison

The model with the highest mean test PR-AUC is chosen. The final model is trained on the whole training/test period and measured only once on the validation; since there is a single training, the result has no error.

The advantage of the chosen model over the others is assessed by the difference in each fold, with the *t* test corrected for resampling [[12]](#ref-12). There are three comparisons, and the *p*-values receive the Holm adjustment [[18]](#ref-18). The significance level is 5%.

The importance of each variable in the chosen model is measured by permutation [[6]](#ref-6): its values are shuffled in the test, and the drop in PR-AUC is recorded. Since the three variables on the history of the recipient account are correlated, they are also shuffled together.

### 4.9 External validation

The 10 trainings of each model are applied to MoMTSim with no retraining and with the same threshold. In that dataset, more than half of the transactions are frauds, and PR-AUC is not comparable to that of PaySim. The main measure is ROC-AUC.

In MoMTSim, every fraud is a transfer. A model that recognized only the transaction type would already have a high ROC-AUC, without distinguishing a fraudulent transfer from a legitimate one. There are therefore two controls: the rule "every transfer is fraud" and the ROC-AUC computed only among transfers.

## 5. Results

### 5.1 Input variables

![Figure 2: frauds and legitimate transactions in the input variables](figuras/en/fig-2-variaveis.png)

**Figure 2.** Frauds and legitimate transactions in the training/test period. (a) Only transfers and cash outs contain fraud. (b) Frauds are constant throughout the day, whereas legitimate transactions almost disappear in the early hours. (c) Frauds have higher amounts. (d) In PaySim, a fraudulent transfer goes, as a rule, to an account that has never received anything; in MoMTSim, this does not happen. In panel (d), the line of the PaySim frauds collapses to a point because percentiles 5 to 95 are all zero.

Between 3 a.m. and 5 a.m., almost one in every five transactions is fraud. Of the 2,215 fraudulent transfers, 2,210 go to an account with no history; among the legitimate ones, the figure is 54,323 out of 473,884. These three pieces of information describe behaviours of the simulated fraudster.

![Figure 3: information and redundancy of the variables](figuras/en/fig-3-relacoes.png)

**Figure 3.** (a) ROC-AUC of each variable alone and (b) correlation between the variables. Type is the variable that separates best over the whole set. Among transfers and cash outs, where the decision is difficult, the history of the recipient account moves ahead. The number and the amount of transactions received have a correlation of 0.98 and are almost the same information.

**Table 5.** ROC-AUC of each variable alone. In bold, the best value in each column.

| Variable | All transactions | Transfers and cash outs only |
|---|---|---|
| Amount | 0.783 | 0.674 |
| Type | **0.849** | 0.654 |
| Hour of day | 0.733 | 0.747 |
| Transactions received | 0.616 | 0.769 |
| Amount received | 0.619 | **0.773** |
| Hours since the last | 0.579 | 0.712 |

Source: [`variaveis.csv`](dados/variaveis.csv). The measurement describes the data and involves no training; it therefore has no error.

### 5.2 Training techniques

![Figure 4: effect of each technique on the test](figuras/en/fig-4-tecnicas.png)

**Figure 4.** Change in test PR-AUC with each technique. Point: mean of 10 folds; bar: standard deviation. The preparation transforms logistic regression. Removing class weights raises the mean of all four models, with a small gain in logistic regression and LightGBM.

**Table 6.** PR-AUC with each technique. Mean ± standard deviation across 10 trainings. In bold, the best value for each model.

| Model | Technique | Training | Test | Validation |
|---|---|---|---|---|
| Logistic regression | With class weights | 0.013 ± 0.001 | 0.014 ± 0.004 | 0.149 ± 0.002 |
| Logistic regression | With preparation and weights | 0.230 ± 0.005 | 0.231 ± 0.025 | 0.371 ± 0.003 |
| Logistic regression | With preparation, no weights | **0.235 ± 0.008** | **0.236 ± 0.023** | **0.392 ± 0.006** |
| Random Forest | With class weights | 0.925 ± 0.021 | 0.296 ± 0.019 | **0.428 ± 0.007** |
| Random Forest | No weights | **0.999 ± 0.001** | **0.329 ± 0.017** | 0.413 ± 0.011 |
| XGBoost | With class weights | 0.451 ± 0.008 | 0.407 ± 0.019 | **0.561 ± 0.003** |
| XGBoost | No weights | **0.519 ± 0.005** | **0.465 ± 0.018** | 0.501 ± 0.009 |
| LightGBM | With class weights | 0.518 ± 0.007 | 0.439 ± 0.022 | **0.508 ± 0.013** |
| LightGBM | No weights | **0.649 ± 0.007** | **0.445 ± 0.021** | 0.452 ± 0.015 |

Source: [`medidas.csv`](dados/medidas.csv).

Without the preparation, logistic regression detects almost no fraud: its test PR-AUC is 0.014 ± 0.004. The limitation lay in the form of the data, and not only in the model. By the rule of section 4.3, all four models proceed without class weights, and logistic regression, with the preparation.

The validation does not always agree with the test. In it, the three tree models have a higher mean with the weights. The choice was not changed, because the validation would cease to be independent. The difference is discussed in section 6.

### 5.3 Model performance

![Figure 5: model performance in training, test and validation](figuras/en/fig-5-modelos.png)

**Figure 5.** (a) PR-AUC, (b) ROC-AUC and (c) Brier skill score per model. Point: mean of 10 trainings; bar: standard deviation, sometimes smaller than the point. Random Forest has the largest distance between training and test, a sign of overfitting.

**Table 7.** Performance in training. Mean ± standard deviation across 10 trainings. In bold, the best value in each column.

| Model | PR-AUC | ROC-AUC | Brier skill score | MCC |
|---|---|---|---|---|
| Logistic regression | 0.235 ± 0.008 | 0.950 ± 0.0003 | 0.143 ± 0.007 | 0.300 ± 0.012 |
| Random Forest | **0.999 ± 0.001** | **1.000 ± 0.000001** | **0.614 ± 0.002** | **0.677 ± 0.003** |
| XGBoost | 0.519 ± 0.005 | 0.988 ± 0.0002 | 0.368 ± 0.005 | 0.563 ± 0.007 |
| LightGBM | 0.649 ± 0.007 | 0.998 ± 0.0002 | 0.444 ± 0.005 | 0.615 ± 0.004 |

**Table 8.** Performance in the test (cross-validation). Mean ± standard deviation across 10 trainings. In bold, the best value in each column.

| Model | PR-AUC | ROC-AUC | Brier skill score | MCC |
|---|---|---|---|---|
| Logistic regression | 0.236 ± 0.023 | 0.949 ± 0.004 | 0.143 ± 0.019 | 0.308 ± 0.025 |
| Random Forest | 0.329 ± 0.017 | 0.892 ± 0.007 | 0.152 ± 0.033 | 0.444 ± 0.017 |
| XGBoost | **0.465 ± 0.018** | **0.973 ± 0.002** | **0.331 ± 0.015** | **0.517 ± 0.015** |
| LightGBM | 0.445 ± 0.021 | 0.970 ± 0.003 | 0.313 ± 0.021 | 0.502 ± 0.021 |

**Table 9.** Performance in the validation. Mean ± standard deviation across 10 trainings. In bold, the best value in each column.

| Model | PR-AUC | PR-AUC, test proportion | ROC-AUC | Brier skill score | MCC |
|---|---|---|---|---|---|
| Logistic regression | 0.392 ± 0.006 | 0.192 ± 0.009 | 0.952 ± 0.0002 | 0.197 ± 0.004 | 0.402 ± 0.007 |
| Random Forest | 0.413 ± 0.011 | 0.160 ± 0.013 | 0.903 ± 0.002 | 0.220 ± 0.013 | 0.433 ± 0.006 |
| XGBoost | **0.501 ± 0.009** | **0.237 ± 0.013** | **0.973 ± 0.0004** | **0.275 ± 0.013** | **0.456 ± 0.006** |
| LightGBM | 0.452 ± 0.015 | 0.185 ± 0.017 | 0.968 ± 0.001 | 0.157 ± 0.026 | 0.436 ± 0.006 |

Source of Tables 7 to 9: [`medidas.csv`](dados/medidas.csv). A random draw has a PR-AUC of 0.0008 in the test and 0.0059 in the validation.

XGBoost has the highest mean test PR-AUC and is the chosen model. Its PR-AUC seems to rise in the validation, but the direct comparison is misleading, because fraud is more common there. At the same proportion of frauds, the value falls from 0.465 ± 0.018 to 0.237 ± 0.013.

**Table 10.** Difference in test PR-AUC between XGBoost and the others. Mean ± standard deviation across 10 folds, and corrected *p*-value.

| Comparison | Difference | *p* |
|---|---|---|
| XGBoost − Logistic regression | 0.230 ± 0.010 | < 0.001 |
| XGBoost − Random Forest | 0.137 ± 0.020 | < 0.001 |
| XGBoost − LightGBM | 0.020 ± 0.006 | < 0.001 |

Source: [`comparacao.csv`](dados/comparacao.csv). All three differences are significant.

**Final model.** Trained on the 10 folds and measured once on the validation, XGBoost has a PR-AUC of 0.502 and a ROC-AUC of 0.973. It finds 1,609 of the 3,764 frauds, with 1,726 false alerts. It is a single training, and the result therefore has no error.

### 5.4 Alerts and errors

![Figure 6: precision and recall for every threshold](figuras/en/fig-6-precisao-recall.png)

**Figure 6.** Precision and recall at every threshold. Line: mean of 10 trainings; band: standard deviation. In the test, XGBoost finds about 20% of the frauds with almost no false alerts. Beyond 40% recall, precision drops quickly.

**Table 11.** Precision, recall and F1 at the threshold of each training. Mean ± standard deviation across 10 trainings. In bold, the best value in each column.

| Model, test | Precision | Recall | F1 |
|---|---|---|---|
| Logistic regression | 35.07% ± 3.01% | 27.18% ± 2.55% | 0.306 ± 0.025 |
| Random Forest | 53.99% ± 3.74% | 36.71% ± 1.53% | 0.436 ± 0.015 |
| XGBoost | **66.17% ± 1.81%** | **40.39% ± 1.81%** | **0.501 ± 0.016** |
| LightGBM | 65.06% ± 3.53% | 38.91% ± 2.58% | 0.486 ± 0.022 |

| Model, validation | Precision | Recall | F1 |
|---|---|---|---|
| Logistic regression | **54.08% ± 2.14%** | 30.28% ± 0.54% | 0.388 ± 0.005 |
| Random Forest | 48.78% ± 1.14% | 39.04% ± 0.53% | 0.434 ± 0.005 |
| XGBoost | 49.14% ± 1.60% | **42.83% ± 0.59%** | **0.457 ± 0.005** |
| LightGBM | 46.24% ± 0.47% | 41.63% ± 0.97% | 0.438 ± 0.006 |

**Table 12.** Confusion matrix in the test (one fold). Mean ± standard deviation across 10 trainings; percentage of all transactions in the set.

| Model | TP | FN | FP | TN |
|---|---|---|---|---|
| Logistic regression | 120.9 ± 11.2 (0.021% ± 0.002%) | 324.0 ± 12.3 (0.057% ± 0.002%) | 224.8 ± 24.9 (0.039% ± 0.004%) | 571,920.0 ± 492.9 (99.883% ± 0.005%) |
| Random Forest | 163.3 ± 6.5 (0.029% ± 0.001%) | 281.6 ± 7.9 (0.049% ± 0.001%) | 140.6 ± 23.8 (0.025% ± 0.004%) | 572,004.2 ± 502.3 (99.898% ± 0.004%) |
| XGBoost | 179.7 ± 8.1 (0.031% ± 0.001%) | 265.2 ± 8.5 (0.046% ± 0.001%) | 92.0 ± 7.9 (0.016% ± 0.001%) | 572,052.8 ± 502.1 (99.906% ± 0.002%) |
| LightGBM | 173.1 ± 11.3 (0.030% ± 0.002%) | 271.8 ± 12.1 (0.047% ± 0.002%) | 93.8 ± 17.7 (0.016% ± 0.003%) | 572,051.0 ± 489.4 (99.906% ± 0.003%) |

**Table 13.** Confusion matrix in the validation. Mean ± standard deviation across 10 trainings; percentage of all transactions in the set.

| Model | TP | FN | FP | TN |
|---|---|---|---|---|
| Logistic regression | 1,139.6 ± 20.3 (0.179% ± 0.003%) | 2,624.4 ± 20.3 (0.412% ± 0.003%) | 971.2 ± 91.0 (0.153% ± 0.014%) | 631,987.8 ± 91.0 (99.256% ± 0.014%) |
| Random Forest | 1,469.3 ± 20.1 (0.231% ± 0.003%) | 2,294.7 ± 20.1 (0.360% ± 0.003%) | 1,544.2 ± 76.0 (0.243% ± 0.012%) | 631,414.8 ± 76.0 (99.166% ± 0.012%) |
| XGBoost | 1,612.0 ± 22.3 (0.253% ± 0.004%) | 2,152.0 ± 22.3 (0.338% ± 0.004%) | 1,672.2 ± 118.4 (0.263% ± 0.019%) | 631,286.8 ± 118.4 (99.146% ± 0.019%) |
| LightGBM | 1,567.1 ± 36.6 (0.246% ± 0.006%) | 2,196.9 ± 36.6 (0.345% ± 0.006%) | 1,821.9 ± 45.7 (0.286% ± 0.007%) | 631,137.1 ± 45.7 (99.123% ± 0.007%) |

Fraud is the positive case. In the test, XGBoost finds 40.39% ± 1.81% of the frauds, with a precision of 66.17% ± 1.81%.

**Table 14.** Test recall when only part of the transactions is reviewed, from the most to the least suspicious. Mean ± standard deviation across 10 trainings. In bold, the best value in each column.

| Model | 0.1% reviewed | 0.5% reviewed | 1% reviewed |
|---|---|---|---|
| Logistic regression | 31.58% ± 1.92% | 48.28% ± 1.12% | 57.63% ± 1.59% |
| Random Forest | 43.88% ± 1.56% | 60.53% ± 1.21% | 67.46% ± 1.75% |
| XGBoost | **48.59% ± 1.86%** | **66.01% ± 1.96%** | **76.19% ± 1.21%** |
| LightGBM | 47.38% ± 1.77% | 64.71% ± 1.43% | 75.03% ± 1.64% |

Source of Tables 11 to 14: [`medidas.csv`](dados/medidas.csv). The points of Figure 6 are in [`curvas_pr.csv`](dados/curvas_pr.csv).

### 5.5 Variable importance

![Figure 7: variable importance in the chosen model](figuras/en/fig-7-importancia.png)

**Figure 7.** Drop in test PR-AUC when the values of a variable are shuffled. Bar: mean of 10 trainings; line: standard deviation. Without the amount, the model loses almost all its detection capability; without the type, most of it.

**Table 15.** Drop in the test PR-AUC of XGBoost. Mean ± standard deviation across 10 trainings.

| Shuffled variable | Drop in PR-AUC |
|---|---|
| Amount | 0.445 ± 0.015 |
| Type | 0.400 ± 0.021 |
| Hour of day | 0.330 ± 0.017 |
| The three recipient variables, together | 0.252 ± 0.012 |
| Hours since the last | 0.118 ± 0.009 |
| Amount received | 0.100 ± 0.013 |
| Transactions received | 0.078 ± 0.009 |

Source: [`importancia.csv`](dados/importancia.csv). The three recipient variables seem unimportant one by one, because each partly replaces the others. Together, the drop is 0.252 ± 0.012.

<a id="sec-quantidade"></a>

### 5.6 Amount of legitimate transactions in training

![Figure 8: PR-AUC and amount of legitimate transactions in training](figuras/en/fig-8-quantidade-de-legitimas.png)

**Figure 8.** PR-AUC of XGBoost by share of legitimate transactions in training. Line: mean of 10 trainings; band: standard deviation. With more legitimate transactions, the mean rises in the test and falls in the validation.

**Table 16.** PR-AUC of XGBoost by share of legitimate transactions in training. Mean ± standard deviation across 10 trainings. In bold, the best value in each column.

| Legitimate used | Training | Test | Validation |
|---|---|---|---|
| 1% | **0.527 ± 0.024** | 0.429 ± 0.023 | **0.548 ± 0.016** |
| 3% | 0.523 ± 0.011 | 0.454 ± 0.019 | 0.525 ± 0.008 |
| 10% | 0.519 ± 0.005 | 0.465 ± 0.018 | 0.501 ± 0.009 |
| 30% | 0.516 ± 0.003 | **0.473 ± 0.015** | 0.465 ± 0.008 |

Source: [`medidas.csv`](dados/medidas.csv). The 10% share was set before the trainings and was not changed by this result.

<a id="sec-saldos"></a>

### 5.7 Effect of the balance columns

A one-line rule, with no model, shows the leakage: flag as fraud every transfer or cash out whose amount equals the balance of the origin account.

**Table 17.** Rule "amount equal to the balance". Percentage of all transactions in the set.

| Set | TP | FN | FP | TN |
|---|---|---|---|---|
| Training/test | 4,361 (0.076%) | 88 (0.002%) | 0 (0.000%) | 5,721,448 (99.922%) |
| Validation | 3,673 (0.577%) | 91 (0.014%) | 0 (0.000%) | 632,959 (99.409%) |

Source: [`regra_do_saldo.csv`](dados/regra_do_saldo.csv). The rule finds 8,034 of the 8,213 frauds, with no false alerts. There is no training, and therefore no error.

![Figure 9: PR-AUC by set of variables](figuras/en/fig-9-conjuntos-de-variaveis.png)

**Figure 9.** PR-AUC by set of variables. Point: mean of 10 trainings; bar: standard deviation. With the balances, the three tree models come close to 1, which reproduces the result of the earlier version of this study.

**Table 18.** Test PR-AUC by set of variables. Mean ± standard deviation across 10 trainings.

| Set | Logistic regression | Random Forest | XGBoost | LightGBM |
|---|---|---|---|---|
| Basic: amount and type | 0.011 ± 0.003 | 0.129 ± 0.016 | 0.007 ± 0.001 | 0.175 ± 0.012 |
| History (main) | 0.014 ± 0.004 | 0.296 ± 0.019 | 0.407 ± 0.019 | 0.439 ± 0.022 |
| History and scheme pair | 0.328 ± 0.166 | 0.635 ± 0.052 | 0.751 ± 0.011 | 0.734 ± 0.009 |
| With balances (leakage) | 0.509 ± 0.028 | 0.994 ± 0.004 | 0.995 ± 0.004 | 0.995 ± 0.004 |

Source: [`sem_saldos_cv10.csv`](dados/sem_saldos_cv10.csv). This experiment was carried out before the study of the techniques, with class weights and without the preparation; its values are comparable with one another, and not with those of Table 8. The "scheme pair" set adds an indicator of whether a transfer of equal amount has already taken place in the same hour. It helps a great deal, but it exploits the way the simulator builds the scheme, and was left out of the main model.

### 5.8 External validation

![Figure 10: external validation on MoMTSim](figuras/en/fig-10-validacao-externa.png)

**Figure 10.** ROC-AUC on MoMTSim. Point: mean of 10 trainings; bar: standard deviation. With all transactions, no mean reaches that of the rule that flags every transfer as fraud. Among transfers only, the three tree models slightly outperform a random draw.

**Table 19.** Performance on MoMTSim. Mean ± standard deviation across 10 trainings. In bold, the best value in each column.

| Model | ROC-AUC, all | ROC-AUC, transfers only | PR-AUC | MCC |
|---|---|---|---|---|
| Logistic regression | 0.902 ± 0.001 | 0.352 ± 0.005 | 0.852 ± 0.002 | 0.072 ± 0.015 |
| Random Forest | 0.496 ± 0.049 | 0.571 ± 0.063 | 0.547 ± 0.043 | 0.033 ± 0.005 |
| XGBoost | 0.854 ± 0.021 | 0.603 ± 0.018 | 0.835 ± 0.023 | 0.046 ± 0.005 |
| LightGBM | 0.816 ± 0.059 | **0.638 ± 0.048** | 0.827 ± 0.044 | 0.034 ± 0.009 |
| *Rule "every transfer is fraud"* | **0.930** | 0.500 | **0.889** | **0.875** |

**Table 20.** Confusion matrix on MoMTSim. Mean ± standard deviation across 10 trainings; percentage of all transactions.

| Model | TP | FN | FP | TN |
|---|---|---|---|---|
| Logistic regression | 29,494.1 ± 11,612.8 (0.698% ± 0.275%) | 2,203,623.9 ± 11,612.8 (52.145% ± 0.275%) | 1,463.6 ± 902.4 (0.035% ± 0.021%) | 1,991,376.4 ± 902.4 (47.122% ± 0.021%) |
| Random Forest | 6,383.6 ± 1,818.3 (0.151% ± 0.043%) | 2,226,734.4 ± 1,818.3 (52.692% ± 0.043%) | 431.8 ± 95.5 (0.010% ± 0.002%) | 1,992,408.2 ± 95.5 (47.147% ± 0.002%) |
| XGBoost | 11,757.4 ± 2,057.3 (0.278% ± 0.049%) | 2,221,360.6 ± 2,057.3 (52.565% ± 0.049%) | 476.4 ± 47.2 (0.011% ± 0.001%) | 1,992,363.6 ± 47.2 (47.146% ± 0.001%) |
| LightGBM | 7,013.1 ± 3,035.0 (0.166% ± 0.072%) | 2,226,104.9 ± 3,035.0 (52.677% ± 0.072%) | 397.8 ± 65.4 (0.009% ± 0.002%) | 1,992,442.2 ± 65.4 (47.148% ± 0.002%) |
| *Rule "every transfer is fraud"* | 2,233,118 (52.843%) | 0 (0.000%) | 277,829 (6.574%) | 1,715,011 (40.583%) |

Source of Tables 19 and 20: [`validacao_externa.csv`](dados/validacao_externa.csv).

## 6. Discussion

The first question was how much of the fraud can be detected without the balance columns. The answer is: part of it. At the chosen threshold, XGBoost finds 40.39% ± 1.81% of the frauds in the test, and the precision of 66.17% ± 1.81% indicates that about one alert in every three is false. If 1% of the transactions can be reviewed, the model places 76.19% ± 1.21% of the frauds in that share. This is a result far above a random draw and far below the 0.9987 reported earlier.

The comparison between periods requires care. The validation PR-AUC of XGBoost, 0.501 ± 0.009, suggests a stable model, but that value benefits from the higher proportion of frauds. At the proportion of the test, it is 0.237 ± 0.013, about half of that obtained in the test. ROC-AUC, in turn, did not change. The model still separates most transactions well, but loses quality at the top of the list, where the alerts are.

One possible explanation lies in the hour of day. In the training/test period, at 11 a.m., 0.04% of the transactions are frauds; in the validation, 1.23%. At 4 a.m., the proportion changes little: 20.60% and 23.99% ([`periodos.csv`](dados/periodos.csv)). The model learns that daytime is safe, and this ceases to hold. The explanation is consistent with Figure 8, in which more legitimate transactions in training improve the test and worsen the validation, and with the effect of class weights in Table 6. The study did not test this hypothesis directly.

The second question concerned the information that supports the detection. Amount and type are the most important, followed by the hour and the history of the recipient account (Table 15). The study of the variables shows where this comes from: simulated fraud occurs only in transfers and cash outs, keeps a constant pace in the early hours, when there are almost no other transactions, and uses new recipient accounts. These are rules of the simulator, which the model reconstructs from the data.

The third question was whether what is learned holds on another dataset. It hardly does. On MoMTSim, the mean ROC-AUC values over all transactions are below the 0.930 of the fixed rule (Table 19). Among transfers, the highest is that of LightGBM, 0.638 ± 0.048, and that of XGBoost is 0.603 ± 0.018: above a random draw, but far from the values obtained on PaySim. That of logistic regression, 0.352 ± 0.005, is below that of a random draw. Figure 2(d) shows one cause: in PaySim, the account that receives the fraudulent transfer is new; in MoMTSim, it has already received 68 transactions, at the median. The signal learned in one simulation does not exist in the other.

## 7. Limitations

Both datasets are simulations, and no result predicts performance on real payments. The external validation also does not separate the causes of the drop: the currencies were not converted, the proportion of frauds is about 400 times higher and the fraudster behaves differently.

The order of the decisions has caveats. The study of the variables, the two techniques, the threshold and part of the metrics were defined after the results of a first version without the balances were known, including those of the validation. The adoption rule uses only the test and was written before the new trainings. The rule of the external validation was written after observing the distribution of the dataset and before measuring any model on it.

The threshold of each training comes from the predictions of the other nine folds, but the models that produced them used the assessed fold in training. A small dependence may therefore remain in the measures that use the threshold. PR-AUC and ROC-AUC are not affected.

Finally, the hyperparameters were chosen in the earlier version, with the balances, and may not be the best ones here.

## 8. Conclusion

Without the columns that reveal the answer, fraud detection on PaySim is partial. XGBoost obtains a PR-AUC of 0.465 ± 0.018 in the test and 0.501 ± 0.009 in the validation, and the latter falls to 0.237 ± 0.013 when the proportion of frauds is equalized. The value of 0.9987 reported earlier came from the balances, which a one-line rule exploits without a model. On another simulation, with all transactions, no model outperforms, on average, the rule "every transfer is fraud". Performance measured on a simulated dataset describes the simulator, and not real fraud.

## Data and code availability

The measurements of each training are in [`dados/`](dados/), and the figures are generated by [`figuras.py`](figuras.py). Both datasets are public [[2]](#ref-2) [[3]](#ref-3) and are not redistributed here. The notebook with the full analysis and the training code are in a private repository.

## References

1. <a id="ref-1"></a>Lopez-Rojas, E. A.; Elmir, A.; Axelsson, S. (2016). *PaySim: a financial mobile money simulator for fraud detection*. 28th European Modeling and Simulation Symposium (EMSS), 249–255. [msc-les.org](https://msc-les.org/proceedings/emss/emss2016/emss2016_249.html)
2. <a id="ref-2"></a>Lopez-Rojas, E. A. *Synthetic financial datasets for fraud detection* (PaySim). [Kaggle](https://www.kaggle.com/datasets/ealaxi/paysim1)
3. <a id="ref-3"></a>Azamuke, D.; Katarahweire, M.; Bainomugisha, E. (2025). *A labeled synthetic mobile money transaction dataset*. Data in Brief, 60, 111534. [doi:10.1016/j.dib.2025.111534](https://doi.org/10.1016/j.dib.2025.111534). Data: [Mendeley Data, version 2](https://data.mendeley.com/datasets/zhj366m53p/2)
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

> The source code is in a private repository. For a demonstration, get in touch through [LinkedIn](https://www.linkedin.com/in/fernandomarciano/).
