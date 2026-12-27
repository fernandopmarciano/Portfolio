🇧🇷 [Português](1-introducao.md)  ·  🇬🇧 **English**

[Article](../README.en.md) · [Chapter 2](2-fisica-de-particulas.en.md) →

<a id="sec-1"></a>

# 1. Introduction

The generation of information has reached significant levels today, with exponentially growing volume. This phenomenon, driven by the proliferation of connected devices and by continuous technological advances, characterises the current context of information acquisition and use. The massive generation of data, coming from a myriad of channels and diverse sources, highlights a challenge: Big Data. How can meaningful and relevant knowledge be extracted amid this abundance of information? The complexity of this problem demands not only advanced technological capabilities but also strategic approaches that ensure the efficient acquisition, processing and interpretation of the data.

The concept of Big Data refers to data sets so extensive and complex that they become difficult to process and analyse using traditional database management methods or processing tools. In this context, it becomes essential to develop robust filtering and analysis mechanisms to extract something constructive from these data efficiently, thus allowing the identification and extraction of relevant information while discarding noise and irrelevant data, such as *outliers*.

The effectiveness of analyses in Big Data scenarios is intrinsically linked to the quality and structure of the data. An effective database must contain specific and relevant information for each type of work. Choosing the appropriate database is crucial to ensure that the analyses are conducted efficiently. For example, if the goal is to obtain as much information as possible, a robust database containing a vast amount of data is needed, including signals and noise, bringing the local distribution closer to the global one. This allows a comprehensive analysis and the discovery of patterns or trends that may not be immediately evident. For more specific problems, however, where the precision and clarity of the data are fundamental, the use of purer data is essential. This means that the data must be carefully filtered and processed to remove noise, *outliers* and irrelevant content, keeping only the information that matters for the purpose of the analysis.

The challenges associated with these problems are not limited to analysis and storage; they also include the efficient filtering of data in real time, or online. Online filtering is a continuous and dynamic process of selecting data as they are generated. This process is crucial to ensure that only relevant data are considered for subsequent analysis, especially in contexts where fast decisions are needed.

The use of effective online filters requires a combination of diverse technologies and, in some cases, artificial intelligence techniques play a central role, allowing the automatic detection of patterns, the identification of *outliers* and the elimination of noise. These algorithms are trained to recognise meaningful data within a specific context, telling them apart from those that add no value or that may distort the results of the analysis.

Therefore, the proper selection and structuring of the database are fundamental for effective analyses. The use of robust and specific databases, adjusted to the particular needs of each study or application, ensures that the knowledge extracted is both meaningful and relevant.

<a id="sec-1-1"></a>

## 1.1 Motivation

