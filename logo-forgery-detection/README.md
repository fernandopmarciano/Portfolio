# Logo Forgery Detection

> Deteccao de logos falsificados com Redes Siamesas, EfficientNetV2-S e busca por similaridade visual via FAISS.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c?logo=pytorch&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-Similarity_Search-blue)

---

## Sobre o Projeto

Sistema que verifica a autenticidade de logos comparando imagens suspeitas contra um banco de referencia. Uma rede siamesa aprende representacoes visuais (embeddings) discriminativas, e a busca por vizinho mais proximo via FAISS decide se o logo e genuino ou falsificado.

### Aplicacoes

- Combate a pirataria e falsificacao de marcas
- Verificacao automatizada de autenticidade em marketplaces
- Analise forense de propriedade intelectual

---

## Resultados

Cada numero junta 5 treinos, um por parte da divisao: valor ± desvio padrao entre os treinos e, entre colchetes, o intervalo de confianca de 95%.

### Classificacao (Conjunto de Validacao)

5.000 pares de recortes, 1.000 por treino: metade genuinos (mesma marca, em fotos diferentes) e metade impostores (marcas diferentes).

| Metrica | Valor | IC 95% |
|---------|-------|--------|
| AUC-ROC | 0,957 ± 0,012 | [0,937; 0,973] |
| Average Precision | 0,970 ± 0,007 | [0,957; 0,981] |
| F1-score | 0,913 ± 0,017 | [0,887; 0,935] |
| Acuracia | 91,5% ± 1,7% | [89,2; 93,5] |
| Precisao | 93,3% ± 3,6% | [91,5; 94,9] |
| Recall | 89,4% ± 2,3% | [85,1; 93,0] |

O limiar de decisao de cada treino foi escolhido no conjunto de teste, antes de olhar a validacao, e ficou entre 0,960 e 1,065. O intervalo sorteia as fotos de novo, 4.000 vezes: contar pares daria um intervalo estreito demais, porque pares que usam a mesma foto acertam ou erram juntos. A variacao de um treino para outro nao entra no intervalo. Ela esta no ±.

**Matriz de confusao.** Par genuino = positivo. O percentual e sobre os 5.000 pares, entao as quatro celulas somam 100%. Aqui o ± vale metade do intervalo de 95%.

| | Previu genuino | Previu impostor |
|---|---|---|
| **Genuino** (2.500 pares) | TP = 2.234 ± 98 (44,7% ± 2,0%) | FN = 266 ± 98 (5,3% ± 2,0%) |
| **Impostor** (2.500 pares) | FP = 161 ± 43 (3,2% ± 0,9%) | TN = 2.339 ± 43 (46,8% ± 0,9%) |

### Busca por Similaridade (FAISS)

Cada recorte e consultado uma vez, no treino que nao o usou, contra os 913 a 1.003 recortes de treino daquela parte.

| Metrica | Valor | IC 95% | Acertos |
|---------|-------|--------|---------|
| Recall@1 | 93,7% ± 2,6% | [92,3; 95,1] | 1.373 de 1.465 |
| Recall@5 | 94,0% ± 2,5% | [92,6; 95,3] | 1.377 de 1.465 |
| Recall@10 | 94,0% ± 2,5% | [92,6; 95,3] | 1.377 de 1.465 |

Quando a primeira resposta erra, a marca certa quase nunca vem logo depois: so 4 dos 92 erros se resolvem ate a 10ª posicao.

### Onde a rede erra

**Genuinos recusados.** O problema esta na imagem: 266 dos 266 genuinos recusados tem um dos 92 recortes que a busca poe na marca errada. E 46 desses 92 sao fotos inteiras com logo, que o dataset traz sem a caixa e por isso entram sem recorte.

| Imagem consultada | Recall@1 | IC 95% | Acertos |
|-------------------|----------|--------|---------|
| Logo recortado | 96,6% ± 2,3% | [95,3; 97,7] | 1.154 de 1.195 |
| Foto inteira, com logo | 65,9% ± 9,7% | [57,7; 73,7] | 89 de 135 |
| Foto inteira, sem logo (`none`) | 96,3% ± 2,6% | [92,7; 99,2] | 130 de 135 |

