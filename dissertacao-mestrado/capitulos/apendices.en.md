🇧🇷 [Português](apendices.md)  ·  🇬🇧 **English**

[Article](../README.en.md) · ← [Chapter 4](4-identificacao-de-eletrons.en.md)

# Appendices

<a id="sec-a"></a>

## Appendix A. Principal Component Analysis (PCA)

Principal Component Analysis (PCA) [[75]](../README.en.md#ref-75) is a statistical dimensionality reduction technique widely used in the field of computational intelligence. Its goal is to transform a set of possibly correlated data into a new set of orthogonal variables called principal components, preserving as much of the variance of the original data as possible.

Let the data set be $`X \in \mathbb{R}^{n \times d}`$, centred on the mean; PCA seeks a projection matrix $`W \in \mathbb{R}^{d \times p}`$ such that:

```math
Z = XW,
\qquad\text{(A.1)}
```

where $`Z`$ represents the projection of the data onto a subspace of lower dimensionality $`p \leq d`$, maximising the projected variance:

```math
W = \underset{W^T W = I}{\text{argmax}}\ \text{tr} \left( W^T X^T X W \right).
\qquad\text{(A.2)}
```

#### How the Algorithm Works

PCA can be carried out in the following steps:

1. Centring: subtract the mean of each attribute from the data.
2. Calculation of the covariance matrix:

   ```math
   C = \frac{1}{n-1} X^T X.
   \qquad\text{(A.3)}
   ```

3. Spectral decomposition: obtain the eigenvalues and eigenvectors of $`C`$.
4. Selection of the principal components: choose the $`p`$ eigenvectors corresponding to the largest eigenvalues.
5. Projection of the data: transform the original data using the selected eigenvectors.

PCA produces orthogonal components, ordered by the variance they explain, which makes multidimensional data easier to interpret and visualise. Its computational complexity is related to the spectral decomposition, being $`O(d^3)`$ for exact methods or $`O(nd^2)`$ in SVD-based approximations.

<a id="sec-b"></a>

## Appendix B. Self-Organising Maps (SOM)

The Self-Organising Map (SOM) [[76]](../README.en.md#ref-76) is an unsupervised learning technique based on neural networks, used to project high-dimensional data into a space that is usually two-dimensional, preserving the topology of the data.

Given a data set $`\{ x_1, \dots, x_n \} \subset \mathbb{R}^d`$, the SOM network consists of a regular grid of neurons $`\{ w_i \in \mathbb{R}^d \}`$, where each $`w_i`$ represents a weight vector adapted during training.

#### How the Algorithm Works

The training of the SOM follows these iterative steps:

1. Initialisation: assign random weights $`w_i`$ to each node of the grid.
2. Selection of the input vector: randomly choose an $`x \in \mathbb{R}^d`$.
3. Identification of the Best Matching Unit (BMU): find the neuron whose weight vector is closest to $`x`$:

   ```math
   i^* = \arg\min_i \| x - w_i \|
   \qquad\text{(B.1)}
   ```

4. Weight update: update the weights of the BMU and of its neighbours:

   ```math
   w_i(t+1) = w_i(t) + \eta(t)\, h_{i,i^*}(t)\, \big(x - w_i(t)\big)
   \qquad\text{(B.2)}
   ```

   where $`\eta(t)`$ is the learning rate and $`h_{i,i^*}(t)`$ is the neighbourhood function, which decreases with time and with the topological distance between the nodes.

5. Repetition: repeat steps 2–4 for a fixed number of iterations or until convergence.

The SOM maps high-dimensional data onto lower-dimensional grids, preserving topological relations between the data. Its complexity is $`O(n \cdot m \cdot d)`$, where $`n`$ is the number of samples, $`m`$ is the number of nodes in the grid and $`d`$ is the dimensionality. It is often applied in exploratory analysis, data compression and pattern recognition [[76]](../README.en.md#ref-76), [[77]](../README.en.md#ref-77).

<a id="sec-c"></a>

## Appendix C. K-means Algorithm

The K-means algorithm is an unsupervised learning method used to partition an unlabelled data set into $`k`$ distinct groups. The goal of the algorithm is to minimise the intra-cluster variance, that is, the sum of the squared distances between each point and the centroid of its group.

Let the data set be $`\{\mathbf{x}_1, \mathbf{x}_2, \dots, \mathbf{x}_n\} \subset \mathbb{R}^d`$; the K-means optimisation problem can be formulated as follows:

```math
\underset{S}{\arg\min} \sum_{i=1}^{k} \sum_{\mathbf{x} \in S_i} \| \mathbf{x} - \boldsymbol{\mu}_i \|^2,
\qquad\text{(C.1)}
```

where $`S = \{S_1, S_2, \dots, S_k\}`$ represents the partition of the data and $`\boldsymbol{\mu}_i`$ is the centroid of cluster $`S_i`$, given by:

```math
\boldsymbol{\mu}_i = \frac{1}{|S_i|} \sum_{\mathbf{x} \in S_i} \mathbf{x}.
\qquad\text{(C.2)}
```

This criterion is known as *Within-Cluster Sum of Squares* (WCSS) and measures the compactness of the clusters formed.

#### How the Algorithm Works

The algorithm can be described by the following steps:

1. **Initialisation:** select $`k`$ initial centroids (random or through specific methods).
2. **Assignment:** each point $`\mathbf{x}_j`$ is assigned to the cluster with the nearest centroid:

   ```math
   S_i = \{ \mathbf{x}_j : \| \mathbf{x}_j - \boldsymbol{\mu}_i \|^2 \leq \| \mathbf{x}_j - \boldsymbol{\mu}_l \|^2, \forall l \}.
   \qquad\text{(C.3)}
   ```

3. **Update:** recompute the centroids based on the new partition:

   ```math
   \boldsymbol{\mu}_i = \frac{1}{|S_i|} \sum_{\mathbf{x}_j \in S_i} \mathbf{x}_j.
   \qquad\text{(C.4)}
   ```

4. **Repetition:** repeat steps 2 and 3 until convergence (when the centroids do not change significantly).

K-means is a heuristic algorithm with guarantees of local convergence only [[78]](../README.en.md#ref-78). The complexity of each iteration is $`O(nkd)`$, where $`n`$ is the number of samples, $`k`$ the number of *clusters* and $`d`$ the dimensionality of the data [[79]](../README.en.md#ref-79). The total number of iterations needed for convergence depends on the distribution of the data and on the initialisation, and some applications demonstrate the flexibility of K-means in exploring latent structures in unlabelled data [[79]](../README.en.md#ref-79), [[77]](../README.en.md#ref-77).

<a id="sec-d"></a>

## Appendix D. Silhouette Method

The *Silhouette Score* method [[17]](../README.en.md#ref-17) is a technique used to assess the quality of the *clusters* generated by a clustering algorithm. It computes a measure for each data point that reflects how well it fits into its own *cluster* compared with the nearest other *cluster*.

The *Silhouette Score* for a point $`i`$ is computed in two steps:

- Calculation of $`a(i)`$: The mean distance between point $`i`$ and all the other points within the same *cluster*. This value represents the cohesion of the point within its own *cluster*.
- Calculation of $`b(i)`$: The smallest mean distance between point $`i`$ and all the points of any other *cluster*. This value reflects the separation of the point from the other *clusters*.

The *Silhouette* index $`s(i)`$ for point $`i`$ is given by the following formula:

```math
s(i) = \frac{b(i) - a(i)}{\max(a(i), b(i))}
\qquad\text{(D.1)}
```

where:

- $`s(i)`$ is the *Silhouette Score* of point $`i`$.
- $`a(i)`$ is the mean distance between point $`i`$ and all the other points within the same *cluster*.
- $`b(i)`$ is the smallest mean distance between point $`i`$ and all the points of any other *cluster*.

The *Silhouette Score* is interpreted as follows:

- If $`s(i)`$ is close to 1, the point is well placed within its own *cluster* and far from the others.
- If $`s(i)`$ is close to 0, the point is on the boundary between two *clusters* and may be misclassified.
- If $`s(i)`$ is negative, the point was assigned to the wrong *cluster*, being closer to other *clusters* than to its own.

The mean *Silhouette Score* of all the points in the data set gives an overview of the quality of the clustering. The higher this value, the better the definition and separation of the *clusters*.

---

[Article](../README.en.md) · ← [Chapter 4](4-identificacao-de-eletrons.en.md)
