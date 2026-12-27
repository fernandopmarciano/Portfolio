# NLP Sentiment Analyzer

> Analise de sentimento financeiro multi-abordagem: do TF-IDF classico ao FinBERT, com comparacao sistematica de 4 niveis de complexidade e exportacao de features para integracao cross-project.
>
> **O FinBERT ajustado acerta 93,8% ± 1,8% das sentencas de teste, contra 83,1% ± 3,0% do SVM com TF-IDF.**

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Transformers-yellow?logo=huggingface&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.0+-orange?logo=scikit-learn&logoColor=white)

---

## Sobre o Projeto

Pipeline completo de analise de sentimento financeiro que compara tecnicas classicas de NLP com modelos baseados em Transformers. Classifica sentimento em 3 classes (negativo, neutro, positivo) sobre o dataset Financial PhraseBank: 3.453 sentencas em que ao menos 75% dos anotadores concordam.

Inclui modulo de exportacao de sentimento diario (`src/export/`) para integracao com o projeto [Market Forecast](../market-forecast/), alimentando features de sentimento NLP no pipeline de previsao.

---

## Ficha Tecnica

| Item | Configuracao |
|------|--------------|
| **Tarefa** | Classificar a sentenca em negativa, neutra ou positiva |
| **Dados** | Financial PhraseBank: 2.762 sentencas de treino e 691 de teste, na mesma proporcao de classes |
| **Redes** | `bert-base-uncased` e `yiyanghkust/finbert-pretrain`: 12 camadas, 768 dimensoes, ~110 milhoes de parametros, mais uma camada linear de 3 classes |
| **Treinamento** | Fine-tuning de todas as camadas: 3 epocas, lotes de 32, ate 128 tokens, dropout de 0,3 antes da saida |
| **Otimizacao** | AdamW, taxa de aprendizado 2e-5, weight decay 0,01, aquecimento nos primeiros 10% dos passos |
| **Modelos de comparacao** | TF-IDF (10 mil termos de 1 e 2 palavras) com SVM linear, Logistic Regression e Naive Bayes; Word2Vec (100 dimensoes) com Random Forest e XGBoost |
| **Medicao** | 3 sementes por modelo com sorteio, 5-fold no treino, IC 95% por bootstrap, teste de McNemar nas mesmas sentencas |
| **Equipamento** | GPU Tesla T4, cerca de 1 min e meio por treino |

---

## Resultados

Teste com 691 sentencas que os modelos nao viram no treino (2.762 sentencas). O ± e a margem do intervalo de confianca de 95%; quando o intervalo e assimetrico, vale o lado maior.

| Modelo | Acuracia no teste | F1-macro no teste | Diferenca para o SVM | Acuracia no 5-fold |
|--------|-------------------|-------------------|----------------------|--------------------|
| **FinBERT fine-tuned** | 93,8% ± 1,8% (DP 0,1%) | 0,923 ± 0,024 (DP 0,001) | +10,7 ± 2,9 pp | 92,9% ± 1,1% |
| BERT fine-tuned | 93,4% ± 1,8% (DP 0,2%) | 0,921 ± 0,024 (DP 0,0004) | +10,3 ± 3,0 pp | 92,7% ± 1,3% |
| SVM linear + TF-IDF | 83,1% ± 3,0% | 0,753 ± 0,046 | referencia | 82,2% ± 1,4% |
| Logistic Regression + TF-IDF | 82,1% ± 3,1% | 0,730 ± 0,046 | −1,0 ± 1,9 pp | 77,9% ± 1,1% |
| Naive Bayes + TF-IDF | 76,3% ± 3,3% | 0,579 ± 0,049 | −6,8 ± 2,9 pp | 73,6% ± 1,8% |
| Random Forest + Word2Vec | 74,8% ± 3,3% (DP 0,7%) | 0,593 ± 0,046 (DP 0,008) | −8,3 ± 3,0 pp | 71,3% ± 3,5% |
| XGBoost + Word2Vec | 73,3% ± 3,2% (DP 0,8%) | 0,581 ± 0,047 (DP 0,019) | −9,7 ± 3,1 pp | 71,2% ± 2,5% |
| *Responder sempre "neutro"* | 62,1% ± 3,7% | 0,255 ± 0,009 | −21,0 ± 3,8 pp | — |

No teste, DP e o desvio-padrao entre 3 sementes de treino; os modelos com TF-IDF foram medidos uma vez. O 5-fold foi feito so com as sentencas de treino.

- **BERT e FinBERT acertam cerca de 10 pontos a mais que o SVM** nas mesmas sentencas (McNemar, p < 0,001 nas tres sementes).
- **BERT e FinBERT empatam:** a diferenca entre eles e de +0,4 ± 1,4 pp. O pre-treino em textos financeiros nao trouxe ganho mensuravel aqui.
- **Word2Vec fica abaixo do TF-IDF**, provavelmente porque os vetores sao treinados so com estas 2.762 sentencas.