Na pratica, recorte o logo antes de consultar. Entre logos recortados, a rede faz AUC-ROC de 0,986 [0,971; 0,995] e acuracia de 94,7% [92,6; 96,4]. As 135 fotos sem logo entram como se fossem uma marca.

**Impostores aceitos.** Aqui pesa o limiar de decisao: em 117 dos 161 impostores aceitos, a busca acerta a marca das duas imagens. Com um limiar de 0,5, a rede aceita menos impostores, FP = 17 ± 13 (0,3% ± 0,3%), e recusa mais genuinos, FN = 411 ± 114 (8,2% ± 2,3%).

### Dividir por foto, e nao por recorte

Uma foto pode ter varios logos, e cada logo vira um recorte. Na primeira versao os recortes eram sorteados um a um, e 525 dos 1.465 recortes (35,8% [28,9; 42,8]) eram validados por um treino que tinha visto a mesma foto. Para medir quanto isso inflava o resultado, a mesma receita foi treinada 5 vezes com cada divisao. A divisao anterior foi medida como antes, com pares genuinos que podiam vir da mesma foto. O intervalo da diferenca cobre a escolha das fotos. O valor de p, do teste t de Welch entre os 5 treinos de cada divisao, cobre a variacao de um treino para outro. A diferenca e calculada antes de arredondar.

| Metrica | Por recorte (antes) | Por foto (agora) | Diferenca | p |
|---------|---------------------|------------------|-----------|---|
| AUC-ROC | 0,970 ± 0,012 [0,954; 0,982] | 0,957 ± 0,012 [0,937; 0,973] | −0,013 [−0,033; +0,007] | 0,131 |
| Average Precision | 0,979 ± 0,007 [0,969; 0,988] | 0,970 ± 0,007 [0,957; 0,981] | −0,010 [−0,023; +0,003] | 0,066 |
| F1-score | 0,944 ± 0,012 [0,925; 0,962] | 0,913 ± 0,017 [0,887; 0,935] | −0,032 [−0,058; −0,008] | 0,010 |
| Acuracia | 94,7% ± 1,1% [92,9; 96,3] | 91,5% ± 1,7% [89,2; 93,5] | −3,2 p.p. [−5,6; −1,0] | 0,010 |
| Precisao | 98,8% ± 1,1% [97,9; 99,5] | 93,3% ± 3,6% [91,5; 94,9] | −5,5 p.p. [−7,4; −3,7] | 0,027 |
| Recall | 90,5% ± 1,6% [87,1; 93,5] | 89,4% ± 2,3% [85,1; 93,0] | −1,1 p.p. [−5,5; +2,9] | 0,394 |
| Recall@1 | 95,4% ± 1,2% [94,1; 96,5] | 93,7% ± 2,6% [92,3; 95,1] | −1,6 p.p. [−2,9; −0,5] | 0,221 |
| Recall@1, foto ja vista (525 recortes) | 99,2% ± 0,4% [98,3; 99,8] | 96,4% ± 3,5% [93,9; 98,3] | −2,9 p.p. [−5,3; −0,9] | 0,102 |
| Recall@1, foto nova (940 recortes) | 93,2% ± 1,9% [91,5; 94,8] | 92,2% ± 2,2% [90,5; 93,9] | −1,0 p.p. [−2,3; +0,3] | 0,493 |

"Foto ja vista" sao os recortes cuja foto estava no treino da divisao por recorte. As fotos novas tem nota menor nas duas divisoes principalmente porque 263 das 270 fotos inteiras estao nesse grupo.

**A divisao anterior escondia falsos positivos.** Com ela eram FP = 28 ± 18 (0,6% ± 0,4%), e por foto sao FP = 161 ± 43 (3,2% ± 0,9%). F1, acuracia e precisao caem pelos dois criterios: o intervalo nao passa pelo zero e o p fica abaixo de 0,05. Nas outras medidas, a queda pode ser so a variacao entre os treinos.

