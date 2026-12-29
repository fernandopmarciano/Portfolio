[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →

# 2. Fundamentação teórica

Este capítulo reúne os conceitos usados no artigo: as redes siamesas, a perda contrastiva, a transferência de aprendizado, a busca por similaridade, o vazamento de dados e as métricas.

## 2.1 Reconhecimento por comparação

Um classificador aprende uma saída para cada classe e só responde sobre as classes que viu. No reconhecimento por comparação, a rede aprende uma função *f* que transforma a imagem em um vetor, chamado *embedding*, de modo que imagens parecidas fiquem próximas. A classe de uma imagem nova é a do exemplo de referência mais próximo.

A rede siamesa aplica a mesma função, com os mesmos pesos, às duas imagens de um par [[2]](../README.md#ref-2). A comparação usa a distância euclidiana entre os vetores:

```math
d(a, b) = \lVert f(a) - f(b) \rVert_2, \qquad \lVert f(\cdot) \rVert_2 = 1
```

Com vetores de norma 1, a distância fica entre 0, para vetores iguais, e 2, para vetores opostos. A ordem das distâncias é, nesse caso, a mesma da similaridade por cosseno.

## 2.2 Perda contrastiva

A perda contrastiva [[6]](../README.md#ref-6) atua sobre pares. Para um par da mesma marca (*y* = 1), ela cresce com a distância. Para um par de marcas diferentes (*y* = 0), só há perda quando a distância é menor que a margem *m*:

```math
L = y\,d^2 + (1 - y)\,\max(m - d,\; 0)^2
```

A margem evita que a rede continue a afastar pares já separados. No treino com cópias adulteradas, o par formado por um logo e a sua cópia também deve ser afastado, mas com uma margem menor, 0,75 em vez de 1,5. A cópia fica, assim, entre o original e as outras marcas.

## 2.3 Transferência de aprendizado

Redes profundas têm milhões de pesos e precisam de muitas imagens. A transferência aproveita uma rede treinada em um conjunto grande, como o ImageNet, e a ajusta ao problema. As primeiras camadas respondem a bordas, texturas e formas, úteis em muitas tarefas.

O ajuste de todas as camadas desde o início pode estragar essas representações, porque a camada final, ainda aleatória, envia erros grandes para o resto da rede. Ajustar primeiro a camada final e depois a rede inteira reduz esse efeito [[7]](../README.md#ref-7).

A EfficientNetV2 é uma família de redes convolucionais cuja arquitetura foi buscada para equilibrar acerto, número de pesos e velocidade de treinamento [[4]](../README.md#ref-4).

## 2.4 Aumento de dados e parada antecipada

O aumento de dados cria variações das imagens de treino, como rotações e mudanças de brilho, sem mudar o rótulo. Ele amplia a variedade vista e tende a reduzir o sobreajuste [[11]](../README.md#ref-11). Ao mesmo tempo, ensina a rede a *ignorar* essas variações, o que é desejável para reconhecer a marca e pode atrapalhar a percepção de uma adulteração.

A parada antecipada acompanha a perda em imagens fora do treino e guarda a rede do ponto em que ela é menor [[8]](../README.md#ref-8). Como essas imagens passam a influenciar o modelo, não servem mais como medida independente.

## 2.5 Busca por similaridade

A busca compara o vetor da imagem consultada com os vetores de um banco de referência. O FAISS é uma biblioteca para essa tarefa, com índices exatos e aproximados [[16]](../README.md#ref-16). Neste estudo, o banco tem cerca de mil vetores, e a busca exata é viável.

A distância ao vizinho mais próximo é a menor entre muitas. Quanto maior o banco, maior a chance de haver alguma referência próxima por acaso. Por isso, o limiar que decide se dois logos são da mesma marca não serve para aceitar o resultado de uma busca.

## 2.6 Vazamento de dados por grupos

A avaliação supõe que as imagens de validação são independentes das de treino. Recortes da mesma fotografia não são: têm em comum a luz, a câmera e o fundo. Separá-los entre treino e validação dá ao modelo uma informação que ele não teria no uso real [[3]](../README.md#ref-3). A solução é sortear grupos inteiros, neste caso as fotografias.

## 2.7 Métricas

Na comparação de pares, o caso positivo é o par da mesma marca. VP e FN são os pares da mesma marca aceitos e recusados; FP e VN, os de marcas diferentes aceitos e recusados.

```math
\text{Precisão} = \frac{VP}{VP + FP} \qquad \text{Recall} = \frac{VP}{VP + FN} \qquad F_1 = \frac{2\,VP}{2\,VP + FP + FN}
```

**AUC-ROC.** Probabilidade de um par da mesma marca ter distância menor que um par de marcas diferentes, quando os dois são sorteados [[13]](../README.md#ref-13). Um sorteio vale 0,5. A mesma medida, entre originais e cópias, é a probabilidade de a cópia ficar mais distante que o original.

**Coeficiente de Matthews (MCC).** Correlação entre a decisão e a resposta correta, calculada com as quatro células da matriz de confusão [[14]](../README.md#ref-14). Vale 1 na decisão perfeita e 0 quando não há relação:

```math
\text{MCC} = \frac{VP \cdot VN - FP \cdot FN}{\sqrt{(VP + FP)(VP + FN)(VN + FP)(VN + FN)}}
```

**Recall@K.** Proporção de consultas com ao menos uma referência da marca certa entre as *K* mais próximas [[15]](../README.md#ref-15). O Recall@1 é o acerto da busca.

## 2.8 Comparação entre treinamentos

Os treinamentos da validação cruzada compartilham a maior parte das imagens. O teste *t* comum supõe amostras independentes e, aqui, apontaria diferenças falsas com frequência maior que a nominal. A correção de Nadeau e Bengio aumenta a variância pela razão entre os tamanhos de avaliação e de treino [[17]](../README.md#ref-17). Com *k* diferenças de média *d̄* e variância *s²*:

```math
t = \frac{\bar{d}}{\sqrt{\left(\dfrac{1}{k} + \dfrac{n_{\text{avaliação}}}{n_{\text{treino}}}\right) s^2}}
```

Quando são feitas várias comparações, cresce a chance de ao menos uma parecer significativa por acaso. O ajuste de Holm controla essa chance [[18]](../README.md#ref-18).

---

[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →
