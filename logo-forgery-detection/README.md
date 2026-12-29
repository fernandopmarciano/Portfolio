# Reconhecimento de logos e sensibilidade a cópias adulteradas com redes siamesas

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c?logo=pytorch&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-busca_por_similaridade-blue)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · dezembro de 2026

## Resumo

**Objetivo.** Avaliar se uma rede siamesa reconhece a marca de um logo em fotografias novas e se ela percebe quando o logo foi adulterado. **Método.** Estudo com o conjunto público FlickrLogos-27 (1.465 imagens de 27 marcas e de um grupo sem logo). Uma EfficientNetV2-S foi treinada cinco vezes com perda contrastiva, com treino, teste e validação separados por fotografia. Foram medidos a comparação de pares, a busca da marca, a decisão de aceitação e a resposta a sete alterações do logo. **Resultados.** Na validação, a AUC-ROC dos pares foi de 0,957 ± 0,012 e a busca acertou a marca em 93,56% ± 2,64% das imagens (média ± desvio-padrão entre 5 treinamentos); a cor da imagem, sozinha, acertou 33,43% ± 7,31%. Em fotografias inteiras, a busca por janelas elevou o acerto de 65,29% ± 9,70% para 74,72% ± 7,27%. A rede aceitou como da mesma marca 84,63% ± 3,48% das cópias com todas as cores trocadas. Treiná-la com cópias melhorou a separação só nas alterações vistas no treino e reduziu o acerto da busca. **Conclusão.** O sistema reconhece a marca, mas não detecta falsificação.

**Palavras-chave:** redes siamesas; aprendizado de métrica; reconhecimento de logos; busca por similaridade; falsificação.

## 1. Introdução

