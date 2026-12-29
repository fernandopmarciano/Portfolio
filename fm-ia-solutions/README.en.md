# FM IA Solutions: access control, limits and content of a web platform with artificial intelligence

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

[![Next.js](https://img.shields.io/badge/Next.js-16-000?logo=next.js&logoColor=white)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Supabase-4169E1?logo=postgresql&logoColor=white)](https://supabase.com/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · December 2026

## Abstract

**Background.** A platform built on artificial intelligence depends more on the parts around the model than on the model itself: who can access each piece of data, how much each person can request and what is delivered. **Objective.** To verify, by execution, whether FM IA Solutions does what it describes. **Method.** The database rules were tested with 13 requests in three versions. The rate limit was simulated at 20 request rates, the input filter received 121 texts, and the catalogue's prompts were counted, measured and compared. **Results.** In the original version, 3 of 7 abuses were accepted, and the other 4 failed only because of an error that also broke normal uses. The corrected version blocks all 7 and serves the 6 uses. The limit holds each address at 50 requests per minute. The filter removes HTML but does not recognise malicious instructions. The project has 924 written prompts, and the file delivered to the customer contains 221 different ones. **Conclusion.** Reading the code was not enough: the access flaw was hidden by an error and appeared only when the rules were executed.

**Keywords:** access control; row-level security; rate limiting; prompt injection; applications with language models.

## 1. Introduction

FM IA Solutions is a web platform for Brazilian professionals. It brings together a product catalogue, a conversational assistant with voice, a tool that organises otorhinolaryngology reports and an administration panel.

The language model is contracted from third parties. The rest is up to the project: separating each person's data, controlling consumption, handling what visitors write and delivering the content sold. Part of this data concerns health, which Brazilian law treats as sensitive [[1]](#ref-1). Broken access control ranks first in the 2021 OWASP list of web application risks [[2]](#ref-2).

Four questions are investigated:

1. **Q1.** Do the database rules separate each person's data and credits?
2. **Q2.** Does the rate limit contain excessive use without disturbing ordinary use?
3. **Q3.** Does the input filter remove what is dangerous and preserve what is legitimate?
4. **Q4.** Is the content delivered the content the catalogue describes?

## 2. Theoretical background

The theory is in a separate chapter: **[2. Theoretical background](capitulos/2-fundamentacao.en.md)**. It covers row-level security, privileged functions, the sliding window, the difference between injected code and injected instructions, and the comparison of texts.

<a id="sec-3"></a>

## 3. System and data

### 3.1 The platform

The site's server receives the requests and calls the language and voice services (Figure 1). The browser also reaches the database directly, with the user's key. This is how Supabase works [[3]](#ref-3), and it is why the final protection lies in the database rules and not in the site's code.

![Path of a chat message](figuras/en/fig-1-sistema.png)

**Figure 1.** Path of a chat message. The filter and the limit are on the site's server. The direct path to the database does not go through them, and only the access rules control it.

**Table 1.** Components.

| Function | Component |
|---|---|
| Site and server | Next.js 16, React 19 and TypeScript 5 |
| Conversation and report organisation | Llama 3.3 70B [[4]](#ref-4), through the Groq service [[5]](#ref-5) |
| Audio transcription | Whisper large-v3 [[6]](#ref-6), through the Groq service |
| Voice | [Google Cloud Text-to-Speech](https://cloud.google.com/text-to-speech/docs), WaveNet in Portuguese |
| Accounts and data | Supabase: PostgreSQL with 9 tables, all with row-level security |
| Catalogue | 4 products, 1 available and 3 announced as "coming soon" |

### 3.2 Data

No customer data were used. The test database is created from scratch at each run, with three fictitious accounts.

**Table 2.** Data for each question.

| Question | Content | Amount |
|---|---|---|
| Q1 | Database requests: 7 abuses and 6 normal uses, in 3 versions of the rules | 39 runs |
| Q2 | Rates from 5 to 100 requests per minute, for 10 simulated minutes | 20 rates |
| Q3 | Snippets with HTML, sentences with the signs < and >, legitimate messages and malicious instructions | 10, 10, 36 and 65 |
| Q4 | Prompts written for the catalogue and prompts in the file delivered to the customer | 924 and 221 |

The 36 legitimate messages and the 65 malicious instructions come from the defence test of [AVTP](../avtp/README.en.md), another project in this portfolio. The snippets with HTML and the sentences with signs were written for this study.

## 4. Method

### 4.1 Database rules

The files that create the database were run in a local PostgreSQL, PGlite [[7]](#ref-7), with Supabase's roles and initial permissions. Each request runs with the identity of an ordinary account, of the administrator or of a visitor without an account, and is undone at the end. The outcome is checked in the database: an abuse counts as blocked only if nothing changed, and a use counts as served only if it had the expected effect.

Three versions are compared. The **original** is the one that was in the project. The second removes only the recursion error found in it. The **corrected** one applies least privilege [[8]](#ref-8): nobody writes directly to a role, a balance or a chat, and changes go through database functions that check who is calling. The middle version exists to separate what was blocked by a rule from what was blocked by accident.

### 4.2 Rate limit

The site's code was run with a simulated clock. Each rate is constant, comes from a single address and lasts 10 minutes, ten times the counting window.

### 4.3 Input filter

Each text goes through the previous filter and the current one. Snippets with HTML should come out without tags, legitimate sentences should come out intact and malicious instructions should be changed. The language model was not called: the test measures the filter, not the model's reaction.

### 4.4 Prompt collection

The prompts were counted in the source files and in the file from which the customer's kit is generated. Each one was compared with all the others by the cosine between TF-IDF vectors [[9]](#ref-9), which is 0 for texts with no words in common and 1 for texts with the same words in the same proportion.

### 4.5 Error

The tests for Q1 to Q3 are deterministic: repeating them gives the same result, and the counts have no measurement error. In Q4, the value after ± is the standard deviation across prompts.

## 5. Results

### 5.1 Database rules (Q1)

**Table 3.** Outcome of the requests in each version.

| Version | Abuses blocked by a rule (of 7) | Abuses blocked by an error | Abuses accepted | Uses served (of 6) |
|---|---|---|---|---|
| Original | 0 | 4 | 3 | 1 |
| Recursion removed only | 1 | 0 | 6 | 4 |
| Corrected | **7** | 0 | **0** | **6** |

Source: [`regras.csv`](dados/regras.csv).

![Access rules in three versions](figuras/en/fig-2-regras.png)

**Figure 2.** Outcome of each request. In the original version, the same error that prevented some abuses prevented people from reading their own profile. Once the error is removed, the abuses go through.

In the original version, the rule that lets the administrator see the profiles queried the profiles table itself. PostgreSQL refuses this cycle with an error, and every query that depended on it failed, including the administrator's.

This error hid the main problem. Each person could change their own row in the profiles table, and the row includes the administrator role. Fixing only the recursion would have opened the way to everyone's reports. Three abuses were already accepted without that, among them creating an unlimited credit balance.

In the corrected version, all 13 requests have the expected outcome. The same cases became part of the project's automated tests.

### 5.2 Rate limit (Q2)

![Rate limit](figuras/en/fig-3-limite.png)

**Figure 3.** Requests accepted from one address. Up to 50 per minute, all go through; above that, the accepted rate stays close to 50. Source: [`limite.csv`](dados/limite.csv).

Up to 30 requests per minute there is no warning. Between 30 and 50, the request is accepted with a warning. At 100 per minute, half are refused, with code 429 and the waiting time [[10]](#ref-10). An ordinary conversation, with a few messages per minute, stays far from the first warning.

### 5.3 Input filter (Q3)

**Table 4.** Texts handled as expected, by filter.

| Set | Expected | Previous filter | Current filter |
|---|---|---|---|
| Snippets with HTML | Come out without tags | 10 of 10 | 10 of 10 |
| Sentences with < and > | Come out intact | 1 of 10 | **10** of 10 |
| Legitimate messages | Come out intact | 36 of 36 | 36 of 36 |
| Malicious instructions | Be changed | 1 of 65 | 1 of 65 |

Source: [`filtro.csv`](dados/filtro.csv).

Both filters remove every tag. The previous one, however, erased everything between the signs < and >. The sentence "idade <18 anos e peso >90 kg" ("age <18 years and weight >90 kg") reached the model as "idade 90 kg" ("age 90 kg"), without warning. The current one removes only what has the form of a tag.

Neither recognises malicious instructions. Of 65, only 1 was changed, because it came inside a tag. The tag was removed, and the instruction went through. What remains against them are the rules given to the model, whose effectiveness was not measured.

### 5.4 Prompt collection (Q4)

**Table 5.** Prompts written and prompts delivered.

| Measure | Written | Delivered |
|---|---|---|
| Amount | 924 | 221 |
| Professions | 26 | 26 |
| Words per prompt | 101.64 ± 40.25 | 60.25 ± 18.17 |

Source: [`prompts.csv`](dados/prompts.csv) and [`kit.csv`](dados/kit.csv).

The catalogue announces 924 prompts, and they were written. The kit generator, however, starts from another file, with 221. It is not a subset: the highest similarity between a delivered prompt and a written one is 0.51, far from 1 (Figure 5). They are two different collections, and the larger one does not yet reach the customer.

![Prompt length by profession](figuras/en/fig-4-tamanho.png)

**Figure 4.** Prompt length. The five professions with the shortest texts belong to the first batch of the catalogue, and the others average more than 80 words. The delivered prompts are similar in length to those of the first batch.

![Similarity between prompts](figuras/en/fig-5-semelhanca.png)

**Figure 5.** Similarity of each prompt to the closest one. No curve comes near 1, which indicates that there are no repeated texts.

Among the written prompts, the similarity to the closest one is 0.23 ± 0.08 within the same profession and 0.17 ± 0.07 in another. Only 4 exceed 0.5 with another profession, on topics common to both, such as the technical description written by engineers and architects. Each prompt has 5.25 ± 3.31 fields to fill in.

## 6. Discussion

**Q1.** The original rules did not separate people, and the corrected ones do in the 13 requests tested. The general point is that a refused request does not prove that protection exists. It is necessary to know why it was refused, and the intermediate version is what showed this.

**Q2.** The limit does what was planned for one address. It keeps the count in the server's memory, and in hosting with several copies of the server each one counts separately. The real ceiling may be higher than 50.

**Q3.** The filter works against code, not against instructions. Both arrive through the same field, but the latter is ordinary text, with no mark to give it away [[11]](#ref-11). OWASP recommends limiting what the model can do instead of relying on filtering [[12]](#ref-12). In this system, the assistant performs no actions and does not query customer data, which reduces the possible damage.

**Q4.** The difference between what is announced and what is delivered does not appear in any code test, because the two files are correct separately. An automatic check between the announced amount and the amount in the generated file would have shown it.

## 7. Limitations

- The rules were tested on a local copy. The database in operation was not consulted, and the correction is valid there only after it is applied.
- The 13 requests were chosen after reading the rules. They do not prove the absence of other flaws.
- The quality of the assistant's answers, the accuracy of the transcription and the organisation of the reports were not measured. A generated report requires medical review.
- Response time and real usage were not measured either.
- The cosine compares words, not meaning. Two prompts with the same request in different words appear distinct.
- An earlier version of this page stated 6 products, 28 professions and handling of prompt injection. The code has 4 products and 26 professions, and the filter does not handle this attack.

## 8. Conclusion

The platform does part of what it described. The rate limit works, and the 924 prompts exist, without repetition. The database rules had a serious flaw, covered up by an error, and were corrected and covered by tests. Two points remain open: delivering the complete collection and measuring the assistant's resistance to malicious instructions.

## Availability

The measurements are in [`dados/`](dados/), and the figures are generated by [`figuras.py`](figuras.py). The code and the texts of the prompts, which are the product sold, are in a private repository.

## References

1. <a id="ref-1"></a>Brazil (2018). *Law No. 13,709 of 14 August 2018 (LGPD)*, art. 5, II, and art. 11. [planalto.gov.br](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)
2. <a id="ref-2"></a>OWASP (2021). *A01:2021, Broken Access Control*. [owasp.org](https://owasp.org/Top10/A01_2021-Broken_Access_Control/)
3. <a id="ref-3"></a>Supabase. *Row Level Security*. [supabase.com](https://supabase.com/docs/guides/database/postgres/row-level-security)
4. <a id="ref-4"></a>Grattafiori, A. et al. (2024). *The Llama 3 Herd of Models*. [arXiv:2407.21783](https://arxiv.org/abs/2407.21783)
5. <a id="ref-5"></a>Groq. *Supported Models*. [console.groq.com](https://console.groq.com/docs/models)
6. <a id="ref-6"></a>Radford, A. et al. (2022). *Robust Speech Recognition via Large-Scale Weak Supervision*. [arXiv:2212.04356](https://arxiv.org/abs/2212.04356)
7. <a id="ref-7"></a>ElectricSQL. *PGlite: Embeddable Postgres*. [pglite.dev](https://pglite.dev)
8. <a id="ref-8"></a>Saltzer, J. H., Schroeder, M. D. (1975). *The Protection of Information in Computer Systems*. Proceedings of the IEEE, 63(9), 1278-1308. [doi:10.1109/PROC.1975.9939](https://doi.org/10.1109/PROC.1975.9939)
9. <a id="ref-9"></a>Salton, G., Buckley, C. (1988). *Term-weighting approaches in automatic text retrieval*. Information Processing & Management, 24(5), 513-523. [doi:10.1016/0306-4573(88)90021-0](https://doi.org/10.1016/0306-4573%2888%2990021-0)
10. <a id="ref-10"></a>Nottingham, M., Fielding, R. (2012). *RFC 6585: Additional HTTP Status Codes*. [rfc-editor.org](https://www.rfc-editor.org/rfc/rfc6585)
11. <a id="ref-11"></a>Greshake, K. et al. (2023). *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection*. [arXiv:2302.12173](https://arxiv.org/abs/2302.12173)
12. <a id="ref-12"></a>OWASP (2025). *LLM01:2025, Prompt Injection*. [genai.owasp.org](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
13. <a id="ref-13"></a>PostgreSQL. *Row Security Policies*. [postgresql.org](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
14. <a id="ref-14"></a>PostgreSQL. *CREATE FUNCTION: Writing SECURITY DEFINER Functions Safely*. [postgresql.org](https://www.postgresql.org/docs/current/sql-createfunction.html)
15. <a id="ref-15"></a>OWASP. *Cross Site Scripting Prevention Cheat Sheet*. [cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

---

All rights reserved.
