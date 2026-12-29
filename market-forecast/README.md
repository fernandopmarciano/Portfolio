# Previsão da direção diária do Ibovespa com *gradient boosting*: um resultado negativo com preços negociáveis

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-0072B2)](https://xgboost.readthedocs.io/)
[![LightGBM](https://img.shields.io/badge/LightGBM-E69F00)](https://lightgbm.readthedocs.io/)
[![CatBoost](https://img.shields.io/badge/CatBoost-009E73)](https://catboost.ai/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · dezembro de 2026

## Resumo

**Contexto.** Uma versão anterior deste estudo informava 59,5% de acerto na direção diária do Ibovespa. **Objetivo.** Verificar se esse resultado se mantém com preços pelos quais se pode comprar e vender. **Método.** Três modelos de *gradient boosting* foram treinados de novo a cada dia, com 13 a 19 atributos, para quatro operações com o BOVA11, fundo negociado em bolsa que acompanha o índice. Cada combinação foi treinada cinco vezes. O critério de sinal foi escrito antes, o teste cobre 2017 a 2024, e a validação, 2025 e 2026. **Resultados.** O acerto antigo vinha da abertura do índice, que praticamente repete o fechamento anterior em 87,4% dos dias. No pregão do BOVA11, o melhor modelo acerta 90,75% ± 0,08% no treino, 50,09% ± 0,71% no teste e 49,13% ± 0,83% na validação. A aposta fixa acerta 51,23% e 52,33%. Nenhuma das 12 combinações cumpre o critério. **Conclusão.** Com estes atributos e modelos, não há evidência de que a direção diária possa ser prevista, e nenhum modelo é recomendado para uso.

**Palavras-chave:** previsão financeira; *gradient boosting*; *walk-forward*; vazamento de informação; resultado negativo.

## 1. Introdução

Prever se um índice de ações vai subir ou cair é um problema antigo. A hipótese de mercado eficiente diz que os preços já refletem a informação disponível, e que o passado dos preços não basta para ganhar dinheiro [[1]](#ref-1). Há resultados na direção contrária: regras técnicas simples tiveram poder de previsão no índice Dow Jones entre 1897 e 1986 [[2]](#ref-2), e modelos de árvores tiveram retorno com ações do S&P 500, em queda nos anos mais recentes [[3]](#ref-3).

Uma versão anterior deste estudo informava 59,5% de acerto para o Ibovespa, com índice de Sharpe de 1,82. Um valor tão alto pede uma explicação, e ela foi procurada antes de qualquer melhoria no modelo. São investigadas quatro questões:

1. **Q1.** De onde vinha o acerto de 59,5%?
2. **Q2.** Os atributos têm relação estável com o retorno do dia seguinte?
3. **Q3.** Com preços negociáveis, algum modelo acerta mais que uma aposta fixa?
4. **Q4.** As previsões dão retorno depois do custo?

## 2. Fundamentação teórica

A teoria está em capítulo à parte: **[2. Fundamentação teórica](capitulos/2-fundamentacao.md)**. Ele trata da eficiência de mercado, dos atributos técnicos, do *gradient boosting*, da validação *walk-forward*, do vazamento de informação e do índice de Sharpe.

<a id="sec-3"></a>

## 3. Dados

### 3.1 Séries

**Tabela 1.** Séries diárias, de janeiro de 2016 a dezembro de 2026.

| Série | Uso | Fonte |
|---|---|---|
| BOVA11 | Preços de compra e de venda, e atributos | [Yahoo Finance](https://finance.yahoo.com/quote/BOVA11.SA/history/) |
| ^BVSP, o Ibovespa | Só para examinar o resultado anterior | [Yahoo Finance](https://finance.yahoo.com/quote/%5EBVSP/history/) |
| VIX, dólar (DXY) e S&P 500 | Atributos de mercado externo | Yahoo Finance: [VIX](https://finance.yahoo.com/quote/%5EVIX/history/), [DXY](https://finance.yahoo.com/quote/DX-Y.NYB/history/), [S&P 500](https://finance.yahoo.com/quote/%5EGSPC/history/) |

O Ibovespa é um número calculado a partir de uma carteira de ações [[4]](#ref-4), e não se compra. O BOVA11 é um fundo que acompanha esse índice e é negociado como uma ação [[5]](#ref-5). Por isso, ele é a base de todo o experimento.

### 3.2 Operações

Cada operação define a hora da compra e a da venda. A resposta a prever é se o preço de venda será maior que o de compra.

**Tabela 2.** Operações e quantidade de dias.

| Operação | Compra | Venda | Atributos | Dias de teste (altas) | Dias de validação (altas) |
|---|---|---|---|---|---|
| Pregão, a principal | Abertura | Fechamento | 14 | 1.911 (932) | 493 (258) |
| Pregão, com mercado externo | Abertura | Fechamento | 19 | 1.911 (932) | 493 (258) |
| Noite | Fechamento | Abertura seguinte | 13 | 1.911 (1.081) | 493 (245) |
| Dia inteiro | Fechamento | Fechamento seguinte | 13 | 1.911 (996) | 493 (256) |

Fonte: [`apostas.csv`](dados/apostas.csv).

### 3.3 Atributos de entrada

Os 14 atributos técnicos resumem o passado recente do próprio fundo: retorno, amplitude e volume da véspera, RSI, MACD, bandas de Bollinger, volatilidade, distância às médias móveis, retorno acumulado e o salto entre o fechamento e a abertura. Os cinco de mercado externo são o VIX e a sua variação, a variação do dólar e os retornos do S&P 500.

Todos usam só o que se conhece na hora da compra. O salto da abertura fica de fora nas operações que compram no fechamento, porque ainda não aconteceu.

Antes de treinar, vale perguntar se cada atributo se relaciona com o que se quer prever. A Figura 1 mostra essa relação em cada ano do teste.

![Relação de cada atributo com o retorno](figuras/fig-1-atributos.png)

**Figura 1.** Correlação de Spearman entre cada atributo e o retorno do pregão. Em todos os atributos, há anos com relação positiva e anos com relação negativa. Fonte: [`atributos.csv`](dados/atributos.csv).

A maior média, em módulo, é de 0,034, e nenhum atributo mantém o mesmo sinal nos oito anos. O que o modelo aprende em um ano tende a não valer no seguinte.

Há também repetição entre atributos: a distância à média de 50 dias e o MACD têm correlação de 0,95, e 3 pares passam de 0,9. Eles foram mantidos, porque árvores escolhem um atributo por divisão e lidam bem com variáveis repetidas ou pouco informativas [[6]](#ref-6). Pelo mesmo motivo, os valores não foram padronizados: uma árvore só usa a ordem deles.

## 4. Método

### 4.1 Verificação do resultado anterior

As previsões publicadas antes foram guardadas. Elas foram aplicadas aos dois preços, o do índice e o do BOVA11, nos mesmos dias. Foram comparadas com uma regra sem modelo: prever alta sempre que a abertura ficar acima do fechamento anterior. Se a regra também acerta muito, a informação está no preço de abertura, e não no modelo.

### 4.2 Modelos

São comparados o XGBoost [[7]](#ref-7), o LightGBM [[8]](#ref-8) e o CatBoost [[9]](#ref-9). Em tabelas de tamanho médio, modelos de árvores superam redes neurais com menos ajuste [[6]](#ref-6), e aqui há no máximo 2.700 dias.

Todos usam 200 árvores, profundidade 4 e taxa de aprendizado 0,05. Os valores são fixos. A versão anterior buscava os melhores valores na série inteira, inclusive no período de teste, o que é uma forma de vazamento de informação [[10]](#ref-10).

### 4.3 Treino, teste e validação

Em séries temporais, sortear os dias entre treino e teste permitiria aprender com o futuro. A avaliação segue a ordem do tempo, com origem móvel [[11]](#ref-11). Para decidir um dia, o modelo treina do zero com todos os dias anteriores, já com o resultado da véspera, e no dia seguinte o treino é refeito (Figura 2).

![Treino refeito a cada dia](figuras/fig-2-janela.png)

**Figura 2.** Janela de treino em quatro decisões. A janela cresce, e o dia previsto nunca está nela.

- **Treino:** acerto nos próprios dias em que o modelo treinou, na média dos treinos de 2017 a 2024.
- **Teste:** 2017 a 2024. É o período em que o critério de sinal é avaliado.
- **Validação:** janeiro de 2025 a dezembro de 2026. Nenhuma escolha usou esses dias. Ela só pode confirmar um sinal achado no teste.

O estudo não tem *folds*. O erro vem de repetir cada combinação cinco vezes, com sementes diferentes. O valor após ± é o desvio-padrão entre os cinco treinos. O CatBoost e os demais sorteiam parte dos dados ou da estrutura das árvores, e o desvio mede quanto o resultado depende desse sorteio.

### 4.4 Métricas

- **Acerto:** dias com a direção certa, sobre todos os dias.
- **Aposta fixa:** o acerto de quem escolhe sempre a direção mais comum do período. É a comparação mais exigente entre as duas constantes, porque essa direção só é conhecida no fim.
- **Índice de Sharpe:** retorno médio dividido pelo desvio-padrão, anualizado [[12]](#ref-12). O modelo compra quando prevê alta, e nos outros dias o retorno é zero. A taxa livre de risco não foi descontada.
- **Custo:** 0,10% por operação, uma suposição do estudo.

O acerto diz se o modelo prevê, e o Sharpe, se a previsão vale dinheiro. Um modelo pode acertar pouco e ganhar nos dias de maior variação, por isso os dois são necessários.

### 4.5 Critério de sinal

A regra foi escrita antes de rodar o experimento. Há sinal se as três condições valem ao mesmo tempo, no teste:

1. acerto acima da aposta fixa nos cinco treinos;
2. acerto médio acima da aposta fixa em pelo menos 6 dos 8 anos;
3. Sharpe depois do custo positivo nos cinco treinos.

O estudo tem 12 combinações. Quanto mais tentativas, maior a chance de uma parecer boa por sorte [[13]](#ref-13), e é isso que as três condições tentam evitar.

O modelo escolhido é o de maior acerto médio no teste, na operação principal. Sem sinal, nenhum é recomendado para uso.

## 5. Resultados

### 5.1 De onde vinha o acerto anterior (Q1)

![Salto entre o fechamento e a abertura](figuras/fig-3-abertura.png)

**Figura 3.** Diferença entre a abertura e o fechamento anterior, em 1.927 dias. No índice, quase todos os dias estão em zero; no BOVA11, a diferença se espalha. As barras das pontas somam os valores além de 3%. Fonte: [`abertura.csv`](dados/abertura.csv).

A abertura do índice, na série usada, é menos de 0,02% diferente do fechamento anterior em 87,4% dos dias. No BOVA11, isso ocorre em 5,9%. O índice começa o dia com o preço da véspera e só depois incorpora os primeiros negócios. Comprar por aquele valor não era possível, e a pequena diferença que sobrava já trazia parte do movimento do dia.

**Tabela 3.** As mesmas previsões com os dois preços.

| Estratégia | Acerto no índice | Sharpe no índice | Acerto no BOVA11 | Sharpe no BOVA11 |
|---|---|---|---|---|
| CatBoost da versão anterior | 59,52% | 1,82 | 49,77% | −1,46 |
| Regra “abriu acima do fechamento” | 61,13% | 3,02 | 50,44% | −1,52 |
| *Aposta fixa* | 51,95% | | 51,27% | |

Fonte: [`diagnostico.json`](dados/diagnostico.json). São previsões guardadas, medidas uma vez, e por isso não têm desvio entre treinos.

No índice, a regra sem modelo acerta mais que o modelo publicado. No BOVA11, os dois ficam abaixo da aposta fixa, e o Sharpe passa a negativo.

### 5.2 Acerto com preços negociáveis (Q3)

**Tabela 4.** Acerto no treino, no teste e na validação. Em negrito, o maior valor de cada operação.

| Operação | Modelo | Treino | Teste | Validação |
|---|---|---|---|---|
| Pregão | XGBoost | 90,34% ± 0,11% | 49,53% ± 0,64% | 50,34% ± 0,60% |
| Pregão | LightGBM | **90,75% ± 0,08%** | 50,09% ± 0,71% | 49,13% ± 0,83% |
| Pregão | CatBoost | 84,94% ± 0,09% | 49,92% ± 0,64% | 50,30% ± 1,67% |
| Pregão | *Aposta fixa* |  | **51,23%** | **52,33%** |
| Pregão, com mercado externo | XGBoost | 92,99% ± 0,13% | 49,99% ± 0,15% | 50,10% ± 1,60% |
| Pregão, com mercado externo | LightGBM | **93,35% ± 0,10%** | 50,03% ± 0,70% | 49,33% ± 1,75% |
| Pregão, com mercado externo | CatBoost | 87,22% ± 0,11% | 49,70% ± 0,70% | 52,29% ± 1,63% |
| Pregão, com mercado externo | *Aposta fixa* |  | **51,23%** | **52,33%** |
| Noite | XGBoost | 88,04% ± 0,10% | 53,95% ± 0,58% | 50,55% ± 1,12% |
| Noite | LightGBM | **88,38% ± 0,06%** | 54,40% ± 0,41% | **50,83% ± 1,76%** |
| Noite | CatBoost | 81,08% ± 0,10% | 54,92% ± 0,58% | 48,92% ± 1,69% |
| Noite | *Aposta fixa* |  | **56,57%** | 50,30% |
| Dia inteiro | XGBoost | 88,94% ± 0,07% | 51,54% ± 0,59% | 52,90% ± 1,94% |
| Dia inteiro | LightGBM | **89,47% ± 0,07%** | 51,73% ± 0,35% | **54,16% ± 1,15%** |
| Dia inteiro | CatBoost | 82,97% ± 0,06% | 51,73% ± 0,36% | 51,85% ± 1,91% |
| Dia inteiro | *Aposta fixa* |  | **52,12%** | 51,93% |

Fonte: [`treinos.csv`](dados/treinos.csv).

![Acerto no treino, no teste e na validação](figuras/fig-4-acerto.png)

**Figura 4.** Acerto por operação. Os modelos acertam mais de 80% dos dias em que treinaram e voltam a cerca de metade nos dias novos.

No teste, a aposta fixa vence os três modelos nas quatro operações. A distância entre treino e teste, de mais de 26 pontos em todos os casos, mostra que os modelos memorizam o passado sem achar uma regra que continue valendo.

Na validação, alguns modelos passam da aposta fixa. O maior ganho é do LightGBM no dia inteiro, com 2,23 ± 1,15 pontos. Em 493 dias, porém, o acerto de quem joga uma moeda já varia cerca de 2,3 pontos por acaso. O mesmo modelo ficou abaixo da aposta fixa no teste, e a regra não aceita um sinal que só aparece na validação.

**Tabela 5.** Matriz de confusão do LightGBM, o modelo de maior acerto no teste do pregão. “Alta” é o caso positivo; os percentuais são sobre todos os dias do período.

| Teste | Previu alta | Previu baixa |
|---|---|---|
| **Subiu** | VP = 449,6 ± 12,4 (23,53% ± 0,65%) | FN = 482,4 ± 12,4 (25,24% ± 0,65%) |
| **Caiu ou ficou igual** | FP = 471,4 ± 5,9 (24,67% ± 0,31%) | VN = 507,6 ± 5,9 (26,56% ± 0,31%) |

| Validação | Previu alta | Previu baixa |
|---|---|---|
| **Subiu** | VP = 127,6 ± 2,1 (25,88% ± 0,42%) | FN = 130,4 ± 2,1 (26,45% ± 0,42%) |
| **Caiu ou ficou igual** | FP = 120,4 ± 4,3 (24,42% ± 0,87%) | VN = 114,6 ± 4,3 (23,25% ± 0,87%) |

As quatro células têm tamanho parecido. É o que se espera quando a previsão não depende do que vai acontecer.

![Diferença para a aposta fixa, ano a ano](figuras/fig-5-anos.png)

**Figura 5.** Acerto acima ou abaixo da aposta fixa em cada ano, no pregão. A linha é a média dos cinco treinos, e a faixa, o desvio-padrão. Um ano bom, como 2020, é seguido de um ano ruim. Fonte: [`anos.csv`](dados/anos.csv).

### 5.3 Retorno (Q4)

**Tabela 6.** Índice de Sharpe. Em negrito, o maior valor de cada operação.

| Operação | Estratégia | Teste, sem custo | Teste, com custo | Validação, com custo |
|---|---|---|---|---|
| Pregão | XGBoost | −0,88 ± 0,12 | −1,89 ± 0,11 | 0,41 ± 0,13 |
| Pregão | LightGBM | −0,72 ± 0,15 | −1,72 ± 0,15 | 0,32 ± 0,05 |
| Pregão | CatBoost | **−0,52 ± 0,23** | **−1,53 ± 0,22** | **0,55 ± 0,12** |
| Pregão | *Comprar todos os dias* | −0,63 | −2,04 | −0,05 |
| Pregão, com mercado externo | XGBoost | −0,59 ± 0,09 | −1,64 ± 0,10 | 0,52 ± 0,25 |
| Pregão, com mercado externo | LightGBM | −0,58 ± 0,15 | −1,61 ± 0,14 | 0,50 ± 0,15 |
| Pregão, com mercado externo | CatBoost | **−0,48 ± 0,20** | **−1,52 ± 0,20** | **0,73 ± 0,27** |
| Pregão, com mercado externo | *Comprar todos os dias* | −0,63 | −2,04 | −0,05 |
| Noite | XGBoost | 1,13 ± 0,14 | −0,19 ± 0,09 | −0,86 ± 0,07 |
| Noite | LightGBM | 1,15 ± 0,13 | −0,16 ± 0,09 | **−0,85 ± 0,15** |
| Noite | CatBoost | **1,52 ± 0,10** | **−0,03 ± 0,06** | −1,06 ± 0,19 |
| Noite | *Comprar todos os dias* | 1,33 | −0,19 | −1,04 |
| Dia inteiro | XGBoost | 0,32 ± 0,13 | −0,52 ± 0,12 | 0,05 ± 0,24 |
| Dia inteiro | LightGBM | 0,39 ± 0,09 | −0,46 ± 0,09 | **0,11 ± 0,29** |
| Dia inteiro | CatBoost | **0,58 ± 0,08** | **−0,35 ± 0,06** | −0,36 ± 0,43 |
| Dia inteiro | *Comprar todos os dias* | 0,44 | −0,60 | −0,26 |

Fonte: [`treinos.csv`](dados/treinos.csv) e [`apostas.csv`](dados/apostas.csv).

![Índice de Sharpe no teste](figuras/fig-6-sharpe.png)

**Figura 6.** Índice de Sharpe no teste. O traço preto é comprar todos os dias, sem modelo.

À noite, os modelos têm Sharpe alto sem custo, de até 1,52 ± 0,10. Quase tudo vem da própria operação: comprar todas as noites, sem prever nada, dá 1,33. Esse retorno maior fora do pregão já foi descrito no mercado americano [[14]](#ref-14). Uma compra e uma venda por dia a 0,10% bastam para eliminá-lo, e na validação ele não se repetiu.

Depois do custo, os modelos perdem menos que comprar todos os dias porque operam menos. No pregão, o LightGBM comprou em 48,2% dos dias.

Na validação, o pregão tem Sharpe positivo nos três modelos, com acerto igual ou menor que o da aposta fixa. Foi um período de alta no pregão, em que o retorno médio foi de 0,096% por dia, contra −0,045% no teste. Sem um sinal no teste, esse resultado não conta como confirmação.

### 5.4 Critério de sinal

**Tabela 7.** O melhor resultado entre as 12 combinações em cada condição.

| Condição | Exigido | Melhor combinação |
|---|---|---|
| Treinos acima da aposta fixa | 5 de 5 | 1 de 5 |
| Anos acima da aposta fixa | 6 de 8 | 4 de 8 |
| Treinos com Sharpe positivo depois do custo | 5 de 5 | 1 de 5 |

Nenhuma combinação cumpre sequer uma das três condições.

## 6. Discussão

**Q1.** O acerto anterior vinha de um preço que não se negocia. A regra sem modelo foi o teste decisivo: se uma linha de código supera o modelo, o ganho está no dado. É um caso de vazamento de informação [[10]](#ref-10), difícil de ver no código, porque cada cálculo estava correto.

**Q2.** Nenhum atributo tem relação estável com o retorno. Isso já indicava o resultado dos modelos, e o estudo dos atributos poderia ter vindo antes deles.

**Q3.** Nenhum modelo supera a aposta fixa no teste. As diferenças entre os três são menores que a distância de todos para a aposta fixa, e trocar de algoritmo não muda a conclusão. Somar o mercado externo também não: o acerto no teste do pregão é praticamente o mesmo.

**Q4.** Não há retorno depois do custo no teste. O ganho aparente da noite pertence à operação, e não à previsão.

O resultado é compatível com a hipótese de mercado eficiente para informação de preços [[1]](#ref-1), mas não a prova. Ele diz que esta combinação de dados, atributos e modelos não encontra uma regra.

## 7. Limitações

- O desvio-padrão mede a variação entre treinos, e não a do mercado. Outro período pode dar outro resultado.
- A compra e a venda são feitas exatamente no preço de abertura ou de fechamento. Na prática, há diferença de execução.
- O custo de 0,10% é uma suposição, e o rendimento do dinheiro parado não foi incluído.
- Os parâmetros dos modelos são fixos. O estudo não exclui sinal com outros atributos, outro horizonte ou outra frequência.
- A origem da abertura repetida foi observada na série do Yahoo Finance. Outras fontes do índice não foram comparadas.
- O desenho mudou duas vezes antes do resultado final, para incluir a validação e para treinar todos os dias. Na segunda mudança, 12 resultados parciais do teste já eram conhecidos, todos negativos. O critério não mudou, e nenhum resultado de 2025 ou 2026 tinha sido visto.
- Uma versão anterior desta página informava 59,5% de acerto e Sharpe de até 2,45. Esses números não se sustentam, pelo motivo da seção 5.1.

## 8. Conclusão

Com preços negociáveis, nenhum dos três modelos prevê a direção diária do BOVA11 melhor que uma aposta fixa, em nenhuma das quatro operações. O acerto publicado antes era efeito da abertura do índice. O projeto não tem modelo em uso, e a próxima tentativa precisa de informação nova, e não de outro algoritmo sobre os mesmos preços.

## Disponibilidade

As medidas estão em [`dados/`](dados/), e as figuras são geradas por [`figuras.py`](figuras.py). O código dos modelos e o registro do experimento estão em repositório privado.

## Referências

1. <a id="ref-1"></a>Fama, E. F. (1970). *Efficient Capital Markets: A Review of Theory and Empirical Work*. The Journal of Finance, 25(2), 383-417. [doi:10.2307/2325486](https://doi.org/10.2307/2325486)
2. <a id="ref-2"></a>Brock, W., Lakonishok, J., LeBaron, B. (1992). *Simple Technical Trading Rules and the Stochastic Properties of Stock Returns*. The Journal of Finance, 47(5), 1731-1764. [doi:10.1111/j.1540-6261.1992.tb04681.x](https://doi.org/10.1111/j.1540-6261.1992.tb04681.x)
3. <a id="ref-3"></a>Krauss, C., Do, X. A., Huck, N. (2017). *Deep neural networks, gradient-boosted trees, random forests: Statistical arbitrage on the S&P 500*. European Journal of Operational Research, 259(2), 689-702. [doi:10.1016/j.ejor.2016.10.031](https://doi.org/10.1016/j.ejor.2016.10.031)
4. <a id="ref-4"></a>B3. *Ibovespa B3*. [b3.com.br](https://www.b3.com.br/pt_br/market-data-e-indices/indices/indices-amplos/ibovespa.htm)
5. <a id="ref-5"></a>BlackRock. *iShares Ibovespa Fundo de Índice (BOVA11)*. [blackrock.com](https://www.blackrock.com/br/products/251816/ishares-ibovespa-fundo-de-ndice-fund)
6. <a id="ref-6"></a>Grinsztajn, L., Oyallon, E., Varoquaux, G. (2022). *Why do tree-based models still outperform deep learning on tabular data?* [arXiv:2207.08815](https://arxiv.org/abs/2207.08815)
7. <a id="ref-7"></a>Chen, T., Guestrin, C. (2016). *XGBoost: A Scalable Tree Boosting System*. KDD, 785-794. [doi:10.1145/2939672.2939785](https://doi.org/10.1145/2939672.2939785)
8. <a id="ref-8"></a>Ke, G. et al. (2017). *LightGBM: A Highly Efficient Gradient Boosting Decision Tree*. NeurIPS 30. [papers.nips.cc](https://papers.nips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree)
9. <a id="ref-9"></a>Prokhorenkova, L. et al. (2018). *CatBoost: unbiased boosting with categorical features*. [arXiv:1706.09516](https://arxiv.org/abs/1706.09516)
10. <a id="ref-10"></a>Kaufman, S., Rosset, S., Perlich, C., Stitelman, O. (2012). *Leakage in data mining*. ACM Transactions on Knowledge Discovery from Data, 6(4), 1-21. [doi:10.1145/2382577.2382579](https://doi.org/10.1145/2382577.2382579)
11. <a id="ref-11"></a>Tashman, L. J. (2000). *Out-of-sample tests of forecasting accuracy: an analysis and review*. International Journal of Forecasting, 16(4), 437-450. [doi:10.1016/S0169-2070(00)00065-0](https://doi.org/10.1016/S0169-2070%2800%2900065-0)
12. <a id="ref-12"></a>Sharpe, W. F. (1994). *The Sharpe Ratio*. The Journal of Portfolio Management, 21(1), 49-58. [stanford.edu](https://web.stanford.edu/~wfsharpe/art/sr/sr.htm)
13. <a id="ref-13"></a>Bailey, D. H., López de Prado, M. (2014). *The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality*. The Journal of Portfolio Management, 40(5), 94-107. [doi:10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094)
14. <a id="ref-14"></a>Cooper, M. J., Cliff, M. T., Gulen, H. (2008). *Return Differences between Trading and Non-Trading Hours: Like Night and Day*. [doi:10.2139/ssrn.1004081](https://doi.org/10.2139/ssrn.1004081)

---

Todos os direitos reservados.
