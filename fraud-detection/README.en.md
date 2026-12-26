# Fraud Detection

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

> Financial transaction fraud detection with Machine Learning, stratified cross-validation, and analysis across 6.3 million transactions.

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)](https://scikit-learn.org/)

---

## About the Project

A fraud detection system built on the **PaySim** dataset (6.3 million simulated financial transactions). It tackles one of the biggest challenges in digital payments: catching fraud under extreme class imbalance (only 0.13% fraud).

### How the project evolved

1. **Honest baseline** — I started by fixing the tree models for the extreme imbalance
   (`class_weight` / `scale_pos_weight`); without it, "99.87% accuracy" hid near-zero detection.
2. **The right metric** — I adopted **PR-AUC** as the primary metric (accuracy and even ROC-AUC
   mislead at 0.13% fraud).
3. **Robustness analyses** — model agreement (quadrant), operational queue (queue emulation), and
   PR-AUC sensitivity to split size.
4. **Scale** — I ran the pipeline on the **full dataset (6.3M)** for real numbers, not a sample.
5. **Data efficiency** — the learning curve showed the signal is learnable from **~30 frauds**;
   the 6.3M rows are redundant.

---

## Results

Run on the **full dataset** (6,362,620 transactions, 0.129% fraud; train 5,090,096 /
test 1,272,524) on 2026-04-06. Primary metric: **PR-AUC**. The repetition on Kaggle on 2026-07-25 gave
the same result for the tree models, with a difference of at most 0.0001 in PR-AUC.

Brackets show the 95% confidence interval.

### Model comparison (5-fold cross-validation)

| Model | PR-AUC (mean ± std) | 95% CI |
|-------|:-------------------:|:------:|
| **Random Forest** | **0.9978 ± 0.0010** | [0.9965, 0.9990] |
| XGBoost | 0.9972 ± 0.0014 | [0.9954, 0.9990] |
| LightGBM | 0.9967 ± 0.0015 | [0.9949, 0.9985] |
| Logistic Regression | 0.5487 ± 0.0107 | [0.5353, 0.5620] |

On PR-AUC, the three tree models tie within the error.

### Hold-out test (1,272,524 transactions, 1,643 frauds)

**Random Forest** reaches PR-AUC **0.9987** [0.9950, 0.9997] and ROC-AUC 0.9998 [0.9978, 1.0000].
At the default 0.5 threshold:

| Model | Precision | Recall | F1 |
|-------|-----------|--------|----|
| Random Forest | 96.24% [95.23, 97.05] | **99.82%** [99.46, 99.94] | 0.9800 [0.9746, 0.9842] |
| XGBoost | 97.91% [97.11, 98.49] | 99.76% [99.38, 99.91] | 0.9882 [0.9839, 0.9914] |
| LightGBM | **99.09%** [98.51, 99.45] | 99.76% [99.38, 99.91] | **0.9942** [0.9910, 0.9963] |
| Logistic Regression | 4.08% [3.89, 4.29] | 91.91% [90.49, 93.13] | 0.0782 [0.0746, 0.0820] |

**Confusion matrix.** Fraud = positive. Percentages are relative to all 1,272,524 test transactions, so
each row of the table adds up to 100%.

| Model | TP | FN | FP | TN |
|-------|----|----|----|----|
| Random Forest | 1,640 [1,634 to 1,642] (0.1289% [0.1284, 0.1290]) | 3 [1, 9] (0.0002% [0.0001, 0.0007]) | 64 ± 16 (0.005% ± 0.001%) | 1,270,817 ± 16 (99.866% ± 0.001%) |
| XGBoost | 1,639 [1,633 to 1,641] (0.1288% [0.1283, 0.1290]) | 4 [2, 10] (0.0003% [0.0001, 0.0008]) | 35 ± 12 (0.0028% ± 0.0009%) | 1,270,846 ± 12 (99.8681% ± 0.0009%) |
| LightGBM | 1,639 [1,633 to 1,641] (0.1288% [0.1283, 0.1290]) | 4 [2, 10] (0.0003% [0.0001, 0.0008]) | 15 ± 8 (0.0012% ± 0.0006%) | 1,270,866 ± 8 (99.8697% ± 0.0006%) |
| Logistic Regression | 1,510 ± 22 (0.119% ± 0.002%) | 133 ± 22 (0.010% ± 0.002%) | 35,463 ± 364 (2.79% ± 0.03%) | 1,235,418 ± 364 (97.08% ± 0.03%) |

With fewer than 10 cases the error is not symmetric, so the cell shows [low, high] instead of ±.
The tree models miss 3 or 4 frauds; what separates them is the number of false alarms, and
there LightGBM is the best.

### Highlights

- **Logistic Regression** makes the central point: in the 10-fold run, ROC-AUC of 0.9839 ± 0.0070 but
  PR-AUC of only **0.5510 ± 0.0164** — at 0.13% fraud, accuracy and even ROC-AUC mislead; only PR-AUC
  reveals real quality.
- **Engineered features dominate:** `amountRatioOrig`, `balanceDeltaOrig`, `errorBalanceOrig`
  (balance inconsistencies) outweigh the raw values.
- **Stratified cross-validation** (5-fold and 10-fold) with mean, std and 95% confidence interval.

### Data efficiency — how many frauds does the model really need?

Learning curve with a **fixed test set** (1.59M rows): only the **training** size varies
(stratified subsampling, 3 seeds) to isolate the effect of data volume. Result: training on just
**31 frauds**, Random Forest already reaches PR-AUC **0.9955 ± 0.0010** [0.9930, 0.9980]; from 154
frauds on it stays between 0.9971 and 0.9975, a gain that fits within the error. The signal is
learnable from very few examples. The 8,213 frauds / 6.3M rows are **massively redundant**, with
direct impact on retraining cost and latency in production.

In both charts, the line is the mean of 3 seeds and the band spans the lowest to the highest one.

![Learning curve — PR-AUC vs number of frauds in training](assets/learning_curve_vs_fraud.png)

![Learning curve — PR-AUC vs training size](assets/learning_curve_pr_auc.png)

### Robustness — 10-fold cross-validation

| Model | PR-AUC | 95% CI | ROC-AUC |
|-------|:------:|:------:|:-------:|
| Random Forest | 0.9962 ± 0.0025 | [0.9944, 0.9980] | 0.9981 ± 0.0013 |
| XGBoost | 0.9977 ± 0.0021 | [0.9962, 0.9991] | 0.9993 ± 0.0006 |
| LightGBM | 0.9971 ± 0.0023 | [0.9955, 0.9988] | 0.9991 ± 0.0009 |
| Logistic Regression | 0.5510 ± 0.0164 | [0.5393, 0.5627] | 0.9839 ± 0.0070 |

10-fold confirms 5-fold. The order of the three tree models changes from one to the other, a sign
that the difference between them fits within the error.

![10-fold model comparison, with error bars](assets/cv10_comparison.png)

*Error bar = standard deviation across the 10 folds.*

> Rigor note: with default hyperparameters, XGBoost and LightGBM failed on some folds because of the
> extreme imbalance. With the tuned configuration, all 40 trainings (4 models x 10 folds) finished
> without failures.

### Temporal validation — does the model generalize to the future?

Beyond the random split, I reserved the **last time period** as **validation** — data that
**never** entered training or testing. Training only on the past and evaluating on the future:

![Temporal generalization, with 95% confidence intervals](assets/temporal_validation.png)

- **Fraud is non-stationary:** ~46% of frauds are in the last time decile (train 0.08% vs
  validation 0.33%). Even so, **the signal generalizes** — ROC-AUC 1.0000 [0.9991, 1.0000] in the
  future for the three tree models.
- **Methodological caveat:** PR-AUC is **not** comparable across periods with different base rates
  (it grows with the fraud rate); I used **ROC-AUC** and **normalized PR-AUC** for a fair comparison.
- **What changes is the rate, not how fraud works:** measured one by one in the past and in the future,
  none of the 11 features loses power beyond the error. The strongest one alone, `balanceDeltaOrig`, has
  ROC-AUC 0.962 [0.961, 0.963] in the past and 0.969 [0.968, 0.970] in the future. *(This corrects an
  earlier reading on this page, which saw `errorBalanceOrig` losing power.)*

### Cost analysis — which threshold to use?

The best threshold is not the one with the highest PR-AUC, but the one with the **lowest expected
cost**: each **false negative** costs the **real value** of the fraud that slipped through (its
`amount`); each **false positive** costs an analyst's review. With a review cost of R$30, the
optimal point catches 772 of the 775 test frauds with no false alarm: **recall 99.61%** [98.87, 99.87]
and **precision 100%** [99.50, 100]. The minimum cost is R$ 0.95 million [0.00, 2.19], and any
threshold between 0.01 and 0.82 costs almost the same: the choice is only critical at the curve's ends (low
threshold = drowning in false positives; high = expensive fraud slips through).

