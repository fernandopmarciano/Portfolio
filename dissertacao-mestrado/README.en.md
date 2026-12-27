# Semi-supervised learning for offline filtering in a low-resolution region of a finely segmented calorimeter

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

**Fernando Pereira Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/) · August 2025

Master’s dissertation, Electrical Engineering Program (PEE), COPPE, Federal University of Rio de Janeiro (UFRJ). Research carried out in collaboration with the **ATLAS** experiment at **CERN**.

**Advisors:** José Manoel de Seixas, D.Sc., and Marcia Begalli, Ph.D. **Examining committee:** Jorge Luís Machado do Amaral, Ph.D.; Mariane Rembold Petraglia, Ph.D.; Marisilvia Donadelli, D.Sc.; and João Victor Fonseca Pinto, D.Sc. **Funding:** CAPES.

> Text of the dissertation, translated from Portuguese, with the original numbering and typing errors corrected. This page contains the method, the results and the conclusion (chapters 5 to 7). The introduction, the literature review and the appendices are in [separate chapters](#capitulos). Citations: **[n]**, [references](#referencias).

## Energy ring profile

<a id="fig-6-1"></a>

![Figure 6.1: Mean profile of the 100 rings of the 2017 collision data, for the region of the ensemble at 30≤ ET<40 GeV and 2.37≤ |η| < 2.47](figuras/fig-6-1.png)

**Figure 6.1.** Mean profile of the 100 rings of the 2017 collision data, for the region of the *ensemble* at $`30\leq E_T \lt 40`$ GeV and $`2.37\leq \lvert\eta\rvert \lt 2.47`$. In the figure, the data in blue represent the signal, while those in red represent the *background*. The shaded regions indicate the values of the square root of the variance for the two types of data.

**Data source.** Proton-proton collisions at the LHC recorded by ATLAS in 2017 (*Run 2*). For each candidate, the energy deposited in each calorimeter layer is summed in rings concentric to the most energetic cell ([section 5.2](#sec-5-2)). **Behaviour.** The signal (electrons) concentrates its energy in a few rings of the EM2 layer. The *background* (jets) spreads its energy over the neighbouring rings and reaches the hadronic layers. The standard deviation bands of the two classes overlap. **Dimensionality reduction.** The 100 rings become 84 with the removal of the PS and EM3 layers. The sequence that follows is **84 → 9 → 2**: 84 rings, 9 PCA components ([section 5.4.1](#sec-5-4-1)) and 2 dimensions of the SOM map ([section 5.4.2](#sec-5-4-2)).

## Abstract

The ATLAS experiment, one of the LHC's main detectors, is located at CERN and is part of the world's largest particle accelerator. At the LHC, collisions are generated every 25 ns, reaching an energy of 13 TeV in 2018. Since 2017, the ATLAS experiment has been using the *NeuralRinger* algorithm in the fast stage of the second level of the electron *trigger*. This algorithm condenses the information from the calorimetry system by constructing concentric rings around the most energetic cell in the shower, which are then used as inputs for an ensemble of specialized neural networks.

Currently, the electron *trigger* operates exclusively in the central region of the detector ($`\lvert\eta\rvert \lt 2.5`$), without contemplating the *forward* region ($`\lvert\eta\rvert \gt 2.5`$). However, several physical processes of interest include electrons in their final states which are produced in regions of high pseudorapidity, i.e. close to the particle beam. As ATLAS has operating points that classify samples by means of restrictive criteria of various levels, where each level has more restrictive criteria than others, an operating point with very restrictive criteria has a higher purity, while it has few samples; while the low restrictive criteria have a lower purity, but have a high number of samples.

This work aims to extend the application of the *NeuralRinger* *offline* to the *forward* region of the calorimeter, by emulating the characteristics of this region, readjusting its granularity and using data from the outermost area already covered by the *trigger*. To do this, a clustering model was used, trained with collision data in order to classify whether samples classified in a less restrictive criterion can be incorporated into more restrictive criteria, increasing their statistics and maintaining their purity; this creates an intermediate operating point called *medium+*, since previously rejected samples will be added to the *medium*, making it more robust, but maintaining its original purity.

**Keywords:** *NeuralRinger*, CERN, machine learning.

<a id="capitulos"></a>

## Chapters

| Chapter | Title |
|:---:|---|
| 1 | [Introduction](capitulos/1-introducao.en.md) |
| 2 | [Particle Physics](capitulos/2-fisica-de-particulas.en.md) |
| 3 | [CERN, the LHC and the ATLAS Experiment](capitulos/3-cern-lhc-atlas.en.md) |
| 4 | [ATLAS Electron Identification and Filtering System](capitulos/4-identificacao-de-eletrons.en.md) |
| 5 | [Method](#sec-5) |
| 6 | [Results](#sec-6) |
| 7 | [Conclusion](#sec-7) |
| A–D | [Appendices: PCA, SOM, K-Means and Silhouette](capitulos/apendices.en.md) |

<a id="sec-5"></a>

## 5. Method

The method proposed in this study uses a Clustering algorithm; however, the labels used for the supervised training will be created artificially, taking advantage of a semi-supervised approach, relying on *offline* labelling, sample selection, preprocessing, the application of the training processes of neural models and their evaluation. A representation of the method can be seen in [Figure 5.1](#fig-5-1).

<a id="fig-5-1"></a>

![Figure 5.1: Representation of the method applied in this study](figuras/fig-5-1.png)

**Figure 5.1.** Representation of the method applied in this study.

[Section 5.1](#sec-5-1) presents the method for applying the semi-supervised paradigm and the offline labelling of the input data. The selection of the samples used in the model is presented in [section 5.2](#sec-5-2), while in [section 5.3](#sec-5-3) the samples are normalised as preprocessing. In [section 5.4](#sec-5-4), we detail how the optimal configuration of the models used was obtained, as well as the techniques chosen. It is worth noting that the programming for this study was developed entirely in Python.

<a id="sec-5-1"></a>

### 5.1 Semi-Supervised Training and the Offline Labelling Method

Since ATLAS is a general-purpose experiment, that is, it seeks to study the entire spectrum of physics in the energy range provided by the LHC, it must be prepared to provide as much information as possible for the most diverse types of research in particle physics in the LHC energy region. The data need to have high purity so that rare events can be studied, such as the production of the Higgs Boson or the search for dark matter candidate particles, and this reduces the number of samples selected. Other studies, however, prioritise the largest statistics they can obtain with a more robust database, at the expense of very high purity.

To meet the most diverse needs of the research groups, ATLAS adopts criteria for data selection and acquisition, where one criterion is more restrictive than the other. For *online* and *offline* electron identification, the *NeuralRinger* was configured to provide four of these criteria, called "Operating Points" (OP) - *Tight*, *Medium*, *Loose* and *Very Loose* - where *Tight* is the most restrictive criterion, with higher quality at the expense of the number of samples; *Medium* seeks a balance between quality and quantity in the samples; *Loose* prioritises the number of samples at the expense of their quality; and *Very Loose* is the least restrictive criterion, where the purity of the electrons is lower but the number of samples is larger than at the previous point. Samples classified as "rejected by *Very Loose*" are labelled as *Background*.

To use the semi-supervised approach, an additional labelling is made:

- Positive Class: Samples approved by the *offline* *Medium* criterion.
- Negative Class: Samples rejected by the least restrictive *offline* criterion, *Very Loose*.
- Unlabelled: Samples rejected by *Medium* and approved by *Very Loose* *offline*.

The unlabelled samples will later be classified by the clustering model.

<a id="sec-5-2"></a>

### 5.2 Sample selection

The samples are selected from the collision data obtained in 2017 (*Run 2*), through the T&P method [[1]](#ref-1) of the $`Z \to e^+ e^-`$ boson.

For the signal, samples that met the *offline* T&P requirements for the *medium* criterion were selected; this criterion was required in order to obtain a balance between the quantity and quality of the samples. To select the *background* records, samples rejected by the *offline* T&P requirement for the *Very Loose* criterion were selected.

Since *online* electron identification at ATLAS takes place only in the region $`\lvert\eta\rvert \lt 2.5`$, this study aims to create an electron *trigger* for the EMEC region ($`2.5 \lt \lvert\eta\rvert \lt 3.16`$), emulating its conditions by using the granularity and energy resolution of the Barrel ($`\lvert\eta\rvert \lt 2.5`$). An adaptation was adopted [[2]](#ref-2): the rings corresponding to the PS and EM3 layers were removed, since these layers are not present in the EMEC region. Thus, of the 100 rings present in the Barrel region, the 8 related to the PS and 8 from EM3 were removed, leaving a total of 84 rings. [Table 5.1](#tab-5-1) below shows the initial configuration of the number of rings in the ATLAS calorimetry system, and [Table 5.2](#tab-5-2) then presents the number of rings in the calorimetry system after the removal of the 16 rings.

<a id="tab-5-1"></a>

**Table 5.1.** Number of rings in each layer of the ATLAS calorimetry system.

<table>
  <thead>
    <tr>
      <th>Section</th>
      <th colspan="4" align="center">Electromagnetic</th>
      <th colspan="3" align="center">Hadronic</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th align="left">Layer</th>
      <td align="center">PS</td>
      <td align="center">EM1</td>
      <td align="center">EM2</td>
      <td align="center">EM3</td>
      <td align="center">HAD1</td>
      <td align="center">HAD2</td>
      <td align="center">HAD3</td>
    </tr>
    <tr>
      <th align="left">Rings</th>
      <td align="center">8</td>
      <td align="center">64</td>
      <td align="center">8</td>
      <td align="center">8</td>
      <td align="center">4</td>
      <td align="center">4</td>
      <td align="center">4</td>
    </tr>
  </tbody>
</table>

<a id="tab-5-2"></a>

**Table 5.2.** Number of rings in each layer of the ATLAS calorimetry system after the removal of the 16 rings.

<table>
  <thead>
    <tr>
      <th>Section</th>
      <th colspan="2" align="center">Electromagnetic</th>
      <th colspan="3" align="center">Hadronic</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th align="left">Layer</th>
      <td align="center">EM1</td>
      <td align="center">EM2</td>
      <td align="center">HAD1</td>
      <td align="center">HAD2</td>
      <td align="center">HAD3</td>
    </tr>
    <tr>
      <th align="left">Rings</th>
      <td align="center">64</td>
      <td align="center">8</td>
      <td align="center">4</td>
      <td align="center">4</td>
      <td align="center">4</td>
    </tr>
  </tbody>
</table>

The *ensemble* of neural networks in the ATLAS HLT divides the phase space into 25 regions, 5 in $`\eta`$ and 5 in $`E_T`$. In $`\eta`$, the region with the highest pseudorapidity in which ATLAS has *online* filtering in operation was chosen, the region $`2.37 \lt \lvert\eta\rvert \lt 2.47`$. For $`E_T`$, the intermediate phase space was selected as an initial step, so that the analysis could later be applied to the other energy ranges; the energy phase space $`30\text{ GeV} \lt E_T \lt 40\text{ GeV}`$ was selected, totalling 164,380 signal events and 24,980 background events.

With this labelling and sample selection, it is possible to start the Preprocessing, responsible for preparing the input data for the analyses.

<a id="sec-5-3"></a>

### 5.3 Preprocessing

Since the goal of this study is to apply a semi-supervised approach through a clustering model capable of classifying samples, the input data need to be normalised, thus ensuring convergence and avoiding local minima.

To normalise the input data and prepare them for use in the models described in this study, $`L1`$ Normalisation was used, dividing the energy of the ring by the total energy.

```math
r'_i = \frac{r_i}{\sum_{j=1}^{N} r_j} \quad \forall i = 1, 2, \dots, N
\qquad\text{(5.1)}
```

The input data are then ready to be used in the neural models.

<a id="sec-5-4"></a>

### 5.4 Models Used

Clustering algorithms are known to have their precision compromised when the input data have high dimensionality, due to the well-known Curse of Dimensionality [[3]](#ref-3). To work around this problem, the dimension of the input data was reduced, since after the removal of the rings belonging to the PS and EM3 layers our input data have dimension 84; for this, Dimensionality Reduction with Principal Component Analysis (PCA) was applied. To estimate the uncertainty of the models, Stratified Cross-Validation with 10 *folds* was used, which separates the samples into 10 equal portions, 1 for testing and 9 for training. It is appropriate for the classification problem because it ensures that the proportion of classes is kept between the *folds*, avoiding the problem of unbalanced classes. A *seed* = 512 was used, the same as in the study [[4]](#ref-4) that makes the same granularity adaptation of this region with the same *signal* and *background* samples, in order to have the same shuffling of the samples across our *folds*.

<a id="sec-5-4-1"></a>

#### 5.4.1 Dimensionality Reduction with Principal Component Analysis (PCA)

Principal Component Analysis (PCA) [[5]](#ref-5), used in other studies at ATLAS [[6]](#ref-6), [[7]](#ref-7), [[8]](#ref-8), [[9]](#ref-9), [[10]](#ref-10), was applied for dimensionality reduction, preserving 95% of the total variance of the data. The transformation was performed with whitening enabled, ensuring uncorrelated outputs with unit variance per component. For the spectral decomposition, the *Singular Value Decomposition* (SVD) approach [[5]](#ref-5) was used, ensuring an exact extraction of the eigenvalues and eigenvectors. The model was trained on the labelled training data and, once trained, the transformation is applied separately to the training, test and unlabelled data, giving a representation above the threshold set for the variance explained by the generated components. The algorithm that defines the PCA components and the explanation of this method can be found in [Appendix A](capitulos/apendices.en.md#sec-a).

After reducing the dimensionality of the input data from 84 to 9, a Kohonen Self-Organising Map (SOM) was applied in order to extract useful information and, at the same time, further compact the information into 2-dimensional data.

<a id="sec-5-4-2"></a>

#### 5.4.2 Kohonen Self-Organising Map (SOM)

The approach chosen to explore the data, already normalised and with the 9 dimensions extracted from the PCA, the SOM [[11]](#ref-11), [[12]](#ref-12) is an unsupervised technique based on competitive learning. It consists of a number of neurons, each represented by weight vectors with the same dimension as the input data, creating a two-dimensional map; the size of the map is therefore determined by the number of neurons to be used. To determine the size of the map, a known approach [[6]](#ref-6), [[13]](#ref-13) was used, based on the number of samples through equation 5.2.

```math
n_x n_y = 5\sqrt{n_d}
\qquad\text{(5.2)}
```

In this equation, $`n_x`$ and $`n_y`$ represent the size (*grid*) of this map in two dimensions, that is, the number of neurons in $`X`$ and $`Y`$, while $`n_d`$ represents the number of input data samples. The proportion between $`n_x`$ and $`n_y`$ is described by the difference between how much the second PCA component explains the variance and how much the first PCA component explains the variance. Since the proportion of these values is 1 to 2, we have the following final equation.

```math
\left( \frac{2}{3} n_x , \frac{1}{3} n_y \right) = 5\sqrt{n_d}
\qquad\text{(5.3)}
```

Since the input data are composed of 189,344 samples, applying this number to equation 5.3 implies:

```math
\begin{aligned}
n_x &= 33 \text{ neurons} \\
n_y &= 66 \text{ neurons}
\end{aligned}
\qquad\text{(5.4–5.5)}
```

The SOM map was therefore configured with a size of $`(33\times66)`$. The $`\sigma`$, which is a parameter of the SOM map, was varied between 0 and 1 in order to assess its influence on the result of the model. The *learning rate* was also varied for the same assessment. An exponential decay method for this parameter was also assessed, in order to escape local minima and, at the end of the training, to allow a minimum adjustment in the model. [Figure 5.2](#fig-5-2) shows the decay of this parameter over the iterations.

<a id="fig-5-2"></a>

![Figure 5.2: Decay of the learning rate parameter in the SOM map](figuras/fig-5-2.png)

**Figure 5.2.** Decay of the *learning rate* parameter in the SOM map.

The number of iterations was also assessed in this step, reaching a value with low reconstruction error at 200,000 iterations. The neighbourhood function chosen was the Gaussian, the topology of the SOM map is rectangular and the *seed* = 512.

The SOM was trained on the data of the components created by the PCA, in each training *fold*, and later applied separately to the training, test and unlabelled data. The SOM method is explained in more detail in [Appendix B](capitulos/apendices.en.md#sec-b).

After the model is trained with the components created by the PCA, the unsupervised neural model **K-Means** will be used on the SOM map, dividing it into *clusters*.

<a id="sec-5-4-3"></a>

#### 5.4.3 K-Means

With the distance map between the neurons of the SOM (U-Matrix), it is possible to use a neural model to label the neurons of this map. The *K-Means* model [[14]](#ref-14), [[15]](#ref-15), explained in more detail in [Appendix C](capitulos/apendices.en.md#sec-c), was then selected as an unsupervised approach to label the SOM neurons as belonging to a *cluster*.

To find the optimal number of *clusters* to be used in the model, the silhouette figure of merit [[15]](#ref-15) was used, which is a measure for determining this optimal number. This method, used to assess the quality of the *clusters*, is explained in more detail in [Appendix D](capitulos/apendices.en.md#sec-d).

*K-means* was applied with 2 to 10 *clusters* in a training of 200,000 iterations in *mini-batches* of 10,000 iterations on the neurons of the *U-Matrix*. Each configuration was restarted 50 times to avoid local minima, using the *k-means++* initialisation algorithm [[16]](#ref-16).

In all the *folds*, a value of 2 *clusters* was obtained; it was then assessed which of these *clusters* refers to the *signal* and which refers to the *background*. *K-Means* was trained on the training data, and then the labelling was applied to the training, test and unlabelled data. It is thus possible to evaluate the model, using the labels from the supervised training as true labels.

Since all the *folds* were classified into 2 clusters, it is understood that one refers to the signal and the other to the *background*; the accuracy between the labels generated by *K-Means* and the *offline* labels was then assessed to determine whether each *cluster* is signal or *background*. To determine whether there is a subdivision of the *clusters*, *K-Means* was applied a second time, with the same settings, to the *cluster* referring to the *background*. This method is explained in more detail in [Appendix C](capitulos/apendices.en.md#sec-c).

<a id="sec-6"></a>

## 6. Results

This chapter presents the results obtained by applying the method presented in [Chapter 5](#sec-5). For the sample selection, collision data from 2017 were used, in the region of the *ensemble* corresponding to the energy $`30\text{ GeV} \lt E_T \lt 40\text{ GeV}`$ and to $`2.37 \lt \lvert\eta\rvert \lt 2.47`$ in $`\eta`$, as mentioned in [section 5.2](#sec-5-2), using the offline labelling presented in [section 5.1](#sec-5-1), in order to use the semi-supervised paradigm to incorporate initially unlabelled data into the Positive Class set. The samples selected went through the granularity reduction described in [section 5.2](#sec-5-2), in order to emulate the conditions of the region neighbouring $`\lvert\eta\rvert \gt 2.5`$. [Figure 6.1](#fig-6-1) presents the mean profile of the rings, after normalisation, considering the construction of the rings presented in [Table 5.1](#tab-5-1), and [Figure 6.2](#fig-6-2) presents the mean profile of the rings, after normalisation, considering the granularity reduction presented in [Table 5.2](#tab-5-2).

<a id="fig-6-2"></a>

![Figure 6.2: Mean profile of the 84 rings, after the granularity reduction indicated in Table 5.2, for the region of the ensemble at 30≤ ET<40 GeV and 2.37≤ |η| < 2.47](figuras/fig-6-2.png)

**Figure 6.2.** Mean profile of the 84 rings, after the granularity reduction indicated in [Table 5.2](#tab-5-2), for the region of the *ensemble* at $`30\leq E_T \lt 40`$ GeV and $`2.37\leq \lvert\eta\rvert \lt 2.47`$. In the figure, the data in blue represent the signal, while those in red represent the *background*. The shaded regions indicate the values of the square root of the variance for the two types of data.

The data labelled as *Positive Class* and *Negative Class* will take part in the training of the model and will be submitted to the Cross-Validation method, while the unlabelled data will not take part in this method. At the end of the method, these will be the data classified.

<a id="sec-6-1"></a>

### 6.1 Cross-Validation

Stratified Cross-Validation is applied to the samples selected for training the model, adopting 10 *folds*, 9 for training and 1 for testing, in order to estimate the statistical uncertainty of the models mentioned in [section 5.4](#sec-5-4). Since clustering algorithms do not perform well on high-dimensional input data, the method chosen to reduce the dimension of the input samples was PCA, applied to each training *fold* separately, extracting components until they add up to 95% of the explained variance of the input data. [Figure 6.3](#fig-6-3) shows the mean cumulative variance and the mean variance explained for each component, with the standard deviation between the *folds* after each component extracted from the PCA. Respecting the limit of at least 95% of explained variance, a total of 9 components are extracted in each *fold*.

<a id="fig-6-3"></a>

![Figure 6.3: Mean cumulative variance (line) and mean variance explained by each component (bars), as well as the standard deviation for the variation of the explained variance in each component](figuras/fig-6-3.png)

**Figure 6.3.** Mean cumulative variance (line) and mean variance explained by each component (bars), as well as the standard deviation for the variation of the explained variance in each component. It also shows that the 95% explained variance threshold is exceeded with 9 components.

The plot in [Figure 6.3](#fig-6-3) suggests that the components explain very close variances between similar components of distinct *folds*.

After the 9 components are extracted, the same weights used in the PCA model for training are applied to the test data and to the unlabelled data. To ensure that the components were extracted correctly, the covariance of the eigenvectors between each of the 9 components was observed, for each *fold*, in the training set. [Figure 6.4](#fig-6-4) shows, for *fold* 1, the heat map of the covariance between the eigenvectors of each component extracted by the PCA, in the training set. The calculation of the Covariance is shown in Equation 6.1. As expected, the covariance between distinct components is zero, while identical ones have a non-zero, positive variance.

```math
\text{cov}(\text{PC}_i, \text{PC}_j) = 0, \quad \text{for } i \neq j
\qquad\text{(6.1)}
```

The Pearson correlation between components $`X`$ and $`Y`$ is defined as:

```math
\rho(X, Y) = \frac{\text{cov}(X, Y)}{\sigma_X \sigma_Y}
\qquad\text{(6.2)}
```

Since the covariance between different principal components is zero:

```math
\text{cov}(\text{PC}_i, \text{PC}_j) = 0, \quad \text{for } i \neq j
\qquad\text{(6.3)}
```

It follows that the correlation between the principal components will also be:

```math
\rho(\text{PC}_i, \text{PC}_j) = 1, \quad \text{for } i = j
\qquad\text{(6.4)}
```

[Figure 6.5](#fig-6-5) accordingly shows the heat map of the Pearson Correlation between the eigenvectors of the 9 components.

<a id="fig-6-4"></a>

![Figure 6.4: Heat map of the covariance between the 9 components extracted by the PCA, for fold 1](figuras/fig-6-4.png)

**Figure 6.4.** Heat map of the covariance between the 9 components extracted by the PCA, for *fold* 1.

<a id="fig-6-5"></a>

![Figure 6.5: Heat map of the Pearson Correlation between the eigenvectors of the 9 components extracted by the PCA, for fold 1](figuras/fig-6-5.png)

**Figure 6.5.** Heat map of the Pearson Correlation between the eigenvectors of the 9 components extracted by the PCA, for *fold* 1.

The angles between the vectors that make up each component, between the *folds*, were also evaluated. [Figure 6.6](#fig-6-6) shows that the vectors of all the components have angles, in degrees, very close to zero, confirming that the same components, between different *folds*, are really similar.

<a id="fig-6-6"></a>

![Figure 6.6: For each component, the heat map of the angle formed by the eigenvector of that component, between two folds, extracted by the PCA](figuras/fig-6-6.png)

**Figure 6.6.** For each component, the heat map of the angle formed by the eigenvector of that component, between two *folds*, extracted by the PCA.

To ensure that all the components are orthogonal to each other (except for a component with itself), [Figure 6.7](#fig-6-7) shows, for each *fold*, the heat map of the angle between the eigenvectors of each component extracted by the PCA.

<a id="fig-6-7"></a>

![Figure 6.7: Heat map of the angle between the eigenvectors of the 9 components, in each fold](figuras/fig-6-7.png)

**Figure 6.7.** Heat map of the angle between the eigenvectors of the 9 components, in each *fold*.

Since all the characteristics of the PCA seem to agree with the literature, it was then analysed whether the eigenvectors between the components and the rings differ between the *folds*.

To assess this, the heat map of the eigenvectors of the components with respect to the rings was made for *fold* 1, shown in [Figure 6.8](#fig-6-8). The same was then done for *fold* 2, shown in [Figure 6.9](#fig-6-9). Finally, the difference between the heat maps of *fold* 1 and *fold* 2 was computed, as can be seen in [Figure 6.10](#fig-6-10), where we observe that this difference is relatively small, of the order of $`10^{-3}`$ or less. The differences between the other *folds* follow the same behaviour.

<a id="fig-6-8"></a>

![Figure 6.8: For fold 1, the heat map of the eigenvectors that make up the transformation between the 84 rings and the 9 PCA components](figuras/fig-6-8.png)

**Figure 6.8.** For *fold* 1, the heat map of the eigenvectors that make up the transformation between the 84 rings and the 9 PCA components.

<a id="fig-6-9"></a>

![Figure 6.9: For fold 2, the heat map of the eigenvectors that make up the transformation between the 84 rings and the 9 PCA components](figuras/fig-6-9.png)

**Figure 6.9.** For *fold* 2, the heat map of the eigenvectors that make up the transformation between the 84 rings and the 9 PCA components.

<a id="fig-6-10"></a>

![Figure 6.10: The heat map of the difference between the eigenvectors that make up the transformation between the 84 rings and the 9 PCA components, for fold 1 and fold 2](figuras/fig-6-10.png)

**Figure 6.10.** The heat map of the difference between the eigenvectors that make up the transformation between the 84 rings and the 9 PCA components, for *fold* 1 and *fold* 2.

After applying the transformation to the training, test and unlabelled data, the SOM map was applied to reduce the dimension of the data, in order to visualise the information compacted by the PCA and to be used as input data for the clustering model. For this, a U-Matrix was created for each *fold* with the settings: map size $`(X \times Y)=(35 \times 70)`$, $`\sigma=1`$, *Learning Rate* (Lr) = 1, *seed*=512 and Gaussian neighbourhood function, on the components extracted from the training data. The impact on the SOM map was then analysed at every 100,000 iterations, as shown in [Figure 6.11](#fig-6-11). [Figure 6.12](#fig-6-12) shows the result for 1,000,000 iterations.

<a id="fig-6-11"></a>

![Figure 6.11: In the upper plots, the activation heat map of the SOM neurons, from left to right: 100,000 iterations, 200,000 iterations, 300,000 iterations and 400,000 iterations](figuras/fig-6-11.png)

**Figure 6.11.** In the upper plots, the activation heat map of the SOM neurons, from left to right: 100,000 iterations, 200,000 iterations, 300,000 iterations and 400,000 iterations. The lower plots are the respective U-Matrices generated by the SOM. SOM settings: $`(X \times Y)=(35 \times 70)`$, $`\sigma=1`$, Lr = 1, *seed*=512 and Gaussian neighbourhood function.

<a id="fig-6-12"></a>

![Figure 6.12: On the left, the activation heat map of the SOM neurons and, on the right, the respective U-Matrix, generated by the SOM](figuras/fig-6-12.png)

**Figure 6.12.** On the left, the activation heat map of the SOM neurons and, on the right, the respective U-Matrix, generated by the SOM. SOM settings: 1,000,000 iterations, $`(X \times Y)=(35 \times 70)`$, $`\sigma=1`$, Lr = 1, *seed*=512 and Gaussian neighbourhood function.

The impact of varying $`\sigma`$ and Lr was then assessed. The same plots were obtained for $`\sigma =0.5`$, as can be seen in [Figure 6.13](#fig-6-13). [Figure 6.14](#fig-6-14) shows the respective plots for 1,000,000 iterations.

<a id="fig-6-13"></a>

![Figure 6.13: In the upper plots, the activation heat map of the SOM neurons, from left to right: 100,000 iterations, 200,000 iterations, 300,000 iterations and 400,000 iterations](figuras/fig-6-13.png)

**Figure 6.13.** In the upper plots, the activation heat map of the SOM neurons, from left to right: 100,000 iterations, 200,000 iterations, 300,000 iterations and 400,000 iterations. The lower plots are the respective U-Matrices generated by the SOM. SOM settings: $`(X \times Y)=(35 \times 70)`$, $`\sigma=0.5`$, Lr = 1, *seed*=512 and Gaussian neighbourhood function.

<a id="fig-6-14"></a>

![Figure 6.14: On the left, the activation heat map of the SOM neurons and, on the right, the respective U-Matrix, generated by the SOM](figuras/fig-6-14.png)

**Figure 6.14.** On the left, the activation heat map of the SOM neurons and, on the right, the respective U-Matrix, generated by the SOM. SOM settings: 1,000,000 iterations, $`(X \times Y)=(35 \times 70)`$, $`\sigma=0.5`$, Lr = 1, *seed*=512 and Gaussian neighbourhood function.

As a next step, the same procedure was repeated with *learning rate* = 2, shown in [Figure 6.15](#fig-6-15).

<a id="fig-6-15"></a>

![Figure 6.15: In the upper plots, the activation heat map of the SOM neurons, from left to right: 100,000 iterations, 200,000 iterations, 300,000 iterations and 400,000 iterations](figuras/fig-6-15.png)

**Figure 6.15.** In the upper plots, the activation heat map of the SOM neurons, from left to right: 100,000 iterations, 200,000 iterations, 300,000 iterations and 400,000 iterations. The lower plots are the respective U-Matrices generated by the SOM. SOM settings: $`(X \times Y)=(35 \times 70)`$, $`\sigma=1`$, Lr = 2, *seed*=512 and Gaussian neighbourhood function.

Three strategies were applied to optimise the result of the SOM map. The first is the adjustment of the map size to $`33 \times 66`$; the second was the implementation of an exponentially decreasing Lr to escape local minima; and the third was training in *batches* of 10,000 samples, for reasons of processing capacity.

For each *fold*, the *Silhouette* method [[17]](#ref-17) was applied to determine the best number of *clusters*, and *K-Means* was then used to classify the neurons of the map as belonging to one class or the other. [Figure 6.16](#fig-6-16) shows this process, from left to right: the U-Matrix, the *Silhouette* method from 2 to 10 *clusters*, for one of the *folds*, and the classification made by *K-Means*.

<a id="fig-6-16"></a>

![Figure 6.16: From left to right, the U-Matrix extracted by the SOM; the result of the Silhouette method; the result of the classification made by K-Means for 2 clusters](figuras/fig-6-16.png)

**Figure 6.16.** From left to right, the U-Matrix extracted by the SOM; the result of the *Silhouette* method; the result of the classification made by *K-Means* for 2 *clusters*. The SOM settings are: 300,000 iterations, $`(X \times Y)=(33 \times 66)`$, $`\sigma=1`$, exponentially decreasing Lr, *seed*=512 and Gaussian neighbourhood function.

To check the class representativeness and to ensure that the *clusters* were separated correctly, for each *offline* label (Tight, Medium, Loose, Very Loose and Background) a heat map was made ([Figure 6.17](#fig-6-17)) showing how many times each neuron was the winner during the training of the SOM, for one *fold*.

<a id="fig-6-17"></a>

| (a) | (b) | (c) |
|:---:|:---:|:---:|
| ![Figure 6.17 (1): For one fold: (a) U-Matrix created by the SOM, (b) class representativeness for tight = 1, (c) class representativeness for medium = 1, (d) class representativeness for loose = 1, (e) class representativeness for very lo](figuras/fig-6-17-a.png) | ![Figure 6.17 (2): For one fold: (a) U-Matrix created by the SOM, (b) class representativeness for tight = 1, (c) class representativeness for medium = 1, (d) class representativeness for loose = 1, (e) class representativeness for very lo](figuras/fig-6-17-b.png) | ![Figure 6.17 (3): For one fold: (a) U-Matrix created by the SOM, (b) class representativeness for tight = 1, (c) class representativeness for medium = 1, (d) class representativeness for loose = 1, (e) class representativeness for very lo](figuras/fig-6-17-c.png) |
| **(d)** | **(e)** | **(f)** |
| ![Figure 6.17 (4): For one fold: (a) U-Matrix created by the SOM, (b) class representativeness for tight = 1, (c) class representativeness for medium = 1, (d) class representativeness for loose = 1, (e) class representativeness for very lo](figuras/fig-6-17-d.png) | ![Figure 6.17 (5): For one fold: (a) U-Matrix created by the SOM, (b) class representativeness for tight = 1, (c) class representativeness for medium = 1, (d) class representativeness for loose = 1, (e) class representativeness for very lo](figuras/fig-6-17-e.png) | ![Figure 6.17 (6): For one fold: (a) U-Matrix created by the SOM, (b) class representativeness for tight = 1, (c) class representativeness for medium = 1, (d) class representativeness for loose = 1, (e) class representativeness for very lo](figuras/fig-6-17-f.png) |

**Figure 6.17.** For one *fold*: (a) U-Matrix created by the SOM, (b) class representativeness for *tight* = 1, (c) class representativeness for *medium* = 1, (d) class representativeness for *loose* = 1, (e) class representativeness for *very loose* = 1 and (f) class representativeness for *very loose* = 0 (jets).

Another relevant analysis of class representativeness is the classification of each neuron of the map according to the class for which it was most often the winning neuron. The classification in the plot is made as follows:

- Blue: Tight = 1
- Green: Tight = 0 and Medium = 1
- Yellow: Medium = 0 and Loose = 1
- Orange: Loose = 0 and Very Loose = 1
- Red: Very Loose = 0

This analysis can be seen in the plots for the training set (d) and for the test set (e) of [Figure 6.18](#fig-6-18), which show that the distribution of classes in the SOM map is aligned with the K-Means classification, and that the blue neurons in the training set are much more concentrated, while in the test set the *cluster* referring to the *background* is much more diverse and therefore noisier to classify. For (a), (b) and (c), the same method applied to [Figure 6.16](#fig-6-16) was used.

<a id="fig-6-18"></a>

| (a) | (b) |   |
|:---:|:---:|:---:|
| ![Figure 6.18 (1): For each fold: (a) the U-Matrix created by the SOM, (b) the Silhouette analysis, (c) the classification by K-Means, (d) the classification of the neurons by the class representativeness of the SOM map on the training set](figuras/fig-6-18-a.png) | ![Figure 6.18 (2): For each fold: (a) the U-Matrix created by the SOM, (b) the Silhouette analysis, (c) the classification by K-Means, (d) the classification of the neurons by the class representativeness of the SOM map on the training set](figuras/fig-6-18-b.png) |  |
| **(c)** | **(d)** | **(e)** |
| ![Figure 6.18 (3): For each fold: (a) the U-Matrix created by the SOM, (b) the Silhouette analysis, (c) the classification by K-Means, (d) the classification of the neurons by the class representativeness of the SOM map on the training set](figuras/fig-6-18-c.png) | ![Figure 6.18 (4): For each fold: (a) the U-Matrix created by the SOM, (b) the Silhouette analysis, (c) the classification by K-Means, (d) the classification of the neurons by the class representativeness of the SOM map on the training set](figuras/fig-6-18-d.png) | ![Figure 6.18 (5): For each fold: (a) the U-Matrix created by the SOM, (b) the Silhouette analysis, (c) the classification by K-Means, (d) the classification of the neurons by the class representativeness of the SOM map on the training set](figuras/fig-6-18-e.png) |

**Figure 6.18.** For each *fold*: (a) the U-Matrix created by the SOM, (b) the *Silhouette* analysis, (c) the classification by *K-Means*, (d) the classification of the neurons by the class representativeness of the SOM map on the training set and (e) the classification of the neurons by the class representativeness of the SOM map on the test set.

Another strategy applied was to assess a second application of *K-Means* to the SOM map, but only to the *cluster* referring to the *Background*. These results can be seen in [Figure 6.19](#fig-6-19).

<a id="fig-6-19"></a>

|  | U-Matrix | Silhouette 1 | K-Means 1 | Silhouette 2 | K-Means 2 |
|---|---|---|---|---|---|
| **Fold 1** | ![Figure 6.19 (1): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-11.png) | ![Figure 6.19 (2): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-12.png) | ![Figure 6.19 (3): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-13.png) | ![Figure 6.19 (4): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-14.png) | ![Figure 6.19 (5): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-15.png) |
| **Fold 2** | ![Figure 6.19 (6): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-21.png) | ![Figure 6.19 (7): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-22.png) | ![Figure 6.19 (8): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-23.png) | ![Figure 6.19 (9): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-24.png) | ![Figure 6.19 (10): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-25.png) |
| **Fold 3** | ![Figure 6.19 (11): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-31.png) | ![Figure 6.19 (12): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-32.png) | ![Figure 6.19 (13): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-33.png) | ![Figure 6.19 (14): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-34.png) | ![Figure 6.19 (15): The plots in the upper row refer to fold 1, those in the middle row to fold 2 and those in the lower row to fold 3](figuras/fig-6-19-35.png) |

**Figure 6.19.** The plots in the upper row refer to *fold* 1, those in the middle row to *fold* 2 and those in the lower row to *fold* 3. From left to right, the U-Matrix generated by the SOM map, the *Silhouette* method for the first *K-means*, the first *K-Means* classification, the second application of the *Silhouette* method to the *cluster* of the first *K-Means* referring to the *background* and the result of the second application of *K-Means* to the *background* *cluster* of the first application.

To ensure that K-Means is classifying as signal the data with class representativeness referring to the signal, these labels were assessed through the accuracy.

```math
\text{Acc}(P, Q) = \sum_{i} \min(P_i, Q_i)
\qquad\text{(6.5)}
```

If the accuracy is greater than 50%, the classification is correct; otherwise, the label is inverted.

After this method is trained on the training set and applied separately to the training, test and unlabelled sets, it is possible to extract the confusion matrices of the classifications between *K-Means* and the *offline* labels discussed in [section 5.1](#sec-5-1), which can be seen in [Figure 6.20](#fig-6-20) for the *tight* samples, [Figure 6.21](#fig-6-21) for the *medium* samples, [Figure 6.22](#fig-6-22) for the *loose* samples, [Figure 6.23](#fig-6-23) for the *very loose* samples and [Figure 6.24](#fig-6-24) for the unlabelled samples.

<a id="fig-6-20"></a>

![Figure 6.20: Confusion matrices of the training set (left) and the test set (right) between the K-Means classification and the offline label, for the tight=1 samples](figuras/fig-6-20.png)

**Figure 6.20.** Confusion matrices of the training set (left) and the test set (right) between the *K-Means* classification and the *offline* label, for the *tight*=1 samples.

<a id="fig-6-21"></a>

![Figure 6.21: Confusion matrices of the training set (left) and the test set (right) between the K-Means classification and the offline label, for the tight=0 and medium=1 samples](figuras/fig-6-21.png)

**Figure 6.21.** Confusion matrices of the training set (left) and the test set (right) between the *K-Means* classification and the *offline* label, for the *tight*=0 and *medium*=1 samples.

<a id="fig-6-22"></a>

![Figure 6.22: Confusion matrices of the training set (left) and the test set (right) between the K-Means classification and the offline label, for the medium=0 and loose=1 samples](figuras/fig-6-22.png)

**Figure 6.22.** Confusion matrices of the training set (left) and the test set (right) between the *K-Means* classification and the *offline* label, for the *medium*=0 and *loose*=1 samples.

<a id="fig-6-23"></a>

![Figure 6.23: Confusion matrices of the training set (left) and the test set (right) between the K-Means classification and the offline label, for the loose=0 and very loose=1 samples](figuras/fig-6-23.png)

**Figure 6.23.** Confusion matrices of the training set (left) and the test set (right) between the *K-Means* classification and the *offline* label, for the *loose*=0 and *very loose*=1 samples.

<a id="fig-6-24"></a>

![Figure 6.24: Confusion matrix between the K-Means classification and the offline label, for the unlabelled samples](figuras/fig-6-24.png)

**Figure 6.24.** Confusion matrix between the *K-Means* classification and the *offline* label, for the unlabelled samples.

<a id="tab-6-1"></a>

**Table 6.1.** Confusion matrices between the *offline* label and the *K-Means* classification, on the test set and on the unlabelled samples. Mean of the 10 *folds* ± margin of the 95% CI; percentages over all the samples of each matrix. Values from Figures 6.20 to 6.24, which show the standard deviation. The margin was computed for this page (Student's t, 9 degrees of freedom: 0.715 × deviation) and is approximate, because the *folds* share training data. TN: true negative; FP: false positive; FN: false negative; TP: true positive; the signal is the positive class.

<table>
  <thead>
    <tr>
      <th rowspan="3">Criterion</th>
      <th colspan="2" align="center"><em>Offline</em> label: <em>background</em></th>
      <th colspan="2" align="center"><em>Offline</em> label: signal</th>
    </tr>
    <tr>
      <th colspan="2" align="center"><em>K-Means</em> classification</th>
      <th colspan="2" align="center"><em>K-Means</em> classification</th>
    </tr>
    <tr>
      <th align="center"><em>Background</em> (TN)</th>
      <th align="center">Signal (FP)</th>
      <th align="center"><em>Background</em> (FN)</th>
      <th align="center">Signal (TP)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th align="left">Tight</th>
      <td align="center">6,244 ± 4,658<br>(32.97% ± 24.60%)</td>
      <td align="center">3,206 ± 878<br>(16.93% ± 4.64%)</td>
      <td align="center">6,265 ± 4,662<br>(33.09% ± 24.62%)</td>
      <td align="center">3,220 ± 874<br>(17.01% ± 4.62%)</td>
    </tr>
    <tr>
      <th align="left">Medium</th>
      <td align="center">6,913 ± 5,157<br>(36.51% ± 27.23%)</td>
      <td align="center">2,537 ± 380<br>(13.40% ± 2.01%)</td>
      <td align="center">6,944 ± 5,166<br>(36.68% ± 27.28%)</td>
      <td align="center">2,541 ± 372<br>(13.42% ± 1.97%)</td>
    </tr>
    <tr>
      <th align="left">Loose</th>
      <td align="center">7,304 ± 5,449<br>(38.57% ± 28.78%)</td>
      <td align="center">2,146 ± 92<br>(11.33% ± 0.49%)</td>
      <td align="center">7,339 ± 5,460<br>(38.76% ± 28.83%)</td>
      <td align="center">2,146 ± 87<br>(11.33% ± 0.46%)</td>
    </tr>
    <tr>
      <th align="left">Very Loose</th>
      <td align="center">8,202 ± 6,121<br>(43.32% ± 32.32%)</td>
      <td align="center">1,247 ± 586<br>(6.59% ± 3.10%)</td>
      <td align="center">8,234 ± 6,125<br>(43.49% ± 32.35%)</td>
      <td align="center">1,251 ± 591<br>(6.61% ± 3.12%)</td>
    </tr>
    <tr>
      <th align="left">Unlabelled</th>
      <td align="center">4,592 ± 3,380<br>(49.50% ± 36.44%)</td>
      <td align="center">1.00 ± 0.75<br>(0.01% ± 0.01%)</td>
      <td align="center">4,683 ± 3,380<br>(50.48% ± 36.44%)</td>
      <td align="center">1.00 ± 0.75<br>(0.01% ± 0.01%)</td>
    </tr>
  </tbody>
</table>

The confusion matrices point to a large variation of the model between the *folds*, but on average the model indicates that most of the samples should not be classified as *medium*, for the training samples as well as for the test and unlabelled ones.

<a id="sec-7"></a>

## 7. Conclusion

The field of High Energy Physics is characterised by an environment of high event rate and high dimensionality, resulting from the segmentation of the detectors. In addition, the presence of a dense volume of noise makes it difficult to identify the physical phenomena of interest. These particularities make this field especially suitable for developing and evaluating Computational Intelligence techniques. This work developed a model capable of simulating the conditions of an electron *trigger* in the high-pseudorapidity region of ATLAS, as a possible extension of the *NeuralRinger* to the region of $`\lvert\eta\rvert \gt 2.5`$. After this simulation, the model was able to classify electrons, already labelled by the *offline* model, through a semi-supervised approach by means of a clustering model, creating an intermediate operating point named *medium+*. For this, models were used to reduce the dimensionality of the input samples, since the weakness of clustering algorithms on high-dimensional data is well known. The *K-Means* model was then used to classify the input samples and check whether or not they should be incorporated into the *medium+* operating point. The results indicate that, despite the high variation of the model, it manages to classify as signal (for the *medium+* operating point) a small portion of the *loose* and *very loose* samples, in order to meet the most diverse demands imposed by ATLAS.

<a id="sec-7-1"></a>

### 7.1 Future Work

This is a work in progress. The absence of L1Calo selection for the region with $`\lvert\eta\rvert \gt 2.5`$ is the greatest obstacle to building the rings online and to developing the Trigger for the Forward region; nevertheless, the emulation of this method for a low-granularity region manages to incorporate samples into the training set, so that it can meet the most diverse needs at ATLAS, in a region where this *trigger* is not in operation.

Another alternative for simulating the granularity of the *Forward* region consists of removing the PS and EM3 calorimeter layers and then grouping the rings of the other layers. This approach makes it possible to reproduce not only the absence of certain calorimeter layers in this region, in contrast with the barrel region, but also the coarser granularity that characterises this high-pseudorapidity region.

In addition to PCA, used to reduce the dimension of the input data, other methods with this purpose can be explored, such as ICA, or autoencoder-based or non-linear methods.

For the SOM, the hexagonal structure can be explored, which changes the way the map is arranged as well as the number of neighbours of each neuron.

The next step is to apply this method to other energy ranges, in order to explore whether there is any different behaviour when we change the regions of the *ensemble*. Additionally, this model can be expanded to the *Run 3* data. Another approach that can be applied is the creation of other intermediate operating points with the same purpose, hypothetical *tight+*, *loose+* or *very loose+*, and to assess whether the behaviour of the methods remains the same.

## Data availability

The collision data are private to the ATLAS experiment and are not distributed on this page.

## Acknowledgements

To the advisor, José Manoel de Seixas, to the co-advisor, Marcia Begalli, and to Natanael Moura Junior, for their guidance and support. To the examining committee, for their suggestions. To UFRJ, COPPE and the Electrical Engineering Program (PEE), for the education and infrastructure. To CAPES, for the financial support. To the colleagues of the ATLAS experiment at CERN, for the scientific collaboration and discussions. To the colleagues and professors of LPS (COPPE/UFRJ).

## How to cite

MARCIANO, F. P. *Aprendizado semi-supervisionado para filtragem offline em uma região de baixa resolução para um calorímetro finamente segmentado*. Master’s dissertation (Electrical Engineering) – COPPE, Federal University of Rio de Janeiro, Rio de Janeiro, 2025.

<a id="referencias"></a>

## References

<a id="ref-1"></a>[1] ATLAS COLLABORATION. *Electron efficiency measurements with the ATLAS detector using the 2015 LHC proton-proton collision data*. ATLAS-CONF-2016-024. CERN, 2016. <https://cds.cern.ch/record/2157687>

<a id="ref-2"></a>[2] SCHEFER, M. *NeuralRinger: A Machine Learning-Based Electron Identification Algorithm in the Forward Region of the ATLAS Detector*. ATL-DAQ-PROC-2023-001. CERN, 2023. <https://cds.cern.ch/record/2851302/files/ATL-DAQ-PROC-2023-001.pdf>

<a id="ref-3"></a>[3] SARKAR, S.; GHOSH, A. K. On perfect clustering of high dimension, low sample size data. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, v. 42, n. 9, p. 2257–2272, 2020. <https://doi.org/10.1109/TPAMI.2019.2912599>

<a id="ref-4"></a>[4] FERREIRA, I. S. *Aprendizado profundo para filtragem online numa região de baixa resolução de um calorímetro finamente segmentado*. Master's dissertation – COPPE/UFRJ, Rio de Janeiro, 2022.

<a id="ref-5"></a>[5] JOLLIFFE, I. T.; CADIMA, J. Principal component analysis: a review and recent developments. *Philosophical Transactions of the Royal Society A*, v. 374, n. 2065, 20150202, 2016. <https://doi.org/10.1098/rsta.2015.0202>

<a id="ref-6"></a>[6] FERREIRA, F. G. *Classificação de petróleo*. D.Sc. thesis – COPPE/UFRJ, Rio de Janeiro, 2018. <https://pantheon.ufrj.br/bitstream/11422/11354/1/887615.pdf>

<a id="ref-7"></a>[7] TORRES, R. C. *Sistema Online de Filtragem em um Ambiente com Alta Taxa de Eventos e Fina Granularidade*. D.Sc. thesis – COPPE/UFRJ, Rio de Janeiro, 2010.

<a id="ref-8"></a>[8] SOUZA, D. M.; MENEGUIN, C. A. D.; XAVIER, F. M. V.; NÓBREGA, R. A. Desenvolvimento de Algoritmos Computacionais para Identificação de Elétrons para o Experimento ATLAS. *Principia*, Juiz de Fora, v. 17, p. 107–116, 2013.

<a id="ref-9"></a>[9] ATLAS COLLABORATION. *ATLAS: Detector and physics performance technical design report*. CERN-LHCC-99-14. CERN, 1999. <https://cds.cern.ch/record/1213930>

<a id="ref-10"></a>[10] ATLAS COLLABORATION. *The new Fast Calorimeter Simulation in ATLAS*. ATL-SOFT-PUB-2018-002. CERN, 2018. <https://cds.cern.ch/record/2630434/files/ATL-SOFT-PUB-2018-002.pdf>

<a id="ref-11"></a>[11] KOHONEN, T. *Self-Organizing Maps*. 3rd ed. Springer, 2001. (Springer Series in Information Sciences, v. 30). <https://doi.org/10.1007/978-3-642-56927-2>

<a id="ref-12"></a>[12] SIMAS FILHO, E. F. *Análise Não-Linear de Componentes Independentes para uma Filtragem Online Baseada em Calorimetria de Alta Energia e com Fina Segmentação*. D.Sc. thesis – COPPE/UFRJ, Rio de Janeiro, 2010.

<a id="ref-13"></a>[13] TIAN, J.; AZARIAN, M. H.; PECHT, M. Anomaly Detection Using Self-Organizing Maps-Based K-Nearest Neighbor Algorithm. *PHM Society European Conference*, v. 2, n. 1, 2014. <https://doi.org/10.36001/phme.2014.v2i1.1554>

<a id="ref-14"></a>[14] BISHOP, C. M. *Pattern Recognition and Machine Learning*. Springer, 2006. <https://www.springer.com/gp/book/9780387310732>

<a id="ref-15"></a>[15] LENSSEN, L.; SCHUBERT, E. Medoid Silhouette clustering with automatic cluster number selection. arXiv:2309.03751, 2023. <https://arxiv.org/abs/2309.03751>

<a id="ref-16"></a>[16] ARTHUR, D.; VASSILVITSKII, S. k-means++: The advantages of careful seeding. In: *Proceedings of the eighteenth annual ACM-SIAM symposium on Discrete algorithms*. SIAM, 2007, p. 1027–1035.

<a id="ref-17"></a>[17] ROUSSEEUW, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, v. 20, p. 53–65, 1987. <https://doi.org/10.1016/0377-0427%2887%2990125-7>

<a id="ref-18"></a>[18] ATLAS COLLABORATION. *ATLAS Experiment*. 2025. Accessed: 17 Feb. 2025. <https://atlas.cern>

<a id="ref-19"></a>[19] CERN. *The European Organization for Nuclear Research*. 2025. Accessed: 17 Feb. 2025. <https://home.cern>

<a id="ref-20"></a>[20] EVANS, L.; BRYANT, P. LHC Machine. *Journal of Instrumentation*, v. 3, S08001, 2008. <https://doi.org/10.1088/1748-0221/3/08/S08001>

<a id="ref-21"></a>[21] ATLAS COLLABORATION. *Technical Design Report for the Phase-II Upgrade of the ATLAS TDAQ System*. CERN-LHCC-2017-020, ATLAS-TDR-029. CERN, 2017. <https://cds.cern.ch/record/2285584>

<a id="ref-22"></a>[22] CERN SCIENTIFIC POLICY COMMITTEE. *The High-Luminosity LHC Project*. CERN, 2016. <https://cds.cern.ch/record/2199189>

<a id="ref-23"></a>[23] AIRAPETIAN, A. et al. *ATLAS Detector and Physics Performance: Technical Design Report, Volume 1*. CERN-LHCC-99-014. CERN, 1999. <https://cds.cern.ch/record/391176>

<a id="ref-24"></a>[24] AIRAPETIAN, A. et al. *ATLAS Detector and Physics Performance: Technical Design Report, Volume 2*. CERN-LHCC-99-015. CERN, 1999. <https://cds.cern.ch/record/391177>

<a id="ref-25"></a>[25] SEIXAS, J.; CALOBA, L. et al. Neural second-level trigger system based on calorimetry. *Computer Physics Communications*, v. 95, n. 2–3, p. 143–157, 1996. <https://doi.org/10.1016/0010-4655%2896%2900012-4>

<a id="ref-26"></a>[26] CARUSO, F.; OGURI, V. *Física moderna: origens clássicas e fundamentos quânticos*. Elsevier, 2006. ISBN 978-85-352-1613-5.

<a id="ref-27"></a>[27] ARBUZOV, A. Quantum Field Theory and the Electroweak Standard Model. *CERN Yellow Reports: School Proceedings*, v. 4, p. 1–34, 2018. <https://doi.org/10.23730/CYRSP-2017-004.1>

<a id="ref-28"></a>[28] BEACHAM, J. et al. Physics Beyond Colliders at CERN: Beyond the Standard Model Working Group Report. arXiv:1901.09966, 2019. <https://arxiv.org/abs/1901.09966>

<a id="ref-29"></a>[29] *Perspectives on LHC Physics*. Singapore: World Scientific, 2008. <https://doi.org/10.1142/6686>

<a id="ref-30"></a>[30] DOBRESCU, B. A.; LYKKEN, J. D. Semileptonic decays of the standard Higgs boson. *Journal of High Energy Physics*, v. 2010, n. 4, 083, 2010. <https://doi.org/10.1007/JHEP04%282010%29083>

<a id="ref-31"></a>[31] DAWSON, S.; GIARDINO, P. P.; ISMAIL, A. Standard model EFT and the Drell-Yan process at high energy. *Physical Review D*, v. 99, n. 3, 035044, 2019. <https://doi.org/10.1103/PhysRevD.99.035044>

<a id="ref-32"></a>[32] CMS COLLABORATION. Search for the Higgs boson decay to a pair of electrons in proton-proton collisions at √s = 13 TeV. *Physics Letters B*, v. 846, 137783, 2023. <https://doi.org/10.1016/j.physletb.2023.137783>

<a id="ref-33"></a>[33] CERN INDICO. *Os Detectores de Partículas*. 2018. Accessed: 17 Feb. 2025. <https://indico.cern.ch/event/675300/contributions/2813780/attachments/1709580/2755644/deJesusDamiaoDilsonDetectores.pdf>

<a id="ref-34"></a>[34] GRIFFITHS, D. J. *Introduction to Elementary Particles*. 2nd ed. Wiley-VCH, 2008. ISBN 978-3-527-40601-2.

<a id="ref-35"></a>[35] GRUPEN, C. *Particle Detectors*. 2nd ed. 2008. <https://doi.org/10.1017/CBO9780511534966>

<a id="ref-36"></a>[36] PEQUENAO, J. *Event Cross Section in a computer generated image of the ATLAS detector*. CERN, 2008. Accessed: 17 Feb. 2025. <https://cds.cern.ch/record/1096081>

<a id="ref-37"></a>[37] DESY. *Deutsches Elektronen-Synchrotron*. 2025. Accessed: 17 Feb. 2025. <https://www.desy.de>

<a id="ref-38"></a>[38] FERMILAB. *Fermi National Accelerator Laboratory*. 2025. Accessed: 17 Feb. 2025. <https://www.fnal.gov>

<a id="ref-39"></a>[39] CERN. *CERN welcomes Estonia as its 24th Member State*. 2024. Accessed: 17 Feb. 2025. <https://home.cern/news/press-release/cern/cern-welcomes-estonia-its-24th-member-state>

<a id="ref-40"></a>[40] CMS COLLABORATION. *CMS Experiment at the LHC*. 2025. Accessed: 17 Feb. 2025. <https://cms.cern>

<a id="ref-41"></a>[41] BAYATIAN, G. L. et al. CMS physics: Technical Design Report, Volume II: Physics Performance. *Journal of Physics G*, v. 34, p. 995–1579, 2007. <https://doi.org/10.1088/0954-3899/34/6/S01>

<a id="ref-42"></a>[42] ALICE COLLABORATION. *ALICE Experiment*. 2025. Accessed: 17 Feb. 2025. <https://alice.cern>

<a id="ref-43"></a>[43] ALICE COLLABORATION. *Upgrade of the ALICE Time Projection Chamber*. CERN-LHCC-2013-020. CERN, 2013. <https://cds.cern.ch/record/1622286/files/ALICE-TDR-016.pdf>

<a id="ref-44"></a>[44] LHCb COLLABORATION. *LHCb Experiment*. 2025. Accessed: 17 Feb. 2025. <https://home.cern/science/experiments/lhcb>

<a id="ref-45"></a>[45] LHCb COLLABORATION. *LHCb Detector at the LHC*. CERN-LHCC-2008-001, LHCb-TDR-9. CERN, 2008. <https://cds.cern.ch/record/1087474/files/LHCb-TDR-009.pdf>

<a id="ref-46"></a>[46] SCHOTT, M.; DUNFORD, M. Review of single vector boson production in pp collisions at √s = 7 TeV. *International Journal of Modern Physics A*, v. 29, n. 24, 1430042, 2014. <https://cds.cern.ch/record/1699952>

<a id="ref-47"></a>[47] ATLAS COLLABORATION. The ATLAS Experiment at the CERN Large Hadron Collider. *Journal of Instrumentation*, v. 3, S08003, 2008. <https://doi.org/10.1088/1748-0221/3/08/S08003>

<a id="ref-48"></a>[48] ATLAS COLLABORATION. *ATLAS Muon Spectrometer: Technical Design Report*. CERN-LHCC-97-022, ATLAS-TDR-010. CERN, 1997. <https://cds.cern.ch/record/331068>

<a id="ref-49"></a>[49] *CMS 3D Axis Diagram*. tikz.net, 2023. Accessed: 12 Jul. 2025. <https://tikz.net/axis3d_cms/>

<a id="ref-50"></a>[50] ATLAS COLLABORATION. *ATLAS Inner Detector: Technical Design Report, Volume I*. CERN-LHCC-97-016, ATLAS-TDR-4. CERN, 1997. <https://cds.cern.ch/record/331063>

<a id="ref-51"></a>[51] ATLAS COLLABORATION. *ATLAS Inner Detector: Technical Design Report, Volume II*. CERN-LHCC-97-017, ATLAS-TDR-5. CERN, 1997. <https://cds.cern.ch/record/331064>

<a id="ref-52"></a>[52] WERMES, N.; HALLEWEL, G.; ATLAS COLLABORATION. *ATLAS Pixel Detector: Technical Design Report*. CERN, 1998. <https://cds.cern.ch/record/381263>

<a id="ref-53"></a>[53] AHMAD, A. et al. The silicon microstrip sensors of the ATLAS semiconductor tracker. *Nuclear Instruments and Methods in Physics Research Section A*, v. 578, n. 1, p. 98–118, 2007. <https://doi.org/10.1016/j.nima.2007.04.157>

<a id="ref-54"></a>[54] ABAT, E. et al. The ATLAS TRT barrel detector. *Journal of Instrumentation*, v. 3, n. 2, P02014, 2008. <https://doi.org/10.1088/1748-0221/3/02/P02014>

<a id="ref-55"></a>[55] ATLAS COLLABORATION. *ATLAS Calorimeter Performance: Technical Design Report*. CERN-LHCC-96-040, ATLAS-TDR-001. CERN, 1996. <https://cds.cern.ch/record/331059>

<a id="ref-56"></a>[56] CHEN, K. et al. Design and Evaluation of LAr Trigger Digitizer Board in the ATLAS Phase-I Upgrade. arXiv:1806.08046, 2018. <https://arxiv.org/abs/1806.08046>

<a id="ref-57"></a>[57] ATLAS COLLABORATION. *Liquid Argon Calorimeter Technical Design Report*. CERN-LHCC-96-041. CERN, 1996. <https://cds.cern.ch/record/331061>

<a id="ref-58"></a>[58] GINGRICH, D. M. et al. Construction, assembly and testing of the ATLAS hadronic end-cap calorimeter. *Journal of Instrumentation*, v. 2, P05005, 2007. <https://doi.org/10.1088/1748-0221/2/05/P05005>

<a id="ref-59"></a>[59] ATLAS COLLABORATION. *Tile Calorimeter Technical Design Report*. CERN-LHCC-96-042. CERN, 1996. <https://cds.cern.ch/record/331062>

<a id="ref-60"></a>[60] ABDALLAH, J. et al. *Design, Construction, and Installation of the ATLAS Hadronic Barrel Scintillator-Tile Calorimeter*. ATL-TILECAL-PUB-2008-1. CERN, 2008. <https://cds.cern.ch/record/1071921>

<a id="ref-61"></a>[61] ORR, R. S.; ATLAS COLLABORATION. The ATLAS Forward Calorimeter. In: *Astroparticle, Particle, Space Physics and Detectors for Physics Applications*. World Scientific, 2012, p. 780–786.

<a id="ref-62"></a>[62] ORR, R. S. *The ATLAS Forward Calorimeter: Construction to Physics*. CERN, 2011. <https://cds.cern.ch/record/1393395>

<a id="ref-63"></a>[63] VAZQUEZ, W. P.; ATLAS COLLABORATION. The ATLAS data acquisition system in LHC run 2. *Journal of Physics: Conference Series*, v. 898, 032017, 2017. <https://doi.org/10.1088/1742-6596/898/3/032017>

<a id="ref-64"></a>[64] ATLAS COLLABORATION. Operation of the ATLAS trigger system in Run 2. *Journal of Instrumentation*, v. 15, n. 10, P10004, 2020. <https://doi.org/10.1088/1748-0221/15/10/P10004>

<a id="ref-65"></a>[65] RUIZ-MARTINEZ, A.; ATLAS COLLABORATION. *The Run-2 ATLAS Trigger System*. ATL-DAQ-PROC-2016-003. CERN, 2016. <https://cds.cern.ch/record/2133909>

<a id="ref-66"></a>[66] PINTO, J. V. F. Ring-shaped Calorimetry Information for a Neural Egamma Identification with ATLAS Detector. *Journal of Physics: Conference Series*, v. 762, n. 1, 012049, 2016. <https://doi.org/10.1088/1742-6596/762/1/012049>

<a id="ref-67"></a>[67] ATLAS COLLABORATION. Performance of the ATLAS Level-1 topological trigger in Run 2. arXiv:2105.01416, 2021. <https://arxiv.org/abs/2105.01416>

<a id="ref-68"></a>[68] BERNIUS, C. The ATLAS Trigger Algorithms Upgrade and Performance in Run-2. arXiv:1709.09427, 2017. <https://arxiv.org/abs/1709.09427>

<a id="ref-69"></a>[69] ACHENBACH, R. et al. The ATLAS level-1 calorimeter trigger. *Journal of Instrumentation*, v. 3, n. 3, P03001, 2008. <https://doi.org/10.1088/1748-0221/3/03/P03001>

<a id="ref-70"></a>[70] FREUND, W. *Identificação de Elétrons Baseada em um Calorímetro de Altas Energias Finamente Segmentado*. D.Sc. thesis – COPPE/UFRJ, Rio de Janeiro, 2018.

<a id="ref-71"></a>[71] RIEDMILLER, M.; BRAUN, H. A direct adaptive method for faster backpropagation learning: the RPROP algorithm. In: *IEEE International Conference on Neural Networks*, 1993, p. 586–591. <https://doi.org/10.1109/ICNN.1993.298623>

<a id="ref-72"></a>[72] HAYKIN, S. *Neural Networks: A Comprehensive Foundation*. Prentice Hall PTR, 2009.

<a id="ref-73"></a>[73] CIODARO, T. *Identificação online de sinais baseada em calorimetria de altas energias e fina segmentação*. D.Sc. thesis – COPPE/UFRJ, Rio de Janeiro, 2012. <https://cds.cern.ch/record/1626269/files/CERN-THESIS-2013-197.pdf>

<a id="ref-74"></a>[74] ANASTOPOULOS, C. et al. *Support Note for Electron ID: electron reconstruction and identification*. CERN, 2017. <https://cds.cern.ch/record/2273328>

<a id="ref-75"></a>[75] JOLLIFFE, I. T. *Principal Component Analysis*. 2nd ed. Springer, 2002. <https://doi.org/10.1007/b98835>

<a id="ref-76"></a>[76] KOHONEN, T. The self-organizing map. *Proceedings of the IEEE*, v. 78, n. 9, p. 1464–1480, 1990. <https://doi.org/10.1109/5.58325>

<a id="ref-77"></a>[77] HAYKIN, S. *Neural Networks: A Comprehensive Foundation*. 2nd ed. Prentice Hall, 1999.

<a id="ref-78"></a>[78] LLOYD, S. P. Least squares quantization in PCM. *IEEE Transactions on Information Theory*, v. 28, n. 2, p. 129–137, 1982. <https://doi.org/10.1109/TIT.1982.1056489>

<a id="ref-79"></a>[79] JAIN, A. K. Data clustering: 50 years beyond K-means. *Pattern Recognition Letters*, v. 31, n. 8, p. 651–666, 2010. <https://doi.org/10.1016/j.patrec.2009.09.011>

## License

**All Rights Reserved.** Figures taken or adapted from third parties have their source in the caption and belong to their authors.
