# Hermes: a personal assistant on Telegram with expense recording independent of the language model

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Telegram](https://img.shields.io/badge/Telegram-Bot_API-26A5E4?logo=telegram&logoColor=white)](https://core.telegram.org/bots/api)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · December 2026

## Abstract

**Background.** An assistant that sends every message to a language model stops working when the model's provider fails. **Objective.** To describe a personal assistant on Telegram in which expense recording does not depend on the model. **Method.** Messages in the expenses topic go through a parser written with regular expressions before reaching the model. The stored code and configuration were read, and the parser was run on eight sentences. **Results.** Five of the eight sentences were handled correctly. An amount with a thousands separator, a quantity and a time of day were recorded as wrong expenses. **Conclusion.** The separation keeps recording available without the model, but handwritten rules fail silently. The project is closed.

**Keywords:** personal assistant; language models; regular expressions; automation.

## 1. Introduction

Hermes is a personal assistant used in a Telegram group, with one topic for each subject. It records expenses, summarises the calendar and e-mails, and follows code repositories. It is based on Hermes Agent [[1]](#ref-1), an open-source agent by Nous Research. This project added the message router, the expense parser, the reports and its own functions.

The question guiding the text is which functions remain available when the language model does not respond, and at what cost.

## 2. System

**Table 1.** Components.

| Function | Component |
|---|---|
| Agent | Hermes Agent [[1]](#ref-1), in Python |
| Main model | Gemini 2.5 Flash [[2]](#ref-2) |
| Alternative model | Llama 3.3 70B, through the Groq service [[3]](#ref-3) |
| Messages | Telegram Bot API [[4]](#ref-4) |
| Calendar and e-mail | Google Calendar API [[5]](#ref-5) and Gmail API [[6]](#ref-6) |
| Expenses | SQLite |
| Environment | Ubuntu on Windows, through WSL |

![Path of a message in Hermes](figuras/en/fig-1-fluxo.png)

**Figure 1.** Path of a message. In the expenses topic, recording happens before the model, which only writes the confirmation.

## 3. Method

### 3.1 Expense recording

The router identifies the topic of each message. In the expenses topic, the parser looks for an amount, chooses a category by keywords and extracts the description. There are eight categories, and a ninth, "outros" (other), for what was not recognised. The category can also be written after a comma.

If there is an amount, the expense is written to the database, and the model receives only the order to confirm it. If there is none, or if the message begins like a question, it goes on to the model.

### 3.2 Reports and scheduled tasks

The daily report gathers calendar, e-mails and expenses in a program that sends the text directly to Telegram, without the model. Telegram limits each message to 4,096 characters [[4]](#ref-4), and the program splits the text into parts of up to 4,000.

**Table 2.** Scheduled tasks in the last configuration record, from May 2026.

| Task | Time | Status |
|---|---|---|
| Daily report | 23:59 | On |
| Outdated dependencies | 23:50 | On |
| E-mail summary | 23:30 | On |
| Pull requests | 10:00, 16:00 and 22:00 | On |
| Monthly summary | Day 1, 08:00 | On |
| Monthly expense closing | Day 1, 08:00 | On |
| Repository audit | Every 2 hours | Off |
| Audit report | 23:59 | Off |
| Budget monitor | Every 6 hours | Off |
| Daily expense summary | 23:59 | Off |

### 3.3 Verification

The parser was run without writing to the database, on eight sentences: three from the intended use and five chosen to test its limits. It is a behaviour test, not an estimate of the success rate. The result does not vary between runs.

## 4. Results

**Table 3.** The parser's response to each sentence. The messages are in Portuguese, the language of use.

| Message | Meaning | Response | Correct |
|---|---|---|---|
| gastei 50 no mercado | I spent 50 at the market | R$ 50.00, food | Yes |
| uber 23,50 | uber 23.50 | R$ 23.50, transport | Yes |
| pokehome 10,90, lazer | pokehome 10.90, leisure | R$ 10.90, leisure | Yes |
| quanto gastei esse mes? | how much did I spend this month? | Sent to the model | Yes |
| paguei cinquenta no mercado | I paid fifty at the market | Sent to the model | Yes |
| aluguel 1.500,00 | rent 1,500.00 | R$ 500.00, housing | No |
| comprei 3 pizzas por 45 | I bought 3 pizzas for 45 | R$ 3.00, food | No |
| reuniao as 15 amanha | meeting at 15:00 tomorrow | R$ 15.00, other | No |

Simple sentences are recorded without the model. The three errors have the same origin: the parser accepts the first fragment that looks like an amount. The thousands separator cuts the number, the quantity of items comes before the price, and a time of day is also a number.

## 5. Discussion

When the model does not respond, the expense is already stored, and only the confirmation may be missing. The daily report does not depend on it either. The other functions, such as conversation and the e-mail summary, stop.

The cost appears in Table 3. The model might understand "3 pizzas for 45", but it never reads the sentence for that purpose, because the parser has already answered. The confirmation shows the amount recorded, and it is up to the person to notice the mistake. Asking for confirmation before writing, when the sentence has more than one number, would reduce this risk.

## 6. Limitations

- The eight sentences do not represent real use, and the success rate was not measured.
- The time the service stayed up was not measured.
- The status of the tasks is that of the last stored record, not today's.
- An earlier version of this page stated 124 tests, 118 of them passing, 8 active tasks and continuous operation. The tests were not found in the project's repositories, the stored configuration has 6 of 10 tasks switched on, and there is no measurement of continuous operation. These numbers were removed.
- The errors in Table 3 were not corrected, because the project is closed.

## 7. Conclusion

Placing simple rules before the language model keeps expense recording available during provider failures. The same rules store wrong amounts when the sentence departs from the expected format, and this needs a check that the project does not have.

## Availability

The figure is generated by [`figuras.py`](figuras.py). The code is in a private repository, because it includes personal data.

## References

1. <a id="ref-1"></a>Nous Research. *Hermes Agent*. [github.com](https://github.com/NousResearch/hermes-agent)
2. <a id="ref-2"></a>Google. *Gemini API: Models*. [ai.google.dev](https://ai.google.dev/gemini-api/docs/models)
3. <a id="ref-3"></a>Groq. *Supported Models*. [console.groq.com](https://console.groq.com/docs/models)
4. <a id="ref-4"></a>Telegram. *Telegram Bot API*. [core.telegram.org](https://core.telegram.org/bots/api#sendmessage)
5. <a id="ref-5"></a>Google. *Google Calendar API*. [developers.google.com](https://developers.google.com/workspace/calendar/api/guides/overview)
6. <a id="ref-6"></a>Google. *Gmail API*. [developers.google.com](https://developers.google.com/workspace/gmail/api/guides)

---

All rights reserved.
