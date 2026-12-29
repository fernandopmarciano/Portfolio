# Sentiment analysis of financial news: term counting and pre-trained language networks

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)](https://scikit-learn.org/)
[![Transformers](https://img.shields.io/badge/HuggingFace-Transformers-yellow)](https://huggingface.co/docs/transformers)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · December 2026

## Abstract

**Objective.** To measure how much pre-trained language networks add to term counting in classifying financial news as negative, neutral or positive. **Method.** Study with 3,453 sentences from the Financial PhraseBank. Seven models were trained with stratified 5-fold cross-validation on 2,762 sentences. The other 691 form the validation set, and 11,931 Twitter texts, the external validation. Text preparation was chosen on the test, model by model. **Results.** On the validation, accuracy was 93.52% ± 0.31% with FinBERT, 93.43% ± 0.35% with BERT and 85.96% ± 0.79% with the SVM on TF-IDF (mean ± standard deviation over 5 trainings). Classical preparation, which deletes words such as *up* and *down*, lowered the test accuracy of the SVM from 86.06% ± 1.52% to 82.22% ± 1.09%. On the Twitter texts, the three fell to 75.20% ± 0.52%, 71.02% ± 0.46% and 65.68% ± 0.75%. **Conclusion.** Pre-trained networks outperform term counting on both datasets. Pre-training on financial texts made a difference only on texts from another source.

**Keywords:** sentiment analysis; financial news; BERT; FinBERT; TF-IDF; text preparation.

## 1. Introduction

News about companies is published in larger volume than a person can read. Classifying it as negative, neutral or positive for investors makes it possible to summarise that volume in an indicator.

The task has its own features. Financial vocabulary gives common words a particular meaning [[3]](#ref-3), and the effect of a news item often depends on the combination of terms: "profit rose" and "loss rose" have the same verb and opposite meanings [[1]](#ref-1). Pre-trained language networks, such as BERT [[8]](#ref-8), read the whole sentence and tend to resolve these cases. They also cost more: they require a GPU for fine-tuning and have over one hundred million weights.

Three questions are investigated:

1. **Q1.** How much more accurate are pre-trained networks than models based on term counting?
2. **Q2.** Does pre-training on financial texts add anything to BERT?
3. **Q3.** Does the result hold on texts from another source?

## 2. Theoretical background

The theory is in a separate chapter: **[2. Theoretical background](capitulos/2-fundamentacao.en.md)**. It covers sentiment in finance, TF-IDF, word vectors, pre-trained networks, text preparation, the metrics and the comparison between models.

<a id="sec-3"></a>

## 3. Data

The study uses two public datasets, in English, and involved no data collection. The text of the sentences is not republished here; the files in [`dados/`](dados/) contain only measures and predictions.

**Table 1.** Datasets.

| Characteristic | Financial PhraseBank [[1]](#ref-1) | Twitter Financial News Sentiment [[2]](#ref-2) |
|---|---|---|
| Use in the study | Training, test and validation | External validation |
| Origin | News about companies listed in Helsinki | Finance-related posts on Twitter |
| Texts | 3,453 | 11,931 |
| Negative | 420 (12.2%) | 1,789 (15.0%) |
| Neutral | 2,146 (62.1%) | 7,744 (64.9%) |
| Positive | 887 (25.7%) | 2,398 (20.1%) |
| Words per text, median | 21 | 12 |
| Texts with a web address | 0.0% | 47.0% |

**Labels.** In the PhraseBank, each sentence was read by several people with knowledge of finance, who indicated the likely effect on the share price [[1]](#ref-1). The study uses the version in which at least 75% of them agree. In the Twitter dataset, the labels *bearish*, *bullish* and *neutral* were treated as negative, positive and neutral.

**Imbalance.** Almost two thirds of the texts are neutral in both datasets. A model that always answers "neutral" is right on 62.08% ± 0.00% of the validation, and this value is the minimum reference.

## 4. Method

![Figure 1: analysis flow](figuras/en/fig-1-fluxo.png)

**Figure 1.** Analysis flow. In purple, the steps carried out only with the training/test sentences; in black, those that use the validation data.

### 4.1 Data split

The 3,453 sentences are split once, with the same class proportions: 2,762 (80%) for training and test and 691 (20%) for validation. The validation set takes no part in training or in any choice, because a test that chooses a model gives an optimistic estimate of the performance of the chosen one [[21]](#ref-21).

The 2,762 sentences go through stratified 5-fold cross-validation. In each round, the model is trained on 4 folds (about 2,210 sentences) and tested on the remaining one (about 552). The folds are the same for all models. Five were adopted, and not the usual 10 [[22]](#ref-22), because each one requires fine-tuning two networks on a GPU, and because the test must contain a reasonable number of negative sentences: there are 67 per fold.

The five resulting models are also measured on the validation and, with no new fit, on the external validation.

### 4.2 Study of the input sentences

Before the trainings, the length of the texts, the presence of numbers and the words that indicate direction, such as *rose*, *up*, *fell* and *down*, are examined. Length defines how many terms the networks need to read. Direction words show how much of the problem is solved by vocabulary.

The terms most associated with each class are identified by the odds ratio with a base frequency [[15]](#ref-15), which avoids highlighting rare words. Everything that depends on the label is computed only with the training/test sentences.

### 4.3 Text preparation

Classical preparation removes numbers and punctuation, deletes the common words in the English list of the NLTK library, except for negations, and reduces each word to its dictionary form. It shrinks the vocabulary but may discard information [[13]](#ref-13). Its effect is measured in two ways. In the SVM, each step is removed one at a time. In the five models that are not pre-trained networks, four combinations are compared: with and without preparation, with and without class weights [[14]](#ref-14).

Each model keeps the combination with the highest mean accuracy on the test. BERT and FinBERT always receive the original text, as in their pre-training.

### 4.4 Models

The models range from term counting to a network pre-trained in the field, so that each step isolates one gain: word vectors, sentence context and financial texts.

**Table 2.** Text representations and model configuration. Parameters not mentioned keep the library default [[23]](#ref-23).

| Representation | Models | Configuration |
|---|---|---|
| TF-IDF [[4]](#ref-4) | Linear SVM [[5]](#ref-5), logistic regression, Naive Bayes | Up to 10,000 terms of 1 and 2 words, with counts on a logarithmic scale |
| Word2Vec [[6]](#ref-6) | Random Forest [[24]](#ref-24), XGBoost [[25]](#ref-25) | Vectors of 100 values, learned from the training sentences in 30 passes, averaged per sentence; 200 trees |
| BERT [[8]](#ref-8) | [`bert-base-uncased`](https://huggingface.co/google-bert/bert-base-uncased) | Fine-tuning of all layers, with a 3-class output |
| FinBERT [[9]](#ref-9) | [`yiyanghkust/finbert-pretrain`](https://huggingface.co/yiyanghkust/finbert-pretrain) | The same fine-tuning as BERT |

The two networks have the same architecture and the same fine-tuning: 3 passes over the data, batches of 32 sentences, up to 128 text units (*tokens*), dropout of 0.3 before the output and the AdamW optimiser [[26]](#ref-26), with a learning rate of 2·10⁻⁵ and warm-up in the first 10% of the steps. The values are within the ranges indicated by the authors of BERT for this kind of fine-tuning [[8]](#ref-8) and were not optimised. Only 1 of the 3,453 sentences exceeds 128 tokens. Fine-tuning was done on a Tesla T4 GPU, on Kaggle.

The FinBERT by Prosus [[27]](#ref-27), the most widely used under that name, was left out. It was fine-tuned on the Financial PhraseBank itself and has already seen the answers.

### 4.5 Final model

The final model is the one with the highest mean accuracy on the test. It is trained again with the 2,762 sentences and measured on the validation. The same is done with the others, for comparison. Models with random steps in training repeat the process with 3 seeds [[12]](#ref-12).

### 4.6 Metrics and comparison

Accuracy is the metric used for the choice. Macro F1 [[16]](#ref-16) accompanies the comparisons between models, because it gives the three classes the same weight and reveals a model that is right only on neutral texts.

The published error is the sample standard deviation over the 5 cross-validation trainings and, for the final model, over the 3 seeds. It measures how much the result varies from one training to another.

Differences on the test are computed fold by fold and assessed with the *t* test corrected for resampling [[18]](#ref-18), with Holm adjustment for the six comparisons [[19]](#ref-19). The final models are compared on the same 691 sentences with McNemar's test [[20]](#ref-20), and the *p* value reported is the largest among the seeds. The significance level is 0.05.

## 5. Results

### 5.1 The input sentences

![Figure 2: characteristics of the texts](figuras/en/fig-2-dados.png)

**Figure 2.** (a) Share of each class in the two datasets. (b) Words per text. (c) Training/test sentences with up words (such as *rose* and *up*) and down words (such as *fell* and *down*).

The two datasets have similar class proportions but different texts: those from Twitter are just over half as long, and almost half of them contain a web address. Class proportions will therefore not explain a possible drop in performance between the datasets.

Direction words separate the neutral sentences well: 94.9% of them have none. Among the negative ones, 70.5% have a down word. However, 45.3% of the positive ones have no word from these lists: they deal with contracts, acquisitions or plans, and require more than direction vocabulary. Numbers appear in 83.9% of the negative, 48.8% of the neutral and 66.0% of the positive sentences.

![Figure 3: terms that best distinguish each class](figuras/en/fig-3-termos.png)

**Figure 3.** The ten terms most associated with each class, relative to the other two, in the training/test sentences. *Mn* and *eur* stand for millions and euros.

The terms confirm this reading. *Down* is the one most associated with the negative class, and *rose*, with the positive class. The neutral terms are descriptive: *is*, *will be*, *the*. Several of these words belong to the list of common words that classical preparation deletes.

<a id="sec-preparo"></a>

### 5.2 Text preparation

**Table 3.** SVM with TF-IDF without each preparation step, on the test. In bold, the best value in each column.

| Text | Accuracy | Macro F1 |
|---|---|---|
| Full preparation | 82.22% ± 1.09% | 0.746 ± 0.012 |
| Without lemmatisation | 82.22% ± 0.86% | 0.745 ± 0.017 |
| With the numbers | 82.11% ± 1.46% | 0.747 ± 0.024 |
| With the common words | 85.95% ± 1.62% | **0.805 ± 0.033** |
| Original text | **86.06% ± 1.52%** | **0.805 ± 0.031** |

The loss comes from a single step. Removing lemmatisation or keeping the numbers does not change the result, and keeping the common words recovers almost all the performance of the original text. The NLTK list contains *up*, *down*, *from*, *to*, *above* and *below*. Without them, *profit went up from* and *profit went down from* become identical. A similar result was observed in Twitter datasets [[13]](#ref-13).

**Table 4.** Accuracy on the test with each form of preparation. In bold, the best value in each row, which defines the form adopted for each model.

| Model | Preparation | Preparation and class weights | Original text | Original and class weights |
|---|---|---|---|---|
| TF-IDF + SVM | 82.22% ± 1.09% | 81.17% ± 1.72% | **86.06% ± 1.52%** | 85.73% ± 0.89% |
| TF-IDF + logistic regression | 77.91% ± 0.85% | 80.20% ± 1.42% | 80.74% ± 1.65% | **83.63% ± 1.90%** |
| TF-IDF + Naive Bayes | 73.61% ± 1.42% | 72.67% ± 2.27% | 74.29% ± 1.24% | **75.96% ± 2.41%** |
| Word2Vec + Random Forest | 71.25% ± 2.79% | 71.54% ± 1.75% | **73.57% ± 1.97%** | 73.35% ± 1.95% |
| Word2Vec + XGBoost | 71.22% ± 1.97% | 70.13% ± 2.10% | **74.30% ± 1.99%** | 72.92% ± 1.69% |

![Figure 4: text preparation and number of sentences](figuras/en/fig-4-tecnicas.png)

**Figure 4.** (a) The same values as in Table 4. (b) SVM trained with growing parts of the training sentences.

The original text outperforms the prepared text in all five models. Class weights raise accuracy only for logistic regression and Naive Bayes, which without them favour the neutral class. An earlier version of this study applied the preparation to all models and attributed 82.22% ± 1.09% on the test to the SVM. That value underestimated term counting and increased the advantage of the networks.

The size of the terms matters less. With 1 word, the accuracy of the SVM is 86.02% ± 1.86%; with 1 and 2, 86.06% ± 1.52%; and with 1 to 3, 85.37% ± 1.73%. Terms of 1 and 2 words were kept.

The curve in Figure 4 rises less and less: the last 20% of the sentences bring a gain from 85.52% ± 1.48% to 86.06% ± 1.52% in accuracy. More sentences of the same kind would give the SVM little gain.

### 5.3 Performance of the models

**Table 5.** Accuracy on the four sets (mean ± standard deviation over 5 trainings). In bold, the best value in each column.

| Model | Training | Test | Validation | External validation |
|---|---|---|---|---|
| FinBERT | 98.01% ± 0.20% | **92.94% ± 0.88%** | **93.52% ± 0.31%** | **75.20% ± 0.52%** |
| BERT | 97.91% ± 0.26% | 92.69% ± 1.01% | 93.43% ± 0.35% | 71.02% ± 0.46% |
| TF-IDF + SVM | 99.97% ± 0.02% | 86.06% ± 1.52% | 85.96% ± 0.79% | 65.68% ± 0.75% |
| TF-IDF + logistic regression | 97.58% ± 0.25% | 83.63% ± 1.90% | 84.20% ± 0.57% | 64.59% ± 0.76% |
| TF-IDF + Naive Bayes | 90.01% ± 0.49% | 75.96% ± 2.41% | 78.35% ± 1.03% | 56.63% ± 1.65% |
| Word2Vec + Random Forest | **100.00% ± 0.00%** | 73.57% ± 1.97% | 75.37% ± 0.90% | 62.93% ± 0.68% |
| Word2Vec + XGBoost | **100.00% ± 0.00%** | 74.30% ± 1.99% | 75.31% ± 0.92% | 61.83% ± 0.51% |
| *Always answer "neutral"* | 62.17% ± 0.01% | 62.17% ± 0.04% | 62.08% ± 0.00% | 64.91% ± 0.00% |

**Table 6.** Macro F1 on the four sets.

| Model | Training | Test | Validation | External validation |
|---|---|---|---|---|
| FinBERT | 0.968 ± 0.003 | 0.906 ± 0.012 | 0.920 ± 0.004 | **0.655 ± 0.008** |
| BERT | 0.973 ± 0.005 | **0.908 ± 0.015** | **0.921 ± 0.004** | 0.627 ± 0.003 |
| TF-IDF + SVM | 0.999 ± 0.0005 | 0.805 ± 0.031 | 0.799 ± 0.010 | 0.428 ± 0.006 |
| TF-IDF + logistic regression | 0.970 ± 0.003 | 0.784 ± 0.034 | 0.789 ± 0.008 | 0.437 ± 0.005 |
| TF-IDF + Naive Bayes | 0.866 ± 0.006 | 0.699 ± 0.034 | 0.724 ± 0.012 | 0.466 ± 0.007 |
| Word2Vec + Random Forest | **1.000 ± 0.000** | 0.563 ± 0.039 | 0.591 ± 0.016 | 0.330 ± 0.006 |
| Word2Vec + XGBoost | **1.000 ± 0.000** | 0.588 ± 0.039 | 0.604 ± 0.017 | 0.340 ± 0.005 |
| *Always answer "neutral"* | 0.256 ± 0.00002 | 0.256 ± 0.0001 | 0.255 ± 0.000 | 0.262 ± 0.000 |

![Figure 5: performance on the four sets](figuras/en/fig-5-desempenho.png)

**Figure 5.** Accuracy and macro F1 on the four sets. The light dots are the 5 trainings.

Test and validation give similar values for all models, a sign that the choices made on the test did not make it optimistic. The gap between training and test is another matter. The SVM and the Word2Vec models are right on almost all the training set and on much less outside it. In the networks, the difference is about five points.

Word vectors fall below term counting. They were learned from just over two thousand sentences, and averaging per sentence mixes the few decisive words with the rest.

**Table 7.** Differences between models, fold by fold, with the *p* value of the corrected *t* test adjusted by Holm.

| Comparison | Measure | Test | Validation | External validation | *p* (test) |
|---|---|---|---|---|---|
| BERT − TF-IDF + SVM | Accuracy | +6.63 ± 1.61 pp | +7.47 ± 0.82 pp | +5.34 ± 0.37 pp | 0.014 |
| BERT − TF-IDF + SVM | Macro F1 | +0.103 ± 0.032 | +0.122 ± 0.011 | +0.199 ± 0.007 | 0.026 |
| FinBERT − TF-IDF + SVM | Accuracy | +6.88 ± 1.25 pp | +7.55 ± 0.78 pp | +9.52 ± 0.37 pp | 0.007 |
| FinBERT − TF-IDF + SVM | Macro F1 | +0.101 ± 0.023 | +0.122 ± 0.010 | +0.226 ± 0.013 | 0.014 |
| FinBERT − BERT | Accuracy | +0.25 ± 0.61 pp | +0.09 ± 0.33 pp | +4.18 ± 0.22 pp | 1.000 |
| FinBERT − BERT | Macro F1 | −0.002 ± 0.012 | −0.001 ± 0.003 | +0.027 ± 0.007 | 1.000 |

**Q1.** Both networks outperform the SVM on the test, with a significant difference in both measures. The advantage is repeated on the validation, with +7.55 ± 0.78 pp for FinBERT.

**Q2.** Between FinBERT and BERT, there is no detectable difference on the PhraseBank. The sentences in this dataset are short and well written, and BERT already solves most of them. Financial pre-training shows up only on the external validation ([section 5.6](#sec-externa)).

![Figure 6: hit rate in each class](figuras/en/fig-6-classes.png)

**Figure 6.** Share of the texts of each class that the model recognises.

The gain of the networks lies in the smaller classes. On neutral sentences, the SVM does as well as they do. Of the negative ones, it recognises 59.05% ± 1.36% on the validation, against 90.48% ± 1.19% for FinBERT.

### 5.4 Final model

FinBERT had the highest mean accuracy on the test and is the chosen model. The choice between it and BERT is, on the PhraseBank, almost a tie.

**Table 8.** Models trained with the 2,762 sentences and measured on the validation. The last three columns give the share recognised in each class. Models with no random step have a single training, with no deviation.

| Model | Trainings | Accuracy | Macro F1 | Negative | Neutral | Positive |
|---|---|---|---|---|---|---|
| FinBERT | 3 | **93.78% ± 0.14%** | **0.923 ± 0.001** | 90.87% ± 0.69% | **96.19% ± 0.54%** | 89.33% ± 0.56% |
| BERT | 3 | 93.54% ± 0.08% | **0.923 ± 0.001** | **91.67% ± 1.19%** | 94.72% ± 0.27% | **91.57% ± 0.00%** |
| TF-IDF + SVM | 1 | 86.11% | 0.804 | 59.52% | 96.04% | 74.72% |
| TF-IDF + logistic regression | 1 | 84.80% | 0.801 | 70.24% | 91.61% | 75.28% |
| TF-IDF + Naive Bayes | 1 | 79.59% | 0.737 | 80.95% | 84.38% | 67.42% |
| Word2Vec + Random Forest | 3 | 75.74% ± 0.51% | 0.594 ± 0.016 | 24.21% ± 3.00% | 95.96% ± 0.67% | 51.31% ± 1.30% |
| Word2Vec + XGBoost | 3 | 75.98% ± 1.40% | 0.613 ± 0.024 | 28.57% ± 3.15% | 93.24% ± 1.46% | 56.74% ± 3.42% |
| *Always answer "neutral"* | 1 | 62.08% | 0.255 | 0.00% | 100.00% | 0.00% |

On the same sentences, FinBERT and BERT are right more often than the SVM (McNemar, *p* < 0.001 in both cases). FinBERT and BERT do not differ (*p* ≥ 0.851 in the three seeds).

**Table 9.** Confusion matrix of FinBERT on the validation (mean ± standard deviation over 3 seeds). Percentages are of the 691 sentences.

| True class | Sentences | Predicted negative | Predicted neutral | Predicted positive |
|---|---|---|---|---|
| Negative | 84 | 76.3 ± 0.6 (11.05% ± 0.08%) | 4.3 ± 0.6 (0.63% ± 0.08%) | 3.3 ± 0.6 (0.48% ± 0.08%) |
| Neutral | 429 | 2.3 ± 0.6 (0.34% ± 0.08%) | 412.7 ± 2.3 (59.72% ± 0.33%) | 14.0 ± 1.7 (2.03% ± 0.25%) |
| Positive | 178 | 5.0 ± 0.0 (0.72% ± 0.00%) | 14.0 ± 1.0 (2.03% ± 0.14%) | 159.0 ± 1.0 (23.01% ± 0.14%) |

Confusion between neutral and positive accounts for 65.10% ± 0.81% of the errors. Reversing the meaning of a news item, from negative to positive or the opposite, is rarer.

### 5.5 Where the model fails

![Figure 7: hits by direction word and by confidence](figuras/en/fig-7-erros.png)

**Figure 7.** Final models on the validation. (a) Accuracy according to the direction words in the sentence. (b) Accuracy of FinBERT and share of sentences in each probability range.

The SVM makes more errors on sentences with a down word, where it reaches 76.19%, against 87.88% on sentences with no direction word. Almost all the error lies in the negative sentences: out of 62, it takes 12 as neutral and 5 as positive. A likely explanation is that the down word is one term among dozens, with its weight diluted in the sum. FinBERT is right on 91.27% ± 1.37% of the sentences with a down word.

The probability reported by FinBERT helps to separate the doubtful cases. When it exceeds 98%, the hit rate is about 99%. When it is below 80%, which happens in 7.48% ± 0.17% of the sentences, the hit rate falls to 62.54% ± 4.96%. A person could review only those.

The three trainings of FinBERT all fail on the same 29 sentences, and the three of BERT also fail on 18 of them. In 18 of the 29, the confusion is between neutral and positive. Reading them shows two kinds of case. In the first, the sentence reports a favourable fact, such as an order or an acquisition, with no evaluative term. In the second, the assessment depends on comparing values, such as a loss that shrank from one year to the next, or on knowing that a fall in a cost is good news.

<a id="sec-externa"></a>

### 5.6 External validation

![Figure 8: change of source](figuras/en/fig-8-externa.png)

**Figure 8.** (a) Words of the set that do not appear in training. (b) Share of texts that each model assigns to each class; the dashed line marks the true share.

**Q3.** All the trained models lose accuracy on the Twitter texts, including the networks, which remain ahead. FinBERT reaches 75.20% ± 0.52%, +4.18 ± 0.22 pp above BERT. The SVM stays at 65.68% ± 0.75%, almost the same as always answering "neutral" (64.91% ± 0.00%).

One cause is vocabulary. On the test, 8.32% ± 0.45% of the words do not appear in training; in the Twitter texts, 31.27% ± 0.20%. Term counting ignores unknown words, and the SVM is left with little information to move away from the most common class: it assigns "neutral" to 85.19% ± 2.58% of the texts and recognises only 10.24% ± 0.64% of the negative ones.

The networks bring vocabulary from pre-training but do not escape the drop. FinBERT also comes to answer "neutral" more often than the true share and recognises 43.09% ± 2.94% of the negative texts and 56.46% ± 3.05% of the positive ones. Its advantage over BERT comes from the neutral and positive texts; of the negative ones, BERT recognises more, 58.09% ± 3.98%.

**Table 10.** Confusion matrix of FinBERT on the external validation (mean ± standard deviation over 5 trainings). Percentages are of the 11,931 texts.

| True class | Texts | Predicted negative | Predicted neutral | Predicted positive |
|---|---|---|---|---|
| Negative | 1,789 | 770.8 ± 52.5 (6.46% ± 0.44%) | 937.2 ± 50.8 (7.86% ± 0.43%) | 81.0 ± 27.3 (0.68% ± 0.23%) |
| Neutral | 7,744 | 301.4 ± 51.4 (2.53% ± 0.43%) | 6,847.0 ± 45.0 (57.39% ± 0.38%) | 595.6 ± 59.2 (4.99% ± 0.50%) |
| Positive | 2,398 | 92.4 ± 29.1 (0.77% ± 0.24%) | 951.6 ± 61.2 (7.98% ± 0.51%) | 1,354.0 ± 73.2 (11.35% ± 0.61%) |

## 6. Discussion

The advantage of pre-trained networks is real, but smaller than the first measurement in this study indicated. Part of the difference came from a preparation that harmed the SVM. The case illustrates a general precaution: in a comparison, the reference deserves the same effort as the proposed model.

Classical text preparation arose for document retrieval, where *down* and *from* say little about the subject. In financial sentiment analysis, these are the words that indicate where the value went.

The choice between FinBERT and BERT depends on the use. On written news such as that in the PhraseBank, the two are equivalent. When the source changes, pre-training on financial texts helps, in agreement with studies on domain adaptation [[11]](#ref-11).

The authors of FinBERT also report that it outperforms BERT on the PhraseBank [[9]](#ref-9). Here, the difference on that dataset did not exceed the variation between trainings.

## 7. Limitations

- **Consensus sentences.** The dataset contains only sentences on which 75% or more of the people agree. Ambiguous cases were left out, and performance on arbitrary news is likely to be lower.
- **Nearly repeated sentences.** 15 of the 691 validation sentences repeat one from training/test, with changes only in numbers or punctuation ([`split.json`](dados/split.json)). Without them, the accuracy of the final model is 93.64% ± 0.15%, and that of the SVM, 85.80%.
- **Change of source and of criterion.** The Twitter dataset differs from the other in the type of text and also in the way of labelling, which its page does not describe in detail [[2]](#ref-2). The measure does not separate the two effects.
- **Parameters not optimised.** The model parameters are fixed. A search could change the differences, mainly between models that are close.
- **Language and use.** The texts are in English. The study measures the classification of sentences, not the ability to predict prices.

## 8. Conclusion

Pre-trained language networks classify the sentiment of financial news more accurately than term counting: 93.52% ± 0.31% with FinBERT and 85.96% ± 0.79% with the SVM, on the validation. The gain lies in negative and positive news, which matter most to investors.

Pre-training on financial texts made no difference on sentences of the same kind as the training ones, and did on texts from another source. On those, however, all the models drop, and use outside the original dataset requires new labelled sentences.

The study also showed that removing common words, a usual step in text preparation, eliminates the information on direction and lowers the accuracy of the SVM by about four points.

## Availability

The measures and predictions of each model are in [`dados/`](dados/), and the code of the figures, in [`figuras.py`](figuras.py). The datasets are public: [Financial PhraseBank](https://huggingface.co/datasets/takala/financial_phrasebank) and [Twitter Financial News Sentiment](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment). The notebook with the complete analysis and the training code are in a private repository.

## References

1. <a id="ref-1"></a>Malo, P. et al. (2014). *Good debt or bad debt: detecting semantic orientations in economic texts*. Journal of the Association for Information Science and Technology, 65(4), 782–796. [doi:10.1002/asi.23062](https://doi.org/10.1002/asi.23062)
2. <a id="ref-2"></a>zeroshot (2022). *Twitter Financial News Sentiment*. Hugging Face, revision `ccbe24de`. [Dataset page](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment)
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

> The source code is in a private repository. For a demonstration, get in touch through [LinkedIn](https://www.linkedin.com/in/fernandomarciano/).
