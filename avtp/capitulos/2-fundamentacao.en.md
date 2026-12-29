[Article](../README.en.md) · [3. System and data](../README.en.md#sec-3) →

# 2. Theoretical background

This chapter gathers the concepts used in the article: text generation and the card's memory, speculative decoding, cache reuse, document search, prompt injection and the comparison between measurements.

## 2.1 Text generation and the card's memory

A language model of the *Transformer* type generates one token at a time, and each new token depends on all the previous ones [[16]](../README.en.md#ref-16). The time of a request therefore has two parts: the reading of the instructions, in which many tokens are processed together, and the generation, in which they come out one by one:

```math
t_{\text{total}} = t_{\text{reading}} + \frac{n_{\text{generated}}}{v_{\text{generation}}}
```

The end-to-end speed divides the generated tokens by the total time. It is always lower than the generation speed, and the difference grows when the answer is short.

For each generated token, the model's weights are read from memory. If they are all in the card's memory, the reading is fast. If part of them stays in the computer's ordinary memory, each token waits for it, and a small fraction off the card already reduces the speed a lot.

To fit in 8 GB, the weights are stored with fewer bits. With 4 bits per weight, the loss of quality is usually small for the space saved [[5]](../README.en.md#ref-5).

## 2.2 Speculative decoding

In speculative decoding, a small model proposes some tokens, and the large model checks them all at once [[6]](../README.en.md#ref-6). The accepted ones are kept; at the first rejected one, the large model takes over. The acceptance rule guarantees that the text follows the distribution of the large model.

If each proposed token is accepted with probability α and γ are proposed at a time, the expected number of tokens per step of the large model is:

```math
E = \frac{1 - \alpha^{\gamma + 1}}{1 - \alpha}
```

The gain therefore depends on how much the two models agree and on the cost of the small one. With little agreement, the method may even slow things down.

## 2.3 Cache reuse

When reading the instructions, the model computes intermediate values for each token. As each one depends only on the previous ones, the values at the beginning of the text remain valid as long as the beginning does not change. The server keeps them and, in the next request, only processes what comes after the first difference [[12]](../README.en.md#ref-12).

In an assistant, the beginning holds the instructions and the tool list, and the conversation comes afterwards. A change in the list invalidates everything that follows it, including the whole conversation.

## 2.4 Document search

A small model stores little knowledge and knows nothing about the user's files. Retrieval-augmented generation looks for passages related to the question and gives them to the model along with it [[1]](../README.en.md#ref-1).

**By words.** For each term of the question, BM25 adds a weight that is larger when the term is rare in the set and when it is repeated in the document, with a discount for long documents [[7]](../README.en.md#ref-7):

```math
s(q, d) = \sum_{t \in q \cap d} \ln\!\left(1 + \frac{N - n_t + 0.5}{n_t + 0.5}\right) \left(\frac{f_{t,d}\,(k_1 + 1)}{f_{t,d} + k_1\left(1 - b + b\,\frac{|d|}{\bar{d}}\right)} + \delta\right)
```

*N* is the number of documents, *n* the number of those that contain the term, *f* the number of times it appears in the document, and the bars indicate the size of the document and the mean of the set. The term δ = 1 is that of BM25+, which prevents long documents from being penalised too much [[17]](../README.en.md#ref-17). The assistant uses *k*₁ = 1.2 and *b* = 0.75. Reducing words to their stems makes "meeting" and "meetings" count as the same term.

**By meaning.** A network turns each text into a vector, so that texts with a similar meaning are close to each other, even with different words [[9]](../README.en.md#ref-9). The closeness is the cosine of the angle between the vectors of the question and of the document.

**Both together.** The scores of the two searches have different scales. Merging by rank avoids the problem: each document adds up the inverse of its position in each list, with a constant *k* = 60 [[10]](../README.en.md#ref-10):

```math
\mathrm{RRF}(d) = \sum_{i} \frac{1}{k + r_i(d)}
```

## 2.5 Prompt injection

The model receives the system's rules, the user's request and the content of the files in a single text. There is no strict separation between order and data, and a file may carry a sentence written to be obeyed. This is indirect prompt injection [[11]](../README.en.md#ref-11).

A simple defence is to look for typical attack sentences with text patterns. It is fast and easy to understand, but it only recognises what was foreseen. Encoded texts or texts with replaced letters keep their meaning for the model and escape the pattern [[13]](../README.en.md#ref-13). For this reason, the defence also has to limit what the model can do without the user's approval.

## 2.6 Comparison between measurements

The same test, when repeated, gives slightly different values, because of the card's temperature, of other programs and of the random choice of tokens. The sample standard deviation between repetitions describes this variation. In the ratio between two independent means, the relative deviations are combined:

```math
\frac{\sigma_r}{r} = \sqrt{\left(\frac{\sigma_a}{\bar{a}}\right)^2 + \left(\frac{\sigma_b}{\bar{b}}\right)^2}
```

Welch's test compares two means without assuming that the variations are equal [[14]](../README.en.md#ref-14). For two searches evaluated on the same questions, the McNemar test considers only those in which one is right and the other is wrong [[15]](../README.en.md#ref-15). If the two are equivalent, these cases split in half.

---

[Article](../README.en.md) · [3. System and data](../README.en.md#sec-3) →
