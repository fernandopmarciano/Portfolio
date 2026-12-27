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

Cada numero junta 5 treinos, um por parte da divisao. O ± e a margem do intervalo de confianca de 95%; quando o intervalo e assimetrico, vale o lado maior. DP e o desvio-padrao entre os 5 treinos.

### Classificacao (Conjunto de Validacao)

5.000 pares de recortes, 1.000 por treino: metade genuinos (mesma marca, em fotos diferentes) e metade impostores (marcas diferentes).

| Metrica | Valor |
|---------|-------|
| AUC-ROC | 0,957 ± 0,020 (DP 0,012) |
| Average Precision | 0,970 ± 0,013 (DP 0,007) |
| F1-score | 0,913 ± 0,026 (DP 0,017) |
| Acuracia | 91,5% ± 2,3% (DP 1,7%) |
| Precisao | 93,3% ± 1,8% (DP 3,6%) |
| Recall | 89,4% ± 4,3% (DP 2,3%) |

O limiar de decisao de cada treino foi escolhido no conjunto de teste, antes de olhar a validacao, e ficou entre 0,960 e 1,065. O intervalo sorteia as fotos de novo, 4.000 vezes: contar pares daria um intervalo estreito demais, porque pares que usam a mesma foto acertam ou erram juntos. A variacao de um treino para outro nao entra no intervalo. Ela esta no DP.

**Matriz de confusao.** Par genuino = positivo. O percentual e sobre os 5.000 pares, entao as quatro celulas somam 100%.

| | Previu genuino | Previu impostor |
|---|---|---|
| **Genuino** (2.500 pares) | TP = 2.234 ± 98 (44,7% ± 2,0%) | FN = 266 ± 98 (5,3% ± 2,0%) |
| **Impostor** (2.500 pares) | FP = 161 ± 43 (3,2% ± 0,9%) | TN = 2.339 ± 43 (46,8% ± 0,9%) |

### Busca por Similaridade (FAISS)