Na acuracia, ter visto a foto no treino valia +2,5 p.p. [+0,2; +4,9]. O resto, +0,7 p.p. [−0,6; +2,0], vem dos pares genuinos tirados da mesma foto e pode ser so acaso.

### Treino

| Parametro | Valor |
|-----------|-------|
| Treinos | 5, um por parte da divisao |
| Melhor epoch | 8 a 29, de ate 30 |
| Melhor test_loss | 0,141 ± 0,030 |
| GPU | Tesla T4 (Kaggle) |
| Tempo por treino | 14,8 ± 5,3 min |

---

## Arquitetura

```
                 ┌────────────────────┐
                 │  EfficientNetV2-S  │
Imagem A ──────> │  (backbone 1280-d) │──> Projecao ──> Embedding A (128-d)
                 │  pesos             │    512 -> 128    L2-normalizado
                 │  compartilhados    │
Imagem B ──────> │  (backbone 1280-d) │──> Projecao ──> Embedding B (128-d)
                 └────────────────────┘    512 -> 128    L2-normalizado
                                                              |
                                                         Distancia L2
                                                              |
                                                    dist < limiar?
                                                    Sim: Genuino
                                                    Nao: Falsificado
```

### Decisoes de Projeto

| Decisao | Motivacao |
|---------|-----------|
| EfficientNetV2-S como backbone | Equilibrio entre acuracia e velocidade de inferencia |
| Embedding 128-d com norma L2 | Dimensao compacta para busca FAISS; normalizacao torna distancia L2 equivalente a similaridade cosseno |
| Contrastive Loss (margem 1.5) | Margem calibrada para embeddings normalizados (distancia maxima = 2.0) |
| Treino em 2 fases | Fase 1: backbone congelado (lr=1e-3) estabiliza a projecao; Fase 2: fine-tuning (lr=1e-4) sem destruir atributos pre-treinados |
| Mixed Precision (AMP) | ~2x de aceleracao em GPUs com Tensor Cores |
| Divisao por foto, em 5 partes | Nenhuma foto do treino aparece na validacao, nem uma copia dela com outro nome. Cada recorte e validado uma vez |

---

## Pipeline

```
FlickrLogos-27 (1.465 recortes unicos: 27 marcas e um grupo de fotos sem logo)
  |
  v
Divisao por foto, em 5 partes (cada treino: 65% treino, 15% teste, 20% validacao)
  |
  v
Geracao de pares (50% genuinos, 50% impostores) — regenerados a cada epoch
  |
  v
Aumento de dados (crop, rotacao, perspectiva, blur, cor, flip)
  |
  v
Treino Siames (Contrastive Loss, 2 fases)
  |
  v
Avaliacao (limiar otimo via F1, AUC-ROC, Average Precision)
  |
  v
Inferencia FAISS (embedding da consulta -> vizinho mais proximo -> decisao)
```

---

## Tecnologias

| Categoria | Tecnologias |
|-----------|-------------|
| Deep Learning | PyTorch, timm (EfficientNetV2-S) |
| Busca por similaridade | FAISS (IndexFlatL2) |
| Visualizacao | matplotlib, seaborn, t-SNE |
| API | FastAPI + uvicorn |
| Dados | FlickrLogos-27 (Kalantidis et al., 2011) |

---

## Referencias

1. Koch, G., Zemel, R., Salakhutdinov, R. (2015). *Siamese Neural Networks for One-shot Image Recognition*
2. Hadsell, R., Chopra, S., LeCun, Y. (2006). *Dimensionality Reduction by Learning an Invariant Mapping*
3. Schroff, F., Kalenichenko, D., Philbin, J. (2015). *FaceNet: A Unified Embedding for Face Recognition and Clustering*

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

> Interessado no codigo-fonte ou em uma demonstracao? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
