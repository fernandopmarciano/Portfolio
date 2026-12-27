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

O modelo principal (CatBoost + Optuna) acerta a direcao do dia em **59,5% ± 2,1%** dos pregoes, contra 51,9% ± 2,2% de quem chuta sempre "alta". Com um segundo modelo filtrando as operacoes, o Sharpe do backtest vai a **2,453 ± 0,657** (DP 0,112).

Cada previsao e feita um dia a frente, com o modelo treinado so no passado. O ± e a margem do intervalo de confianca de 95% por *block bootstrap*, que respeita a dependencia entre dias vizinhos. Quando o intervalo e assimetrico, vale o lado maior. Isso pesa nos retornos, que se acumulam: a margem passa do valor, mas nos modelos de arvore e com qualquer limiar o intervalo inteiro do retorno fica acima de zero.

### Comparacao de Modelos

| Modelo | Dias | Acuracia | Ganho sobre o chute | Sharpe | Retorno |
|--------|------|----------|---------------------|--------|---------|
| **CatBoost + Optuna** | 1.927 | 59,5% ± 2,1% | +7,6 ± 2,9 pp | **1,817 ± 0,682** | +897% ± 1.417% |
| LightGBM + Optuna | 1.927 | 59,8% ± 2,2% | +7,8 ± 3,0 pp | 1,701 ± 0,708 | +788% ± 1.366% |
| Stacking dos tres | 1.677 | 59,8% ± 2,5% | +8,5 ± 3,3 pp | 1,666 ± 0,794 | +583% ± 1.066% |
| XGBoost + Optuna | 1.927 | 59,4% ± 2,1% | +7,5 ± 2,9 pp | 1,490 ± 0,786 | +633% ± 1.018% |
| XGBoost Base | 1.927 | 57,0% ± 2,3% | +5,0 ± 3,1 pp | 1,263 ± 0,675 | +376% ± 784% |
| XGBoost + Macro (VIX e DXY) | 1.925 | 57,5% ± 2,1% | +5,6 ± 2,9 pp | 1,221 ± 0,713 | +364% ± 777% |
| LSTM Classificador | 432 | 51,9% ± 5,1% | +1,4 ± 4,2 pp | -0,681 ± 1,744 | -16% ± 35% |
| *Comprar todo dia* | 1.927 | 51,9% ± 2,2% | 0 | -0,614 ± 0,661 | -74% ± 64% |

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

O CatBoost passou a dar mais peso, no treino, aos dias de retorno grande, e um segundo modelo decide quais sinais dele viram operacao. Media de 5 sementes. O ± e a margem do IC 95% dos dias; DP e o desvio-padrao entre as sementes. Nas duas linhas sem DP, o ± e a margem do IC 95% entre as sementes.

| | Sem o filtro | Com o filtro |
|---|---|---|
| Sharpe | 2,110 ± 0,660 (DP 0,076) | **2,453 ± 0,657** (DP 0,112) |
| Precisao do sinal | 60,0% ± 2,8% (DP 0,3%) | **62,7% ± 3,4%** (DP 0,3%) |
| Dias com operacao | 57,8% ± 0,5% | 44,3% ± 1,4% |
| Retorno | +1.179% ± 2.111% (DP 87%) | +1.345% ± 2.100% (DP 221%) |
| Deflated Sharpe (passa acima de 0,95) | 0,970 ± 0,025 | **0,998 ± 0,002** |

O filtro soma 0,343 ao Sharpe (p=0,009, comparacao pareada entre sementes). O *Deflated Sharpe* desconta o efeito de ter testado 143 configuracoes: com o filtro o modelo passa nas 5 sementes; sem ele, em 4 das 5.

### Limiar de Confianca (XGBoost + Optuna)

So opera quando a probabilidade de alta passa do limiar. Dia sem operacao rende zero e entra na conta do Sharpe.

| Limiar | Operacoes | Precisao do sinal | Retorno | Sharpe | Max Drawdown |
|--------|-----------|-------------------|---------|--------|--------------|
| >= 50% | 1.185 (61,5% ± 3,0%) | 59,2% ± 2,7% | +633% ± 1.018% | 1,49 ± 0,79 | -23,4% ± 12,1% |
| >= 55% | 879 (45,6% ± 2,9%) | 62,7% ± 3,2% | +1.228% ± 1.756% | 2,22 ± 0,76 | -18,6% ± 10,6% |
| >= 60% | 612 (31,8% ± 2,5%) | 63,6% ± 4,0% | +924% ± 1.385% | 2,38 ± 0,62 | -17,2% ± 11,6% |
| >= 65% | 305 (15,8% ± 2,2%) | 62,6% ± 5,3% | +310% ± 444% | 1,78 ± 0,50 | -8,3% ± 4,4% |
| >= 70% | 79 (4,1% ± 1,2%) | 68,4% ± 10,1% | +46% ± 40% | 1,12 ± 0,61 | -3,4% ± 5,1% |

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
| **IBOVESPA** | 1.925 | **57,5% ± 2,1%** | alta: 51,9% ± 2,2% | **+5,6 ± 2,9 pp** | +364% ± 777% | -22,0% ± 16,3% |
| DOW JONES | 1.956 | 53,6% ± 2,2% | alta: 54,0% ± 2,2% | -0,4 ± 2,8 pp | -23,9%* | -29,9%* |
| BSE SENSEX | 1.904 | 52,5% ± 2,3% | baixa: 53,0% ± 2,3% | -0,5 ± 2,8 pp | -67,7%* | -67,9%* |
| NASDAQ | 1.956 | 53,4% ± 2,2% | alta: 54,7% ± 2,2% | -1,2 ± 2,7 pp | -64,0%* | -66,4%* |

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
- Treinado tambem em walk-forward: 59,8% ± 2,5% de acuracia e Sharpe 1,666 ± 0,794. Nao supera os modelos que combina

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
