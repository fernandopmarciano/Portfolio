# Logo Forgery Detection

> Reconhece a marca de um logo com Redes Siamesas, EfficientNetV2-S e busca por similaridade visual via FAISS. E o primeiro passo para detectar logos falsificados.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c?logo=pytorch&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-Similarity_Search-blue)

---

## Sobre o Projeto

Sistema que diz de que marca e um logo, comparando a imagem com um banco de referencia. Uma rede siamesa aprende representacoes visuais (embeddings) discriminativas, e a busca por vizinho mais proximo via FAISS acha o logo mais parecido.

O objetivo e detectar logos falsificados, e isso ainda falta: a rede [aceita a maioria das copias adulteradas](#a-rede-percebe-um-logo-adulterado).

### Aplicacoes

- Identificar a marca em anuncios de marketplaces
- Acompanhar onde uma marca aparece
- Separar imagens para uma pessoa conferir a autenticidade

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

### A rede percebe um logo adulterado?

**Nao o bastante para detectar falsificacao.** Ela reconhece a marca e aceita a maioria das copias adulteradas. Mesmo com todas as cores trocadas, passam 84,6% ± 3,5% [78,8; 89,9].

O FlickrLogos-27 so tem logos verdadeiros. Nas tabelas acima, o impostor e sempre o logo de outra marca: elas dizem se a rede reconhece a marca, e nao se ela percebe uma copia alterada. Para medir isso, cada logo recortado da validacao ganhou copias com um defeito conhecido, do leve ao forte. A medida usa os 1.727 pares genuinos em que os dois lados sao logos recortados: a copia entra no lugar do original, e comparada com a mesma foto de antes e usa o limiar de cada treino.

![Exemplos de cada alteracao em um logo inventado e, embaixo, a fracao das copias que a rede aceita como genuinas](assets/adulterados.png)

| Copia | Intensidade | Aceitas como genuinas | Diferenca para o original | AUC-ROC original × copia |
|-------|-------------|-----------------------|---------------------------|--------------------------|
| **Logo original** | nenhuma | 95,3% ± 1,5% [91,5; 98,1] | – | – |
| Cor trocada | matiz girado 60° | 90,6% ± 2,6% [85,4; 94,8] | −4,2 p.p. [−7,6; −1,6] | 0,641 ± 0,030 [0,612; 0,678] |
| Cor trocada | matiz girado 120° | 86,6% ± 5,5% [80,8; 91,5] | −8,2 p.p. [−12,8; −4,6] | 0,678 ± 0,023 [0,649; 0,717] |
| Cor trocada | matiz girado 180° | 84,6% ± 3,5% [78,8; 89,9] | −10,2 p.p. [−15,0; −6,0] | 0,695 ± 0,038 [0,662; 0,735] |
| Pedaco apagado | 10% da area | 95,2% ± 0,9% [91,7; 97,9] | −0,1 p.p. [−1,3; +1,1] | 0,573 ± 0,013 [0,556; 0,596] |
| Pedaco apagado | 20% da area | 92,6% ± 0,9% [88,6; 95,8] | −2,6 p.p. [−5,1; −0,6] | 0,637 ± 0,016 [0,614; 0,669] |
| Pedaco apagado | 40% da area | 82,8% ± 4,9% [77,9; 87,1] | −12,5 p.p. [−16,6; −8,8] | 0,786 ± 0,034 [0,755; 0,822] |
| Pedacos trocados de lugar | faixas de 12% da largura | 94,7% ± 0,9% [91,1; 97,4] | −0,5 p.p. [−1,9; +0,7] | 0,581 ± 0,013 [0,562; 0,606] |
| Pedacos trocados de lugar | faixas de 20% da largura | 94,3% ± 1,3% [90,5; 97,2] | −1,0 p.p. [−2,4; +0,1] | 0,624 ± 0,018 [0,601; 0,656] |
| Pedacos trocados de lugar | faixas de 33% da largura | 94,2% ± 1,5% [90,5; 97,0] | −1,0 p.p. [−2,6; +0,2] | 0,622 ± 0,020 [0,597; 0,654] |
| Desenho torto | ate 3% do lado | 95,1% ± 2,0% [91,3; 97,9] | −0,1 p.p. [−1,0; +0,6] | 0,511 ± 0,009 [0,501; 0,523] |
| Desenho torto | ate 6% do lado | 94,5% ± 2,3% [90,7; 97,5] | −0,7 p.p. [−1,9; 0,0] | 0,561 ± 0,012 [0,546; 0,582] |
| Desenho torto | ate 10% do lado | 91,9% ± 3,0% [87,9; 95,1] | −3,4 p.p. [−6,0; −1,1] | 0,680 ± 0,023 [0,653; 0,712] |
| Espelhado | inteiro | 94,0% ± 2,5% [89,3; 97,7] | +0,1 p.p. [−1,2; +1,2] | 0,506 ± 0,010 [0,493; 0,520] |
| Esticado na largura | × 1,25 | 95,4% ± 1,6% [91,6; 98,1] | +0,1 p.p. [0,0; +0,5] | 0,499 ± 0,003 [0,494; 0,503] |
| Esticado na largura | × 1,5 | 95,3% ± 1,5% [91,5; 98,1] | 0,0 p.p. [−0,5; +0,5] | 0,499 ± 0,003 [0,495; 0,503] |
| Esticado na largura | × 2 | 95,5% ± 1,1% [92,0; 98,2] | +0,2 p.p. [0,0; +1,2] | 0,500 ± 0,003 [0,496; 0,504] |
| So desfocado (controle) | raio de 1 px | 95,3% ± 1,8% [91,5; 98,1] | 0,0 p.p. [−0,8; +0,6] | 0,495 ± 0,010 [0,483; 0,506] |
| So desfocado (controle) | raio de 2 px | 95,2% ± 1,9% [91,4; 98,1] | −0,1 p.p. [−0,9; +0,5] | 0,509 ± 0,009 [0,493; 0,526] |
| So desfocado (controle) | raio de 3 px | 94,7% ± 1,8% [91,1; 97,4] | −0,5 p.p. [−2,4; +1,2] | 0,545 ± 0,012 [0,525; 0,567] |
| **Logo de outra marca** | – | 5,9% ± 3,4% [4,0; 8,1] | – | – |

A ultima coluna e a chance de a copia ficar mais longe da outra foto do que um original: com 0,5, a distancia nao separa os dois. O desfoque e o controle: a foto piora, mas o logo continua genuino, e a rede deve mesmo aceitar. A cor so conta nos 1.272 pares com logo colorido, e o espelho, nos 1.311 pares de marcas sem simetria. A diferenca sempre compara os mesmos pares. Esticar nao tem efeito porque a rede recebe toda imagem em 224×224, e isso desfaz a mudanca.

**Por que a copia passa.** Trocar todas as cores afasta o logo so 0,347 ± 0,074 [0,291; 0,408] do proprio original, e a rede aceita distancias de ate cerca de 1. Duas fotos do mesmo logo ja ficam, em media, a 0,167 ± 0,071 [0,128; 0,219] uma da outra. Baixar o limiar nao resolve, porque os logos verdadeiros seriam recusados junto: a AUC-ROC nao depende do limiar, e a maior da tabela, com 40% do logo apagado, e 0,786 [0,755; 0,822].

**O aumento de dados nao e a causa.** No treino, cada imagem muda de cor, gira, perde o foco e as vezes e espelhada, e continua contando como o mesmo logo. A hipotese era que isso ensina a rede a ignorar a adulteracao. Treinei outras 5 vezes sem aumento de dados, nas mesmas partes, e a rede separa a copia tao mal quanto antes. Na cor, separa ate pior:

| Metrica | Sem aumento de dados | Com aumento de dados (atual) | Diferenca | p |
|---------|----------------------|------------------------------|-----------|---|
| AUC-ROC | 0,950 ± 0,014 [0,927; 0,969] | 0,957 ± 0,012 [0,937; 0,973] | +0,007 [−0,010; +0,025] | 0,417 |
| Acuracia | 92,4% ± 1,3% [90,1; 94,5] | 91,5% ± 1,7% [89,2; 93,5] | −1,0 p.p. [−2,7; +0,8] | 0,339 |
| Recall@1 | 94,1% ± 1,2% [92,7; 95,4] | 93,7% ± 2,6% [92,3; 95,1] | −0,4 p.p. [−1,6; +0,8] | 0,654 |
| AUC original × copia: cor trocada | 0,636 ± 0,021 [0,607; 0,673] | 0,695 ± 0,038 [0,662; 0,735] | +0,059 [+0,025; +0,091] | 0,022 |
| AUC original × copia: pedaco apagado | 0,767 ± 0,041 [0,739; 0,803] | 0,786 ± 0,034 [0,755; 0,822] | +0,019 [−0,008; +0,043] | 0,456 |
| AUC original × copia: pedacos trocados de lugar | 0,632 ± 0,026 [0,610; 0,661] | 0,622 ± 0,020 [0,597; 0,654] | −0,010 [−0,039; +0,017] | 0,522 |
| AUC original × copia: desenho torto | 0,673 ± 0,027 [0,650; 0,706] | 0,680 ± 0,023 [0,653; 0,712] | +0,006 [−0,022; +0,034] | 0,701 |
| AUC original × copia: espelhado | 0,519 ± 0,010 [0,507; 0,535] | 0,506 ± 0,010 [0,493; 0,520] | −0,013 [−0,033; +0,005] | 0,070 |
| AUC original × copia: esticado na largura | 0,499 ± 0,005 [0,494; 0,505] | 0,500 ± 0,003 [0,496; 0,504] | 0,000 [−0,006; +0,007] | 0,862 |
| AUC original × copia: so desfocado (controle) | 0,563 ± 0,010 [0,540; 0,591] | 0,545 ± 0,012 [0,525; 0,567] | −0,018 [−0,047; +0,009] | 0,035 |

As linhas de copia usam a intensidade mais forte de cada tipo. Decisao: manter o aumento de dados. Tirar nao ajuda a perceber a copia, e as outras metricas ficam iguais dentro do erro.

**Falsificacoes de verdade.** Nao achei um dataset publico que sirva para medir isso:

- No [Fake/Real Logo Detection](https://www.kaggle.com/datasets/prosperchuks/fakereal-logo-detection-dataset) (CC0), as 550 imagens "falsas" sao o proprio original, girado (275) ou so redimensionado (275).
- O [Fake Brand Data](https://www.kaggle.com/datasets/prashanthgolla/fake-brand-data) (CC BY-NC 4.0) tem fotos do produto inteiro e nao diz quem conferiu os rotulos. Nas tres marcas em comum, Adidas, Nike e Puma, a rede aceita 35,0% ± 25,5% [33,2; 36,9] dos 637 genuinos e 30,7% ± 21,2% [28,4; 33,1] dos 484 falsos, com AUC-ROC de 0,533 ± 0,035 [0,509; 0,556]. Nessas fotos, ela nem reconhece a marca.

**Proximo treino.** Incluir copias adulteradas entre os impostores. E so um plano, com o criterio para adotar. As copias daqui sao feitas por programa, e uma falsificacao de verdade pode ter outros defeitos.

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
                                                    Sim: Mesma marca
                                                    Nao: Outra marca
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
