# Aprendizado semi-supervisionado para filtrar elétrons no ATLAS (CERN)

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

> **Pesquisa de mestrado na COPPE/UFRJ, em colaboração com o experimento ATLAS, no CERN**, um dos principais detectores do LHC, o maior acelerador de partículas do mundo.
>
> Usei dados reais de colisão do LHC para investigar se uma rede não supervisionada consegue recuperar elétrons que o critério de seleção descartou, numa região do detector onde ainda não há filtro de elétrons em tempo real.

[![Instituição](https://img.shields.io/badge/COPPE-UFRJ-blue)](#ficha-técnica)
[![Experimento](https://img.shields.io/badge/ATLAS-CERN-ee4c2c)](#o-problema)
[![Dados](https://img.shields.io/badge/dados-colis%C3%B5es%20reais%20de%202017-informational)](#ficha-técnica)
[![Validação](https://img.shields.io/badge/valida%C3%A7%C3%A3o-10%20folds-brightgreen)](#resultados)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#licença)

## De onde parti: os anéis de energia

![Perfil médio dos 100 anéis de energia, para elétrons e jatos, com o desvio-padrão sombreado](assets/perfil_aneis.png)

> **De onde vêm os dados.** Colisões reais de prótons no LHC, registradas pelo ATLAS em 2017, com energia transversa de 30 a 40 GeV e pseudorapidez de 2,37 a 2,47. Cada candidato vira 100 anéis: a energia somada em volta do ponto mais quente, camada por camada do calorímetro (PS, EM1 a EM3 e HAD1 a HAD3). A linha é a média; a sombra, o desvio-padrão. Figura 6.1 da dissertação.

**Como eles se comportam.** O elétron (azul) concentra a energia em poucos anéis da camada EM2: o pico médio fica perto de 0,37 da energia total, contra 0,24 no jato. O jato (vermelho) se espalha: deixa mais energia nos anéis vizinhos e chega às camadas hadrônicas, HAD1 e HAD2, onde o elétron quase não aparece. É essa diferença de forma que o modelo tenta aprender, mas as sombras se cruzam: há jatos que parecem elétrons.

---

| 189.360 | 84 → 9 → 2 | 2.178 | 10 de 10 |
|:---:|:---:|:---:|:---:|
| candidatos a elétron, de colisões reais a 13 TeV | dimensões: a PCA vai a 9, com ao menos 95% da variância, e o mapa SOM, a 2 | neurônios no mapa que organiza os dados | *folds* em que a silhueta escolheu 2 grupos |

---

## Ficha técnica

| Item | O que usei |
|---|---|
| **Título** | Aprendizado semi-supervisionado para filtragem offline em uma região de baixa resolução para um calorímetro finamente segmentado |
| **Autor** | Fernando Pereira Marciano |
| **Instituição** | Programa de Engenharia Elétrica (PEE), COPPE, Universidade Federal do Rio de Janeiro |
| **Colaboração** | Experimento ATLAS, no CERN (Genebra, Suíça). Fiz parte dessa colaboração científica durante o mestrado |
| **Data** | Agosto de 2025 |
| **Orientação** | Prof. José Manoel de Seixas, D.Sc., e Prof.ª Marcia Begalli, Ph.D. |
| **Apoio** | CAPES |
| **Problema** | Separar elétrons de jatos de partículas e avaliar quais candidatos sem rótulo podem reforçar a classe de sinal |
| **Dados** | Colisões próton-próton de 2017 (*Run 2*), selecionadas pelo decaimento Z → e⁺e⁻ (*Tag and Probe*): 164.380 eventos de sinal e 24.980 de fundo |
| **Acesso** | A dissertação é pública. Os dados de colisão são privados, do experimento ATLAS, e não estão aqui: esta página só os descreve e cita |
| **Região estudada** | Energia transversa entre 30 e 40 GeV e pseudorapidez entre 2,37 e 2,47, a borda da área já coberta pelo filtro |
| **Entrada** | 84 anéis de energia do calorímetro. Dos 100 originais, saíram os 16 das camadas que não existem na região frontal |
| **Rótulos** | Sinal: aprovado no critério *Medium*. Fundo: reprovado no *Very Loose*. Sem rótulo: o que fica entre os dois |
| **Pré-processamento** | Normalização L1: cada anel dividido pela soma dos anéis |
| **Redução de dimensão** | De 84 para 9 com PCA (branqueamento, por SVD), e de 9 para 2 com o mapa SOM |
| **Rede** | Mapa auto-organizável de Kohonen (SOM) de 33 × 66 neurônios, vizinhança gaussiana, σ = 1 e taxa de aprendizado com queda exponencial |
| **Agrupamento** | K-Means sobre os neurônios do mapa, com *k-means++*, 50 reinícios e *k* de 2 a 10, escolhido pela silhueta |
| **Validação** | Validação cruzada estratificada de 10 *folds* |
| **Linguagem** | Python |

---

## Resultados

**1. Nove números resumem 84.** Nove componentes passam de 95% da variância em todos os *folds*, e os eixos encontrados são quase os mesmos de um *fold* para outro.

![Variância explicada por componente da PCA](assets/pca_variancia.png)

> Média dos 10 *folds*; as barras de erro são o desvio-padrão entre eles. O gráfico mostra as 8 primeiras componentes. A dissertação não traz o valor numérico desses desvios.

**2. O mapa separa dois grupos.** A silhueta escolheu 2 grupos em todos os *folds*. No *fold* 2, ela fica perto de 0,50 com 2 grupos e cai para cerca de 0,30 com 3.

![Mapa de distâncias do SOM, silhueta e os dois grupos do K-Means no fold 2](assets/som_kmeans_fold2.png)

> Da esquerda para a direita: distância entre neurônios vizinhos, silhueta de 2 a 10 grupos e a divisão do K-Means. É um *fold* só, por isso sem barra de erro.

**3. Uma pequena porção entra no *medium+*.** Apesar da alta variação, o modelo consegue classificar como sinal uma pequena porção das amostras que o *Medium* tinha recusado: cerca de 2 dos 9.277 candidatos sem rótulo, na média dos *folds* (1,00 ± 1,05 de cada classe, ± desvio-padrão).

**4. O modelo é restritivo.** As matrizes de confusão variam muito entre os *folds*. Na média, o modelo indica que a maioria das amostras não deve ser classificada como *Medium*, no treino, no teste e nos dados sem rótulo.

<details>
<summary><b>As matrizes de confusão no teste</b></summary>

| Critério do rótulo | Fundo, visto como fundo | Fundo, visto como sinal | Sinal, visto como fundo | Sinal, visto como sinal |
|---|---|---|---|---|
| **Tight** | 6.244 ± 6.512<br>(32,97% ± 34,39%)<br>[8,37; 57,57] | 3.206 ± 1.227<br>(16,93% ± 6,48%)<br>[12,29; 21,57] | 6.265 ± 6.517<br>(33,09% ± 34,42%)<br>[8,47; 57,71] | 3.220 ± 1.222<br>(17,01% ± 6,46%)<br>[12,39; 21,63] |
| **Medium** | 6.913 ± 7.209<br>(36,51% ± 38,07%)<br>[9,28; 63,74] | 2.537 ± 531<br>(13,40% ± 2,81%)<br>[11,39; 15,41] | 6.944 ± 7.222<br>(36,68% ± 38,14%)<br>[9,40; 63,96] | 2.541 ± 520<br>(13,42% ± 2,75%)<br>[11,45; 15,39] |
| **Loose** | 7.304 ± 7.617<br>(38,57% ± 40,23%)<br>[9,79; 67,35] | 2.146 ± 129<br>(11,33% ± 0,68%)<br>[10,84; 11,82] | 7.339 ± 7.632<br>(38,76% ± 40,31%)<br>[9,93; 67,59] | 2.146 ± 121<br>(11,33% ± 0,64%)<br>[10,87; 11,79] |
| **Very Loose** | 8.202 ± 8.556<br>(43,32% ± 45,19%)<br>[11,00; 75,64] | 1.247 ± 819<br>(6,59% ± 4,33%)<br>[3,49; 9,69] | 8.234 ± 8.562<br>(43,49% ± 45,22%)<br>[11,14; 75,84] | 1.251 ± 826<br>(6,61% ± 4,36%)<br>[3,49; 9,73] |

Média ± desvio-padrão entre os 10 *folds*, como na dissertação. O percentual é sobre todas as amostras de teste do *fold*. Entre colchetes, o IC 95% da média, que calculei para esta página a partir do desvio (t de Student, 9 graus de liberdade, cortado em 0). É aproximado: os *folds* dividem dados de treino, e os desvios são grandes.

</details>

---

## O problema

O LHC cruza feixes de prótons a cada 25 ns. É dado demais para guardar, então o experimento ATLAS decide na hora o que fica. Esse filtro se chama *trigger*.

Desde 2017, uma parte do filtro de elétrons é o **NeuralRinger**, criado na COPPE/UFRJ. Ele resume a energia deixada no detector em anéis ao redor do ponto mais quente e entrega os anéis a redes neurais.

O filtro cobre só a região central, com pseudorapidez até 2,5. Mais perto do feixe não há filtro de elétrons em tempo real, e ali aparecem elétrons de processos raros. A dissertação **emula** essa região frontal com dados da borda da região já coberta.

A outra dificuldade é o rótulo: ninguém sabe com certeza o que é elétron. O ATLAS usa critérios em escada, do mais rígido (*Tight*) ao mais frouxo (*Very Loose*). Quanto mais rígido, mais pureza e menos amostras. A proposta foi um ponto intermediário, o ***medium+***: a pureza do *Medium*, com mais amostras.

## Método

```mermaid
flowchart LR
    A["84 anéis<br/>de energia"] --> B["Normalização L1"]
    B --> C["PCA<br/>84 → 9"]
    C --> D["SOM<br/>9 → 2<br/>33 × 66 neurônios"]
    D --> E["K-Means<br/>k pela silhueta"]
    E --> F["Compara com o<br/>rótulo do ATLAS"]
    G["Candidatos<br/>sem rótulo"] -. "só aplicação,<br/>sem treino" .-> C
    F --> H["Candidatos<br/>ao medium+"]
```

A PCA e o SOM aprendem só com os dados de treino de cada *fold*. Os dados de teste e os sem rótulo passam depois pelo modelo pronto.

---

## Limites

- **Alta variação entre os *folds*.** Os desvios das matrizes de confusão são grandes.
- **Pureza do *medium+*.** A dissertação cria o ponto de operação, mas não mede a pureza dele nem o ganho de um classificador treinado com as novas amostras.
- **A região frontal foi emulada**, não medida: os dados vêm da borda da região central.
- **Uma faixa só** de energia e de pseudorapidez, com dados de um ano.

## Próximos passos da dissertação

Agrupar anéis para imitar melhor a resolução da região frontal; trocar a PCA por ICA ou *autoencoders*; testar o SOM hexagonal; repetir em outras faixas de energia e nos dados do *Run 3*.

---

## Como citar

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

## Referências principais

1. SEIXAS, J. M. et al. Neural second-level trigger system based on calorimetry. *Computer Physics Communications*, v. 95, n. 2-3, p. 143-157, 1996. [doi:10.1016/0010-4655(96)00012-4](https://doi.org/10.1016/0010-4655%2896%2900012-4)
2. DA FONSECA PINTO, J. V. Ring-shaped Calorimetry Information for a Neural Egamma Identification with ATLAS Detector. *Journal of Physics: Conference Series*, v. 762, 012049, 2016. [doi:10.1088/1742-6596/762/1/012049](https://doi.org/10.1088/1742-6596/762/1/012049)
3. SCHEFER, M. NeuralRinger: A Machine Learning-Based Electron Identification Algorithm in the Forward Region of the ATLAS Detector. CERN, ATL-DAQ-PROC-2023-001, 2023. [CDS 2851302](https://cds.cern.ch/record/2851302)
4. ATLAS COLLABORATION. The ATLAS Experiment at the CERN Large Hadron Collider. *Journal of Instrumentation*, v. 3, S08003, 2008. [doi:10.1088/1748-0221/3/08/S08003](https://doi.org/10.1088/1748-0221/3/08/S08003)
5. KOHONEN, T. The self-organizing map. *Proceedings of the IEEE*, v. 78, n. 9, p. 1464-1480, 1990. [doi:10.1109/5.58325](https://doi.org/10.1109/5.58325)
6. JOLLIFFE, I. T.; CADIMA, J. Principal component analysis: a review and recent developments. *Philosophical Transactions of the Royal Society A*, v. 374, 20150202, 2016. [doi:10.1098/rsta.2015.0202](https://doi.org/10.1098/rsta.2015.0202)
7. ROUSSEEUW, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, v. 20, p. 53-65, 1987. [doi:10.1016/0377-0427(87)90125-7](https://doi.org/10.1016/0377-0427%2887%2990125-7)

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

## Licença

**All Rights Reserved.** Esta página é um resumo e não substitui o texto da dissertação. Não é uma publicação oficial da Colaboração ATLAS.