Cada recorte e consultado uma vez, no treino que nao o usou, contra os 913 a 1.003 recortes de treino daquela parte. Esta tabela mede a rede sozinha, so com a imagem inteira. A busca completa esta em [Procurar o logo dentro da foto](#procurar-o-logo-dentro-da-foto).

| Metrica | Valor | Acertos |
|---------|-------|---------|
| Recall@1 | 93,7% ± 1,4% (DP 2,6%) | 1.373 de 1.465 |
| Recall@5 | 94,0% ± 1,4% (DP 2,5%) | 1.377 de 1.465 |
| Recall@10 | 94,0% ± 1,4% (DP 2,5%) | 1.377 de 1.465 |

Quando a primeira resposta erra, a marca certa quase nunca vem logo depois: so 4 dos 92 erros se resolvem ate a 10ª posicao.

### Onde a rede erra

**Genuinos recusados.** O problema esta na imagem: 266 dos 266 genuinos recusados tem um dos 92 recortes que a busca poe na marca errada. E 46 desses 92 sao fotos inteiras com logo, que o dataset traz sem a caixa e por isso entram sem recorte.

Entre logos recortados, a rede faz AUC-ROC de 0,986 ± 0,015 e acuracia de 94,7% ± 2,1%. As 135 fotos sem logo entram como se fossem uma marca.

**Impostores aceitos.** Aqui pesa o limiar de decisao: em 117 dos 161 impostores aceitos, a busca acerta a marca das duas imagens. Com um limiar de 0,5, a rede aceita menos impostores, FP = 17 ± 13 (0,3% ± 0,3%), e recusa mais genuinos, FN = 411 ± 114 (8,2% ± 2,3%).

### Procurar o logo dentro da foto

Numa foto inteira, o logo ocupa so um pedaco, e o embedding descreve a cena toda. Por isso a busca ganhou um segundo passo: quando a imagem inteira fica longe demais do banco, ela consulta tambem janelas, que sao pedacos da foto em varios tamanhos. A rede e a mesma, sem treino novo. Duas regras diminuem a chance de um pedaco de fundo passar por logo: duas ou tres janelas precisam apontar para a mesma marca, e so conta a janela que esta mais perto de um logo do que dos pedacos das fotos sem logo do treino.

Recall@1 por tipo de imagem, antes e depois:

| Imagem consultada | Consultas | Antes: so a imagem inteira | Depois: com janelas | Diferenca |
|-------------------|-----------|----------------------------|---------------------|-----------|
| Logo recortado | 1.195 | 1.154 (96,6% ± 1,3%; DP 2,3%) | 1.152 (96,4% ± 1,3%; DP 2,5%) | −0,2 ± 0,4 p.p. |
| Foto inteira, com logo | 135 | 89 (65,9% ± 8,2%; DP 9,7%) | 101 (74,8% ± 7,4%; DP 7,3%) | +8,9 ± 5,4 p.p. |
| Foto inteira, sem logo (`none`) | 135 | 130 (96,3% ± 3,6%; DP 2,6%) | 130 (96,3% ± 3,6%; DP 2,6%) | 0,0 ± 2,7 p.p. |
| **Todas** | 1.465 | 1.373 (93,7% ± 1,4%; DP 2,6%) | 1.383 (94,4% ± 1,4%; DP 2,8%) | +0,7 ± 0,6 p.p. |

A busca acerta 12 fotos inteiras a mais e perde 2 logos recortados. Na media dos tres tipos de imagem, o ganho e de +2,9 ± 1,8 p.p.

O preco e o tempo. Um logo recortado passa pela rede 4 ± 1 vezes, em media, uma foto inteira, 50 ± 11, e uma foto sem logo, 93 ± 10. Em um Ryzen 5 5600G, sem GPU, a foto sem logo leva uns 6 segundos.

**Decisao: adotar.** O criterio foi escrito antes de olhar a validacao: ganho nas fotos inteiras com o intervalo todo acima de zero, e media dos tres tipos de imagem maior que antes.

### O que a API aceita

`POST /verify` aceita a marca quando a referencia mais proxima esta a menos de um limiar. O padrao era 0,5, escolhido sem medir. Os limiares das outras tabelas nao servem aqui: eles comparam duas imagens, e a API fica com a mais proxima entre centenas, onde as distancias sao menores.

Agora cada treino escolhe o limiar e as janelas no conjunto de teste. Vence a escolha com o maior acerto medio em quatro situacoes: aceitar o logo recortado com a marca certa, aceitar a foto inteira com a marca certa, recusar a foto sem logo e recusar o logo de uma marca que o banco nao tem. Para a ultima, a marca da imagem sai do banco antes da consulta. A validacao so mede o resultado:

| Situacao | Consultas | Limiar 0,5 (antes) | Limiar medido | Limiar medido e janelas (atual) |
|----------|-----------|-----------------------|------------------|------------------------------------|
| Logo recortado: aceita, com a marca certa | 1.195 | 1.147 (96,0% ± 1,5%; DP 2,5%) | 1.110 (92,9% ± 2,0%; DP 2,6%) | 1.062 (88,9% ± 3,2%; DP 3,7%) |
| Foto inteira com logo: aceita, com a marca certa | 135 | 82 (60,7% ± 8,5%; DP 8,9%) | 72 (53,3% ± 8,6%; DP 10,5%) | 95 (70,4% ± 7,9%; DP 10,1%) |
| Foto sem logo: recusa | 135 | 132 (97,8% ± 2,8%; DP 2,0%) | 135 (100,0% ± 2,7%; DP 0,0%) | 133 (98,5% ± 2,3%; DP 2,0%) |
| Marca fora do banco: recusa | 1.330 | 996 (74,9% ± 4,0%; DP 21,1%) | 1.221 (91,8% ± 2,0%; DP 8,2%) | 1.204 (90,5% ± 2,1%; DP 10,7%) |
| **Media das quatro situacoes** | | **82,3% ± 2,4% (DP 6,7%)** | **84,5% ± 2,3% (DP 3,7%)** | **87,1% ± 2,3% (DP 4,4%)** |
| Logo aceito com a marca errada (quanto menos, melhor) | 1.330 | 36 (2,7% ± 1,1%; DP 2,1%) | 23 (1,7% ± 0,9%; DP 2,2%) | 26 (2,0% ± 0,9%; DP 2,8%) |

O limiar escolhido ficou entre 0,14 e 0,56 so com a imagem inteira e entre 0,08 e 0,24 com as janelas. Na media das quatro situacoes, medir o limiar vale +2,2 ± 1,6 p.p., e as janelas somam +2,6 ± 1,9 p.p. **Decisao: adotar os dois**, porque os dois intervalos ficam acima de zero.

O maior ganho e com marcas que o banco nao tem: a API recusava 996 e agora recusa 1.204 dos 1.330 logos. Em troca, ela recusa mais logos certos: aceitava 1.147 e agora aceita 1.062 dos 1.195 recortados. O parametro `threshold` da chamada muda esse equilibrio. Nas tres colunas, a imagem mais parecida com uma foto sem logo do banco conta como recusada. Antes, a API respondia `genuine: true` tambem nesse caso, com a marca `none`.

A API usa o modelo da parte 0 e a escolha dele: limiar de 0,08, com 4 tamanhos de janela e 3 janelas de acordo.

**`genuine: true` quer dizer que a marca foi reconhecida, e nao que o logo e original.** O limiar menor barra mais copias adulteradas, mas nao o bastante. So com a imagem inteira, ja passam 52,3% ± 6,9% (DP 16,5%) das copias com todas as cores trocadas e 40,7% ± 4,6% (DP 11,9%) das que tem 40% do logo apagado. As janelas nao foram medidas com copias, e so podem aumentar esses numeros. Dos logos originais, passam 87,9% ± 3,3% (DP 3,3%).

### A rede percebe um logo adulterado?

**Nao o bastante para detectar falsificacao.** Ela reconhece a marca e aceita a maioria das copias adulteradas. Mesmo com todas as cores trocadas, passam 84,6% ± 5,8% (DP 3,5%).

O FlickrLogos-27 so tem logos verdadeiros. Nas tabelas acima, o impostor e sempre o logo de outra marca: elas dizem se a rede reconhece a marca, e nao se ela percebe uma copia alterada. Para medir isso, cada logo recortado da validacao ganhou copias com um defeito conhecido, do leve ao forte. A medida usa os 1.727 pares genuinos em que os dois lados sao logos recortados: a copia entra no lugar do original, e comparada com a mesma foto de antes e usa o limiar de cada treino.

![Exemplos de cada alteracao em um logo inventado e, embaixo, a fracao das copias que a rede aceita como genuinas](assets/adulterados.png)

| Copia | Intensidade | Aceitas como genuinas | Diferenca para o original | AUC-ROC original × copia |
|-------|-------------|-----------------------|---------------------------|--------------------------|
| **Logo original** | nenhuma | 95,3% ± 3,8% (DP 1,5%) | – | – |
| Cor trocada | matiz girado 60° | 90,6% ± 5,2% (DP 2,6%) | −4,2 ± 3,4 p.p. | 0,641 ± 0,037 (DP 0,030) |
| Cor trocada | matiz girado 120° | 86,6% ± 5,8% (DP 5,5%) | −8,2 ± 4,6 p.p. | 0,678 ± 0,039 (DP 0,023) |
| Cor trocada | matiz girado 180° | 84,6% ± 5,8% (DP 3,5%) | −10,2 ± 4,8 p.p. | 0,695 ± 0,040 (DP 0,038) |
| Pedaco apagado | 10% da area | 95,2% ± 3,5% (DP 0,9%) | −0,1 ± 1,2 p.p. | 0,573 ± 0,023 (DP 0,013) |
| Pedaco apagado | 20% da area | 92,6% ± 4,0% (DP 0,9%) | −2,6 ± 2,5 p.p. | 0,637 ± 0,032 (DP 0,016) |
| Pedaco apagado | 40% da area | 82,8% ± 4,9% (DP 4,9%) | −12,5 ± 4,1 p.p. | 0,786 ± 0,036 (DP 0,034) |
| Pedacos trocados de lugar | faixas de 12% da largura | 94,7% ± 3,6% (DP 0,9%) | −0,5 ± 1,4 p.p. | 0,581 ± 0,025 (DP 0,013) |
| Pedacos trocados de lugar | faixas de 20% da largura | 94,3% ± 3,8% (DP 1,3%) | −1,0 ± 1,4 p.p. | 0,624 ± 0,032 (DP 0,018) |
| Pedacos trocados de lugar | faixas de 33% da largura | 94,2% ± 3,7% (DP 1,5%) | −1,0 ± 1,6 p.p. | 0,622 ± 0,032 (DP 0,020) |
| Desenho torto | ate 3% do lado | 95,1% ± 3,8% (DP 2,0%) | −0,1 ± 0,9 p.p. | 0,511 ± 0,012 (DP 0,009) |
| Desenho torto | ate 6% do lado | 94,5% ± 3,8% (DP 2,3%) | −0,7 ± 1,2 p.p. | 0,561 ± 0,021 (DP 0,012) |
| Desenho torto | ate 10% do lado | 91,9% ± 4,0% (DP 3,0%) | −3,4 ± 2,6 p.p. | 0,680 ± 0,032 (DP 0,023) |
| Espelhado | inteiro | 94,0% ± 4,7% (DP 2,5%) | +0,1 ± 1,3 p.p. | 0,506 ± 0,014 (DP 0,010) |
| Esticado na largura | × 1,25 | 95,4% ± 3,8% (DP 1,6%) | +0,1 ± 0,4 p.p. | 0,499 ± 0,005 (DP 0,003) |
| Esticado na largura | × 1,5 | 95,3% ± 3,8% (DP 1,5%) | 0,0 ± 0,5 p.p. | 0,499 ± 0,004 (DP 0,003) |
| Esticado na largura | × 2 | 95,5% ± 3,5% (DP 1,1%) | +0,2 ± 1,0 p.p. | 0,500 ± 0,004 (DP 0,003) |
| So desfocado (controle) | raio de 1 px | 95,3% ± 3,8% (DP 1,8%) | 0,0 ± 0,8 p.p. | 0,495 ± 0,012 (DP 0,010) |
| So desfocado (controle) | raio de 2 px | 95,2% ± 3,8% (DP 1,9%) | −0,1 ± 0,8 p.p. | 0,509 ± 0,017 (DP 0,009) |
| So desfocado (controle) | raio de 3 px | 94,7% ± 3,6% (DP 1,8%) | −0,5 ± 1,9 p.p. | 0,545 ± 0,022 (DP 0,012) |
| **Logo de outra marca** | – | 5,9% ± 2,2% (DP 3,4%) | – | – |

A ultima coluna e a chance de a copia ficar mais longe da outra foto do que um original: com 0,5, a distancia nao separa os dois. O desfoque e o controle: a foto piora, mas o logo continua genuino, e a rede deve mesmo aceitar. A cor so conta nos 1.272 pares com logo colorido, e o espelho, nos 1.311 pares de marcas sem simetria. A diferenca sempre compara os mesmos pares. Esticar nao tem efeito porque a rede recebe toda imagem em 224×224, e isso desfaz a mudanca.

**Por que a copia passa.** Trocar todas as cores afasta o logo so 0,347 ± 0,061 (DP 0,074) do proprio original, e a rede aceita distancias de ate cerca de 1. Duas fotos do mesmo logo ja ficam, em media, a 0,167 ± 0,052 (DP 0,071) uma da outra. Baixar o limiar nao resolve, porque os logos verdadeiros seriam recusados junto: a AUC-ROC nao depende do limiar, e a maior da tabela, com 40% do logo apagado, e 0,786 ± 0,036.

**O aumento de dados nao e a causa.** No treino, cada imagem muda de cor, gira, perde o foco e as vezes e espelhada, e continua contando como o mesmo logo. A hipotese era que isso ensina a rede a ignorar a adulteracao. Treinei outras 5 vezes sem aumento de dados, nas mesmas partes, e a rede separa a copia tao mal quanto antes. Na cor, separa ate pior:

| Metrica | Sem aumento de dados | Com aumento de dados (atual) | Diferenca | p |
|---------|----------------------|------------------------------|-----------|---|
| AUC-ROC | 0,950 ± 0,023 (DP 0,014) | 0,957 ± 0,020 (DP 0,012) | +0,007 ± 0,018 | 0,417 |
| Acuracia | 92,4% ± 2,3% (DP 1,3%) | 91,5% ± 2,3% (DP 1,7%) | −1,0 ± 1,8 p.p. | 0,339 |
| Recall@1 | 94,1% ± 1,4% (DP 1,2%) | 93,7% ± 1,4% (DP 2,6%) | −0,4 ± 1,2 p.p. | 0,654 |
| AUC original × copia: cor trocada | 0,636 ± 0,037 (DP 0,021) | 0,695 ± 0,040 (DP 0,038) | +0,059 ± 0,034 | 0,022 |
| AUC original × copia: pedaco apagado | 0,767 ± 0,036 (DP 0,041) | 0,786 ± 0,036 (DP 0,034) | +0,019 ± 0,027 | 0,456 |
| AUC original × copia: pedacos trocados de lugar | 0,632 ± 0,029 (DP 0,026) | 0,622 ± 0,032 (DP 0,020) | −0,010 ± 0,029 | 0,522 |
| AUC original × copia: desenho torto | 0,673 ± 0,033 (DP 0,027) | 0,680 ± 0,032 (DP 0,023) | +0,006 ± 0,028 | 0,701 |
| AUC original × copia: espelhado | 0,519 ± 0,016 (DP 0,010) | 0,506 ± 0,014 (DP 0,010) | −0,013 ± 0,020 | 0,070 |
| AUC original × copia: esticado na largura | 0,499 ± 0,006 (DP 0,005) | 0,500 ± 0,004 (DP 0,003) | 0,000 ± 0,007 | 0,862 |
| AUC original × copia: so desfocado (controle) | 0,563 ± 0,028 (DP 0,010) | 0,545 ± 0,022 (DP 0,012) | −0,018 ± 0,029 | 0,035 |

As linhas de copia usam a intensidade mais forte de cada tipo. Decisao: manter o aumento de dados. Tirar nao ajuda a perceber a copia, e as outras metricas ficam iguais dentro do erro.

**Falsificacoes de verdade.** Nao achei um dataset publico que sirva para medir isso:

- No [Fake/Real Logo Detection](https://www.kaggle.com/datasets/prosperchuks/fakereal-logo-detection-dataset) (CC0), as 550 imagens "falsas" sao o proprio original, girado (275) ou so redimensionado (275).
- O [Fake Brand Data](https://www.kaggle.com/datasets/prashanthgolla/fake-brand-data) (CC BY-NC 4.0) tem fotos do produto inteiro e nao diz quem conferiu os rotulos. Nas tres marcas em comum, Adidas, Nike e Puma, a rede aceita 35,0% ± 1,9% (DP 25,5%) dos 637 genuinos e 30,7% ± 2,4% (DP 21,2%) dos 484 falsos, com AUC-ROC de 0,533 ± 0,024 (DP 0,035). Nessas fotos, ela nem reconhece a marca.

### Treinar com copias adulteradas

**A rede aprende os defeitos que ve no treino, e so eles.** Na receita atual, todo impostor do treino e o logo de outra marca. Na nova, metade e uma copia do proprio logo, com a cor trocada, um pedaco apagado ou o desenho torto. A contrastive loss usa duas margens: 0,75 para a copia e 1,5 para outra marca. Os outros tres defeitos ficaram fora do treino, para saber se a rede aprende a ideia de copia adulterada.

![O quanto cada receita de treino separa o original da copia, em cada defeito, com IC 95%](assets/copias_no_treino.png)

Das copias com 40% do logo apagado, a receita atual aceita 90,3% ± 3,6% (DP 5,6%) e a nova, 34,6% ± 6,5% (DP 19,3%). Das que tem os pedacos trocados de lugar, um defeito que o treino nao mostrou, a receita atual aceita 97,0% ± 2,8% (DP 2,6%) e a nova, 97,7% ± 1,8% (DP 1,7%). O limiar aqui e mais largo que o da tabela anterior: o que aceita 95% dos pares genuinos do teste.

A receita nova muda mais uma coisa: o logo entra com borda, sem esticar, e nenhuma imagem e espelhada. Para separar os dois efeitos, treinei outras 5 vezes so com a borda e sem espelhar:

| Metrica | Receita atual | So com a borda | Com copias | Diferenca (com copias − atual) | p |
|---------|---------------|----------------|------------|--------------------------------|---|
| AUC-ROC | 0,957 ± 0,020 (DP 0,012) | 0,958 ± 0,020 (DP 0,009) | 0,943 ± 0,021 (DP 0,015) | −0,014 ± 0,017 | 0,133 |
| Acuracia | 91,5% ± 2,3% (DP 1,7%) | 92,6% ± 2,2% (DP 1,5%) | 89,2% ± 2,3% (DP 1,1%) | −2,2 ± 2,1 p.p. | 0,046 |
| Recall@1 | 93,7% ± 1,4% (DP 2,6%) | 94,4% ± 1,4% (DP 1,4%) | 89,7% ± 1,9% (DP 3,3%) | −4,0 ± 1,6 p.p. | 0,071 |
| AUC original × copia: media dos tres defeitos que o treino viu | 0,720 ± 0,029 (DP 0,025) | 0,716 ± 0,026 (DP 0,027) | 0,943 ± 0,020 (DP 0,030) | +0,223 ± 0,029 | < 0,001 |
| AUC original × copia: media dos tres defeitos que o treino nao viu | 0,543 ± 0,014 (DP 0,009) | 0,585 ± 0,020 (DP 0,021) | 0,589 ± 0,019 (DP 0,016) | +0,047 ± 0,017 | 0,001 |

Nos defeitos que o treino nao viu, o ganho vem da borda: sozinha, ela vale +0,043 ± 0,017, e as copias somam +0,004 ± 0,019. A maior parte aparece no logo esticado, porque com a borda a rede enxerga a proporcao, que antes se perdia no 224×224.

**Decisao: nao adotar a receita com copias.** O criterio foi escrito antes de medir a validacao e pede os tres itens, com o intervalo inteiro da diferenca acima do minimo:

| Criterio | Diferenca | Minimo | Passou |
|----------|-----------|--------|--------|
| AUC original × copia, nos tres defeitos que o treino nao viu | +0,047 ± 0,017 | 0 | sim |
| Recall@1 | −4,0 ± 1,6 p.p. | −2 p.p. | nao |
| Foto so desfocada: aceitacao menos a do original | −1,4 ± 1,6 p.p. | −5 p.p. | sim |

A rede que separa melhor a copia reconhece pior a marca: a busca cai de 1.373 para 1.314 dos 1.465 recortes. Ao afastar a copia, o treino afasta tambem as fotos verdadeiras. A distancia media entre duas fotos do mesmo logo sobe de 0,167 ± 0,052 (DP 0,071) para 0,242 ± 0,047 (DP 0,046).

A API continua com a receita atual. Um piloto escolheu a receita com copias entre quatro jeitos de ensinar.

**Proximo passo.** Separar as duas tarefas: a rede atual reconhece a marca, e uma segunda, treinada com mais tipos de defeito, compara a copia com o original. As copias daqui sao feitas por programa, e uma falsificacao de verdade pode ter outros defeitos.

### Dividir por foto, e nao por recorte

Uma foto pode ter varios logos, e cada logo vira um recorte. Na primeira versao os recortes eram sorteados um a um, e 525 dos 1.465 recortes (35,8% ± 7,0%) eram validados por um treino que tinha visto a mesma foto. Para medir quanto isso inflava o resultado, a mesma receita foi treinada 5 vezes com cada divisao. A divisao anterior foi medida como antes, com pares genuinos que podiam vir da mesma foto. O intervalo da diferenca cobre a escolha das fotos. O valor de p, do teste t de Welch entre os 5 treinos de cada divisao, cobre a variacao de um treino para outro. A diferenca e calculada antes de arredondar.

| Metrica | Por recorte (antes) | Por foto (agora) | Diferenca | p |
|---------|---------------------|------------------|-----------|---|
| AUC-ROC | 0,970 ± 0,016 (DP 0,012) | 0,957 ± 0,020 (DP 0,012) | −0,013 ± 0,020 | 0,131 |
| Average Precision | 0,979 ± 0,010 (DP 0,007) | 0,970 ± 0,013 (DP 0,007) | −0,010 ± 0,013 | 0,066 |
| F1-score | 0,944 ± 0,019 (DP 0,012) | 0,913 ± 0,026 (DP 0,017) | −0,032 ± 0,026 | 0,010 |
| Acuracia | 94,7% ± 1,8% (DP 1,1%) | 91,5% ± 2,3% (DP 1,7%) | −3,2 ± 2,4 p.p. | 0,010 |
| Precisao | 98,8% ± 0,9% (DP 1,1%) | 93,3% ± 1,8% (DP 3,6%) | −5,5 ± 1,9 p.p. | 0,027 |
| Recall | 90,5% ± 3,4% (DP 1,6%) | 89,4% ± 4,3% (DP 2,3%) | −1,1 ± 4,4 p.p. | 0,394 |
| Recall@1 | 95,4% ± 1,3% (DP 1,2%) | 93,7% ± 1,4% (DP 2,6%) | −1,6 ± 1,3 p.p. | 0,221 |
| Recall@1, foto ja vista (525 recortes) | 99,2% ± 0,9% (DP 0,4%) | 96,4% ± 2,5% (DP 3,5%) | −2,9 ± 2,4 p.p. | 0,102 |
| Recall@1, foto nova (940 recortes) | 93,2% ± 1,7% (DP 1,9%) | 92,2% ± 1,7% (DP 2,2%) | −1,0 ± 1,3 p.p. | 0,493 |

"Foto ja vista" sao os recortes cuja foto estava no treino da divisao por recorte. As fotos novas tem nota menor nas duas divisoes principalmente porque 263 das 270 fotos inteiras estao nesse grupo.

**A divisao anterior escondia falsos positivos.** Com ela eram FP = 28 ± 18 (0,6% ± 0,4%), e por foto sao FP = 161 ± 43 (3,2% ± 0,9%). F1, acuracia e precisao caem pelos dois criterios: o intervalo nao passa pelo zero e o p fica abaixo de 0,05. Nas outras medidas, a queda pode ser so a variacao entre os treinos.

Na acuracia, ter visto a foto no treino valia +2,5 ± 2,4 p.p. O resto, +0,7 ± 1,3 p.p., vem dos pares genuinos tirados da mesma foto e pode ser so acaso.

### Treino

| Parametro | Valor |
|-----------|-------|
| Treinos | 5, um por parte da divisao |
| Melhor epoch | 8 a 29, de ate 30 |
| Melhor test_loss | 0,141 ± 0,037 |
| GPU | Tesla T4 (Kaggle) |
| Tempo por treino | 14,8 ± 6,6 min |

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
| Busca em dois passos: a imagem inteira e, se preciso, janelas dela | Acha o logo que ocupa so um pedaco da foto, sem outro modelo |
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
Inferencia FAISS (imagem inteira e, se ela e recusada, janelas da foto -> vizinho mais proximo -> decisao)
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
