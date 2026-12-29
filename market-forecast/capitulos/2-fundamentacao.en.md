[Article](../README.en.md) · [3. Data](../README.en.md#sec-3) →

# 2. Theoretical background

This chapter gathers the concepts used in the article: market efficiency, technical features, gradient boosting, walk-forward validation, information leakage and return measures.

## 2.1 Market efficiency

A market is efficient when prices reflect the available information [[1]](../README.en.md#ref-1). In the weak form of the hypothesis, that information is the price history: if it contained a profitable and known rule, those using it would move prices until the rule stopped working.

The hypothesis does not say that prices do not vary, but that the next variation cannot be predicted from what is already known. There are contrary results, such as those of moving average rules on Dow Jones data [[2]](../README.en.md#ref-2). It serves here as a starting point: whoever claims to predict has to show it.

## 2.2 Technical features

The features summarise recent prices. With C as the closing price, the k-day return is

```math
R_k(t) = \frac{C_t}{C_{t-k}} - 1
```

- **Distance to the moving average:** how far the price is above or below the average of the last 7, 21 or 50 days.
- **RSI:** compares the average of rises, A, with the average of falls, B, over 14 days. It ranges from 0 to 100.

```math
\mathrm{RSI} = 100 - \frac{100}{1 + A / B}
```

- **MACD:** difference between two exponential averages, of 12 and 26 days. The histogram is the difference between the MACD and its own 9-day average.
- **Bollinger bands:** a band of two standard deviations around the 20-day average. The feature is the width of the band.
- **Volatility:** standard deviation of returns over 30 days.

Almost all of them are transformations of the same series, and so are highly correlated with each other. Many features do not mean much information.

The relation of each one to the return was measured with the Spearman correlation, which compares the order of the values, and not the values. It does not assume a straight-line relation and is little affected by extreme days, common in finance.

## 2.3 Gradient boosting

The model is a sum of small decision trees. Each new tree is fitted to correct the error of the previous ones:

```math
F_m(x) = F_{m-1}(x) + \eta \, h_m(x)
```

where h is the tree of step m and η is the learning rate, which reduces the weight of each one. The sum is converted into a probability, and the model predicts a rise when it is 50% or more.

The three algorithms differ in how they build the trees. XGBoost includes a penalty for complex trees in the fit [[7]](../README.en.md#ref-7). LightGBM groups values and uses less data in each split, to train faster [[8]](../README.en.md#ref-8). CatBoost orders the examples so that the error of each one is computed by trees that have not seen it [[9]](../README.en.md#ref-9).

With 200 trees of depth 4, the model is able to memorise a good part of a few hundred days. Training accuracy, on its own, says nothing about prediction.

## 2.4 Walk-forward validation

Ordinary cross-validation draws the examples at random for training and test. In a time series, this places future days in the training. In rolling-origin evaluation, training uses only the past, the test is the following period, and the origin moves forward [[11]](../README.en.md#ref-11).

Here, the origin moves one day at a time, and the window always starts in 2016. This is the situation of someone who decides every morning with everything that has already happened.

## 2.5 Information leakage

There is leakage when the model uses, in training or evaluation, information that would not exist at the time of the prediction [[10]](../README.en.md#ref-10). The most common sign is a result that is too good.

This study found two cases. In the first, the index open was not a possible buying price. In the second, the parameters had been chosen with the test data. Neither shows up as a program error. They are found by asking, for each value, when it was known and whether it was possible to trade at it.

## 2.6 Sharpe ratio and cost

The Sharpe ratio compares the mean return with its variation [[12]](../README.en.md#ref-12). With daily returns r and 252 trading days per year:

```math
S = \sqrt{252} \; \frac{\bar{r}}{s_r}
```

A negative value indicates a loss on average. The cost applies to each day with a trade, and weighs more the more often the strategy trades.

When many worthless strategies are tested, the best of them still has a positive Sharpe ratio, by luck. This expected maximum grows with the number of attempts [[13]](../README.en.md#ref-13). For this reason, the criterion of the study was written beforehand and requires the result to repeat across trainings and across years.

---

[Article](../README.en.md) · [3. Data](../README.en.md#sec-3) →
