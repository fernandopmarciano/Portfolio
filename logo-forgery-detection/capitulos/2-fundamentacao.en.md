[Article](../README.en.md) · [3. Data](../README.en.md#sec-3) →

# 2. Theoretical background

This chapter gathers the concepts used in the article: siamese networks, contrastive loss, transfer learning, similarity search, data leakage and the metrics.

## 2.1 Recognition by comparison

A classifier learns one output for each class and only answers about the classes it has seen. In recognition by comparison, the network learns a function *f* that turns the image into a vector, called an *embedding*, so that similar images are close together. The class of a new image is that of the nearest reference example.

The siamese network applies the same function, with the same weights, to the two images of a pair [[2]](../README.en.md#ref-2). The comparison uses the Euclidean distance between the vectors:

```math
d(a, b) = \lVert f(a) - f(b) \rVert_2, \qquad \lVert f(\cdot) \rVert_2 = 1
```

With vectors of norm 1, the distance lies between 0, for equal vectors, and 2, for opposite vectors. In this case, the ordering of the distances is the same as that of cosine similarity.

## 2.2 Contrastive loss

Contrastive loss [[6]](../README.en.md#ref-6) acts on pairs. For a pair of the same brand (*y* = 1), it grows with the distance. For a pair of different brands (*y* = 0), there is a loss only when the distance is smaller than the margin *m*:

```math
L = y\,d^2 + (1 - y)\,\max(m - d,\; 0)^2
```

The margin prevents the network from continuing to push apart pairs that are already separated. In training with altered copies, the pair formed by a logo and its copy must also be pushed apart, but with a smaller margin, 0.75 instead of 1.5. The copy thus lies between the original and the other brands.

## 2.3 Transfer learning

Deep networks have millions of weights and need many images. Transfer learning takes a network trained on a large dataset, such as ImageNet, and adjusts it to the problem. The first layers respond to edges, textures and shapes, which are useful in many tasks.

Fitting all the layers from the start can damage these representations, because the final layer, still random, sends large errors to the rest of the network. Fitting the final layer first and then the whole network reduces this effect [[7]](../README.en.md#ref-7).

EfficientNetV2 is a family of convolutional networks whose architecture was searched to balance accuracy, number of weights and training speed [[4]](../README.en.md#ref-4).

## 2.4 Data augmentation and early stopping

Data augmentation creates variations of the training images, such as rotations and brightness changes, without changing the label. It widens the variety seen and tends to reduce overfitting [[11]](../README.en.md#ref-11). At the same time, it teaches the network to *ignore* these variations, which is desirable for recognising the brand and may hinder the perception of an alteration.

Early stopping follows the loss on images outside the training set and keeps the network from the point where it is lowest [[8]](../README.en.md#ref-8). As these images come to influence the model, they no longer serve as an independent measure.

## 2.5 Similarity search

The search compares the vector of the queried image with the vectors of a reference set. FAISS is a library for this task, with exact and approximate indexes [[16]](../README.en.md#ref-16). In this study, the reference set has about a thousand vectors, and exact search is feasible.

The distance to the nearest neighbour is the smallest among many. The larger the reference set, the greater the chance that some reference is close by accident. For this reason, the threshold that decides whether two logos are of the same brand is not suitable for accepting the result of a search.

## 2.6 Data leakage through groups

The evaluation assumes that the validation images are independent of the training ones. Crops from the same photograph are not: they share the light, the camera and the background. Splitting them between training and validation gives the model information it would not have in real use [[3]](../README.en.md#ref-3). The solution is to draw whole groups, in this case the photographs.

## 2.7 Metrics

In pair comparison, the positive case is the pair of the same brand. TP and FN are the pairs of the same brand accepted and refused; FP and TN, those of different brands accepted and refused.

```math
\text{Precision} = \frac{TP}{TP + FP} \qquad \text{Recall} = \frac{TP}{TP + FN} \qquad F_1 = \frac{2\,TP}{2\,TP + FP + FN}
```

**AUC-ROC.** Probability that a pair of the same brand has a smaller distance than a pair of different brands, when both are drawn at random [[13]](../README.en.md#ref-13). Chance is worth 0.5. The same measure, between originals and copies, is the probability that the copy is farther away than the original.

**Matthews correlation coefficient (MCC).** Correlation between the decision and the correct answer, computed with the four cells of the confusion matrix [[14]](../README.en.md#ref-14). It is 1 for a perfect decision and 0 when there is no relation:

```math
\text{MCC} = \frac{TP \cdot TN - FP \cdot FN}{\sqrt{(TP + FP)(TP + FN)(TN + FP)(TN + FN)}}
```

**Recall@K.** Proportion of queries with at least one reference of the right brand among the *K* nearest [[15]](../README.en.md#ref-15). Recall@1 is the hit rate of the search.

## 2.8 Comparison between trainings

The trainings of a cross-validation share most of the images. The ordinary *t* test assumes independent samples and would here point to false differences more often than its nominal rate. The correction of Nadeau and Bengio increases the variance by the ratio between the evaluation and training sizes [[17]](../README.en.md#ref-17). With *k* differences of mean *d̄* and variance *s²*:

```math
t = \frac{\bar{d}}{\sqrt{\left(\dfrac{1}{k} + \dfrac{n_{\text{evaluation}}}{n_{\text{training}}}\right) s^2}}
```

When several comparisons are made, the chance that at least one appears significant by accident grows. Holm's adjustment controls this chance [[18]](../README.en.md#ref-18).

---

[Article](../README.en.md) · [3. Data](../README.en.md#sec-3) →
