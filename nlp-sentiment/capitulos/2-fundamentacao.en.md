[Article](../README.en.md) · [3. Data](../README.en.md#sec-3) →

# 2. Theoretical background

This chapter brings together the concepts used in the article: sentiment in financial texts, the three ways of turning text into numbers, the fine-tuning of pre-trained networks, text preparation, the metrics and the comparison between trainings.

## 2.1 Sentiment in financial texts

Sentiment analysis assigns a polarity to a text: negative, neutral or positive. In finance, the question is the likely effect of the news on investors, not the tone of the writing [[1]](../README.en.md#ref-1).

The vocabulary also changes. Words such as *liability* and *tax* are negative in general dictionaries and neutral in company reports [[3]](../README.en.md#ref-3). The meaning often depends on the combination: "profit rose" is good news, and "loss rose" is bad news, with the same verb. A model that reads isolated words does not separate the two cases.

## 2.2 Term counting: TF-IDF

The simplest way to represent a text is to count its terms and ignore their order. TF-IDF weights the count: a term is worth more when it appears in the text and less when it appears in many texts [[4]](../README.en.md#ref-4). With *tf* occurrences of term *t* in text *d*, *N* training texts and *n<sub>t</sub>* texts containing the term:

```math
w_{t,d} = \left(1 + \ln \mathit{tf}_{t,d}\right)\left(\ln\frac{1 + N}{1 + n_t} + 1\right)
```

The vector is then divided by its norm, so that long and short texts are comparable. Pairs of neighbouring words, such as *profit rose*, also enter as terms and recover part of the order.

The result has thousands of columns, almost all of them zero. In this case, linear separators work well, and the SVM handles many variables without requiring prior selection [[5]](../README.en.md#ref-5).

## 2.3 Word vectors: Word2Vec

Word2Vec learns a vector for each word from its neighbouring words, so that words used in similar contexts lie close together [[6]](../README.en.md#ref-6). Here the text is represented by the mean of the vectors of its words.

There are two limits. Each word has a single vector, whatever the sentence, and the mean discards the order. In addition, good vectors require a lot of text. In this study, they are learned only from the training sentences.

## 2.4 Pre-trained networks: BERT and FinBERT

The *Transformer* computes the representation of each word from all the others in the text, with learned attention weights [[7]](../README.en.md#ref-7). The vector of a word thus comes to depend on the sentence.

BERT is a network of this type, first trained to predict hidden words in books and in Wikipedia, without labels [[8]](../README.en.md#ref-8). An output layer is then added, and the whole network is fine-tuned to the task with the labelled examples. Knowledge of the language comes from pre-training, and few examples are enough for fine-tuning.

FinBERT uses the same architecture, with pre-training on company reports, transcripts of earnings calls and analyst reports [[9]](../README.en.md#ref-9) [[10]](../README.en.md#ref-10). Continuing pre-training on texts from the field usually improves results on tasks in that field [[11]](../README.en.md#ref-11).

Fine-tuning depends on the random draw of the output layer weights and on the order of the examples. With little data, changing the seed changes the result [[12]](../README.en.md#ref-12), and a single training is not enough to compare models.

## 2.5 Text preparation

Classical preparation reduces the vocabulary: it removes numbers and punctuation, deletes very common words (*stopwords*) and replaces each word with its dictionary form (lemmatisation). The reduction may discard information. Ready-made stopword lists worsened sentiment analysis in a study with six Twitter datasets [[13]](../README.en.md#ref-13). The English list of the NLTK library, used here, contains *up*, *down*, *above* and *below*, which indicate direction.

Pre-trained networks receive the original text, because they learned the language with the common words present.

## 2.6 Imbalanced classes

When one class dominates, the model is right more often by favouring it. One correction is to give each example a weight inversely proportional to the size of its class [[14]](../README.en.md#ref-14). With *N* examples, *K* classes and *n<sub>c</sub>* examples of class *c*:

```math
\omega_c = \frac{N}{K \, n_c}
```

## 2.7 Terms associated with each class

Comparing plain frequencies favours rare words, which appear once or twice in a single class. The method of Monroe, Colaresi and Quinn compares the odds ratio of each term between two groups, after adding a base frequency to the counts, and divides the result by its uncertainty [[15]](../README.en.md#ref-15). The *z*-score is high when the term is more frequent in the class and there are enough occurrences to say so.

## 2.8 Metrics

**Accuracy.** Share of texts classified correctly. With unequal classes, always answering the largest one already gives a high value, and this value serves as a reference.

**Macro F1.** For each class, precision is the share of correct answers among the predictions of that class, and recall, the share of its texts that were recognised. F1 is the harmonic mean of the two. Macro F1 is the simple mean over the classes, in which the smaller ones weigh as much as the largest [[16]](../README.en.md#ref-16):

```math
F_{1,\text{macro}} = \frac{1}{K}\sum_{c=1}^{K} \frac{2\,TP_c}{2\,TP_c + FP_c + FN_c}
```

**Calibration.** A model is calibrated when it is right 90% of the times it assigns 90% probability to the answer. Deep networks tend to be more confident than they should be [[17]](../README.en.md#ref-17).

## 2.9 Comparison between models

Cross-validation trainings share most of the sentences. The ordinary *t* test assumes independent samples and, here, would point to false differences more often than the nominal rate. The correction by Nadeau and Bengio increases the variance by the ratio between the evaluation and training sizes [[18]](../README.en.md#ref-18). With *k* differences of mean *d̄* and variance *s²*:

```math
t = \frac{\bar{d}}{\sqrt{\left(\dfrac{1}{k} + \dfrac{n_{\text{evaluation}}}{n_{\text{training}}}\right) s^2}}
```

When several comparisons are made, the chance that at least one appears significant by accident grows. The Holm adjustment controls that chance [[19]](../README.en.md#ref-19).

Two final models, measured on the same sentences, are compared with McNemar's test, which considers only the sentences on which one is right and the other is wrong [[20]](../README.en.md#ref-20).

---

[Article](../README.en.md) · [3. Data](../README.en.md#sec-3) →