![Operational cost curve, with a 95% error band](assets/cost_curve.png)

### Why PR-AUC and not Accuracy?

In datasets with 99.87% legitimate transactions, a model that labels everything "not fraud" would
score 99.87% accuracy. PR-AUC specifically evaluates the model's ability to find real frauds
(recall) without generating excessive false alarms (precision).

---

## Dataset — PaySim

| Property | Value |
|----------|-------|
| Transactions | 6,362,620 |
| Attributes | 11 model features (5 kept originals + 6 engineered) |
| Frauds | 8,213 (0.13%) |
| Period | 30 simulated days |
| Types | CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER |

**Key finding:** fraud concentrates in only 2 types — TRANSFER (0.77%) and CASH_OUT (0.18%). The
other types have zero fraud rate.

---

## Pipeline

```
Raw data (6,362,620 transactions, 11 columns)
  |
  v
Feature engineering (6 engineered)
  |-- balanceDeltaOrig / balanceDeltaDest   (origin/destination balance change)
  |-- errorBalanceOrig / errorBalanceDest    (accounting balance inconsistency)
  |-- amountRatioOrig                          (amount / origin balance)
  |-- type_encoded                             (encoded transaction type)
  |   dropped: nameOrig, nameDest, step, raw type, isFlaggedFraud
  |
  v
Stratified train/test split (80/20 -> 5.09M / 1.27M, preserves 0.13% fraud)
  |
  v
5-fold stratified CV on TRAIN   (model comparison by PR-AUC)
  |
  v
Best model: Random Forest
  |
  v
Evaluation on the hold-out TEST (1.27M)   ->   PR-AUC 0.9987 [0.9950, 0.9997]
```

