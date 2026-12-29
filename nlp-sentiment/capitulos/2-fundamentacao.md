[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →

# 2. Fundamentação teórica

Este capítulo reúne os conceitos usados no artigo: o sentimento em textos financeiros, as três formas de transformar texto em números, o ajuste de redes pré-treinadas, o preparo do texto, as métricas e a comparação entre treinamentos.

## 2.1 Sentimento em textos financeiros

A análise de sentimento atribui a um texto uma polaridade: negativa, neutra ou positiva. Em finanças, a pergunta é o efeito provável da notícia para quem investe, e não o tom da escrita [[1]](../README.md#ref-1).

O vocabulário também muda. Palavras como *liability* (passivo) e *tax* (imposto) são negativas em dicionários gerais e neutras em relatórios de empresas [[3]](../README.md#ref-3). Muitas vezes o sentido depende da combinação: "o lucro subiu" é boa notícia, e "o prejuízo subiu" é má, com o mesmo verbo. Um modelo que lê palavras isoladas não separa os dois casos.

## 2.2 Contagem de termos: TF-IDF

A forma mais simples de representar um texto é contar os seus termos e ignorar a ordem. O TF-IDF pondera a contagem: um termo vale mais quando aparece no texto e menos quando aparece em muitos textos [[4]](../README.md#ref-4). Com *tf* ocorrências do termo *t* no texto *d*, *N* textos de treino e *n<sub>t</sub>* textos que contêm o termo:

```math
w_{t,d} = \left(1 + \ln \mathit{tf}_{t,d}\right)\left(\ln\frac{1 + N}{1 + n_t} + 1\right)
```

O vetor é depois dividido pela sua norma, para que textos longos e curtos sejam comparáveis. Pares de palavras vizinhas, como *profit rose*, também entram como termos e recuperam parte da ordem.

O resultado tem milhares de colunas, quase todas nulas. Nesse caso, separadores lineares funcionam bem, e o SVM lida com muitas variáveis sem exigir uma seleção prévia [[5]](../README.md#ref-5).

## 2.3 Vetores de palavras: Word2Vec

O Word2Vec aprende um vetor para cada palavra a partir das palavras vizinhas, de modo que palavras usadas em contextos parecidos fiquem próximas [[6]](../README.md#ref-6). O texto é representado aqui pela média dos vetores das suas palavras.

Há dois limites. Cada palavra tem um único vetor, seja qual for a frase, e a média descarta a ordem. Além disso, bons vetores exigem muito texto. Neste estudo, eles são aprendidos só com as frases de treino.

## 2.4 Redes pré-treinadas: BERT e FinBERT

O *Transformer* calcula a representação de cada palavra a partir de todas as outras do texto, com pesos de atenção aprendidos [[7]](../README.md#ref-7). O vetor de uma palavra passa, assim, a depender da frase.

O BERT é uma rede desse tipo, treinada primeiro para prever palavras escondidas em livros e na Wikipédia, sem rótulos [[8]](../README.md#ref-8). Depois, uma camada de saída é acrescentada, e a rede inteira é ajustada à tarefa com os exemplos rotulados. O conhecimento da língua vem do pré-treinamento, e poucos exemplos bastam para o ajuste.

O FinBERT usa a mesma arquitetura, com o pré-treinamento feito em relatórios de empresas, transcrições de teleconferências de resultados e análises financeiras [[9]](../README.md#ref-9) [[10]](../README.md#ref-10). Continuar o pré-treinamento em textos da área costuma melhorar o resultado em tarefas dessa área [[11]](../README.md#ref-11).

O ajuste depende do sorteio dos pesos da camada de saída e da ordem dos exemplos. Com poucos dados, a troca da semente muda o resultado [[12]](../README.md#ref-12), e um único treinamento não basta para comparar modelos.

## 2.5 Preparo do texto

O preparo clássico reduz o vocabulário: retira números e pontuação, elimina palavras muito comuns (*stopwords*) e troca cada palavra pela forma de dicionário (lematização). A redução pode descartar informação. Listas prontas de *stopwords* pioraram a análise de sentimento em estudo com seis bases do Twitter [[13]](../README.md#ref-13). A lista em inglês da biblioteca NLTK, usada aqui, contém *up*, *down*, *above* e *below*, que indicam direção.

As redes pré-treinadas recebem o texto original, porque aprenderam a língua com as palavras comuns presentes.

## 2.6 Classes desbalanceadas

Quando uma classe domina, o modelo acerta mais ao favorecê-la. Uma correção é dar a cada exemplo um peso inversamente proporcional ao tamanho da sua classe [[14]](../README.md#ref-14). Com *N* exemplos, *K* classes e *n<sub>c</sub>* exemplos da classe *c*:

```math
\omega_c = \frac{N}{K \, n_c}
```

## 2.7 Termos associados a cada classe

A comparação de frequências simples favorece palavras raras, que aparecem uma ou duas vezes em uma classe só. O método de Monroe, Colaresi e Quinn compara a razão de chances de cada termo entre dois grupos, depois de somar às contagens uma frequência de base, e divide o resultado pela sua incerteza [[15]](../README.md#ref-15). O escore *z* é alto quando o termo é mais frequente na classe e há ocorrências suficientes para afirmá-lo.

## 2.8 Métricas

**Acurácia.** Proporção de textos classificados corretamente. Com classes desiguais, responder sempre a maior já dá um valor alto, e esse valor serve de referência.

**F1-macro.** Para cada classe, a precisão é a proporção de acertos entre as previsões dessa classe, e o *recall*, a proporção dos seus textos que foram reconhecidos. O F1 é a média harmônica dos dois. O F1-macro é a média simples entre as classes, em que as menores pesam tanto quanto a maior [[16]](../README.md#ref-16):

```math
F_{1,\text{macro}} = \frac{1}{K}\sum_{c=1}^{K} \frac{2\,VP_c}{2\,VP_c + FP_c + FN_c}
```

**Calibração.** Um modelo é calibrado quando acerta 90% das vezes em que atribui 90% de probabilidade à resposta. Redes profundas tendem a ser mais confiantes do que deveriam [[17]](../README.md#ref-17).

## 2.9 Comparação entre modelos

Os treinamentos da validação cruzada compartilham a maior parte das frases. O teste *t* comum supõe amostras independentes e, aqui, apontaria diferenças falsas com frequência maior que a nominal. A correção de Nadeau e Bengio aumenta a variância pela razão entre os tamanhos de avaliação e de treino [[18]](../README.md#ref-18). Com *k* diferenças de média *d̄* e variância *s²*:

```math
t = \frac{\bar{d}}{\sqrt{\left(\dfrac{1}{k} + \dfrac{n_{\text{avaliação}}}{n_{\text{treino}}}\right) s^2}}
```

Quando são feitas várias comparações, cresce a chance de ao menos uma parecer significativa por acaso. O ajuste de Holm controla essa chance [[19]](../README.md#ref-19).

Dois modelos finais, medidos nas mesmas frases, são comparados pelo teste de McNemar, que considera só as frases em que um acerta e o outro erra [[20]](../README.md#ref-20).

---

[Artigo](../README.md) · [3. Dados](../README.md#sec-3) →
