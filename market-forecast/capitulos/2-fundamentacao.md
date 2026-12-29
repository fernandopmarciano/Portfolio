[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →

# 2. Fundamentação teórica

Este capítulo reúne os conceitos usados no artigo: a eficiência de mercado, os atributos técnicos, o *gradient boosting*, a validação *walk-forward*, o vazamento de informação e as medidas de retorno.

## 2.1 Eficiência de mercado

Um mercado é eficiente quando os preços refletem a informação disponível [[1]](../README.md#ref-1). Na forma fraca da hipótese, essa informação é o histórico de preços: se ele contivesse uma regra lucrativa e conhecida, quem a usasse mudaria os preços até a regra deixar de funcionar.

A hipótese não diz que os preços não variam, e sim que a variação seguinte não pode ser prevista com o que já se sabe. Há resultados contrários, como os de regras de médias móveis em dados do Dow Jones [[2]](../README.md#ref-2). Ela serve aqui como ponto de partida: quem afirma prever precisa mostrar.

## 2.2 Atributos técnicos

Os atributos resumem os preços recentes. Com C o preço de fechamento, o retorno de k dias é

```math
R_k(t) = \frac{C_t}{C_{t-k}} - 1
```

- **Distância à média móvel:** quanto o preço está acima ou abaixo da média dos últimos 7, 21 ou 50 dias.
- **RSI:** compara a média das altas, A, com a média das baixas, B, em 14 dias. Vai de 0 a 100.

```math
\mathrm{RSI} = 100 - \frac{100}{1 + A / B}
```

- **MACD:** diferença entre duas médias exponenciais, de 12 e de 26 dias. O histograma é a diferença entre o MACD e a sua própria média de 9 dias.
- **Bandas de Bollinger:** faixa de dois desvios-padrão em torno da média de 20 dias. O atributo é a largura da faixa.
- **Volatilidade:** desvio-padrão dos retornos em 30 dias.

Quase todos são transformações da mesma série, e por isso têm correlação alta entre si. Muitos atributos não significam muita informação.

A relação de cada um com o retorno foi medida pela correlação de Spearman, que compara a ordem dos valores, e não os valores. Ela não supõe relação em linha reta e é pouco afetada por dias extremos, comuns em finanças.

## 2.3 *Gradient boosting*

O modelo é uma soma de árvores de decisão pequenas. Cada árvore nova é ajustada para corrigir o erro das anteriores:

```math
F_m(x) = F_{m-1}(x) + \eta \, h_m(x)
```

em que h é a árvore da etapa m e η é a taxa de aprendizado, que reduz o peso de cada uma. A soma é convertida em probabilidade, e o modelo prevê alta quando ela é de 50% ou mais.

Os três algoritmos diferem em como constroem as árvores. O XGBoost inclui no ajuste uma penalidade para árvores complexas [[7]](../README.md#ref-7). O LightGBM agrupa valores e usa menos dados em cada divisão, para treinar mais rápido [[8]](../README.md#ref-8). O CatBoost ordena os exemplos para que o erro de cada um seja calculado por árvores que não o viram [[9]](../README.md#ref-9).

Com 200 árvores de profundidade 4, o modelo tem capacidade para decorar boa parte de algumas centenas de dias. O acerto no treino, sozinho, não diz nada sobre a previsão.

## 2.4 Validação *walk-forward*

A validação cruzada comum sorteia os exemplos entre treino e teste. Em uma série temporal, isso coloca dias futuros no treino. Na avaliação com origem móvel, o treino usa só o passado, o teste é o período seguinte, e a origem avança [[11]](../README.md#ref-11).

Aqui, a origem avança um dia de cada vez, e a janela começa sempre em 2016. É a situação de quem decide todas as manhãs com tudo o que já aconteceu.

## 2.5 Vazamento de informação

Há vazamento quando o modelo usa, no treino ou na avaliação, uma informação que não existiria no momento da previsão [[10]](../README.md#ref-10). O sinal mais comum é um resultado bom demais.

Este estudo encontrou dois casos. No primeiro, o preço de abertura do índice não era um preço de compra possível. No segundo, os parâmetros tinham sido escolhidos com os dados do teste. Nenhum aparece como erro de programa. Eles são encontrados ao perguntar, para cada valor, quando ele foi conhecido e se era possível negociar por ele.

## 2.6 Índice de Sharpe e custo

O índice de Sharpe compara o retorno médio com a sua variação [[12]](../README.md#ref-12). Com retornos diários r e 252 dias úteis por ano:

```math
S = \sqrt{252} \; \frac{\bar{r}}{s_r}
```

Um valor negativo indica perda na média. O custo entra em cada dia com operação, e pesa mais quanto mais vezes a estratégia negocia.

Quando se testam muitas estratégias sem valor nenhum, a melhor delas ainda tem um Sharpe positivo, por sorte. Esse máximo esperado cresce com o número de tentativas [[13]](../README.md#ref-13). Por isso, o critério do estudo foi escrito antes e exige que o resultado se repita entre treinos e entre anos.

---

[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →
