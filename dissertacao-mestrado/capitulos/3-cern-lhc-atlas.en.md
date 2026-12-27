🇧🇷 [Português](3-cern-lhc-atlas.md)  ·  🇬🇧 **English**

[Article](../README.en.md) · ← [Chapter 2](2-fisica-de-particulas.en.md) · [Chapter 4](4-identificacao-de-eletrons.en.md) →

<a id="sec-3"></a>

# 3. CERN, the LHC and the ATLAS Experiment

The study of Particle Physics, whose goal is the investigation of the fundamental constituents of matter and of the interactions that govern them, is carried out in experiments with cosmic rays and/or in laboratories that use particle accelerators. Some of these laboratories are: *Organisation Européenne pour la Recherche* (CERN) [[19]](../README.en.md#ref-19), *Deutsches Elektronen-Synchrotron* (DESY) [[37]](../README.en.md#ref-37) and *Fermi National Accelerator Laboratory* (Fermilab) [[38]](../README.en.md#ref-38).

<a id="sec-3-1"></a>

## 3.1 CERN and the LHC

CERN [[19]](../README.en.md#ref-19), founded in 1954, is the largest and most modern Particle Physics laboratory. Located on the border between France and Switzerland, it has a complex of accelerators and detectors in a scientific collaboration of 24 member states, in addition to 8 associate states, of which Brazil is one [[39]](../README.en.md#ref-39). To validate physical theories, CERN studies physical processes whose experimental observation required the construction of the largest particle accelerator in the world, the *Large Hadron Collider* (LHC) [[20]](../README.en.md#ref-20), which is built 100 metres underground, is 27 km in circumference and aims to accelerate particles to speeds close to that of light and collide them at four points where its main detectors are located: ATLAS [[18]](../README.en.md#ref-18), CMS [[40]](../README.en.md#ref-40), [[41]](../README.en.md#ref-41), ALICE [[42]](../README.en.md#ref-42), [[43]](../README.en.md#ref-43) and LHCb [[44]](../README.en.md#ref-44), [[45]](../README.en.md#ref-45). ATLAS and CMS are the two main ones and are detectors for the general study of matter, while ALICE and LHCb focus on specific particles and interactions.

<a id="fig-3-1"></a>

![Figure 3.1: CERN's accelerator complex and experiments](../figuras/fig-3-1.png)

**Figure 3.1.** CERN's accelerator complex and experiments. Taken from [[46]](../README.en.md#ref-46).

<a id="sec-3-2"></a>

## 3.2 The ATLAS Experiment

ATLAS [[18]](../README.en.md#ref-18), [[47]](../README.en.md#ref-47) is a general-purpose experiment, that is, it extends its analyses to the entire spectrum of known physics, in addition to the search for signs of "new physics". At 25 metres high and 44 metres long, it has a cylindrical shape in which each layer of the Detector, with its own characteristics and specialities, is external and concentric to the next. ATLAS has an international collaboration supported by several countries that contribute directly or indirectly to this purpose, in addition to more than 170 laboratories and institutions involved in the experiment.

In ATLAS Calorimetry [[23]](../README.en.md#ref-23), [[24]](../README.en.md#ref-24), the detector is divided into four concentric and subsequent parts: the Presampler (PS), the Liquid Argon Electromagnetic Calorimeter (LAr), the Hadronic Tile Calorimeter (*TileCal*) with its end-caps (HEC), and the Forward Calorimeter (FCAL). The region this work focuses on is the barrel region closest to the FCAL, which is the region with the smallest angle with respect to the axis of the particle beam and therefore has lower granularity, since few particles are detected in this region compared with the others. [Figure 3.5](#fig-3-5) represents the FCAL of the ATLAS experiment and its divisions, and [Table 3.1](#tab-3-1) shows the segmentation of the Calorimeter, the difference in granularity between its parts and their coverage. The Forward region, the focus of this work, is composed of the EMEC region, the HEC and the three forward detectors FCAL1, FCAL2 and FCAL3. In ATLAS, this region is an extension of the end-cap and is designed to receive a large amount of radiation due to its position with respect to the centre of the collision; for this, it is formed of tubes surrounded by Liquid Argon and some parts of Copper and Tungsten to meet the requirements imposed by the detector, thus ensuring a hermetic, high-density and uniform detector. For practical purposes, whenever the Forward region is mentioned in this work, only the EMEC region should be considered. In addition, the outermost layer of ATLAS is the Muon Spectrometer, surrounded by a magnetic field that allows the momentum of Muons to be detected and measured more precisely. Since Muons do not interact with the other layers of the Detector, or interact very little, ATLAS uses this system to carry out analyses of this type of particle. The Muon Spectrometer [[48]](../README.en.md#ref-48) has no direct relevance to this dissertation, and for this reason this system will not be studied in more depth.

<a id="sec-3-2-1"></a>

### 3.2.1 The Coordinate System

ATLAS has a cylindrical shape, which makes it convenient to use cylindrical coordinates to orient the detector [[46]](../README.en.md#ref-46). The z-axis is oriented along the particle beam, with the centre of the axis at the most central point of the detector. The y-axis starts at z=0, vertically upwards, while the x-axis is perpendicular to the other two axes. To sweep the various concentric layers that form the detector, two angular variables are used, the angles $`\eta`$ and $`\phi`$, where $`\phi`$, called the azimuthal angle, is a radial angle given by the projection of the particle's trajectory onto the plane perpendicular to the axis formed by the particle beam at the collision point. $`\eta`$, called Pseudorapidity, maps the entire extent of the detector and is defined by equation 3.1, where $`\theta`$ is the angle between the particle's trajectory and the particle beam. [Figure 3.2](#fig-3-2) shows the relation between these two variables, while [Figure 3.3](#fig-3-3) shows the representation of the ATLAS coordinate system.

```math
\eta = -\ln\left[\tan\left(\frac{\theta}{2}\right)\right]
\qquad\text{(3.1)}
```

<a id="fig-3-2"></a>

![Figure 3.2: Relation between the polar angle θ and the pseudorapidity η](../figuras/fig-3-2.png)

**Figure 3.2.** Relation between the polar angle $`\theta`$ and the pseudorapidity $`\eta`$. Low values of $`\theta`$ (close to the beam axis) correspond to high values of $`\eta`$, while $`\theta = 90`$° (perpendicular to the beam) corresponds to $`\eta = 0`$. As $`\theta`$ approaches 0°, $`\eta`$ tends to infinity.

<a id="fig-3-3"></a>

![Figure 3.3: Schematic three-dimensional representation of the ATLAS detector, highlighting the Cartesian axes used in its geometric description](../figuras/fig-3-3.png)

**Figure 3.3.** Schematic three-dimensional representation of the ATLAS detector, highlighting the Cartesian axes used in its geometric description. The image, although not official, was adapted from a high-quality visualisation available in [[49]](../README.en.md#ref-49).

<a id="sec-3-2-2"></a>

### 3.2.2 Inner Detector

The Inner Detector (ID) [[50]](../README.en.md#ref-50), [[51]](../README.en.md#ref-51), located in the region closest to the collision point, was designed to record the trajectory of charged particles from the collisions, in addition to other important characteristics such as momentum and primary vertex, among others. The ID is composed of three main parts: the Pixel Detector, the Semiconductor Tracker (SCT) and the Transition Radiation Tracker (TRT).

<a id="fig-3-4"></a>

![Figure 3.4: Cross-section of the Inner Detector and its subsystems](../figuras/fig-3-4.png)

**Figure 3.4.** Cross-section of the Inner Detector and its subsystems. Taken from [[47]](../README.en.md#ref-47).

<a id="sec-3-2-2-1"></a>

#### 3.2.2.1 Tracking Detector

The Tracking Detector [[52]](../README.en.md#ref-52) sweeps the region within $`\lvert\eta\rvert \lt 2.5`$ and has the highest granularity of the detector in order to receive the enormous number of particles from the collisions, with about 140 million channels. It is formed of small silicon sensors measuring 50 × 400 µm each. This system has some responsibilities, such as obtaining the highest possible resolution and information about the particles, such as their vertices, in addition to identifying jets from particles that decay very quickly. This detector is composed of three barrels at an average radial distance of 5 cm, 10 cm and 13 cm, respectively, in addition to its end-caps. It can be seen in the *Tracking* region of [Figure 2.3](2-fisica-de-particulas.en.md#fig-2-3).

<a id="sec-3-2-2-2"></a>

#### 3.2.2.2 Semiconductor Tracker (SCT)

The SCT [[53]](../README.en.md#ref-53) is formed of silicone microfibres and 768 readout channels with a spacing of 80 µm. Its end-caps are formed of cylindrical silicon strips and about 6.2 million channels, distributed radially, capable of distinguishing tracks separated by a distance of 200 µm. It is designed to provide greater precision in the intermediate region of the ID, in addition to collecting some information in common with the Tracking Detector.

<a id="sec-3-2-2-3"></a>

#### 3.2.2.3 Transition Radiation Tracker (TRT)

The TRT [[54]](../README.en.md#ref-54) is formed of fibres in the shape of cylindrical tubes that contain sensors and gases, with about 50 thousand channels that are divided in two at their centre to reduce their occupancy, with readout at each end, making it possible to read the channel in the form of pulses that give a spatial resolution of 170 µm per tube. Its end-cap contains 320 thousand cylindrical tubes and 300 radial sensors, with readout at their ends. [Figure 3.4](#fig-3-4) shows the arrangement of the TRT tubes in the ID.

<a id="sec-3-2-3"></a>

### 3.2.3 The Calorimetry System

The ATLAS Calorimetry System [[55]](../README.en.md#ref-55), [[23]](../README.en.md#ref-23), [[24]](../README.en.md#ref-24) is composed of the Presampler (PS), the Electromagnetic Calorimeter (ECAL), the Hadronic Calorimeter (HCAL) and the Forward Calorimeter (FCAL). Its goal is to reconstruct the event absorbed in its detectors in a concentric way, allowing the use of a mutual coordinate system for all the layers, and in a hermetic way, so that no particle goes unobserved in the experiment.

The Presampler (PS) sweeps a region of $`\lvert\eta\rvert \lt 1.52`$ for the Barrel region, while its end-caps are located at $`1.5 \lt \lvert\eta\rvert \lt 1.8`$, and has a granularity of $`(\Delta\eta\times\Delta\phi)\approx0.025\times0.01`$ for both regions, which have more than 9000 readout channels. It is composed of a thin layer of Liquid Argon and has no passive medium, unlike the other ATLAS calorimeters. Its goal is to absorb particles coming from showers formed in regions before its main detectors. For *Run 3*, this granularity was modified to $`(\Delta\eta\times\Delta\phi)\approx0.1\times0.1`$, using the concept of Super Cells (*Super-Cell*) [[56]](../README.en.md#ref-56), which subdivided the EM components into 10 Super Cells.

<a id="fig-3-5"></a>

![Figure 3.5: Representation of the calorimetry system of the ATLAS Experiment](../figuras/fig-3-5.jpg)

**Figure 3.5.** Representation of the calorimetry system of the ATLAS Experiment. Taken from [[55]](../README.en.md#ref-55).

The Electromagnetic Calorimeter (ECAL) is the detector positioned outside the PS, responsible for absorbing electrons and photons; its calorimeter is composed of Liquid Argon and is divided into three layers: $`E_1`$, $`E_2`$ and $`E_3`$. The Hadronic Calorimeter (HCAL) is the next one in the ATLAS calorimetry system, formed of two main layers: the Hadronic Tile Calorimeter (TileCal) and the Intermediate Tile Calorimeter (ITC); its purpose is to absorb hadrons, such as pions. The Forward Calorimeter (FCal) is the last on the list and aims to maintain the hermeticity of the detector; it uses Liquid Argon as sampling medium and is responsible for absorbing particles in a region close to the particle beam; it has lower granularity because fewer particles are absorbed in this region compared with the central region of the detector. It is divided into four layers: $`FCal1`$, $`FCal2`$, $`FCal3`$ and $`Plug3`$. [Figure 3.5](#fig-3-5) shows the position of each subsystem in ATLAS, while [Table 3.1](#tab-3-1) presents the main information about each calorimeter and its divisions, such as coverage region, number of layers, granularity and number of readout channels.

<a id="tab-3-1"></a>

**Table 3.1.** Representation of the calorimetry system of the ATLAS Experiment. Taken from [[55]](../README.en.md#ref-55).

| Subsystem | Barrel | End-cap, extension or forward | Region in $`\lvert\eta\rvert`$ |
|---|---|---|---|
| **Presampler (PS)** | **Barrel** | **End-cap** |  |
| Coverage | $`\lvert\eta\rvert \lt 1.52`$ | $`1.5 \lt \lvert\eta\rvert \lt 1.8`$ |  |
| Longitudinal segmentation | 1 layer | 1 layer |  |
| Granularity ($`\Delta\eta\times\Delta\phi`$) | 0.025 × 0.1 | 0.025 × 0.1 |  |
| Readout channels | 7808 | 1536 (both sides) |  |
| **Electromagnetic cal.** | **Barrel** | **End-cap (EMEC)** |  |
| Coverage | $`\lvert\eta\rvert \lt 1.475`$ | $`1.375 \lt \lvert\eta\rvert \lt 3.2`$ |  |
| Longitudinal segmentation | 3 layers | 3 layers | $`1.5 \lt \lvert\eta\rvert \lt 2.5`$ |
|  |  | 2 layers | $`1.375 \lt \lvert\eta\rvert \lt 1.5`$ |
|  |  | 2 layers | $`2.5 \lt \lvert\eta\rvert \lt 3.2`$ |
| Granularity, layer 1 | 0.003 × 0.1 | 0.025 × 0.1 | $`1.375 \lt \lvert\eta\rvert \lt 1.5`$ |
|  |  | 0.003 × 0.1 | $`1.5 \lt \lvert\eta\rvert \lt 1.8`$ |
|  |  | 0.004 × 0.1 | $`1.8 \lt \lvert\eta\rvert \lt 2.0`$ |
|  |  | 0.006 × 0.1 | $`2.0 \lt \lvert\eta\rvert \lt 2.5`$ |
|  |  | 0.1 × 0.1 | $`2.5 \lt \lvert\eta\rvert \lt 3.2`$ |
| Granularity, layer 2 | 0.025 × 0.025 | 0.025 × 0.025 | $`1.375 \lt \lvert\eta\rvert \lt 1.425`$ |
|  |  | 0.025 × 0.025 | $`1.5 \lt \lvert\eta\rvert \lt 1.8`$ |
|  |  | 0.025 × 0.025 | $`2.0 \lt \lvert\eta\rvert \lt 2.5`$ |
| Granularity, layer 3 | 0.050 × 0.025 | 0.050 × 0.025 | $`1.5 \lt \lvert\eta\rvert \lt 2.5`$ |
| Readout channels | 101760 | 62008 (both sides) |  |
| **Tile-Cal** | **Barrel** | **Extended barrel** |  |
| Coverage | $`\lvert\eta\rvert \lt 1.0`$ | $`0.8 \lt \lvert\eta\rvert \lt 1.7`$ |  |
| Longitudinal segmentation | 3 layers | 3 layers |  |
| Granularity, layers 1 and 2 | 0.1 × 0.1 | 0.1 × 0.1 |  |
| Granularity, layer 3 | 0.2 × 0.1 | 0.2 × 0.1 |  |
| Readout channels | 5760 | 4092 (both sides) |  |
| **HEC** |  | **End-cap** |  |
| Coverage |  | $`1.5 \lt \lvert\eta\rvert \lt 3.2`$ |  |
| Longitudinal segmentation |  | 4 layers |  |
| Granularity ($`\Delta\eta\times\Delta\phi`$) |  | 0.1 × 0.1 | $`1.5 \lt \lvert\eta\rvert \lt 2.5`$ |
|  |  | 0.2 × 0.2 | $`2.5 \lt \lvert\eta\rvert \lt 3.2`$ |
| Readout channels |  | 5632 (both sides) |  |
| **FCal** |  | **Forward** |  |
| Coverage |  | $`3.1 \lt \lvert\eta\rvert \lt 4.9`$ |  |
| Longitudinal segmentation |  | 3 layers |  |
| Granularity ($`\Delta\eta\times\Delta\phi`$) |  | ~ 0.2 × 0.2 |  |
| Readout channels |  | 1762 (both sides) |  |

<a id="sec-3-2-3-1"></a>

#### 3.2.3.1 Electromagnetic Calorimeter (ECAL)

The ECAL [[23]](../README.en.md#ref-23), [[24]](../README.en.md#ref-24) is formed of the central region, called the Barrel (EMB), located in the region $`\lvert\eta\rvert \lt 1.475`$, and of the End-caps (EMEC), located in the region $`1.375 \lt \lvert\eta\rvert \lt 3.2`$. Its active material is Liquid Argon, lead plates are used as passive medium and copper electrodes are used as absorber material. The ECAL is subdivided into two regions, Barrel and End-cap, in addition to three layers: EM1, EM2 and EM3. The first layer (EM1), also called the strip layer, is so named because it is formed of thin strips with high granularity in $`\eta`$, but as $`\eta`$ increases the granularity decreases due to a physical limitation in this layer. This allows greater precision in measuring the position of the particles, in addition to high precision in identifying photons, since it is the first layer of the detector where photons interact with matter. The second layer (EM2), segmented with one layer of granularity $`(\Delta\eta\times\Delta\phi)\approx0.025\times0.025`$, both in the Barrel region and in the End-cap, plus an additional layer in the EMEC with a granularity of $`(\Delta\eta\times\Delta\phi)\approx0.1\times0.1`$, allows good containment of the electromagnetic shower profile for the energy measurement; for this reason, the largest portion of energy absorbed by the ECAL is deposited in it. The third layer (EM3) is formed of the Barrel and End-cap (EMEC) regions, which have the same granularity of $`(\Delta\eta\times\Delta\phi)\approx0.050\times0.025`$, and aims to separate high-energy showers, as well as electron/jet and $`\gamma`$/jet.

<a id="fig-3-6"></a>

![Figure 3.6: Illustration of the ECAL barrel layers at |η|=0](../figuras/fig-3-6.png)

**Figure 3.6.** Illustration of the ECAL barrel layers at $`\lvert\eta\rvert=0`$. Taken from [[55]](../README.en.md#ref-55).

<a id="sec-3-2-3-2"></a>

#### 3.2.3.2 Hadronic Calorimeter (HCAL)

In ATLAS, the Hadronic Calorimeter (HCAL) is located outside the ECAL. It is segmented into two parts: the Barrel, which has two main regions, the first called the Hadronic Tile Calorimeter (*TileCal*) and the second the Intermediate Tile Calorimeter (ITC) [[57]](../README.en.md#ref-57), in addition to the Hadronic End-cap Calorimeter (HEC) [[58]](../README.en.md#ref-58).

The *TileCal* [[59]](../README.en.md#ref-59), [[60]](../README.en.md#ref-60), located in the region $`\lvert\eta\rvert \lt 1.7`$ and with more than 5700 readout channels, has a longitudinal segmentation into three layers: H0, H1 and H2. It is named after the plastic scintillator tiles used as active material, and its passive material is steel. H0 and H1 have a granularity of $`(\Delta\eta\times\Delta\phi)\approx0.1\times0.1`$, while H2 has a granularity of $`(\Delta\eta\times\Delta\phi)\approx0.2\times0.1`$; this makes it possible to achieve a better energy resolution with the calibration carried out using the energy deposited in each of the layers.

The ITC [[57]](../README.en.md#ref-57), located in the region $`0.8 \lt \lvert\eta\rvert \lt 1.7`$, has more than 4000 readout channels and acts as an extension of the Barrel. The ITC also has 3 longitudinal segmentations that follow the granularity of the respective *TileCal* layers. The ITC is composed of a 4-cell scintillator bar that has no passive material and two additional cells that do. This structure aims to ensure the hermeticity of the detector, in addition to allowing an improved calibration of photons, electrons and hadronic jets.

The Hadronic End-cap Calorimeters (HEC) [[58]](../README.en.md#ref-58) have 4 layers and 2 longitudinal segmentations, located in the regions $`1.5 \lt \lvert\eta\rvert \lt 2.5`$ and $`2.5 \lt \lvert\eta\rvert \lt 3.2`$, respectively, with granularities of $`(\Delta\eta\times\Delta\phi)\approx0.1\times0.1`$ and $`0.2\times0.2`$ and more than 5600 readout channels. LAr is used as active material and copper as passive material, in order to withstand the enormous amount of radiation emitted in this region. The HEC has 2 end-caps on each side, each composed of 32 identical modules, where each module consists of 24 copper plates for the first end-cap and 16 of these plates for the second, separated by an 8.5 mm gap containing LAr and 3 electrodes. Designed to be efficient and less costly, the HEC ensures the hermeticity of the detector and must also meet the energy resolution and linearity requirements of the *TileCal*.

<a id="sec-3-2-3-3"></a>

#### 3.2.3.3 Forward Calorimeter (FCAL)

The Forward Calorimeter (FCAL) [[61]](../README.en.md#ref-61), [[62]](../README.en.md#ref-62) is positioned in the region $`3.1 \lt \lvert\eta\rvert \lt 4.9`$, which is the region closest to the particle beam in the ATLAS Experiment. Designed to withstand high levels of radiation, due to its position, it aims to ensure hermeticity in order to capture particles from the collisions that have high transverse momentum, in addition to assisting in jet reconstruction. The FCAL uses LAr as active material and has a longitudinal segmentation of 3 layers: FCal1, FCal2 and FCal3.

<a id="fig-3-7"></a>

![Figure 3.7: Representation of the three FCAL subsystems and of their position after the EMEC and HEC end-cap](../figuras/fig-3-7.png)

**Figure 3.7.** Representation of the three FCAL subsystems and of their position after the EMEC and HEC end-cap. Taken from [[47]](../README.en.md#ref-47).

<a id="fig-3-8"></a>

![Figure 3.8: The general arrangement of the FCal and its position next to the cryostat support](../figuras/fig-3-8.png)

**Figure 3.8.** The general arrangement of the FCal and its position next to the cryostat support. Taken from [[62]](../README.en.md#ref-62).

FCal1 uses a copper matrix as absorber material, with equally spaced holes of the same size into which coaxial rods and copper tubes are inserted, separated by precise plastic fibres with high resistance to radiation. These holes are then filled with LAr, the sampling medium. The capacitive effect occurs here, through the LAr, since the rods are at high voltage and the tube is grounded.

FCal2 and FCal3 use dense tungsten modules as absorber material, with the goal of increasing the absorption of hadronic particles. The holes filled with LAr in the FCAL have different sizes, depending on the layer. FCal1, FCal2 and FCal3 have a *gap* of 269 µm, 376 µm and 508 µm, respectively, and together they have more than 61000 electrodes and 3500 readout channels.

<a id="fig-3-9"></a>

![Figure 3.9: Arrangement of the holes in the copper matrices of FCal1, as well as of the bronze tubes and rods](../figuras/fig-3-9.png)

**Figure 3.9.** Arrangement of the holes in the copper matrices of FCal1, as well as of the bronze tubes and rods. Taken from [[47]](../README.en.md#ref-47).

<a id="sec-3-2-4"></a>

### 3.2.4 Online Electron Filtering System

The ATLAS Experiment produces a large volume of data containing the important information about the collisions, with events generated at a rate of 40 MHz. Since each event can store up to a maximum of 1.5 MB of information [[63]](../README.en.md#ref-63), this generates a flow of approximately 60 TB/s of data, an amount that is impossible to process or store in full. It is therefore essential to have an *online* filtering system that selects only the events containing the best electron candidates, thereby reducing this event rate to an acceptable order of magnitude for later *offline* analysis.

The *Trigger* and Data Acquisition System (TDAQ) [[21]](../README.en.md#ref-21), [[64]](../README.en.md#ref-64), [[65]](../README.en.md#ref-65) is the system responsible for decreasing this data rate with a low probability of error, since this classification has a great impact on the data that will be selected for later analyses. The TDAQ is divided into two main stages: the first is the fast stage, called the First Level Trigger (L1), and the second is the precise stage of the High Level Trigger (HLT). L1 is implemented in *hardware* and therefore has a latency of 2.5 µs, being able to reduce the data rate from 40 MHz to 100 kHz by selecting Regions of Interest (RoI) through energy cuts. L1 is a system of *triggers* for the Calorimeter (L1Calo), muons (L1Muon), Central Trigger Processors (CTP) and Topological Modules (L1Topo). The HLT, implemented in *software*, is the precise stage of the ATLAS filtering chain. It accesses the event information in greater detail and, through fast, specific and precise algorithms, lowers the event rate from 100 kHz to approximately 1.5 kHz with a latency of 200 ms, acting as an *offline* reconstruction but imposing the processing and time requirements *online*. The HLT is also formed of a *trigger* system that gathers information from several regions of the detector, such as Calorimetry (HLTCalo), for decision-making. After the HLT selects the best candidates for events of interest, they are stored so that they can later be analysed *offline*.

The ATLAS *offline* filtering system is not subject to the time and processing requirements of the *online* environment, and can apply algorithms and calculations with a higher computational cost, so that the event can be reconstructed in the greatest detail that ATLAS can provide.

---

[Article](../README.en.md) · ← [Chapter 2](2-fisica-de-particulas.en.md) · [Chapter 4](4-identificacao-de-eletrons.en.md) →
