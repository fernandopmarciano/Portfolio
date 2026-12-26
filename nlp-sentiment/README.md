# NLP Sentiment Analyzer

> Analise de sentimento financeiro multi-abordagem: do TF-IDF classico ao FinBERT, com comparacao sistematica de 4 niveis de complexidade e exportacao de features para integracao cross-project.
>
> **O FinBERT ajustado acerta 93,8% ± 0,1% [92,0; 95,4] das sentencas de teste, contra 83,1% [80,1; 85,7] do SVM com TF-IDF.**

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

Teste com 691 sentencas que os modelos nao viram no treino (2.762 sentencas). Entre colchetes, o intervalo de confianca de 95%.

| Modelo | Acuracia no teste | F1-macro no teste | Diferenca para o SVM | Acuracia no 5-fold |
|--------|-------------------|-------------------|----------------------|--------------------|
| **FinBERT fine-tuned** | 93,8% ± 0,1% [92,0; 95,4] | 0,923 ± 0,001 [0,899; 0,944] | +10,7 pp [7,9; 13,6] | 92,9% ± 0,9% [91,8; 94,0] |
| BERT fine-tuned | 93,4% ± 0,2% [91,6; 95,1] | 0,921 ± 0,0004 [0,897; 0,942] | +10,3 pp [7,3; 13,3] | 92,7% ± 1,0% [91,4; 93,9] |
| SVM linear + TF-IDF | 83,1% [80,1; 85,7] | 0,753 [0,707; 0,794] | referencia | 82,2% ± 1,1% [80,9; 83,6] |
| Logistic Regression + TF-IDF | 82,1% [79,0; 84,7] | 0,730 [0,684; 0,774] | −1,0 pp [−2,9; 0,9] | 77,9% ± 0,9% [76,9; 79,0] |
| Naive Bayes + TF-IDF | 76,3% [73,0; 79,3] | 0,579 [0,530; 0,627] | −6,8 pp [−9,6; −3,9] | 73,6% ± 1,4% [71,8; 75,4] |
| Random Forest + Word2Vec | 74,8% ± 0,7% [71,5; 78,0] | 0,593 ± 0,008 [0,547; 0,638] | −8,3 pp [−11,3; −5,3] | 71,3% ± 2,8% [67,8; 74,7] |
| XGBoost + Word2Vec | 73,3% ± 0,8% [70,1; 76,5] | 0,581 ± 0,019 [0,534; 0,625] | −9,7 pp [−12,8; −6,8] | 71,2% ± 2,0% [68,8; 73,7] |
| *Responder sempre "neutro"* | 62,1% [58,4; 65,6] | 0,255 [0,246; 0,264] | −21,0 pp [−24,6; −17,2] | — |

No teste, o ± e o desvio entre 3 sementes de treino; os modelos com TF-IDF foram medidos uma vez. No 5-fold, feito so com as sentencas de treino, e o desvio entre os folds.

- **BERT e FinBERT acertam cerca de 10 pontos a mais que o SVM** nas mesmas sentencas (McNemar, p < 0,001 nas tres sementes).
- **BERT e FinBERT empatam:** a diferenca entre eles e de +0,4 pp [−1,0; 1,8]. O pre-treino em textos financeiros nao trouxe ganho mensuravel aqui.
- **Word2Vec fica abaixo do TF-IDF**, provavelmente porque os vetores sao treinados so com estas 2.762 sentencas.

### Matriz de confusao (FinBERT)

Semente de acuracia mediana. O percentual e sobre as 691 sentencas do teste, entao a matriz inteira soma 100%.

| | Previu negativo | Previu neutro | Previu positivo |
|---|---|---|---|
| **Negativo** (84) | **76 [69; 80] (11,0% [10,0; 11,6])** | 5 [2; 11] (0,7% [0,3; 1,6]) | 3 [1; 8] (0,4% [0,1; 1,2]) |
| **Neutro** (429) | 2 [1; 7] (0,3% [0,1; 1,0]) | **414 ± 7 (59,9% ± 1,1%)** | 13 ± 7 (1,9% ± 1,0%) |
| **Positivo** (178) | 5 [2; 11] (0,7% [0,3; 1,7]) | 15 ± 7 (2,2% ± 1,1%) | **158 ± 8 (22,9% ± 1,2%)** |

Perto de zero ou do total da classe o erro nao e simetrico, e a celula traz [minimo; maximo] no lugar do ±.

O ganho esta nas classes menores: o FinBERT reconhece 90,5% [82,3; 95,1] das sentencas negativas e 88,8% [83,3; 92,6] das positivas; o SVM, 51,2% [40,7; 61,6] e 70,8% [63,7; 77,0]. 28 dos 43 erros do FinBERT sao entre neutro e positivo.

### Cuidados com estes numeros

- **O FinBERT mais baixado fica fora da tabela.** O `ProsusAI/finbert` acerta 95,5% [93,7; 96,8] sem nenhum ajuste, mas foi treinado neste mesmo dataset e ja viu as respostas. O FinBERT medido aqui parte do `yiyanghkust/finbert-pretrain`, que so leu textos financeiros sem rotulo.
- **Sentencas repetidas.** 15 das 691 sentencas de teste repetem uma do treino, mudando so numeros ou pontuacao. Sem elas, o FinBERT acerta 93,6% ± 0,1% [91,8; 95,3] e o SVM 82,8% [79,8; 85,5]: a comparacao nao muda.

---

## Abordagens Comparadas

| Modelo | Representacao | Vantagem | Limitacao | Acuracia no teste |
|--------|--------------|----------|-----------|-------------------|
| **FinBERT fine-tuned** | Domain-specific | Maior acuracia medida, empatado com o BERT | Requer GPU, ~440 MB | 93,8% ± 0,1% [92,0; 95,4] |
| **BERT fine-tuned** | Contextual | Le a frase inteira | Requer GPU, ~440 MB | 93,4% ± 0,2% [91,6; 95,1] |
| SVM linear | TF-IDF | Rapido, o melhor sem GPU | Ignora ordem das palavras | 83,1% [80,1; 85,7] |
| Logistic Regression | TF-IDF | Rapido, interpretavel | Ignora ordem das palavras | 82,1% [79,0; 84,7] |
| Naive Bayes | TF-IDF | O mais simples | Erra mais nas classes menores | 76,3% [73,0; 79,3] |
| Random Forest | Word2Vec medio | Captura semantica | Perde contexto da frase | 74,8% ± 0,7% [71,5; 78,0] |
| XGBoost | Word2Vec medio | Captura semantica | Perde contexto da frase | 73,3% ± 0,8% [70,1; 76,5] |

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
