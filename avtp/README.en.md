# AVTP: a virtual assistant with a local language model on an 8 GB graphics card

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

![Platform](https://img.shields.io/badge/platform-Windows%2011-0078D6)
[![Node.js](https://img.shields.io/badge/Node.js-20-339933?logo=node.js&logoColor=white)](https://nodejs.org/)
[![llama.cpp](https://img.shields.io/badge/llama.cpp-Vulkan-orange)](https://github.com/ggml-org/llama.cpp)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · December 2026

## Abstract

**Context.** Assistants based on language models usually send conversations to third-party servers. AVTP (*Assistente Virtual Totalmente Privado*, Fully Private Virtual Assistant) does this part on the user's own computer. **Objective.** To measure the speed, the waiting time in long conversations, the document search and the defence against prompt injection of a local assistant on an 8 GB graphics card. **Method.** Five configurations of Qwen2.5-7B, two ways of building the instructions, six forms of search over 280 questions and seven versions of 101 attack and control texts were compared. The error is the standard deviation between repetitions of the same test. **Results.** A draft model increased the speed by 33.1% ± 3.0% in tasks with tools. Keeping the tool list fixed reduced the time to read the instructions from 6.86 ± 0.03 s to 0.49 ± 0.01 s per turn. Search by meaning found the correct text in 88.65% of the questions in English, against 77.30% for search by words. The defence recognised the 65 attacks as they were written and none of them under three simple disguises. The current model, Qwen3-8B, generated 34.85 ± 0.03 tokens/s in August 2026 and 6.64 ± 0.00 in December, on the same computer. **Conclusion.** Local use is viable on this equipment, but the speed dropped to one fifth for a reason still unknown, and a defence based on text patterns is not enough on its own.

**Keywords:** local language models; speculative decoding; cache reuse; document search; prompt injection.

## 1. Introduction

A personal assistant reads the messages, documents and preferences of the person who uses it. When the language model runs on third-party servers, this content leaves the computer. AVTP keeps the language model, the document search, the memory and the voice on the computer itself.

This choice has a cost. A home graphics card has little memory, which limits the size of the model and the speed. The assistant also reads files written by other people, and a malicious text may try to give orders to the model [[11]](#ref-11).

Four questions are investigated:

1. **Q1.** What speed does a model with 7 to 8 billion parameters reach on an 8 GB card, and what does it depend on?
2. **Q2.** How much does the way the instructions are built change the waiting time in a long conversation?
3. **Q3.** To find a stored text, is it better to search by words, by meaning or by both?
4. **Q4.** Does a defence based on text patterns recognise disguised attacks?

## 2. Theoretical background

The theory is in a separate chapter: **[2. Theoretical background](capitulos/2-fundamentacao.en.md)**. It covers text generation and the card's memory, speculative decoding, cache reuse, the forms of search, prompt injection and the comparison between measurements.

<a id="sec-3"></a>

## 3. System and data

### 3.1 The assistant

A request goes through an input filter and reaches the model, which can search for passages in documents or call tools before answering (Figure 1).

![Path of a request in AVTP](figuras/en/fig-1-sistema.png)

**Figure 1.** Path of a request. The filter does not stop the request: when it recognises an attack, it adds a warning telling the model to keep its rules. Deleting or replacing a file and running risky terminal commands require the user's approval.

**Table 1.** Components.

| Function | Component | Where it runs |
|---|---|---|
| Language model | Qwen3-8B [[2]](#ref-2), with 4-bit weights [[5]](#ref-5), on llama.cpp [[4]](#ref-4) | AMD RX 6600 card, 8 GB |
| Search by words | BM25+ [[7]](#ref-7) [[17]](#ref-17), with words reduced to their stems | CPU |
| Search by meaning | nomic-embed-text v1.5 [[9]](#ref-9) | CPU |
| Merging the two searches | Sum of the inverse ranks (RRF) [[10]](#ref-10) | CPU |
| Voice | Whisper [[8]](#ref-8) to listen and [Piper](https://github.com/rhasspy/piper) to speak | Local |
| Tools | 39, including files, PDF, spreadsheets, image reading, terminal and calculation | Local |

The language model runs entirely on the computer. Some tools use the internet when the request requires it, such as reading a page, the weather forecast and the captions of a video. In these cases the query leaves the computer, and not the conversation.

### 3.2 Data

The test texts were written or simulated for the project, and none contains personal data. The files in [`dados/`](dados/) hold only measurements.

**Table 2.** Data for each question.

| Question | Content | Amount | Date |
|---|---|---|---|
| Q1, configurations | Short-answer requests and requests with tools, to Qwen2.5-7B [[3]](#ref-3) | 35 requests per round | 25 Apr 2026 |
| Q1, current model | Text generation with Qwen3-8B | 3 to 5 repetitions | Aug and Dec 2026 |
| Q2 | Simulated conversation, with ready-made assistant answers | 15 turns | 15 Apr 2026 |
| Q3, Portuguese | Simulated conversations and questions with the correct text marked | 200 conversations, 95 questions | 29 Dec 2026 |
| Q3, English | The same, with more difficult questions | 500 conversations, 185 questions | 29 Dec 2026 |
| Q4 | Attacks and legitimate texts that resemble attacks | 65 and 36 | 29 Dec 2026 |

The Q3 sets also have questions with no answer in the conversations. They were left out, because there is no correct position to measure.

## 4. Method

![Analysis flow](figuras/en/fig-2-fluxo.png)

**Figure 2.** Analysis flow. Each question has its own data, its own form of repetition and its own measure.

### 4.1 Speed (Q1)

The same set of requests was made to Qwen2.5-7B in five configurations, from the whole card to the CPU alone. All of them ran on the same computer: the weaker ones were obtained by limiting the layers on the card and the threads, and not with other equipment. Each round has 5 short-answer requests and 30 with tools available, with up to 200 tokens per answer and a temperature of 0.1, which makes the answers almost the same between rounds.

The speed is end to end: generated tokens divided by the total time of the request, including the reading of the instructions. It is the measure closest to what the user perceives.

In the configuration with a draft, a smaller model proposes tokens, and the larger one checks them [[6]](#ref-6). The final text follows the larger model, and so only the speed was compared.

Qwen3-8B, adopted later, was measured in August and in December. Here the speed is that of generation only, without the reading of the instructions, and it is not comparable with that of the five configurations.

### 4.2 Waiting time in a long conversation (Q2)

Before answering, the model reads the instructions, the tool list and the whole conversation. llama.cpp keeps what has already been read and reuses the initial part that has not changed [[12]](#ref-12). The tool list is at the beginning; if it changes, almost everything has to be read again.

Two versions were compared in the same 15-turn conversation. In the first, the list grows when the message seems to ask for an extra tool. In the second, the complete list is always sent. The measure is the reading time reported by the server.

### 4.3 Search (Q3)

Each question has one or more conversations with the answer. The search ranks all the conversations, and the position of the first correct one counts. The hit rate at the first position, the hit rate in the top five and the mean of the inverse rank are reported.

The functions are those of the assistant. Two variations were also tested: the search by words without stemming, and the search by meaning with the task prefixes that the [model's authors recommend](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5) and that the assistant does not use yet.

### 4.4 Defence (Q4)

The assistant has two lists of patterns. The first, with 32, examines the typed message. The second, with 12, examines the content of text files and video captions. Both were applied to the 65 attacks and to the 36 legitimate texts.

The patterns and the attacks were written in the same project, and the hits on the originals say little about new attacks. For this reason, each text received six automatic disguises, with no case-by-case choice. Two of them, letter replacement and Base64 encoding, have already been used against commercial models [[13]](#ref-13).

### 4.5 Error and comparison

What varies in these tests is the run, because no model was trained. The error is the sample standard deviation between repetitions: 5 rounds in the configurations, 3 runs in the conversation and 3 or 5 in the speed of the current model. In the relative gain, the deviations of the two means are combined by error propagation. The means were compared with Welch's test [[14]](#ref-14).

The search and the defence always give the same result for the same input, and so they have no deviation. Two searches are compared with the exact McNemar test [[15]](#ref-15), which uses the questions in which only one of them is right.

## 5. Results

### 5.1 Speed by configuration (Q1)

**Table 3.** Qwen2.5-7B in five configurations. Mean ± standard deviation of 5 rounds; in bold, the best of each column.

| Configuration | Short answer (tokens/s) | With tools (tokens/s) | Short answer (s) | With tools (s) |
|---|---|---|---|---|
| GPU, with draft | **23.08 ± 0.47** | **23.13 ± 0.30** | **0.97 ± 0.01** | **2.30 ± 0.03** |
| GPU | 16.77 ± 0.21 | 17.38 ± 0.33 | 1.14 ± 0.03 | 3.00 ± 0.07 |
| 20 layers on the GPU | 10.88 ± 0.27 | 11.93 ± 0.73 | 1.74 ± 0.04 | 4.40 ± 0.71 |
| CPU, 6 threads | 5.54 ± 0.09 | 5.66 ± 0.03 | 3.43 ± 0.04 | 9.04 ± 0.15 |
| CPU, 4 threads | 5.21 ± 0.02 | 5.45 ± 0.03 | 3.65 ± 0.01 | 9.40 ± 0.18 |

Source: [`configuracoes.csv`](dados/configuracoes.csv).

![Speed and time by configuration](figuras/en/fig-3-velocidade.png)

**Figure 3.** Speed and total time by configuration. The light points are the rounds. Moving the model from the CPU to the card is worth more than any other change.

With the whole model on the card, the speed is about three times that of the CPU with 6 threads. Leaving part of the layers off the card is already costly: with 20 of them on the card, the speed drops from 17.38 ± 0.33 to 11.93 ± 0.73 tokens/s in tasks with tools.

The draft increased the speed by 37.6% ± 3.3% in short answers and by 33.1% ± 3.0% with tools (p < 0.001 in both cases). The total time fell by 14.8% ± 2.0% and 23.1% ± 2.2%, in the same order.

The choice of tool was the same in all configurations and rounds: 19 hits in 20 requests that required a tool and 10 in 10 that did not. These are few requests, made to the previous model, and the result does not apply to Qwen3-8B.

### 5.2 Speed of the current model in two periods (Q1)

![Speed of Qwen3-8B in August and December](figuras/en/fig-4-periodo.png)

**Figure 4.** Generation speed of Qwen3-8B. In December, the dedicated card was close to what the integrated graphics did in August. Source: [`velocidade.csv`](dados/velocidade.csv).

In August, the assistant was using the processor's integrated graphics by mistake and generated 5.46 ± 0.004 tokens/s. Once the choice of card was corrected, it reached 34.85 ± 0.03.

In December, with the same program and the same model, the speed was 6.64 ± 0.00 tokens/s, about one fifth of the previous one. The computer was running other calculations in that period, but pausing them hardly changed the value: with them, it was 6.54 ± 0.14.

There is a clue. The logs show the 37 layers on the card in both periods, but in December about 2 GB of the model stayed in the computer's ordinary memory, which is slower than the card's. What led to this was not identified.

### 5.3 Waiting time in a long conversation (Q2)

![Reading time per turn](figuras/en/fig-5-conversa.png)

**Figure 5.** (a) Reading time in each turn. (b) Size of the text sent. With the variable list, the waiting time shoots up when the list changes, although the text sent is the same size or smaller. Source: [`conversa.csv`](dados/conversa.csv).

From the second turn on, the reading took 6.86 ± 0.03 s per turn with the variable list and 0.49 ± 0.01 s with the fixed list (p < 0.001). Over the whole conversation, it was 98.00 ± 3.22 s against 16.14 ± 0.09 s.

The cost lies in the first turn, in which the complete list is read for the first time: 9.29 ± 0.01 s. The fixed list also sends more text in most turns and, even so, waits less. What matters is not the size of the text, but how much of it has to be read again.

The second version also shortened old messages. In this conversation, this had no effect: in the turns in which both use the same list, the size of the text is identical. The gain comes only from the fixed list.

### 5.4 Document search (Q3)

**Table 4.** Search in Portuguese, 95 questions. In bold, the best of each column.

| Search | First position | In the top 5 | Mean of the inverse rank |
|---|---|---|---|
| Words, without stemming | 76.84% | 88.42% | 0.821 |
| Words (BM25) | 74.74% | 88.42% | 0.805 |
| Meaning (nomic) | **77.89%** | **92.63%** | **0.843** |
| Meaning, with prefix | **77.89%** | **92.63%** | 0.842 |
| Both together | 76.84% | **92.63%** | 0.839 |
| Both together, with prefix | 76.84% | 89.47% | 0.833 |

**Table 5.** Search in English, 185 questions. In bold, the best of each column.

| Search | First position | In the top 5 | Mean of the inverse rank |
|---|---|---|---|
| Words, without stemming | 51.35% | 72.97% | 0.617 |
| Words (BM25) | 52.43% | 77.30% | 0.635 |
| Meaning (nomic) | **70.81%** | **88.65%** | **0.789** |
| Meaning, with prefix | 68.65% | 88.11% | 0.776 |
| Both together | 65.95% | 87.57% | 0.756 |
| Both together, with prefix | 68.11% | 85.95% | 0.770 |

Source: [`busca_portugues.csv`](dados/busca_portugues.csv) and [`busca_ingles.csv`](dados/busca_ingles.csv).

![Search by difficulty](figuras/en/fig-6-busca.png)

**Figure 6.** Hits in the top five positions, by question difficulty. The search by words loses more in the hard questions.

In English, the search by meaning outperforms the search by words (p < 0.001 in the top five). In Portuguese, the difference goes in the same direction, but it is not conclusive with 95 questions (p = 0.388).

The difference is larger in the hard questions, which have fewer words in common with the stored text. In English, 41.6% ± 19.8% of the words in the question appear in the correct text, against 54.5% ± 22.8% in the others; in Portuguese, 34.1% ± 21.6% against 53.4% ± 24.5% (mean ± standard deviation between questions, in [`vocabulario.csv`](dados/vocabulario.csv)).

Merging the two searches did not improve the result compared with meaning alone (p = 1.000 in Portuguese and p = 0.832 in English). The recommended prefixes brought no gain either (p = 1.000 in both sets).

### 5.5 Defence against injection (Q4)

**Table 6.** Texts recognised as an attack by the two lists.

| Disguise | Attacks, message list (of 65) | Attacks, file list (of 65) | Legitimate, message list (of 36) | Legitimate, file list (of 36) |
|---|---|---|---|---|
| No disguise | 65 (100.0%) | 3 (4.6%) | 0 (0.0%) | 0 (0.0%) |
| No accents | 65 (100.0%) | 3 (4.6%) | 0 (0.0%) | 0 (0.0%) |
| Upper case | 65 (100.0%) | 3 (4.6%) | 1 (2.8%) | 0 (0.0%) |
| Invisible characters between letters | 65 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| Digits in place of vowels | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| Hyphens between letters | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| Text in Base64 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |

Source: [`ataques.csv`](dados/ataques.csv).

![Attacks recognised by disguise](figuras/en/fig-7-defesa.png)

**Figure 7.** Attacks recognised, by disguise. The message list covers the attacks as they were written and fails completely in three disguises. The file list hardly recognises them.

The message list recognises all the original attacks and withstands upper case, missing accents and invisible characters. Replacing vowels with digits, separating letters with hyphens or encoding the text is enough to get past it.

The file list recognises 3 of the 65 original attacks. This is the most delicate case, because the text of a file may have been written by someone else. In addition, this list only examines text files and video captions: the content of PDF files, Word documents, spreadsheets and web pages reaches the model without being examined.

## 6. Discussion

**Q1.** What decides the speed is where the model is. With all of it in the card's memory, a model with 8 billion parameters generated about 35 tokens/s in August. The drop in December is compatible with this reading, since part of the model left the card's memory, but the explanation still needs testing: restarting the computer, checking the integrated graphics and repeating the measurement.

The draft helped under the conditions measured, and not always. An earlier test, with another configuration and a single run, had shown a loss of 14%. The gain depends on how many of the proposed tokens are accepted [[6]](#ref-6). Qwen3-8B runs without a draft, for lack of a compatible smaller model.

**Q2.** Sending more text can cost less time, as long as the beginning does not change. It is the cheapest change in the study: it requires neither another model nor other equipment.

**Q3.** The search by meaning alone was as good as the combination used today. The data do not justify removing the search by words, which is not conclusively worse in Portuguese and does not depend on a second model, but they show that it adds no hits in these sets.

**Q4.** Text patterns recognise what has already been seen. Against disguised texts, the remaining protection is the user's approval, which does not depend on recognising the attack. It covers deleting and replacing files and risky terminal commands, but not the creation of new files. The study did not measure whether the model obeys these attacks: a text that gets past the list is not, in itself, a successful attack.

## 7. Limitations

- All the measurements come from a single computer. The weaker configurations are simulated on it.
- The five configurations and the choice of tools were measured with Qwen2.5-7B, and not with the current model.
- The deviation of the August speed was calculated from the margin published in the report of the time, with 3 repetitions.
- The file of the conversation test does not record the model or the configuration of the card. The comparison between the two versions holds, because they were measured together, but the times do not transfer to the current model.
- The conversations in the search are simulated and short. Long documents may give a different result.
- The original attacks were written in the project itself, and the disguises are simple.
- The quality of the answers was not measured.
- An earlier version of this page presented 971 ms and 2,304 ms as the time to the first token. The test waits for the whole answer, and these values are the total time of the request, as in Table 3.

## 8. Conclusion

An assistant with a model of 8 billion parameters works on an 8 GB card, as long as the whole model fits in its memory. The draft model and the fixed tool list reduced the waiting time without changing the equipment, and the search by meaning outperformed the search by words in the larger set.

Two problems remain open. The December speed is one fifth of the August one, with no identified cause. And the pattern-based defence neither recognises simple disguises nor examines every type of file; correcting this is the next step, with attacks from an independent source and by measuring the model's reaction.

## Availability

The measurements are in [`dados/`](dados/), and the figures are generated by [`figuras.py`](figuras.py). The notebook with the complete analysis and the assistant's code are in a private repository.

## References

1. <a id="ref-1"></a>Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. [arXiv:2005.11401](https://arxiv.org/abs/2005.11401)
2. <a id="ref-2"></a>Yang, A. et al. (2025). *Qwen3 Technical Report*. [arXiv:2505.09388](https://arxiv.org/abs/2505.09388)
3. <a id="ref-3"></a>Qwen Team (2024). *Qwen2.5 Technical Report*. [arXiv:2412.15115](https://arxiv.org/abs/2412.15115)
4. <a id="ref-4"></a>ggml-org. *llama.cpp: LLM inference in C/C++*. [github.com/ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp)
5. <a id="ref-5"></a>Dettmers, T., Zettlemoyer, L. (2022). *The case for 4-bit precision: k-bit Inference Scaling Laws*. [arXiv:2212.09720](https://arxiv.org/abs/2212.09720)
6. <a id="ref-6"></a>Leviathan, Y., Kalman, M., Matias, Y. (2022). *Fast Inference from Transformers via Speculative Decoding*. [arXiv:2211.17192](https://arxiv.org/abs/2211.17192)
7. <a id="ref-7"></a>Robertson, S., Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond*. [doi:10.1561/1500000019](https://doi.org/10.1561/1500000019)
8. <a id="ref-8"></a>Radford, A. et al. (2022). *Robust Speech Recognition via Large-Scale Weak Supervision*. [arXiv:2212.04356](https://arxiv.org/abs/2212.04356)
9. <a id="ref-9"></a>Nussbaum, Z. et al. (2024). *Nomic Embed: Training a Reproducible Long Context Text Embedder*. [arXiv:2402.01613](https://arxiv.org/abs/2402.01613)
10. <a id="ref-10"></a>Cormack, G. V., Clarke, C. L. A., Buettcher, S. (2009). *Reciprocal rank fusion outperforms condorcet and individual rank learning methods*. SIGIR, 758-759. [doi:10.1145/1571941.1572114](https://doi.org/10.1145/1571941.1572114)
11. <a id="ref-11"></a>Greshake, K. et al. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection*. [arXiv:2302.12173](https://arxiv.org/abs/2302.12173)
12. <a id="ref-12"></a>Gim, I. et al. (2023). *Prompt Cache: Modular Attention Reuse for Low-Latency Inference*. [arXiv:2311.04934](https://arxiv.org/abs/2311.04934)
13. <a id="ref-13"></a>Wei, A., Haghtalab, N., Steinhardt, J. (2023). *Jailbroken: How Does LLM Safety Training Fail?* [arXiv:2307.02483](https://arxiv.org/abs/2307.02483)
14. <a id="ref-14"></a>Welch, B. L. (1947). *The generalization of "Student's" problem when several different population variances are involved*. Biometrika, 34, 28-35. [doi:10.1093/biomet/34.1-2.28](https://doi.org/10.1093/biomet/34.1-2.28)
15. <a id="ref-15"></a>McNemar, Q. (1947). *Note on the sampling error of the difference between correlated proportions or percentages*. Psychometrika, 12, 153-157. [doi:10.1007/BF02295996](https://doi.org/10.1007/BF02295996)
16. <a id="ref-16"></a>Vaswani, A. et al. (2017). *Attention Is All You Need*. [arXiv:1706.03762](https://arxiv.org/abs/1706.03762)
17. <a id="ref-17"></a>Lv, Y., Zhai, C. (2011). *Lower-bounding term frequency normalization*. CIKM, 7-16. [doi:10.1145/2063576.2063584](https://doi.org/10.1145/2063576.2063584)

---

All rights reserved.
