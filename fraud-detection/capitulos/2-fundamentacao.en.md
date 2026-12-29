[Article](../README.en.md) · [3. Data](../README.en.md#sec-3) →

# 2. Theoretical background

This chapter gathers the concepts used in the article: the simulated datasets, data leakage, the models, the treatment of imbalance, cross-validation and the metrics.

## 2.1 Simulated mobile payment datasets

Real payment records are confidential, and few can be published. PaySim addresses this gap with a simulation: agents representing customers, merchants and fraudsters generate transactions with aggregate characteristics of a real mobile money service [[1]](../README.en.md#ref-1). MoMTSim follows the same idea, with another simulator and other fraud scenarios [[3]](../README.en.md#ref-3).

In both datasets, fraud is a programmed rule of behaviour. A model may learn the rule of the simulator, and not a trait of real fraud. For this reason, a result obtained on a single simulation says little about another, and even less about real payments.

## 2.2 Data leakage

Leakage occurs when the model receives, in training, information about the answer that would not be available in real use [[4]](../README.en.md#ref-4). The measured result is high, but is not repeated in practice. Leakage may lie in a variable, when it is a consequence of what is to be predicted, or in the data split, when related records fall into both training and test.

## 2.3 Models

**Logistic regression.** Models the logarithm of the ratio between the probabilities of fraud and non-fraud as a linear combination of the variables [[5]](../README.en.md#ref-5). It represents only relationships that the variables already carry in linear form.

**Random Forest.** Average of many decision trees, each trained on a sample of the transactions and with a random draw of variables at each split [[6]](../README.en.md#ref-6). Averaging reduces the variation of the individual trees.

**XGBoost.** Sum of trees trained in sequence, in which each one corrects the errors of the previous ones, with a penalty for complex trees [[7]](../README.en.md#ref-7).

**LightGBM.** Also adds trees in sequence. It groups the values of each variable into bins and splits the leaf with the highest gain first, which speeds up training on large datasets [[8]](../README.en.md#ref-8).

## 2.4 Imbalanced classes

When fraud is rare, a model that never flags fraud is right almost every time. There are two common ways of dealing with this in training. **Undersampling** discards part of the legitimate transactions. **Class weights** make each fraud count more in the fit. Both change the proportion of frauds seen by the model, and the probabilities come out inflated.

The distortion can be undone. If the ratio between frauds and legitimate transactions was multiplied by a factor in training, the ratio between the predicted probabilities is divided by the same factor [[9]](../README.en.md#ref-9). The correction does not alter the order of the transactions, but it is necessary in order to read the output as a probability [[10]](../README.en.md#ref-10). With *p* as the predicted probability and *β* as the correction factor:

```math
p' = \frac{\beta\,p}{\beta\,p + 1 - p}
```

## 2.5 Grouped cross-validation

In *k*-fold cross-validation, the data are divided into *k* parts, and each one is used once as the test. Kohavi recommends 10 stratified folds for model selection [[11]](../README.en.md#ref-11). The method assumes that the records are independent. When there are groups of related records, the whole group must stay in the same fold.

The trainings of cross-validation share most of the data, and the ordinary *t* test underestimates the variation between them. The correction of Nadeau and Bengio increases the variance by the ratio between the test and training sizes [[12]](../README.en.md#ref-12).

## 2.6 Metrics

TP are the flagged frauds; FP, the flagged legitimate transactions; FN, the frauds not flagged; and TN, the legitimate transactions not flagged.

```math
\text{Precision} = \frac{TP}{TP + FP} \qquad \text{Recall} = \frac{TP}{TP + FN} \qquad F_1 = \frac{2\,TP}{2\,TP + FP + FN}
```

**PR-AUC.** Summarizes precision at all levels of recall. It is computed as the average precision, in which each threshold is weighted by the recall it adds. A random draw has a PR-AUC equal to the proportion of frauds, and sets with different proportions are therefore not directly comparable [[13]](../README.en.md#ref-13).

**ROC-AUC.** Probability that a fraud receives a higher score than a legitimate transaction, when both are drawn at random [[14]](../README.en.md#ref-14). It does not depend on the proportion of frauds, and a random draw scores 0.5.

**Matthews correlation coefficient (MCC).** Correlation between the prediction and the class, computed with the four cells of the confusion matrix. It is 1 for a perfect prediction and 0 for a prediction unrelated to the class [[15]](../README.en.md#ref-15).

**Brier skill score.** The Brier score is the mean squared difference between the predicted probability and the outcome [[16]](../README.en.md#ref-16). With rare frauds, it is small for any model. The skill score compares it with that of always predicting the proportion of frauds, *π*:

```math
\text{Skill score} = 1 - \frac{\frac{1}{N}\sum_{i=1}^{N}(p_i - y_i)^2}{\pi\,(1 - \pi)}
```

It is 1 for a perfect prediction, 0 when the model informs no more than the proportion and negative when the probabilities are worse than it.

**Recall under a review quota.** Share of the frauds found among the highest-scoring transactions, when only a fixed fraction of them can be reviewed.

---

[Article](../README.en.md) · [3. Data](../README.en.md#sec-3) →