### Matriz de confusao (FinBERT)

Semente de acuracia mediana. O percentual e sobre as 691 sentencas do teste, entao a matriz inteira soma 100%.

| | Previu negativo | Previu neutro | Previu positivo |
|---|---|---|---|
| **Negativo** (84) | **76 ± 7 (11,0% ± 1,0%)** | 5 ± 6 (0,7% ± 0,9%) | 3 ± 5 (0,4% ± 0,8%) |
| **Neutro** (429) | 2 ± 5 (0,3% ± 0,7%) | **414 ± 7 (59,9% ± 1,1%)** | 13 ± 7 (1,9% ± 1,0%) |
| **Positivo** (178) | 5 ± 6 (0,7% ± 1,0%) | 15 ± 7 (2,2% ± 1,1%) | **158 ± 8 (22,9% ± 1,2%)** |

Perto de zero ou do total da classe o intervalo e assimetrico e nunca desce abaixo de zero, mesmo onde a margem e maior que o valor.

O ganho esta nas classes menores: o FinBERT reconhece 90,5% ± 8,2% das sentencas negativas e 88,8% ± 5,5% das positivas; o SVM, 51,2% ± 10,5% e 70,8% ± 7,1%. 28 dos 43 erros do FinBERT sao entre neutro e positivo.

### Cuidados com estes numeros

- **O FinBERT mais baixado fica fora da tabela.** O `ProsusAI/finbert` acerta 95,5% ± 1,8% sem nenhum ajuste, mas foi treinado neste mesmo dataset e ja viu as respostas. O FinBERT medido aqui parte do `yiyanghkust/finbert-pretrain`, que so leu textos financeiros sem rotulo.
- **Sentencas repetidas.** 15 das 691 sentencas de teste repetem uma do treino, mudando so numeros ou pontuacao. Sem elas, o FinBERT acerta 93,6% ± 1,8% e o SVM 82,8% ± 3,0%: a comparacao nao muda.

---

## Abordagens Comparadas

| Modelo | Representacao | Vantagem | Limitacao | Acuracia no teste |
|--------|--------------|----------|-----------|-------------------|
| **FinBERT fine-tuned** | Domain-specific | Maior acuracia medida, empatado com o BERT | Requer GPU, ~440 MB | 93,8% ± 1,8% |
| **BERT fine-tuned** | Contextual | Le a frase inteira | Requer GPU, ~440 MB | 93,4% ± 1,8% |
| SVM linear | TF-IDF | Rapido, o melhor sem GPU | Ignora ordem das palavras | 83,1% ± 3,0% |
| Logistic Regression | TF-IDF | Rapido, interpretavel | Ignora ordem das palavras | 82,1% ± 3,1% |
| Naive Bayes | TF-IDF | O mais simples | Erra mais nas classes menores | 76,3% ± 3,3% |
| Random Forest | Word2Vec medio | Captura semantica | Perde contexto da frase | 74,8% ± 3,3% |
| XGBoost | Word2Vec medio | Captura semantica | Perde contexto da frase | 73,3% ± 3,2% |

---

## Pipeline

```
Dados brutos (frases de noticias financeiras)
  |
  v
Pre-processamento (tokenizacao, limpeza, normalizacao)
  |
  v
Engenharia de Atributos
  |-- TF-IDF, 1 e 2 palavras (esparso, interpretavel)
  |-- Word2Vec de 100 dimensoes (embeddings densos)
  |-- BERT Tokenizer (subword, contextual)
  |
  v
Modelagem
  |-- SVM linear, Logistic Regression e Naive Bayes + TF-IDF
  |-- Random Forest e XGBoost + Word2Vec
  |-- BERT e FinBERT fine-tuned
  |
  v
Avaliacao (Acuracia e F1-macro com IC 95%, McNemar, Matriz de Confusao)
  |
  v
Analise de Erros + Interpretabilidade (LIME)
```

---

## Tecnicas Utilizadas

- **Pre-processamento:** remocao de stopwords, lematizacao, limpeza com regex
- **Vetorizacao:** TF-IDF (n-grams), Word2Vec (Gensim), BERT tokenizer
- **Validacao cruzada:** Stratified K-Fold (5 folds) com metricas por fold
- **Comparacao:** 3 sementes por modelo neural ou com Word2Vec, bootstrap e teste de McNemar nas mesmas frases
- **Interpretabilidade:** LIME para explicacao local de predicoes
- **Desbalanceamento:** divisao estratificada e F1-macro, que da o mesmo peso as tres classes

---

## Tecnologias

| Categoria | Tecnologias |
|-----------|-------------|
| NLP Classico | NLTK, scikit-learn (TF-IDF) |
| Embeddings | Gensim (Word2Vec) |
| Transformers | HuggingFace Transformers, PyTorch |
| Visualizacao | Matplotlib, Seaborn, WordCloud |
| Qualidade | pytest, black, isort, flake8, GitHub Actions |

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

> Interessado no codigo-fonte ou em uma demonstracao? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