Identificar a marca de um logo em uma fotografia é difícil porque o mesmo desenho aparece em tamanhos, ângulos e iluminações diferentes, muitas vezes em uma pequena parte da cena [[1]](#ref-1). Um classificador comum resolve o problema para uma lista fechada de marcas e precisa ser treinado de novo a cada marca nova. As redes siamesas seguem outro caminho: aprendem a medir a semelhança entre duas imagens, e a marca é encontrada por comparação com exemplos de referência [[2]](#ref-2).

O projeto nasceu com o objetivo de detectar logos falsificados. As duas tarefas parecem próximas, mas pedem respostas opostas. Reconhecer a marca exige ignorar diferenças entre duas imagens do mesmo logo; perceber a falsificação exige notá-las. Um bom resultado na primeira tarefa não garante a segunda, e por isso elas são medidas em separado.

São investigadas três questões:

1. **Q1.** A rede reconhece a marca em fotografias que não participaram do treinamento?
2. **Q2.** A busca por janelas melhora o reconhecimento quando o logo ocupa só uma parte da fotografia?
3. **Q3.** A rede percebe que um logo foi adulterado, e treiná-la com cópias adulteradas ajuda?

## 2. Fundamentação teórica

A teoria está em capítulo à parte: **[2. Fundamentação teórica](capitulos/2-fundamentacao.md)**. Ele trata das redes siamesas, da perda contrastiva, da transferência de aprendizado, da busca por similaridade, do vazamento de dados e das métricas.

<a id="sec-3"></a>

## 3. Dados

O estudo usa o FlickrLogos-27 [[1]](#ref-1), um conjunto público de fotografias do Flickr com 27 marcas. Ele foi escolhido porque traz a posição de cada logo na fotografia, o que permite recortá-lo, e porque as imagens são fotografias comuns, e não versões digitais limpas. Todos os logos são verdadeiros. O conjunto não serve, portanto, para medir falsificações reais, e as cópias usadas na terceira questão são geradas por programa ([seção 4.8](#sec-copias)).

**Tabela 1.** Composição do conjunto. Lado médio: √(largura × altura), em pixels; mediana e, entre parênteses, primeiro e terceiro quartis.

| Tipo de imagem | Imagens | Lado médio (px) | Uso |
|---|---|---|---|
| Logo recortado | 1.195 | 98 (52–203) | Pares, busca e cópias |
| Fotografia inteira, com logo | 135 | 425 (388–433) | Pares e busca |
| Fotografia inteira, sem logo | 135 | 410 (408–440) | Pares e busca, como um grupo à parte |

**Qualidade dos dados.** As anotações repetidas foram retiradas, o que deixa 1.465 imagens de 1.055 fotografias. Entre essas fotografias, 30 são cópias de outra, com nome diferente. Elas foram identificadas e são tratadas como a mesma fotografia na separação dos dados. O conjunto traz cinco imagens de cada marca sem a posição do logo, e essas entram inteiras.

O capítulo 5 começa pelo estudo das imagens, porque as suas características orientam o preparo da entrada e a busca. As fotografias não são reproduzidas aqui; as medidas de cada imagem estão em [`imagens.csv`](dados/imagens.csv).

## 4. Método

![Figura 1: fluxo da análise](figuras/fig-1-fluxo.png)

**Figura 1.** Fluxo da análise. Em roxo, as etapas de treino e teste; em preto, as medidas feitas com a validação e com a base externa.

### 4.1 Separação dos dados

Uma fotografia pode conter vários logos, e cada um vira uma imagem. Se uma delas cai no treino e outra na validação, a rede é avaliada em uma cena que já viu, com a mesma luz e o mesmo fundo. É uma forma de vazamento de dados, que eleva o resultado medido sem melhorar o modelo [[3]](#ref-3). Por isso, a separação é feita por fotografia, e todos os recortes de uma mesma fotografia ficam no mesmo conjunto. O efeito dessa escolha é medido na [seção 5.7](#sec-divisao).

As fotografias foram divididas em 5 partes. Em cada treinamento, uma parte (20%) é a validação, 15% formam o teste e 65%, o treino. A validação não participa de nenhuma escolha. Ao fim dos 5 treinamentos, cada imagem foi validada exatamente uma vez, por uma rede que não viu a sua fotografia. São cinco partes, e não dez, porque cada treinamento ajusta uma rede de grande porte em GPU e porque, com dez, as menores marcas teriam só três ou quatro imagens na validação. As divisões estão em [`split.json`](dados/split.json).

### 4.2 Rede

![Figura 2: rede siamesa](figuras/fig-2-rede.png)

**Figura 2.** Rede siamesa. As duas imagens passam pela mesma rede, e a decisão depende só da distância entre os dois vetores (*embeddings*).

Com cerca de 950 imagens por treinamento, não é viável ajustar uma rede profunda a partir do zero. O ponto de partida é, então, uma rede já treinada no ImageNet. A EfficientNetV2-S foi escolhida pela relação entre acerto e custo [[4]](#ref-4), já que a aplicação também precisa rodar sem GPU. Os pesos são os da biblioteca timm [[5]](#ref-5).

A saída de 1.280 valores é reduzida a 128 por duas camadas, o que torna a busca mais leve. Os vetores têm norma 1. Com isso, a distância fica sempre entre 0 e 2, e o limiar de decisão tem o mesmo significado em todos os treinamentos.

### 4.3 Treinamento

A rede é ajustada pela perda contrastiva [[6]](#ref-6), que aproxima os pares da mesma marca e afasta os de marcas diferentes até uma margem. Ela trabalha com pares, a mesma forma em que a rede é usada depois. A margem de 1,5 fica abaixo da distância máxima possível, 2, para que a rede não gaste esforço com pares já bem separados. Os pares são sorteados de novo a cada época, metade de cada tipo, e os da mesma marca vêm sempre de fotografias diferentes.

O treinamento tem duas fases. Na primeira, só a projeção é ajustada. Na segunda, a rede inteira, com taxa de aprendizado dez vezes menor. A ordem evita que os erros grandes da projeção ainda sem treino desfaçam o que a rede aprendeu no ImageNet, efeito descrito por Kumar et al. [[7]](#ref-7). O treinamento para quando a perda no teste deixa de cair por sete épocas, e fica a rede da melhor época [[8]](#ref-8).

**Tabela 2.** Configuração do treinamento, igual nas cinco partes.

| Item | Configuração |
|---|---|
| Entrada | 224 × 224 pixels, RGB, normalizada como no ImageNet |
| Perda | Contrastiva, margem de 1,5 [[6]](#ref-6) |
| Otimizador | AdamW, decaimento de pesos de 10⁻⁴ [[9]](#ref-9) |
| Taxa de aprendizado | Fase 1 (5 épocas): 10⁻³. Fase 2 (até 25 épocas): 10⁻⁴. Queda por cosseno [[10]](#ref-10) |
| Pares por época | 5.000 de treino e 1.000 de teste, em lotes de 32 |
| Aumento de dados | Recorte, rotação de até 15°, perspectiva, espelhamento, brilho, contraste, saturação e desfoque |
| Execução | Tesla T4 (Kaggle), 14,8 ± 5,3 minutos por treinamento |

A margem, as taxas e os tamanhos foram fixados antes dos treinamentos, em valores usuais, e não foram otimizados. Escolhê-los no mesmo teste que define a época e o limiar tornaria esse teste mais otimista, e as marcas com menos imagens não comportam mais uma divisão.

### 4.4 Preparo das imagens

Três formas de preparar a entrada são comparadas. Na rede em uso, a imagem é esticada até um quadrado, e o aumento de dados simula fotografias em condições variadas [[11]](#ref-11). Na segunda, o aumento de dados é retirado, para medir o que ele acrescenta. Na terceira, o logo mantém a proporção, com uma borda para completar o quadrado, e não é espelhado, porque espelhar e esticar também são formas de adulterar um logo. Cada receita é treinada cinco vezes, nas mesmas partes.

### 4.5 Referência de comparação

Para saber quanto do resultado vem do desenho aprendido, e não da cor, o mesmo procedimento é repetido sem rede. Cada imagem é representada pelo seu histograma de cor, um descritor clássico para reconhecer objetos [[12]](#ref-12), nas mesmas partes, com os mesmos pares e as mesmas buscas.

### 4.6 Métricas

São medidas duas tarefas. Na **comparação de pares**, a rede diz se duas imagens são da mesma marca. Em cada treinamento e conjunto, são sorteados 1.000 pares, metade de cada tipo. A AUC-ROC avalia a ordenação das distâncias, sem depender do limiar [[13]](#ref-13). O coeficiente de Matthews (MCC) avalia a decisão e só é alto quando as quatro células da matriz de confusão são boas [[14]](#ref-14). O limiar é escolhido no teste.

Na **busca**, a imagem é comparada com todas as de treino, e a marca é a da mais próxima. O Recall@K é a proporção de imagens com a marca certa entre as K primeiras, medida usual em aprendizado de métrica [[15]](#ref-15). Como as marcas têm números diferentes de imagens, o Recall@1 é dado também como média das marcas. Quando a consulta é do próprio treino, as imagens da mesma fotografia são excluídas. A busca é exata, com a mesma conta do índice FAISS [[16]](#ref-16) usado na aplicação.

O erro informado é o desvio-padrão amostral entre os cinco treinamentos. Ele descreve quanto o resultado muda de um treinamento para outro, incluindo a troca das imagens avaliadas.

As receitas são comparadas pela diferença em cada parte. Como os treinamentos compartilham imagens e não são independentes, é usado o teste *t* corrigido para reamostragem [[17]](#ref-17), com ajuste de Holm para o conjunto de comparações [[18]](#ref-18) e nível de significância de 5%.

### 4.7 Fotografias inteiras e decisão de aceitação

Quando o logo ocupa uma pequena parte da fotografia, o vetor descreve a cena toda. A busca ganha, por isso, uma segunda etapa. Se a imagem inteira fica além do limiar, são consultadas janelas, que são regiões da fotografia em vários tamanhos. Para reduzir o risco de um pedaço de fundo passar por logo, duas ou três janelas precisam apontar para a mesma marca, e só conta a janela mais próxima de um logo do que das fotografias sem logo do treino.

O limiar da busca não é o mesmo dos pares. A imagem mais próxima entre centenas está, em geral, mais perto do que uma única imagem sorteada, e o limiar precisa ser menor. Em cada treinamento, o limiar e as janelas são escolhidos no teste, pelo acerto médio em quatro situações: aceitar o logo recortado, aceitar a fotografia com logo, recusar a fotografia sem logo e recusar uma marca que não está no banco. A última é simulada com a retirada da marca antes da consulta.

O **modelo em uso** na aplicação é o da parte 0, que teve a maior nota nesse critério no teste: 0,938, contra 0,875 a 0,934 dos demais ([`search_rules.json`](dados/search_rules.json)). Os seus resultados são de um único treinamento e aparecem sem erro.

<a id="sec-copias"></a>

### 4.8 Cópias adulteradas

Cada logo recortado da validação recebe sete alterações, em até três intensidades: cor, pedaço apagado, pedaços trocados de lugar, desenho torto, espelhamento, alongamento e desfoque. O desfoque é o controle. Ele piora a fotografia, mas o logo continua verdadeiro e deve ser aceito.

Cada cópia ocupa o lugar do original em um par e é comparada com a mesma fotografia de antes, com o limiar do treinamento. Além da proporção aceita, é calculada a AUC-ROC entre originais e cópias. Ela mostra se *algum* limiar separaria os dois; com 0,5, nenhum separa. A cor só é medida em logos coloridos, e o espelhamento, em marcas sem simetria.

Por fim, a rede é treinada com cópias entre os pares que devem ser afastados. Só três alterações entram nesse treino (cor, pedaço apagado e desenho torto). As outras três ficam de fora, para verificar se a rede aprende a noção de cópia ou apenas os defeitos que viu. A forma de incluir as cópias foi escolhida em um experimento piloto, só com imagens de teste da parte 0.

O critério de adoção foi escrito antes da medida na validação. A separação deveria melhorar nas alterações não vistas, o Recall@1 não poderia cair mais de 2 pontos percentuais e o logo desfocado deveria continuar aceito, com queda de até 5 pontos. Cada item precisava valer também no limite inferior do intervalo de 95% obtido por reamostragem das fotografias.

### 4.9 Base externa

Os cinco treinamentos são aplicados, sem ajuste, a fotografias de produtos genuínos e falsos do conjunto público Fake Brand Data [[19]](#ref-19), nas três marcas em comum (Adidas, Nike e Puma). O conjunto não informa quem conferiu os rótulos, e o resultado deve ser lido com essa ressalva. Outro conjunto, o Fake/Real Logo Detection [[20]](#ref-20), foi examinado e descartado: as suas 550 imagens "falsas" são o próprio original, girado ou redimensionado.

## 5. Resultados

### 5.1 Imagens de entrada

![Figura 3: características das imagens de entrada](figuras/fig-3-dados.png)

**Figura 3.** Características das imagens. (a) As marcas têm de 34 a 102 imagens. (b) Metade dos logos tem lado médio de até 98 pixels e é ampliada mais de duas vezes para entrar na rede. (c) Metade ocupa até 7,4% da fotografia. (d) A maioria é mais larga do que alta, e o quadrado de entrada altera a sua proporção.

As imagens explicam três escolhas do método. O tamanho reduzido dos logos justifica incluir o desfoque no aumento de dados, já que a ampliação produz esse efeito. O pouco espaço que o logo ocupa mostra por que uma fotografia inteira é um caso difícil e motiva a busca por janelas. A variação de proporção, com 90% dos logos entre 0,78 e 3,21 de largura por altura, motiva a receita com borda.

### 5.2 Treinamento

![Figura 4: curvas de treinamento](figuras/fig-4-treino.png)

**Figura 4.** Perda no treino e no teste em cada treinamento. A perda cai mais depressa quando a rede inteira passa a ser ajustada, após a faixa cinza. Depois da época escolhida, a perda no treino continua a cair, e a do teste, não.

A melhor época variou de 8 a 29. A distância entre as duas curvas indica sobreajuste: a rede separa quase todos os pares de treino, mas não na mesma medida os de teste. A parada antecipada limita esse efeito, sem eliminá-lo.

### 5.3 Reconhecimento da marca

**Tabela 3.** Desempenho da rede em uso. Média ± desvio-padrão entre 5 treinamentos; na última coluna, o modelo da aplicação, com um único treinamento.

| Métrica | Treino | Teste | Validação | Modelo em uso, validação |
|---|---|---|---|---|
| Pares: AUC-ROC | 1,000 ± 0,000 | 0,966 ± 0,013 | 0,957 ± 0,012 | 0,969 |
| Pares: MCC | 0,946 ± 0,025 | 0,871 ± 0,033 | 0,831 ± 0,035 | 0,885 |
| Pares: F1 | 0,973 ± 0,013 | 0,935 ± 0,016 | 0,913 ± 0,017 | 0,937 |
| Pares: precisão | 94,85% ± 2,40% | 94,19% ± 3,13% | 93,42% ± 3,62% | 99,11% |
| Pares: *recall* | 99,96% ± 0,09% | 92,88% ± 2,23% | 89,36% ± 2,27% | 88,80% |
| Busca: Recall@1 | 99,74% ± 0,34% | 93,68% ± 2,70% | 93,56% ± 2,64% | 96,67% |
| Busca: Recall@1, média das marcas | 99,76% ± 0,33% | 92,38% ± 2,98% | 93,12% ± 2,46% | 96,05% |
| Busca: Recall@5 | 99,82% ± 0,25% | 94,24% ± 2,31% | 93,85% ± 2,55% | 96,67% |

Fonte: [`medidas.csv`](dados/medidas.csv).

![Figura 5: desempenho da rede e da referência por cor](figuras/fig-5-desempenho.png)

**Figura 5.** Rede siamesa e referência por cor nos três conjuntos. Cada ponto claro é um treinamento. A cor acerta a marca em cerca de um terço das buscas, mas quase não separa pares (MCC próximo de zero). Teste e validação ficam próximos em todas as medidas.

O Recall@1 da rede supera o da cor em +60,13 ± 7,63 p.p. (*p* = 0,006). A cor ajuda em marcas de paleta marcante, mas não basta: o que a rede aprendeu vai além dela. A média das marcas fica próxima do valor geral, e o resultado não se deve só às marcas com mais imagens.

**Tabela 4.** Matriz de confusão dos pares, em contagem e em percentual dos 1.000 pares de cada treinamento. O par da mesma marca é o caso positivo.

| Conjunto | VP | FN | FP | VN |
|---|---|---|---|---|
| Treino | 499,8 ± 0,4 (49,98% ± 0,04%) | 0,2 ± 0,4 (0,02% ± 0,04%) | 27,4 ± 13,2 (2,74% ± 1,32%) | 472,6 ± 13,2 (47,26% ± 1,32%) |
| Teste | 464,4 ± 11,2 (46,44% ± 1,12%) | 35,6 ± 11,2 (3,56% ± 1,12%) | 29,2 ± 16,7 (2,92% ± 1,67%) | 470,8 ± 16,7 (47,08% ± 1,67%) |
| Validação | 446,8 ± 11,3 (44,68% ± 1,13%) | 53,2 ± 11,3 (5,32% ± 1,13%) | 32,2 ± 18,5 (3,22% ± 1,85%) | 467,8 ± 18,5 (46,78% ± 1,85%) |

![Figura 6: distâncias entre pares](figuras/fig-6-distancias.png)

**Figura 6.** Distâncias entre pares da mesma marca e de marcas diferentes. No treino, os dois grupos quase não se misturam. No teste e na validação, a maior parte dos pares da mesma marca continua próxima de zero, mas uma parte pequena fica tão distante quanto pares de marcas diferentes. São erros que nenhum limiar corrige.

![Figura 7: imagens de validação em duas dimensões](figuras/fig-7-mapa.png)

**Figura 7.** Imagens de validação da parte 0 projetadas por t-SNE [[21]](#ref-21), a partir (a) da cor e (b) da rede. Na rede, as marcas formam grupos compactos, e as fotografias sem logo ficam reunidas. O t-SNE preserva a vizinhança, e não as distâncias entre grupos, que não devem ser comparadas.

### 5.4 Onde a busca erra

![Figura 8: erros da busca](figuras/fig-8-erros.png)

**Figura 8.** (a) Recall@1 por tamanho do logo recortado e nas fotografias inteiras com logo; (b) erros por marca. As fotografias inteiras são poucas, cinco por marca, mas estão entre os erros de quase todas as marcas.

Dos 92 erros, 46 são fotografias inteiras com logo, que somam só 135 das 1.465 imagens. Entre os recortes, os do quartil de menor tamanho têm Recall@1 de 93,58% ± 7,45%, e os do maior, 97,99% ± 1,32%. O desvio maior nos logos pequenos mostra que o resultado, neles, depende mais do treinamento.

Os erros de pares e de busca têm a mesma origem. Todos os 266 pares da mesma marca recusados incluem uma das imagens que a busca põe na marca errada. Já os pares de marcas diferentes aceitos dependem mais do limiar: em 117 dos 161, a busca acerta a marca das duas imagens.

### 5.5 Fotografias inteiras e decisão

**Tabela 5.** Recall@1 na validação por tipo de imagem, sem e com janelas. Em negrito, o melhor valor de cada linha.

| Imagem consultada | Imagens | Só a imagem inteira | Com janelas |
|---|---|---|---|
| Logo recortado | 1.195 | **96,41% ± 2,32%** | 96,22% ± 2,45% |
| Fotografia inteira, com logo | 135 | 65,29% ± 9,70% | **74,72% ± 7,27%** |
| Fotografia inteira, sem logo | 135 | **96,30% ± 2,62%** | **96,30% ± 2,62%** |
| Todas | 1.465 | 93,56% ± 2,64% | **94,22% ± 2,80%** |

Fonte: [`busca.csv`](dados/busca.csv).

O ganho nas fotografias com logo é de +9,43 ± 5,91 p.p., e a mudança nos recortes, de −0,19 ± 0,26 p.p.. O custo é o tempo. Um logo recortado passa pela rede 3,7 ± 2,6 vezes, uma fotografia com logo, 49,7 ± 39,4, e uma sem logo, 93,2 ± 66,8.

![Figura 9: janelas e decisão](figuras/fig-9-janelas.png)

**Figura 9.** (a) Busca sem e com janelas; (b) decisão de aceitação em quatro situações. Com o limiar anterior, de 0,5, a recusa de marcas desconhecidas variava muito de um treinamento para outro. O limiar medido reduz essa variação, ao custo de recusar mais logos corretos, e as janelas recuperam as fotografias inteiras.

**Tabela 6.** Decisões corretas na validação. Em negrito, o melhor valor de cada linha.

| Situação e resposta correta | Imagens | Limiar 0,5 | Limiar medido | Limiar medido e janelas (em uso) |
|---|---|---|---|---|
| Logo recortado: aceitar, com a marca certa | 1.195 | **95,86% ± 2,54%** | 92,70% ± 2,63% | 88,98% ± 3,66% |
| Fotografia com logo: aceitar, com a marca certa | 135 | 60,41% ± 8,88% | 53,52% ± 10,48% | **70,58% ± 10,14%** |
| Fotografia sem logo: recusar | 135 | 97,78% ± 2,03% | **100,00% ± 0,00%** | 98,52% ± 2,03% |
| Marca fora do banco: recusar | 1.330 | 73,05% ± 21,09% | **91,33% ± 8,22%** | 89,74% ± 10,68% |
| Média das quatro situações |  | 81,78% ± 6,65% | 84,39% ± 3,69% | **86,96% ± 4,37%** |

Na média das quatro situações, medir o limiar acrescenta +2,61 ± 4,81 p.p., menos do que a variação entre os treinamentos, e as janelas, +2,57 ± 1,55 p.p.. Nenhuma configuração é a melhor em tudo. A adotada recusa mais logos corretos do que a original (1.062 aceitos, contra 1.147 de 1.195), em troca de recusar mais marcas desconhecidas (1.204, contra 996 de 1.330).

### 5.6 Cópias adulteradas

![Figura 10: cópias adulteradas](figuras/fig-10-copias.png)

**Figura 10.** Alterações, aplicadas a um logo inventado, e proporção de cópias aceitas como da mesma marca nos logos reais. A linha pontilhada é o valor dos logos originais. Mesmo as alterações fortes são aceitas quase como o original, enquanto o logo de outra marca é recusado.

**Tabela 7.** Cópias na intensidade mais forte, na validação.

| Cópia | Intensidade | Aceitas como a mesma marca | Diferença para o original | AUC-ROC, original × cópia |
|---|---|---|---|---|
| Logo original | nenhuma | 95,27% ± 1,52% | – | – |
| Cor trocada | matiz girado 180° | 84,63% ± 3,48% | −10,19 ± 2,20 p.p. | 0,695 ± 0,038 |
| Pedaço apagado | 40% da área | 82,77% ± 4,88% | −12,50 ± 6,04 p.p. | 0,786 ± 0,034 |
| Pedaços trocados de lugar | faixas de um terço da largura | 94,24% ± 1,47% | −1,03 ± 1,66 p.p. | 0,622 ± 0,020 |
| Desenho torto | até 10% do lado | 91,87% ± 2,96% | −3,40 ± 2,24 p.p. | 0,680 ± 0,023 |
| Espelhado | inteiro | 93,97% ± 2,52% | +0,06 ± 0,92 p.p. | 0,506 ± 0,010 |
| Esticado na largura | × 2 | 95,52% ± 1,15% | +0,25 ± 0,56 p.p. | 0,500 ± 0,003 |
| Desfocado (controle) | raio de 3 px | 94,72% ± 1,77% | −0,55 ± 1,01 p.p. | 0,545 ± 0,012 |
| Logo de outra marca | – | 5,90% ± 3,40% | – | – |

Fonte: [`copias.csv`](dados/copias.csv), com todas as intensidades. A diferença compara sempre os mesmos pares: os de logos coloridos, na cor, e os de marcas sem simetria, no espelhamento. Na última linha, só há pares de logos recortados, como nas demais.

Trocar todas as cores afasta o logo do próprio original em 0,355 ± 0,074, e a rede aceita distâncias de até cerca de 1. Diminuir o limiar não resolve: a AUC-ROC não depende dele, e a maior é de 0,786 ± 0,034. Com o limiar menor da aplicação, ainda são aceitas 53,37% ± 16,49% das cópias com as cores trocadas e 41,12% ± 11,93% das que perderam 40% da área, contra 88,04% ± 3,27% dos originais, só com a imagem inteira. O logo esticado não é percebido porque a entrada quadrada desfaz a mudança.

![Figura 11: receitas de treinamento](figuras/fig-11-receitas.png)

**Figura 11.** (a) Separação entre original e cópia e (b) reconhecimento da marca em cada receita. O treino com cópias separa bem as três alterações que viu. Nas demais, fica igual à receita com borda, e o Recall@1 cai.

**Tabela 8.** Receitas na validação. Alterações vistas: cor, pedaço apagado e desenho torto; não vistas: pedaços trocados, espelhamento e alongamento. Em negrito, o melhor valor de cada coluna.

| Receita | AUC-ROC original × cópia, vistas | AUC-ROC original × cópia, não vistas | Recall@1 |
|---|---|---|---|
| Rede em uso | 0,720 ± 0,025 | 0,543 ± 0,009 | 93,56% ± 2,64% |
| Sem aumento de dados | 0,692 ± 0,027 | 0,550 ± 0,009 | 94,18% ± 1,22% |
| Com borda | 0,716 ± 0,027 | 0,585 ± 0,021 | **94,35% ± 1,44%** |
| Com borda e cópias | **0,943 ± 0,030** | **0,589 ± 0,016** | 89,58% ± 3,31% |

**Tabela 9.** Critério de adoção do treino com cópias. Diferença entre ele e a rede em uso.

| Critério | Diferença | Mínimo | Cumprido |
|---|---|---|---|
| AUC-ROC original × cópia, alterações não vistas | +0,047 ± 0,017 | 0 | sim |
| Recall@1 | −3,98 ± 2,49 p.p. | −2 p.p. | não |
| Logo desfocado: aceitação menos a do original | −1,41 ± 1,26 p.p. | −5 p.p. | sim |

O treino com cópias não cumpriu o critério e **não foi adotado**. O pequeno ganho nas alterações não vistas já aparece só com a borda, que preserva a proporção e torna visível o logo esticado; as cópias quase nada acrescentam a ele. Após o ajuste para várias comparações, esse ganho não é significativo (Tabela 12). Além disso, ao afastar as cópias, o treino afastou também fotografias verdadeiras: a distância média entre duas fotografias do mesmo logo passou de 0,169 ± 0,071 para 0,243 ± 0,046.

### 5.7 Efeito do preparo e da separação dos dados

**Tabela 10.** Recall@1 por receita. Em negrito, o melhor valor de cada coluna.

| Receita | Treino | Teste | Validação |
|---|---|---|---|
| *Só a cor, sem rede* | 32,20% ± 3,14% | 36,96% ± 8,11% | 33,43% ± 7,31% |
| Rede em uso | 99,74% ± 0,34% | 93,68% ± 2,70% | 93,56% ± 2,64% |
| Sem aumento de dados | **100,00% ± 0,00%** | **95,50% ± 1,70%** | 94,18% ± 1,22% |
| Com borda | 99,98% ± 0,05% | 95,28% ± 2,06% | **94,35% ± 1,44%** |
| Com borda e cópias | 99,75% ± 0,36% | 91,89% ± 1,62% | 89,58% ± 3,31% |

**Tabela 11.** MCC dos pares por receita. Em negrito, o melhor valor de cada coluna.

| Receita | Treino | Teste | Validação |
|---|---|---|---|
| *Só a cor, sem rede* | 0,017 ± 0,029 | 0,057 ± 0,052 | 0,028 ± 0,033 |
| Rede em uso | 0,946 ± 0,025 | 0,871 ± 0,033 | 0,831 ± 0,035 |
| Sem aumento de dados | 0,983 ± 0,016 | **0,908 ± 0,036** | 0,854 ± 0,023 |
| Com borda | **0,988 ± 0,005** | 0,896 ± 0,027 | **0,859 ± 0,028** |
| Com borda e cópias | 0,933 ± 0,042 | 0,840 ± 0,026 | 0,788 ± 0,025 |

**Tabela 12.** Rede em uso menos cada receita, na validação, com o valor-*p* do teste corrigido e ajuste de Holm.

| Medida | Receita comparada | Diferença | *p* |
|---|---|---|---|
| Pares: AUC-ROC | Sem aumento de dados | +0,007 ± 0,018 | 1,000 |
| Pares: AUC-ROC | Com borda | −0,001 ± 0,008 | 1,000 |
| Pares: AUC-ROC | Com borda e cópias | +0,014 ± 0,009 | 0,961 |
| Pares: MCC | Sem aumento de dados | −0,023 ± 0,040 | 1,000 |
| Pares: MCC | Com borda | −0,028 ± 0,021 | 1,000 |
| Pares: MCC | Com borda e cópias | +0,042 ± 0,028 | 0,961 |
| Busca: Recall@1 | Sem aumento de dados | −0,62 ± 2,76 p.p. | 1,000 |
| Busca: Recall@1 | Com borda | −0,78 ± 1,75 p.p. | 1,000 |
| Busca: Recall@1 | Com borda e cópias | +3,98 ± 2,49 p.p. | 0,961 |
| Cópias: AUC-ROC, alterações vistas | Sem aumento de dados | +0,028 ± 0,012 | 0,409 |
| Cópias: AUC-ROC, alterações vistas | Com borda | +0,004 ± 0,017 | 1,000 |
| Cópias: AUC-ROC, alterações vistas | Com borda e cópias | −0,223 ± 0,013 | < 0,001 |
| Cópias: AUC-ROC, alterações não vistas | Sem aumento de dados | −0,007 ± 0,006 | 1,000 |
| Cópias: AUC-ROC, alterações não vistas | Com borda | −0,043 ± 0,018 | 0,402 |
| Cópias: AUC-ROC, alterações não vistas | Com borda e cópias | −0,047 ± 0,017 | 0,272 |

As receitas sem aumento de dados e com borda têm médias um pouco maiores que a rede em uso no Recall@1 e no MCC, no teste e na validação. Na validação, porém, as diferenças são menores que a variação entre os treinamentos e não são significativas. Com estes dados, não se demonstra que o aumento de dados ajude no reconhecimento. A rede em uso foi mantida porque o critério de troca não previa essas duas receitas, e escolhê-las depois de ver a validação tiraria dela a função de conjunto independente. A receita com borda é a candidata natural para um próximo estudo.

<a id="sec-divisao"></a>

**Tabela 13.** Efeito da separação dos dados, na validação. Por imagem: cada recorte é sorteado sozinho, com pares que podem vir da mesma fotografia. Por fotografia: a separação deste estudo.

| Métrica | Por imagem | Por fotografia | Diferença |
|---|---|---|---|
| Pares: AUC-ROC | 0,970 ± 0,012 | 0,957 ± 0,012 | −0,013 ± 0,004 |
| Pares: MCC | 0,897 ± 0,022 | 0,831 ± 0,035 | −0,066 ± 0,031 |
| Pares: acurácia | 94,68% ± 1,14% | 91,46% ± 1,70% | −3,22 ± 1,51 p.p. |
| Busca: Recall@1 | 95,36% ± 1,24% | 93,56% ± 2,64% | −1,80 ± 2,46 p.p. |

Na separação por imagem, 525 das 1.465 imagens eram validadas por uma rede que tinha visto a mesma fotografia. Com os mesmos tipos de pares nas duas separações, isso valia +2,54 ± 1,24 p.p. de acurácia. O valor maior não indica um modelo melhor: ele mede cenas já conhecidas.

### 5.8 Base externa

Nas fotografias de produtos, a rede aceita 35,01% ± 25,48% das 637 genuínas e 30,70% ± 21,24% das 484 falsas, com AUC-ROC de 0,533 ± 0,035, próxima do sorteio. O problema aparece antes da falsificação: na maior parte dessas imagens, em que o produto ocupa a cena toda, a rede não reconhece sequer a marca.

## 6. Discussão

**Q1. A rede reconhece a marca em fotografias novas?** Sim, em imagens semelhantes às do conjunto. O Recall@1 de 93,56% ± 2,64% na validação fica próximo do obtido no teste, 93,68% ± 2,70%, o que indica que as escolhas feitas no teste não inflaram o resultado. A queda em relação ao treino mostra sobreajuste, esperado com cerca de 950 imagens. Fora desse tipo de imagem, o resultado não se mantém, como mostra a base externa.

**Q2. As janelas ajudam?** Sim, nas fotografias inteiras, que são o caso mais difícil, e quase sem prejuízo para os recortes. O custo é o número de passagens pela rede. A decisão de aceitação depende do uso: recusar marcas desconhecidas e aceitar todos os logos corretos são objetivos que competem, e o limiar define o equilíbrio.

**Q3. A rede percebe a adulteração?** Não de forma confiável. O treinamento ensina que duas fotografias diferentes do mesmo logo são iguais, e a cópia entra nessa tolerância. O aumento de dados não é a causa principal: sem ele, a separação não melhora (0,692 ± 0,027 nas alterações vistas, contra 0,720 ± 0,025). O treino com cópias mostra que a rede é capaz de aprender defeitos específicos, mas não a noção geral de cópia, e que as duas tarefas competem quando dividem os mesmos vetores.

## 7. Limitações

- **Cópias geradas por programa.** Uma falsificação real pode ter defeitos mais sutis, e o resultado não informa como a rede reagiria a ela.
- **Poucas marcas e poucas imagens.** São 27 marcas e, em cada treinamento, cerca de 290 imagens de validação. O desvio entre os treinamentos inclui a troca dessas imagens.
- **Marcas conhecidas.** As marcas da validação são as mesmas do treino. O estudo não mede o reconhecimento de uma marca acrescentada depois ao banco.
- **Referência simples.** A comparação é feita com a cor da imagem. Não foi medido o desempenho da EfficientNetV2-S só com os pesos do ImageNet, que mostraria quanto o ajuste fino acrescenta.
- **Hiperparâmetros fixos.** Margem, taxas e tamanho da entrada não foram otimizados.

## 8. Conclusão

A rede siamesa reconhece a marca em fotografias que não participaram do treinamento, com AUC-ROC de 0,957 ± 0,012 nos pares e Recall@1 de 93,56% ± 2,64% na busca. As janelas elevam o acerto nas fotografias inteiras. Ela não detecta falsificação: aceita a maioria das cópias alteradas, e treiná-la com cópias melhora só o que foi mostrado, com perda no reconhecimento.

O caminho indicado pelos resultados é separar as tarefas, com uma rede para reconhecer a marca e outra para comparar a cópia com o original, avaliada em alterações que não participaram do seu treino.

## Disponibilidade dos dados e do código

As medidas estão em [`dados/`](dados/), e as figuras são geradas por [`figuras.py`](figuras.py). O FlickrLogos-27 é público [[1]](#ref-1); as suas fotografias não são redistribuídas aqui. O *notebook* com a análise completa e o código de treinamento estão em repositório privado.

## Referências

1. <a id="ref-1"></a>Kalantidis, Y., Pueyo, L. G., Trevisiol, M., van Zwol, R., Avrithis, Y. (2011). *Scalable triangulation-based logo recognition*. ICMR. [doi:10.1145/1991996.1992016](https://doi.org/10.1145/1991996.1992016)
2. <a id="ref-2"></a>Koch, G., Zemel, R., Salakhutdinov, R. (2015). *Siamese Neural Networks for One-shot Image Recognition*. ICML Deep Learning Workshop. [cs.cmu.edu](https://www.cs.cmu.edu/~rsalakhu/papers/oneshot1.pdf)
3. <a id="ref-3"></a>Kaufman, S., Rosset, S., Perlich, C., Stitelman, O. (2012). *Leakage in data mining: formulation, detection, and avoidance*. ACM TKDD, 6(4). [doi:10.1145/2382577.2382579](https://doi.org/10.1145/2382577.2382579)
4. <a id="ref-4"></a>Tan, M., Le, Q. V. (2021). *EfficientNetV2: Smaller Models and Faster Training*. ICML. [arXiv:2104.00298](https://arxiv.org/abs/2104.00298)
5. <a id="ref-5"></a>Wightman, R. *PyTorch Image Models (timm)*: pesos `tf_efficientnetv2_s.in21k_ft_in1k`. [huggingface.co](https://huggingface.co/timm/tf_efficientnetv2_s.in21k_ft_in1k)
6. <a id="ref-6"></a>Hadsell, R., Chopra, S., LeCun, Y. (2006). *Dimensionality Reduction by Learning an Invariant Mapping*. CVPR, 1735–1742. [doi:10.1109/CVPR.2006.100](https://doi.org/10.1109/CVPR.2006.100)
7. <a id="ref-7"></a>Kumar, A., Raghunathan, A., Jones, R., Ma, T., Liang, P. (2022). *Fine-Tuning can Distort Pretrained Features and Underperform Out-of-Distribution*. ICLR. [arXiv:2202.10054](https://arxiv.org/abs/2202.10054)
8. <a id="ref-8"></a>Prechelt, L. (1998). *Early Stopping — But When?* Lecture Notes in Computer Science, 55–69. [doi:10.1007/3-540-49430-8_3](https://doi.org/10.1007/3-540-49430-8_3)
9. <a id="ref-9"></a>Loshchilov, I., Hutter, F. (2019). *Decoupled Weight Decay Regularization*. ICLR. [arXiv:1711.05101](https://arxiv.org/abs/1711.05101)
10. <a id="ref-10"></a>Loshchilov, I., Hutter, F. (2017). *SGDR: Stochastic Gradient Descent with Warm Restarts*. ICLR. [arXiv:1608.03983](https://arxiv.org/abs/1608.03983)
11. <a id="ref-11"></a>Shorten, C., Khoshgoftaar, T. M. (2019). *A survey on Image Data Augmentation for Deep Learning*. Journal of Big Data, 6. [doi:10.1186/s40537-019-0197-0](https://doi.org/10.1186/s40537-019-0197-0)
12. <a id="ref-12"></a>Swain, M. J., Ballard, D. H. (1991). *Color indexing*. International Journal of Computer Vision, 7, 11–32. [doi:10.1007/BF00130487](https://doi.org/10.1007/BF00130487)
13. <a id="ref-13"></a>Fawcett, T. (2006). *An introduction to ROC analysis*. Pattern Recognition Letters, 27, 861–874. [doi:10.1016/j.patrec.2005.10.010](https://doi.org/10.1016/j.patrec.2005.10.010)
14. <a id="ref-14"></a>Chicco, D., Jurman, G. (2020). *The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation*. BMC Genomics, 21. [doi:10.1186/s12864-019-6413-7](https://doi.org/10.1186/s12864-019-6413-7)
15. <a id="ref-15"></a>Musgrave, K., Belongie, S., Lim, S.-N. (2020). *A Metric Learning Reality Check*. ECCV. [arXiv:2003.08505](https://arxiv.org/abs/2003.08505)
16. <a id="ref-16"></a>Johnson, J., Douze, M., Jégou, H. (2021). *Billion-Scale Similarity Search with GPUs*. IEEE Transactions on Big Data, 7, 535–547. [doi:10.1109/TBDATA.2019.2921572](https://doi.org/10.1109/TBDATA.2019.2921572)
17. <a id="ref-17"></a>Nadeau, C., Bengio, Y. (2003). *Inference for the Generalization Error*. Machine Learning, 52, 239–281. [doi:10.1023/A:1024068626366](https://doi.org/10.1023/A:1024068626366)
18. <a id="ref-18"></a>Holm, S. (1979). *A Simple Sequentially Rejective Multiple Test Procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org/stable/4615733](https://www.jstor.org/stable/4615733)
19. <a id="ref-19"></a>Golla, P. *Fake Brand Data*. Kaggle, CC BY-NC 4.0. [kaggle.com](https://www.kaggle.com/datasets/prashanthgolla/fake-brand-data)
20. <a id="ref-20"></a>Chuks, P. *Fake/Real Logo Detection Dataset*. Kaggle, CC0. [kaggle.com](https://www.kaggle.com/datasets/prosperchuks/fakereal-logo-detection-dataset)
21. <a id="ref-21"></a>van der Maaten, L., Hinton, G. (2008). *Visualizing Data using t-SNE*. Journal of Machine Learning Research, 9, 2579–2605. [jmlr.org](https://jmlr.org/papers/v9/vandermaaten08a.html)

---

> O código-fonte está em repositório privado. Para uma demonstração, entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandomarciano/).