The ATLAS experiment [[18]](../README.en.md#ref-18) at the *Conseil Européen pour la Recherche Nucléaire* (CERN) [[19]](../README.en.md#ref-19) is a practical example of this problem, facing the massive generation of data from countless readout channels in its subdetectors. ATLAS, a general-purpose experiment, is the largest particle detector in the world, collecting information on subatomic events in order to explore rare physical phenomena, such as the production of the Higgs boson and other fundamental particles. Located at the *Large Hadron Collider* (LHC) [[20]](../README.en.md#ref-20) at CERN, in Geneva, Switzerland, ATLAS is an example of the problem faced when analysing large volumes of data.

The LHC had its first data-taking period (*Run 1*) [[20]](../README.en.md#ref-20) between 2009 and 2013, with proton beams at 3.5 TeV or 4 TeV, resulting in collisions with a centre-of-mass energy of 7 TeV or 8 TeV[^1]. The second data-taking period (*Run 2*) [[21]](../README.en.md#ref-21) started in 2015 and ended in 2018, with proton beams at 6.5 TeV, totalling a centre-of-mass energy of 13 TeV in proton-proton collisions. The third data-taking period (*Run 3*) [[22]](../README.en.md#ref-22) is under way with a centre-of-mass energy of 13.6 TeV. The energy is projected to increase further for *Run 4*, reaching a centre-of-mass energy of 14 TeV in proton-proton collisions.

ATLAS [[23]](../README.en.md#ref-23), [[24]](../README.en.md#ref-24) is divided into three main components: the inner detector, the calorimetry system and the muon spectrometer. It has thousands of channels that capture signals at a rate of ~70 TB/s, impossible for any computer to process. In order not to lose the information from rare events, a robust filtering system is needed, capable of meeting the demands imposed. The ATLAS filtering system is divided into two levels, the *Level-1 Trigger System* (L1) and the *High Level Trigger* (HLT), which reduce the data rate to an amount that can be analysed.

The first filtering level, L1, is implemented in hardware, and one of its goals is to create regions of interest (RoI) from the information obtained from the calorimetry system (calorimeter) and other regions of the detector. The second filtering level, HLT, is implemented in software and uses the information obtained from the first level, together with other calorimeter information, to decide which events should be kept or discarded. L1 is considered a fast filter, needed to lower the event rate to a level that the HLT can process, the latter being a more precise filter. The HLT uses the ringed calorimetry information, representing all the information through 100 rings, built by an ensemble of specialist neural networks[^2], based on characteristics of the detector, such as its granularity.

The magnitude and complexity of the data generated by ATLAS require a multidimensional analysis approach, which simultaneously explores several physical variables of an event. The various variables and their interactions need to be considered to obtain a complete understanding of the recorded events. The greatest challenge faced at ATLAS is the detection and study of very rare events. Since there is no label stating whether the detected particle is, for example, an electron, the unsupervised nature of this problem further complicates the analysis process. Without labels, traditional supervised learning techniques cannot be applied directly, requiring the development of innovative and adaptive methods for classifying and interpreting the data.

For machine learning methods to be effective in classifying particles at ATLAS, the quality of the training data is crucial. The performance of supervised methods depends significantly on the nature of the data used during training. A database rich in true positives and true negatives, that is, correctly classified samples, tends to provide better results than a database contaminated with many false positives and false negatives, which are wrongly classified samples. Well-labelled training data allow the model to learn more precisely the distinctive characteristics of the events to be identified. In an ideal scenario, the training set would include a large number of examples that are truly representative of the classes of interest.

Since manual labelling is impossible at ATLAS, due to the large volume of data, particle classification currently depends on four operating points that vary in their purity levels: *Tight*, *Medium*, *Loose* and *Very Loose*. *Tight* is a classification with stricter criteria, resulting in fewer samples classified as electrons, while *Very Loose* incorporates less restrictive criteria, with more particles being classified as electrons. These criteria can thus meet the most diverse demands at ATLAS, where researchers face the challenge of obtaining databases that are increasingly robust and, at the same time, have a high “purity”.

The *NeuralRinger* [[25]](../README.en.md#ref-25), initially proposed in the 1990s, is an algorithm developed at COPPE/UFRJ that solved the data pile-up problem created by the increase in the collision rate in the detector. It is used both to compute and build concentric energy rings at L1 and to create an online filter in the HLT, using the ringed information from calorimetry and from L1 to further reduce the events to be processed for later analysis.

In the ATLAS detector, the *NeuralRinger* currently operates only in the Barrel region, at $`\lvert\eta\rvert \lt 2.5`$; there is therefore a good opportunity here to extend this implementation to the neighbouring region, where the *NeuralRinger* is not currently applied. There are other studies [[4]](../README.en.md#ref-4), [[2]](../README.en.md#ref-2) applied to this region in ATLAS that must be considered for this work.

<a id="sec-1-2"></a>

## 1.2 Objective

The objective of this work is to create an electron filtering system in the ATLAS experiment, in the forward region, where regions of interest (RoI) have not yet been defined in the *NeuralRinger*. For this, the *NeuralRinger* will be emulated in this region, using the energy resolution and granularity of the central region of the detector (Barrel), but keeping the characteristics of the forward region, such as having neither a tracking detector nor the third layer of the electromagnetic calorimeter. To do so, the rings corresponding to those parts will be removed and a semi-supervised approach will be applied, in which unsupervised techniques will be used to obtain a label for the collision data recorded in 2017 and 2018. When the supervised techniques are used, the labels obtained from the unsupervised training will be applied to clustering algorithms, which will classify whether a particle not approved at a given operating point, by the unsupervised training, may or may not be incorporated into that point to which it did not previously belong. There will thus be an intermediate operating point, named *Medium+*, with the same purity as *Medium* but with a larger number of records. By incorporating more training data and using this same operating point to redo the supervised training, it will be possible to improve the classification result for the forward region and to assess the efficiency of this method when applied to different energy ranges.

<a id="sec-1-3"></a>

## 1.3 Structure of the Dissertation

This dissertation is structured in seven chapters, organised so as to present the context progressively. A summary of the structure of the work follows.

[Chapter 2](2-fisica-de-particulas.en.md#sec-2) deals with the theoretical background needed to understand the study. Fundamental concepts of particle physics are covered, including the Standard Model, the physical processes of interest[^3] and the description of particle accelerators and detectors.

[Chapter 3](3-cern-lhc-atlas.en.md#sec-3) introduces the ATLAS experiment, describing the Large Hadron Collider (LHC) and the structure of the detector. The main subsystems of the experiment and the organisation of the coordinate system used are presented.

[Chapter 4](4-identificacao-de-eletrons.en.md#sec-4) is dedicated to the ATLAS electron identification and filtering system. It describes the different filtering levels, including the first level (L1) and the High Level Trigger (HLT). In addition, the electron reconstruction and identification methods are presented, as well as the criteria used to discriminate electrons from other types of particles.

[Chapter 5](../README.en.md#sec-5) details the method adopted for this study. It describes the methods for the semi-supervised paradigm, the sample selection, the data preprocessing and the models used.

[Chapter 6](../README.en.md#sec-6) presents the results obtained from the application of the methods described in the previous chapter.

Finally, [Chapter 7](../README.en.md#sec-7) presents the conclusions of the study, highlighting the contributions of the work and pointing out possible directions for future research.

[^1]: The centre-of-mass energy is the total energy available in the frame where the total momentum of the system is zero; it is crucial for determining the effective energy in particle collisions.

[^2]: An *ensemble* of neural networks is a machine learning technique that combines multiple independently trained neural networks to improve performance.

[^3]: Drell-Yan processes, $`\gamma\gamma`$ interactions, $`pp \rightarrow WW(ZZ)`$ and $`pp \rightarrow \tau^+ \tau^-`$ decays, among others. They are covered in [chapter 2](2-fisica-de-particulas.en.md#sec-2).

---

[Article](../README.en.md) · [Chapter 2](2-fisica-de-particulas.en.md) →
