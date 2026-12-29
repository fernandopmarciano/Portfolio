# Forecasting the daily direction of the Ibovespa with gradient boosting: a negative result with tradable prices

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-0072B2)](https://xgboost.readthedocs.io/)
[![LightGBM](https://img.shields.io/badge/LightGBM-E69F00)](https://lightgbm.readthedocs.io/)
[![CatBoost](https://img.shields.io/badge/CatBoost-009E73)](https://catboost.ai/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · December 2026

## Abstract

**Background.** An earlier version of this study reported 59.5% accuracy for the daily direction of the Ibovespa, the main Brazilian stock index. **Objective.** To check whether that result holds with prices at which one can actually buy and sell. **Method.** Three gradient boosting models were retrained every day, with 13 to 19 features, for four trades in BOVA11, an exchange-traded fund that tracks the index. Each combination was trained five times. The signal criterion was written beforehand; the test covers 2017 to 2024, and the validation, 2025 and 2026. **Results.** The earlier accuracy came from the index open, which practically repeats the previous close on 87.4% of days. In the BOVA11 trading day, the best model reaches 90.75% ± 0.08% in training, 50.09% ± 0.71% in the test and 49.13% ± 0.83% in validation. The fixed bet reaches 51.23% and 52.33%. None of the 12 combinations meets the criterion. **Conclusion.** With these features and models, there is no evidence that the daily direction can be predicted, and no model is recommended for use.

**Keywords:** financial forecasting; gradient boosting; walk-forward; information leakage; negative result.

## 1. Introduction

Predicting whether a stock index will rise or fall is an old problem. The efficient market hypothesis states that prices already reflect the available information, and that past prices are not enough to make money [[1]](#ref-1). Some results point the other way: simple technical rules had predictive power on the Dow Jones index between 1897 and 1986 [[2]](#ref-2), and tree-based models earned returns with S&P 500 stocks, declining in more recent years [[3]](#ref-3).

An earlier version of this study reported 59.5% accuracy for the Ibovespa, with a Sharpe ratio of 1.82. A value that high calls for an explanation, which was sought before any improvement to the model. Four questions are investigated:

1. **Q1.** Where did the 59.5% accuracy come from?
2. **Q2.** Do the features have a stable relation with the next day's return?
3. **Q3.** With tradable prices, is any model more accurate than a fixed bet?
4. **Q4.** Do the predictions earn a return after costs?

## 2. Theoretical background

The theory is in a separate chapter: **[2. Theoretical background](capitulos/2-fundamentacao.en.md)**. It covers market efficiency, technical features, gradient boosting, walk-forward validation, information leakage and the Sharpe ratio.

<a id="sec-3"></a>

## 3. Data

### 3.1 Series

**Table 1.** Daily series, from January 2016 to December 2026.

| Series | Use | Source |
|---|---|---|
| BOVA11 | Buying and selling prices, and features | [Yahoo Finance](https://finance.yahoo.com/quote/BOVA11.SA/history/) |
| ^BVSP, the Ibovespa | Only to examine the earlier result | [Yahoo Finance](https://finance.yahoo.com/quote/%5EBVSP/history/) |
| VIX, US dollar (DXY) and S&P 500 | Foreign market features | Yahoo Finance: [VIX](https://finance.yahoo.com/quote/%5EVIX/history/), [DXY](https://finance.yahoo.com/quote/DX-Y.NYB/history/), [S&P 500](https://finance.yahoo.com/quote/%5EGSPC/history/) |

The Ibovespa is a number computed from a portfolio of stocks [[4]](#ref-4), and cannot be bought. BOVA11 is a fund that tracks this index and trades like a stock [[5]](#ref-5). It is therefore the basis of the whole experiment.

### 3.2 Trades

Each trade defines when to buy and when to sell. The target is whether the selling price will be higher than the buying price.

**Table 2.** Trades and number of days.

| Trade | Buy | Sell | Features | Test days (rises) | Validation days (rises) |
|---|---|---|---|---|---|
| Trading day, the main one | Open | Close | 14 | 1,911 (932) | 493 (258) |
| Trading day, with foreign markets | Open | Close | 19 | 1,911 (932) | 493 (258) |
| Overnight | Close | Next open | 13 | 1,911 (1,081) | 493 (245) |
| Full day | Close | Next close | 13 | 1,911 (996) | 493 (256) |

Source: [`apostas.csv`](dados/apostas.csv).

### 3.3 Input features

The 14 technical features summarise the recent past of the fund itself: the previous day's return, range and volume, RSI, MACD, Bollinger bands, volatility, distance to moving averages, cumulative return, and the gap between close and open. The five foreign market features are the VIX and its change, the change in the dollar, and the S&P 500 returns.

All of them use only what is known at the time of buying. The opening gap is left out of the trades that buy at the close, because it has not happened yet.

Before training, it is worth asking whether each feature relates to the target. Figure 1 shows this relation in each year of the test.

![Relation of each feature to the return](figuras/en/fig-1-atributos.png)

**Figure 1.** Spearman correlation between each feature and the trading-day return. Every feature has years with a positive relation and years with a negative one. Source: [`atributos.csv`](dados/atributos.csv).

The largest mean, in absolute value, is 0.034, and no feature keeps the same sign over the eight years. What the model learns in one year tends not to hold in the next.

Features also repeat one another: the distance to the 50-day average and the MACD have a correlation of 0.95, and 3 pairs exceed 0.9. They were kept, because trees choose one feature per split and cope well with repeated or uninformative variables [[6]](#ref-6). For the same reason, the values were not standardised: a tree only uses their order.

## 4. Method

### 4.1 Checking the earlier result

The previously published predictions had been stored. They were applied to both prices, the index and BOVA11, on the same days. They were compared with a rule that uses no model: predict a rise whenever the open is above the previous close. If the rule is also highly accurate, the information lies in the opening price, and not in the model.

### 4.2 Models

XGBoost [[7]](#ref-7), LightGBM [[8]](#ref-8) and CatBoost [[9]](#ref-9) are compared. On medium-sized tables, tree-based models outperform neural networks with less tuning [[6]](#ref-6), and here there are at most 2,700 days.

All of them use 200 trees, depth 4 and a learning rate of 0.05. The values are fixed. The earlier version searched for the best values over the whole series, including the test period, which is a form of information leakage [[10]](#ref-10).

### 4.3 Training, test and validation

In time series, drawing days at random for training and test would allow learning from the future. The evaluation follows the order of time, with a rolling origin [[11]](#ref-11). To decide on a day, the model is trained from scratch on all previous days, already including the outcome of the day before, and on the next day the training is repeated (Figure 2).

![Training repeated every day](figuras/en/fig-2-janela.png)

**Figure 2.** Training window in four decisions. The window grows, and the predicted day is never inside it.

- **Training:** accuracy on the very days on which the model was trained, averaged over the trainings from 2017 to 2024.
- **Test:** 2017 to 2024. This is the period in which the signal criterion is assessed.
- **Validation:** January 2025 to December 2026. No choice used these days. It can only confirm a signal found in the test.

The study has no folds. The error comes from repeating each combination five times, with different seeds. The value after ± is the standard deviation across the five trainings. CatBoost and the others draw part of the data or of the tree structure at random, and the deviation measures how much the result depends on that draw.

### 4.4 Metrics

- **Accuracy:** days with the right direction, over all days.
- **Fixed bet:** the accuracy of always choosing the most common direction of the period. It is the more demanding of the two constant choices, because that direction is only known at the end.
- **Sharpe ratio:** mean return divided by the standard deviation, annualised [[12]](#ref-12). The model buys when it predicts a rise, and on other days the return is zero. The risk-free rate was not deducted.
- **Cost:** 0.10% per trade, an assumption of the study.

Accuracy tells whether the model predicts, and the Sharpe ratio, whether the prediction is worth money. A model can be right less often and still gain on the days with the largest moves, so both are needed.

### 4.5 Signal criterion

The rule was written before running the experiment. There is a signal if the three conditions hold at the same time, in the test:

1. accuracy above the fixed bet in all five trainings;
2. mean accuracy above the fixed bet in at least 6 of the 8 years;
3. positive Sharpe ratio after costs in all five trainings.

The study has 12 combinations. The more attempts, the greater the chance that one looks good by luck [[13]](#ref-13), which is what the three conditions try to avoid.

The chosen model is the one with the highest mean accuracy in the test, in the main trade. Without a signal, none is recommended for use.

## 5. Results

### 5.1 Where the earlier accuracy came from (Q1)

![Gap between close and open](figuras/en/fig-3-abertura.png)

**Figure 3.** Difference between the open and the previous close, over 1,927 days. In the index, almost all days are at zero; in BOVA11, the difference is spread out. The bars at the ends add up the values beyond 3%. Source: [`abertura.csv`](dados/abertura.csv).

The index open, in the series used, differs by less than 0.02% from the previous close on 87.4% of days. In BOVA11, this happens on 5.9%. The index starts the day at the previous day's price and only then takes in the first trades. Buying at that value was not possible, and the small difference that remained already carried part of the day's move.

**Table 3.** The same predictions with the two prices.

| Strategy | Accuracy on the index | Sharpe on the index | Accuracy on BOVA11 | Sharpe on BOVA11 |
|---|---|---|---|---|
| CatBoost of the earlier version | 59.52% | 1.82 | 49.77% | −1.46 |
| Rule “opened above the close” | 61.13% | 3.02 | 50.44% | −1.52 |
| *Fixed bet* | 51.95% | | 51.27% | |

Source: [`diagnostico.json`](dados/diagnostico.json). These are stored predictions, measured once, and so have no deviation across trainings.

On the index, the rule without a model is more accurate than the published model. On BOVA11, both fall below the fixed bet, and the Sharpe ratio turns negative.

### 5.2 Accuracy with tradable prices (Q3)

**Table 4.** Accuracy in training, test and validation. The highest value of each trade is in bold.

| Trade | Model | Training | Test | Validation |
|---|---|---|---|---|
| Trading day | XGBoost | 90.34% ± 0.11% | 49.53% ± 0.64% | 50.34% ± 0.60% |
| Trading day | LightGBM | **90.75% ± 0.08%** | 50.09% ± 0.71% | 49.13% ± 0.83% |
| Trading day | CatBoost | 84.94% ± 0.09% | 49.92% ± 0.64% | 50.30% ± 1.67% |
| Trading day | *Fixed bet* |  | **51.23%** | **52.33%** |
| Trading day, with foreign markets | XGBoost | 92.99% ± 0.13% | 49.99% ± 0.15% | 50.10% ± 1.60% |
| Trading day, with foreign markets | LightGBM | **93.35% ± 0.10%** | 50.03% ± 0.70% | 49.33% ± 1.75% |
| Trading day, with foreign markets | CatBoost | 87.22% ± 0.11% | 49.70% ± 0.70% | 52.29% ± 1.63% |
| Trading day, with foreign markets | *Fixed bet* |  | **51.23%** | **52.33%** |
| Overnight | XGBoost | 88.04% ± 0.10% | 53.95% ± 0.58% | 50.55% ± 1.12% |
| Overnight | LightGBM | **88.38% ± 0.06%** | 54.40% ± 0.41% | **50.83% ± 1.76%** |
| Overnight | CatBoost | 81.08% ± 0.10% | 54.92% ± 0.58% | 48.92% ± 1.69% |
| Overnight | *Fixed bet* |  | **56.57%** | 50.30% |
| Full day | XGBoost | 88.94% ± 0.07% | 51.54% ± 0.59% | 52.90% ± 1.94% |
| Full day | LightGBM | **89.47% ± 0.07%** | 51.73% ± 0.35% | **54.16% ± 1.15%** |
| Full day | CatBoost | 82.97% ± 0.06% | 51.73% ± 0.36% | 51.85% ± 1.91% |
| Full day | *Fixed bet* |  | **52.12%** | 51.93% |

Source: [`treinos.csv`](dados/treinos.csv).

![Accuracy in training, test and validation](figuras/en/fig-4-acerto.png)

**Figure 4.** Accuracy by trade. The models are right on more than 80% of the days they were trained on and return to about half on new days.

In the test, the fixed bet beats the three models in all four trades. The distance between training and test, of more than 26 points in every case, shows that the models memorise the past without finding a rule that keeps holding.

In validation, some models exceed the fixed bet. The largest gain is LightGBM's in the full day, with 2.23 ± 1.15 points. Over 493 days, however, the accuracy of tossing a coin already varies by about 2.3 points by chance. The same model was below the fixed bet in the test, and the rule does not accept a signal that appears only in validation.

**Table 5.** Confusion matrix of LightGBM, the model with the highest test accuracy in the trading day. “Rise” is the positive case; percentages are over all days of the period.

| Test | Predicted rise | Predicted fall |
|---|---|---|
| **Rose** | TP = 449.6 ± 12.4 (23.53% ± 0.65%) | FN = 482.4 ± 12.4 (25.24% ± 0.65%) |
| **Fell or unchanged** | FP = 471.4 ± 5.9 (24.67% ± 0.31%) | TN = 507.6 ± 5.9 (26.56% ± 0.31%) |

| Validation | Predicted rise | Predicted fall |
|---|---|---|
| **Rose** | TP = 127.6 ± 2.1 (25.88% ± 0.42%) | FN = 130.4 ± 2.1 (26.45% ± 0.42%) |
| **Fell or unchanged** | FP = 120.4 ± 4.3 (24.42% ± 0.87%) | TN = 114.6 ± 4.3 (23.25% ± 0.87%) |

The four cells are similar in size. This is what is expected when the prediction does not depend on what is going to happen.

![Difference from the fixed bet, year by year](figuras/en/fig-5-anos.png)

**Figure 5.** Accuracy above or below the fixed bet in each year, in the trading day. The line is the mean of the five trainings, and the band, the standard deviation. A good year, such as 2020, is followed by a bad one. Source: [`anos.csv`](dados/anos.csv).

### 5.3 Return (Q4)

**Table 6.** Sharpe ratio. The highest value of each trade is in bold.

| Trade | Strategy | Test, without cost | Test, with cost | Validation, with cost |
|---|---|---|---|---|
| Trading day | XGBoost | −0.88 ± 0.12 | −1.89 ± 0.11 | 0.41 ± 0.13 |
| Trading day | LightGBM | −0.72 ± 0.15 | −1.72 ± 0.15 | 0.32 ± 0.05 |
| Trading day | CatBoost | **−0.52 ± 0.23** | **−1.53 ± 0.22** | **0.55 ± 0.12** |
| Trading day | *Buying every day* | −0.63 | −2.04 | −0.05 |
| Trading day, with foreign markets | XGBoost | −0.59 ± 0.09 | −1.64 ± 0.10 | 0.52 ± 0.25 |
| Trading day, with foreign markets | LightGBM | −0.58 ± 0.15 | −1.61 ± 0.14 | 0.50 ± 0.15 |
| Trading day, with foreign markets | CatBoost | **−0.48 ± 0.20** | **−1.52 ± 0.20** | **0.73 ± 0.27** |
| Trading day, with foreign markets | *Buying every day* | −0.63 | −2.04 | −0.05 |
| Overnight | XGBoost | 1.13 ± 0.14 | −0.19 ± 0.09 | −0.86 ± 0.07 |
| Overnight | LightGBM | 1.15 ± 0.13 | −0.16 ± 0.09 | **−0.85 ± 0.15** |
| Overnight | CatBoost | **1.52 ± 0.10** | **−0.03 ± 0.06** | −1.06 ± 0.19 |
| Overnight | *Buying every day* | 1.33 | −0.19 | −1.04 |
| Full day | XGBoost | 0.32 ± 0.13 | −0.52 ± 0.12 | 0.05 ± 0.24 |
| Full day | LightGBM | 0.39 ± 0.09 | −0.46 ± 0.09 | **0.11 ± 0.29** |
| Full day | CatBoost | **0.58 ± 0.08** | **−0.35 ± 0.06** | −0.36 ± 0.43 |
| Full day | *Buying every day* | 0.44 | −0.60 | −0.26 |

Source: [`treinos.csv`](dados/treinos.csv) and [`apostas.csv`](dados/apostas.csv).

![Sharpe ratio in the test](figuras/en/fig-6-sharpe.png)

**Figure 6.** Sharpe ratio in the test. The black line is buying every day, without a model.

Overnight, the models have a high Sharpe ratio without costs, of up to 1.52 ± 0.10. Almost all of it comes from the trade itself: buying every night, without predicting anything, gives 1.33. This higher return outside trading hours has already been described in the US market [[14]](#ref-14). One purchase and one sale per day at 0.10% are enough to eliminate it, and it did not recur in validation.

After costs, the models lose less than buying every day because they trade less. In the trading day, LightGBM bought on 48.2% of days.

In validation, the trading day has a positive Sharpe ratio in the three models, with accuracy equal to or lower than that of the fixed bet. It was a rising period within the trading day, with a mean return of 0.096% per day, against −0.045% in the test. Without a signal in the test, this result does not count as confirmation.

### 5.4 Signal criterion

**Table 7.** The best result among the 12 combinations in each condition.

| Condition | Required | Best combination |
|---|---|---|
| Trainings above the fixed bet | 5 of 5 | 1 of 5 |
| Years above the fixed bet | 6 of 8 | 4 of 8 |
| Trainings with a positive Sharpe ratio after costs | 5 of 5 | 1 of 5 |

No combination meets even one of the three conditions.

## 6. Discussion

**Q1.** The earlier accuracy came from a price that is not traded. The rule without a model was the decisive test: if one line of code outperforms the model, the gain is in the data. It is a case of information leakage [[10]](#ref-10), hard to see in the code, because every calculation was correct.

**Q2.** No feature has a stable relation with the return. This already pointed to the outcome of the models, and the feature study could have come before them.

**Q3.** No model outperforms the fixed bet in the test. The differences between the three are smaller than the distance from all of them to the fixed bet, and changing the algorithm does not change the conclusion. Nor does adding foreign markets: test accuracy in the trading day is practically the same.

**Q4.** There is no return after costs in the test. The apparent overnight gain belongs to the trade, and not to the prediction.

The result is compatible with the efficient market hypothesis for price information [[1]](#ref-1), but does not prove it. It states that this combination of data, features and models does not find a rule.

## 7. Limitations

- The standard deviation measures the variation between trainings, and not that of the market. Another period may give another result.
- Buying and selling take place exactly at the opening or closing price. In practice, execution prices differ.
- The 0.10% cost is an assumption, and the yield on idle cash was not included.
- The model parameters are fixed. The study does not rule out a signal with other features, another horizon or another frequency.
- The repeated open was observed in the Yahoo Finance series. Other sources of the index were not compared.
- The design changed twice before the final result, to include the validation and to train every day. At the second change, 12 partial test results were already known, all negative. The criterion did not change, and no result from 2025 or 2026 had been seen.
- An earlier version of this page reported 59.5% accuracy and a Sharpe ratio of up to 2.45. Those numbers do not hold, for the reason given in section 5.1.

## 8. Conclusion

With tradable prices, none of the three models predicts the daily direction of BOVA11 better than a fixed bet, in any of the four trades. The accuracy published earlier was an effect of the index open. The project has no model in use, and the next attempt needs new information, not another algorithm over the same prices.

## Availability

The measurements are in [`dados/`](dados/), and the figures are generated by [`figuras.py`](figuras.py). The model code and the experiment record are in a private repository.

## References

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

All rights reserved.
