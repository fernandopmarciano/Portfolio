# Market Forecast

> Previsao de direcao de preco (alta/baixa) em indices financeiros usando ensemble de Gradient Boosting com Walk-Forward Validation.

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![Version](https://img.shields.io/badge/version-3.2.0-informational)](#)
[![Tests](https://img.shields.io/badge/tests-408%20passing-brightgreen)](#)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#licenca)

---

## Sobre o Projeto

Sistema de classificacao binaria que preve se o preco de fechamento de indices financeiros vai subir ou descer em relacao a abertura do mesmo dia.

Pipeline completo: coleta de dados de multiplas fontes, engenharia de 20 atributos (tecnicos, macroeconomicos e de sentimento), treinamento com validacao temporal, ensemble de 3 modelos gradient boosting e backtest com custos operacionais reais.

---

## Resultados (IBOVESPA, 2017-2024)

O modelo principal (CatBoost + Optuna) acerta a direcao do dia em **59,5%** [57,6; 61,6] dos pregoes, contra 51,9% [49,7; 54,0] de quem chuta sempre "alta". Com um segundo modelo filtrando as operacoes, o Sharpe do backtest vai a **2,453 ± 0,112** [1,84; 3,11].

Cada previsao e feita um dia a frente, com o modelo treinado so no passado. Entre colchetes, o intervalo de confianca de 95% por *block bootstrap*, que respeita a dependencia entre dias vizinhos.

### Comparacao de Modelos

| Modelo | Dias | Acuracia | Ganho sobre o chute | Sharpe | Retorno |
|--------|------|----------|---------------------|--------|---------|
| **CatBoost + Optuna** | 1.927 | 59,5% [57,6; 61,6] | +7,6 pp [4,9; 10,5] | **1,817** [1,185; 2,499] | +897% [326; 2.314] |
| LightGBM + Optuna | 1.927 | 59,8% [57,7; 62,0] | +7,8 pp [5,1; 10,8] | 1,701 [1,039; 2,409] | +788% [262; 2.154] |
| Stacking dos tres | 1.677 | 59,8% [57,6; 62,3] | +8,5 pp [5,4; 11,8] | 1,666 [0,960; 2,460] | +583% [188; 1.649] |
| XGBoost + Optuna | 1.927 | 59,4% [57,4; 61,5] | +7,5 pp [4,8; 10,4] | 1,490 [0,856; 2,276] | +633% [217; 1.651] |
| XGBoost Base | 1.927 | 57,0% [54,8; 59,3] | +5,0 pp [2,2; 8,1] | 1,263 [0,588; 1,914] | +376% [91; 1.160] |
| XGBoost + Macro (VIX e DXY) | 1.925 | 57,5% [55,4; 59,6] | +5,6 pp [2,9; 8,5] | 1,221 [0,554; 1,934] | +364% [88; 1.141] |
| LSTM Classificador | 432 | 51,9% [46,8; 56,7] | +1,4 pp [-2,1; 5,6] | -0,681 [-2,425; 0,847] | -16% [-42; 19] |
| *Comprar todo dia* | 1.927 | 51,9% [49,7; 54,0] | 0 | -0,614 [-1,219; 0,047] | -74% [-93; -10] |

pp = pontos percentuais. O chute e "sempre alta", a classe mais comum.

**Nota:** backtest educacional: compra na abertura e vende no fechamento, com custo de 0,10% por operacao, sem *slippage* e sem descontar a Selic. Nao constitui recomendacao de investimento.

> **Auditoria:** esta pagina ja mostrou Sharpe de 2,31 para o Stacking. Uma auditoria do proprio projeto, em agosto de 2026, achou que ele era avaliado nos mesmos dados em que tinha sido treinado. Refeito em walk-forward, ficou em 1,666, abaixo do CatBoost sozinho.

### Matriz de Confusao (CatBoost + Optuna)

Alta = positivo. O percentual e sobre todos os 1.927 dias, entao as quatro celulas somam 100%.

| | Previu alta | Previu baixa |
|---|---|---|
| **Subiu** (1.001 dias) | TP = 711 ± 33 (36,9% ± 1,7%) | FN = 290 ± 33 (15,0% ± 1,7%) |
| **Caiu** (926 dias) | FP = 490 ± 37 (25,4% ± 1,9%) | TN = 436 ± 37 (22,6% ± 1,9%) |

O modelo reconhece 71,0% ± 3,3% das altas, mas so 47,1% ± 4,0% das quedas. E ai que esta o espaco para melhorar.

### Versao Atual: Filtro de Operacoes (meta-labeling)

O CatBoost passou a dar mais peso, no treino, aos dias de retorno grande, e um segundo modelo decide quais sinais dele viram operacao. Media ± desvio de 5 sementes; entre colchetes, o IC 95% dos dias.

| | Sem o filtro | Com o filtro |
|---|---|---|
| Sharpe | 2,110 ± 0,076 [1,48; 2,77] | **2,453 ± 0,112** [1,84; 3,11] |
| Precisao do sinal | 60,0% ± 0,3% [57,2; 62,8] | **62,7% ± 0,3%** [59,5; 66,1] |
| Dias com operacao | 57,8% ± 0,4% | 44,3% ± 1,1% |
| Retorno | +1.179% ± 87% [437; 3.290] | +1.345% ± 221% [557; 3.445] |
| Deflated Sharpe (passa acima de 0,95) | 0,970 ± 0,020 | **0,998 ± 0,002** |

O filtro soma 0,343 ao Sharpe (p=0,009, comparacao pareada entre sementes). O *Deflated Sharpe* desconta o efeito de ter testado 143 configuracoes: com o filtro o modelo passa nas 5 sementes; sem ele, em 4 das 5.

### Limiar de Confianca (XGBoost + Optuna)

So opera quando a probabilidade de alta passa do limiar. Dia sem operacao rende zero e entra na conta do Sharpe.

| Limiar | Operacoes | Precisao do sinal | Retorno | Sharpe | Max Drawdown |
|--------|-----------|-------------------|---------|--------|--------------|
| >= 50% | 1.185 (61,5% [58,6; 64,5]) | 59,2% [56,6; 61,9] | +633% [217; 1.651] | 1,49 [0,86; 2,28] | -23,4% [-35,5; -11,8] |
| >= 55% | 879 (45,6% [42,7; 48,5]) | 62,7% [59,6; 65,9] | +1.228% [513; 2.984] | 2,22 [1,58; 2,98] | -18,6% [-25,4; -8,0] |
| >= 60% | 612 (31,8% [29,3; 34,3]) | 63,6% [59,9; 67,6] | +924% [393; 2.309] | 2,38 [1,78; 3,00] | -17,2% [-21,1; -5,6] |
| >= 65% | 305 (15,8% [13,8; 18,0]) | 62,6% [57,3; 67,7] | +310% [126; 754] | 1,78 [1,28; 2,27] | -8,3% [-12,7; -4,1] |
| >= 70% | 79 (4,1% [3,0; 5,3]) | 68,4% [58,3; 78,0] | +46% [17; 86] | 1,12 [0,51; 1,64] | -3,4% [-8,5; -2,5] |

O melhor Sharpe aparece em 60%, mas os intervalos se sobrepoem e os limiares foram comparados no mesmo periodo: e um indicio, nao uma regra.

### Baselines de Regressao

| Modelo | Metrica | Valor |
|--------|---------|-------|
| ARIMA | RMSE | 21.261 |
| Prophet | RMSE | 17.617 |
| RNN | MAE / R2 | 3.858 / 0,614 |
| LSTM (regressao) | MAE / R2 | 6.557 / 0,060 |
| GRU | MAE / R2 | 8.591 / -0,417 |

### Interpretacao dos Resultados

- **O ganho sobre o chute e real:** em todos os modelos de arvore o intervalo inteiro fica acima de zero.
- **A tabela da uma ordem, nao um vencedor:** os intervalos dos modelos de arvore se sobrepoem.
- **Gradient boosting (XGBoost, LightGBM, CatBoost) domina LSTM em features tabulares.** O LSTM nao se distingue do chute.
- **Validacao estatistica:** permutation test com p=0,0005 (XGBoost + Optuna).

### Comparacao Multi-Index (XGBoost + Macro)

| Indice | Dias | Acuracia | Classe mais comum | Ganho sobre ela | Retorno | Max Drawdown |
|--------|------|----------|-------------------|-----------------|---------|--------------|
| **IBOVESPA** | 1.925 | **57,5%** [55,4; 59,6] | alta: 51,9% [49,7; 54,0] | **+5,6 pp** [2,9; 8,5] | +364% [88; 1.141] | -22,0% [-38,3; -13,4] |
| DOW JONES | 1.956 | 53,6% [51,4; 55,8] | alta: 54,0% [51,8; 56,2] | -0,4 pp [-3,2; 2,4] | -23,9%* | -29,9%* |
| BSE SENSEX | 1.904 | 52,5% [50,3; 54,8] | baixa: 53,0% [50,7; 55,2] | -0,5 pp [-3,2; 2,3] | -67,7%* | -67,9%* |
| NASDAQ | 1.956 | 53,4% [51,2; 55,6] | alta: 54,7% [52,5; 56,9] | -1,2 pp [-3,9; 1,5] | -64,0%* | -66,4%* |

\* Erro ainda nao estimado: as previsoes diarias destes tres indices nao foram salvas.

> O IBOVESPA e o unico dos quatro em que o modelo ganha do chute — mercados desenvolvidos (NASDAQ, DJI) sao mais eficientes e dificeis de prever.

---

## Indices Analisados

| Indice       | Pais   | Ticker   | Periodo     | Dias  |
|--------------|--------|----------|-------------|-------|
| IBOVESPA     | Brasil | `^BVSP`  | 2016-2024   | 2.177 |
| BSE SENSEX   | India  | `^BSESN` | 2016-2024   | ~2.200|
| NASDAQ       | EUA    | `^IXIC`  | 2016-2024   | ~2.200|
| Dow Jones    | EUA    | `^DJI`   | 2016-2024   | ~2.200|

---

## Arquitetura

```
Dados (yfinance, Stooq, CNN Fear & Greed)
    |
    v
Loader (5 fontes de fallback + cache CSV)
    |
    v
Feature Engineering (24 features)
    |-- Tecnicas: RSI, MACD, Bollinger Bands, MAs, Momentum, Gap
    |-- Macro: VIX, Dollar Index (DXY)
    |-- Sentimento: CNN Fear & Greed Index
    |-- NLP Sentiment: score, volume, dispersao, momentum (via NLP_Sentiment)
    |
    v
Modelos (com persistencia em disco)
    |-- XGBoost + Walk-Forward Validation (principal)
    |-- LightGBM + Optuna HPO
    |-- CatBoost + Optuna HPO
    |-- Stacking Ensemble (meta-learner sobre os 3 acima)
    |-- Meta-labeling (segundo modelo filtra as operacoes)
    |-- ARIMA / SARIMA (baseline estatistico)
    |-- Prophet (Meta)
    |-- Deep Learning: RNN, LSTM, GRU
    |
    v
Avaliacao & Backtest
    |-- Simulacao day trading com custos (0,10%/operacao)
    |-- Threshold Analysis (filtragem por confianca)
    |-- Block bootstrap (IC 95%) + Permutation Test + Deflated Sharpe
    |-- SHAP Feature Importance
```

---

## Metodologia

### Walk-Forward Validation

Diferente de uma divisao fixa treino/teste, a Walk-Forward Validation simula o uso real:

- Para cada dia `t`, o modelo treina com todo o historico `[0, t-1]` e preve apenas o dia `t`
- Retreina a cada 5 dias uteis (semanalmente)
- Elimina vazamento de dados por construcao — o modelo nunca ve dados futuros

### Otimizacao de Hiperparametros

- **Optuna** com busca bayesiana (TPE sampler)
- 5-fold TimeSeriesSplit para XGBoost, LightGBM e CatBoost
- Cada modelo otimizado independentemente (20-30 trials)

### Stacking Ensemble

- Meta-learner (LogisticRegression) sobre probabilidades calibradas
- Combina XGBoost Optuna + LightGBM + CatBoost
- Treinado tambem em walk-forward: 59,8% [57,6; 62,3] de acuracia e Sharpe 1,666 [0,960; 2,460]. Nao supera os modelos que combina

### Validacao Estatistica

- **Block bootstrap:** intervalo de confianca de 95% reamostrando blocos de dias seguidos (10.000 reamostras)
- **Permutation test:** p=0,0005 (XGBoost + Optuna) — estatisticamente significativo
- **Deflated Sharpe:** desconta o numero de configuracoes testadas
- **Linha de base:** todo ganho e medido contra chutar sempre a classe mais comum

---

## Atributos de Entrada (20)

**Tecnicos (14):** RSI, MACD + Histograma, Bollinger Bands, Volatilidade Realizada, Medias Moveis (7/21/50 dias), Momentum, Gap de Abertura, Retorno e Amplitude do dia anterior, Variacao de Volume.

**Macroeconomicos (3):** VIX (nivel e variacao), Dollar Index (DXY).

**Sentimento (3):** CNN Fear & Greed (score, zona categorica, momentum 5 dias).

**NLP Sentiment (4):** Score de sentimento textual, volume de noticias, dispersao, momentum 5 dias — integrado do projeto [NLP Sentiment](../nlp-sentiment/).

> SHAP feature selection validou 14/14 features tecnicas como relevantes.

---

## Tecnologias

| Categoria | Tecnologias |
|-----------|-------------|
| ML / Modelos | XGBoost, LightGBM, CatBoost, Optuna, scikit-learn |
| Deep Learning | TensorFlow / Keras (RNN, LSTM, GRU) |
| Ensemble | Stacking meta-learner (LogisticRegression) |
| Series Temporais | statsmodels (ARIMA), Prophet |
| Interpretabilidade | SHAP (feature importance + selection) |
| Dados | yfinance, pandas-datareader, pandas, NumPy |
| Qualidade | pytest (408 testes), black, isort, flake8, GitHub Actions |

---

## Estrutura do Projeto

```
Market_Forecast/
├── notebooks/
│   ├── 01-eda.ipynb              # Analise exploratoria e visualizacao
│   ├── 02-train-xgboost.ipynb    # XGBoost Base + Macro + Optuna HPO
│   ├── 03-train-boosting.ipynb   # LightGBM, CatBoost, Stacking Ensemble
│   ├── 04-train-deep.ipynb       # ARIMA, Prophet, RNN/LSTM/GRU, LSTM Clf
│   ├── 05-analysis.ipynb         # Backtest, blocked CV, bootstrap, threshold
│   └── legacy/                   # Notebooks historicos
├── src/
│   ├── config.py                 # Constantes centralizadas
│   ├── data/                     # Loader com 5 fontes de fallback
│   ├── features/                 # Feature engineering (20 features)
│   ├── models/                   # XGBoost, LightGBM, CatBoost, LSTM, persistence
│   ├── evaluation/               # Backtest, threshold analysis
│   └── utils/                    # Helpers, statistics (blocked CV, bootstrap)
├── models/saved/                 # Modelos treinados + resultados persistidos
├── tests/                        # 408 testes unitarios + integracao
├── .github/workflows/            # CI/CD (testes + lint)
├── pyproject.toml                # Configuracao do projeto
└── LICENSE
```

---

## Contexto Academico

- Acuracia direcional de 55-60% com WFV e resultado genuinamente bom na literatura (Lo & MacKinlay, 1999; Gu et al., 2020)
- XGBoost/LightGBM dominam LSTM em features tabulares para previsao financeira
- 97% das pessoas que insistiram por mais de 300 pregoes em day trade no mercado futuro brasileiro perderam dinheiro (Chague, De-Losso e Giovannetti, 2019; dados de todos os que comecaram entre 2013 e 2015)

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

## Licenca

Todos os direitos reservados (All Rights Reserved).

---

> Interessado no codigo-fonte ou em uma demonstracao? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
