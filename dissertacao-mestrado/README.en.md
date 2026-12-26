# Semi-supervised learning to filter electrons at ATLAS (CERN)

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

> **Master's research at COPPE/UFRJ, Brazil, in collaboration with the ATLAS experiment at CERN**, one of the main detectors of the LHC, the world's largest particle accelerator.
>
> I used real LHC collision data to investigate whether an unsupervised network can recover electrons that the selection criterion discarded, in a detector region that still has no real-time electron filter.

[![Institution](https://img.shields.io/badge/COPPE-UFRJ-blue)](#technical-sheet)
[![Experiment](https://img.shields.io/badge/ATLAS-CERN-ee4c2c)](#the-problem)
[![Data](https://img.shields.io/badge/data-real%202017%20collisions-informational)](#technical-sheet)
[![Validation](https://img.shields.io/badge/validation-10%20folds-brightgreen)](#results)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#license)

## Where I started: the energy rings

![Mean profile of the 100 energy rings, for electrons and jets, with the standard deviation shaded](assets/perfil_aneis.png)

> **Where the data come from.** Real proton collisions at the LHC, recorded by ATLAS in 2017, with transverse energy from 30 to 40 GeV and pseudorapidity from 2.37 to 2.47. Each candidate becomes 100 rings: the energy summed around the hottest point, layer by layer of the calorimeter (PS, EM1 to EM3 and HAD1 to HAD3). The line is the mean; the shading, the standard deviation. Figure 6.1 of the dissertation.

**How they behave.** The electron (blue) concentrates its energy in a few rings of the EM2 layer: the mean peak is close to 0.37 of the total energy, against 0.24 for the jet. The jet (red) spreads out: it leaves more energy in the neighbouring rings and reaches the hadronic layers, HAD1 and HAD2, where the electron barely shows up. This difference in shape is what the model tries to learn, but the shaded areas overlap: some jets look like electrons.

---

| 189,360 | 84 → 9 → 2 | 2,178 | 10 of 10 |
|:---:|:---:|:---:|:---:|
| electron candidates from real 13 TeV collisions | dimensions: PCA goes to 9, with at least 95% of the variance, and the SOM map to 2 | neurons in the map that organises the data | folds in which the silhouette chose 2 groups |

---

## Technical sheet

| Item | What I used |
|---|---|
| **Title** | Semi-supervised Learning for Offline Filtering in a Low-Resolution Region of a Finely Segmented Calorimeter (written in Portuguese) |
| **Author** | Fernando Pereira Marciano |
| **Institution** | Electrical Engineering Program (PEE), COPPE, Federal University of Rio de Janeiro |
| **Collaboration** | ATLAS experiment, CERN (Geneva, Switzerland). I was part of this scientific collaboration during my master's |
| **Date** | August 2025 |
| **Advisors** | Prof. José Manoel de Seixas, D.Sc., and Prof. Marcia Begalli, Ph.D. |
| **Funding** | CAPES |
| **Problem** | Separate electrons from particle jets and assess which unlabelled candidates can reinforce the signal class |
| **Data** | 2017 proton-proton collisions (Run 2), selected through the Z → e⁺e⁻ decay (Tag and Probe): 164,380 signal and 24,980 background events |
| **Access** | The dissertation is public. The collision data are private to the ATLAS experiment and are not here: this page only describes and cites them |
| **Region studied** | Transverse energy from 30 to 40 GeV and pseudorapidity from 2.37 to 2.47, the edge of the area the filter already covers |
| **Input** | 84 calorimeter energy rings. Of the original 100, I removed the 16 from layers that do not exist in the forward region |
| **Labels** | Signal: passes the *Medium* criterion. Background: fails *Very Loose*. Unlabelled: everything in between |
| **Preprocessing** | L1 normalisation: each ring divided by the sum of the rings |
| **Dimensionality reduction** | From 84 to 9 with PCA (whitened, through SVD), and from 9 to 2 with the SOM map |
| **Network** | Kohonen self-organising map (SOM) with 33 × 66 neurons, Gaussian neighbourhood, σ = 1 and exponentially decaying learning rate |
| **Clustering** | K-Means on the map neurons, with k-means++, 50 restarts and *k* from 2 to 10, chosen by the silhouette |
| **Validation** | Stratified 10-fold cross-validation |
| **Language** | Python |

---

## Results

**1. Nine numbers summarise 84.** Nine components exceed 95% of the variance in every fold, and the axes found are nearly the same from fold to fold.

![Variance explained by each PCA component](assets/pca_variancia.png)

> Mean of the 10 folds; error bars are the standard deviation between them. The chart shows the first 8 components. The dissertation does not give those deviations as numbers.

**2. The map separates two groups.** The silhouette chose 2 groups in every fold. In fold 2 it is close to 0.50 with 2 groups and drops to about 0.30 with 3.

![SOM distance map, silhouette and the two K-Means groups in fold 2](assets/som_kmeans_fold2.png)

> Left to right: distance between neighbouring neurons, silhouette for 2 to 10 groups, and the K-Means split. This is a single fold, hence no error bar.

**3. A small portion joins *medium+*.** Despite the high variation, the model manages to classify as signal a small portion of the samples that *Medium* had rejected: about 2 of the 9,277 unlabelled candidates, averaged over the folds (1.00 ± 1.05 from each class, ± standard deviation).

**4. The model is restrictive.** The confusion matrices vary a lot between folds. On average, the model indicates that most samples should not be classified as *Medium*, in training, test and unlabelled data.

<details>
<summary><b>Confusion matrices on the test set</b></summary>

| Label criterion | Background, seen as background | Background, seen as signal | Signal, seen as background | Signal, seen as signal |
|---|---|---|---|---|
| **Tight** | 6,244 ± 6,512<br>(32.97% ± 34.39%)<br>[8.37, 57.57] | 3,206 ± 1,227<br>(16.93% ± 6.48%)<br>[12.29, 21.57] | 6,265 ± 6,517<br>(33.09% ± 34.42%)<br>[8.47, 57.71] | 3,220 ± 1,222<br>(17.01% ± 6.46%)<br>[12.39, 21.63] |
| **Medium** | 6,913 ± 7,209<br>(36.51% ± 38.07%)<br>[9.28, 63.74] | 2,537 ± 531<br>(13.40% ± 2.81%)<br>[11.39, 15.41] | 6,944 ± 7,222<br>(36.68% ± 38.14%)<br>[9.40, 63.96] | 2,541 ± 520<br>(13.42% ± 2.75%)<br>[11.45, 15.39] |
| **Loose** | 7,304 ± 7,617<br>(38.57% ± 40.23%)<br>[9.79, 67.35] | 2,146 ± 129<br>(11.33% ± 0.68%)<br>[10.84, 11.82] | 7,339 ± 7,632<br>(38.76% ± 40.31%)<br>[9.93, 67.59] | 2,146 ± 121<br>(11.33% ± 0.64%)<br>[10.87, 11.79] |
| **Very Loose** | 8,202 ± 8,556<br>(43.32% ± 45.19%)<br>[11.00, 75.64] | 1,247 ± 819<br>(6.59% ± 4.33%)<br>[3.49, 9.69] | 8,234 ± 8,562<br>(43.49% ± 45.22%)<br>[11.14, 75.84] | 1,251 ± 826<br>(6.61% ± 4.36%)<br>[3.49, 9.73] |

Mean ± standard deviation over the 10 folds, as in the dissertation. Percentages are over all test samples in the fold. In brackets, the 95% CI of the mean, which I computed for this page from the deviation (Student's t, 9 degrees of freedom, cut at 0). It is approximate: folds share training data, and the deviations are large.

</details>

---

## The problem

The LHC crosses proton beams every 25 ns. That is too much data to store, so the ATLAS experiment decides on the spot what to keep. This filter is called the trigger.

Since 2017, part of the electron filter has been the **NeuralRinger**, created at COPPE/UFRJ. It summarises the energy left in the detector as rings around the hottest point and feeds the rings to neural networks.

The filter only covers the central region, up to a pseudorapidity of 2.5. Closer to the beam there is no real-time electron filter, and electrons from rare processes show up there. The dissertation **emulates** this forward region with data from the edge of the region already covered.

The other difficulty is the label: nobody knows for sure what is an electron. ATLAS uses a ladder of criteria, from the strictest (*Tight*) to the loosest (*Very Loose*). The stricter, the purer and the fewer the samples. The proposal was an intermediate point, ***medium+***: the purity of *Medium*, with more samples.

## Method

```mermaid
flowchart LR
    A["84 energy<br/>rings"] --> B["L1 normalisation"]
    B --> C["PCA<br/>84 → 9"]
    C --> D["SOM<br/>9 → 2<br/>33 × 66 neurons"]
    D --> E["K-Means<br/>k by silhouette"]
    E --> F["Compare with the<br/>ATLAS label"]
    G["Unlabelled<br/>candidates"] -. "applied only,<br/>no training" .-> C
    F --> H["medium+<br/>candidates"]
```

PCA and SOM learn only from each fold's training data. Test and unlabelled data then go through the finished model.

---

## Limits

- **High variation between folds.** The deviations in the confusion matrices are large.
- **Purity of *medium+*.** The dissertation creates the operating point but does not measure its purity, or the gain of a classifier trained with the new samples.
- **The forward region was emulated**, not measured: the data come from the edge of the central region.
- **A single range** of energy and pseudorapidity, with data from one year.

## Next steps proposed in the dissertation

Group rings to better imitate the forward region's resolution; replace PCA with ICA or autoencoders; try a hexagonal SOM; repeat on other energy ranges and on Run 3 data.

---

## How to cite

**ABNT**

> MARCIANO, Fernando Pereira. **Aprendizado semi-supervisionado para filtragem offline em uma região de baixa resolução para um calorímetro finamente segmentado**. 2025. Dissertação (Mestrado em Engenharia Elétrica) – COPPE, Universidade Federal do Rio de Janeiro, Rio de Janeiro, 2025.

**BibTeX**

```bibtex
@mastersthesis{marciano2025,
  author  = {Marciano, Fernando Pereira},
  title   = {Aprendizado semi-supervisionado para filtragem offline em uma região de
             baixa resolução para um calorímetro finamente segmentado},
  school  = {COPPE, Universidade Federal do Rio de Janeiro},
  address = {Rio de Janeiro, Brasil},
  year    = {2025},
  month   = aug
}
```

## Main references

1. SEIXAS, J. M. et al. Neural second-level trigger system based on calorimetry. *Computer Physics Communications*, v. 95, n. 2-3, p. 143-157, 1996. [doi:10.1016/0010-4655(96)00012-4](https://doi.org/10.1016/0010-4655%2896%2900012-4)
2. DA FONSECA PINTO, J. V. Ring-shaped Calorimetry Information for a Neural Egamma Identification with ATLAS Detector. *Journal of Physics: Conference Series*, v. 762, 012049, 2016. [doi:10.1088/1742-6596/762/1/012049](https://doi.org/10.1088/1742-6596/762/1/012049)
3. SCHEFER, M. NeuralRinger: A Machine Learning-Based Electron Identification Algorithm in the Forward Region of the ATLAS Detector. CERN, ATL-DAQ-PROC-2023-001, 2023. [CDS 2851302](https://cds.cern.ch/record/2851302)
4. ATLAS COLLABORATION. The ATLAS Experiment at the CERN Large Hadron Collider. *Journal of Instrumentation*, v. 3, S08003, 2008. [doi:10.1088/1748-0221/3/08/S08003](https://doi.org/10.1088/1748-0221/3/08/S08003)
5. KOHONEN, T. The self-organizing map. *Proceedings of the IEEE*, v. 78, n. 9, p. 1464-1480, 1990. [doi:10.1109/5.58325](https://doi.org/10.1109/5.58325)
6. JOLLIFFE, I. T.; CADIMA, J. Principal component analysis: a review and recent developments. *Philosophical Transactions of the Royal Society A*, v. 374, 20150202, 2016. [doi:10.1098/rsta.2015.0202](https://doi.org/10.1098/rsta.2015.0202)
7. ROUSSEEUW, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, v. 20, p. 53-65, 1987. [doi:10.1016/0377-0427(87)90125-7](https://doi.org/10.1016/0377-0427%2887%2990125-7)

---

## Author

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

## License

**All Rights Reserved.** This page is a summary and does not replace the dissertation. It is not an official publication of the ATLAS Collaboration.