---

## Technical Highlights

- **Extreme imbalance** handled with the right metrics (PR-AUC, not accuracy)
- **6 engineered features** from balance patterns and transaction type
- **Memory optimization** with tuned dtypes to process 6.3M rows
- **Stratified split** preserving the fraud ratio in train/test and each fold

---

## Advanced Analyses

### Quadrant Analysis (model agreement)

Agreement/disagreement across the 4 models via out-of-fold predictions (5-fold).
**Result:** the 4 models agree on **96.8%** [96.7, 96.9] of the 6,362,620 transactions. The **3.2%**
[3.1, 3.3] disagreement zone has more fraud than the base rate — that's where human review pays off.

### Queue Emulation (latency and throughput)

Measures inference latency (p50/p95/p99) and per-batch throughput for each model.
**Result — speed vs accuracy:** the three tree models tie on PR-AUC, but RandomForest is the
**slowest**: 19k (± less than 3k) transactions per second in batches of 512, against **179 ± 15k** for XGBoost and
**156 ± 14k** for LightGBM (8 to 10 times faster). For **high-volume** production, a GBDT is the
natural choice.

![Transactions per second for each model, with error bars](assets/queue_throughput_bar.png)

*Error bar = standard deviation across 3 repeated measurements.*

### PR-AUC Splits Analysis

PR-AUC sensitivity to the train/test ratio (50-90%, 3 repetitions).
**Result:** with 300 thousand transactions (388 frauds), RandomForest's PR-AUC never falls below
**0.9998** in the 15 repetitions, from 50% to 90% of the data in training — insensitive to split size
(reinforcing the learning curve's data efficiency).

![PR-AUC vs training size, with error band](assets/splits_prauc.png)

*Band = lowest to highest of the 3 repetitions.*

### Explainability (SHAP) — why each alert?

Each prediction is attributed to the features that drove it (auditability — the analyst needs to
know *why* an alert fired). E.g.: a transaction that **emptied a R$1.15M account** is flagged as
fraud with f(x)=1.0, and SHAP shows exactly which signals weighed in. SHAP's additivity property
was validated by test (sum of SHAP + base = probability, error ~1e-14).

![Individual explanation (SHAP waterfall)](assets/shap_waterfall.png)

---

## Tech Stack

| Category | Technologies |
|----------|--------------|
| ML | scikit-learn (LR, DT, RF, GBM), XGBoost, LightGBM |
| Data | pandas, NumPy |
| Visualization | Matplotlib, Seaborn, UMAP |
| Evaluation | StratifiedKFold (CV), temporal holdout, PR-AUC, ROC-AUC, Confusion Matrix |
| Quality | pytest (112 tests), black, isort, flake8, GitHub Actions |

---

## Author

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

> Interested in the source code or a demo? Reach out on [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
