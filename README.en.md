# Portfolio — Fernando Marciano

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c?logo=pytorch&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.0+-f7931e?logo=scikit-learn&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000?logo=next.js&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-20+-339933?logo=node.js&logoColor=white)

**Education:** M.Sc. in Electrical Engineering (Computational Intelligence and Machine Learning) [COPPE-UFRJ] | B.Sc. in Physics [UERJ]

**Research:** collaboration with the ATLAS experiment at CERN during the master's degree — [dissertation](dissertacao-mestrado/README.en.md)

> The pages of Rocket Landing RL, Fraud Detection and the dissertation are available in English. The other project pages are in Portuguese.

---

## AI Products

| Project | What it does | Result |
|---------|--------------|--------|
| [AVTP — Fully Private Assistant](avtp/) | 100% local AI assistant (LLM, RAG, voice, 30+ custom tools) running on the user's own hardware | TTFT ~32-140 ms, ~37 tok/s on an RX 6600, speculative decoding +33.1% ± 3.2% on tool-calling tasks (95% CI), ~975 tests (E2E and security), cost of R$ 0/month |
| [FM IA Solutions](fm-ia-solutions/) | AI platform with chatbot, TTS and admin panel | Digital products, 924+ structured prompts for professionals in several fields, compliant with the LGPD (Brazilian data protection law) |
| [Hermes Telegram Bot](hermes-telegram-bot/) | Personal assistant on Telegram with expense tracking, calendar and automations | 12 skills, 8 cron jobs, 124 E2E tests, running 24/7 |

---

## Machine Learning and Data Science

| Project | Area | Main Result |
|---------|------|-------------|
| [Master's Dissertation (collaboration with ATLAS/CERN)](dissertacao-mestrado/README.en.md) | Semi-Supervised Learning / Particle Physics | *Offline* electron filtering with PCA (84 → 9 components, 95% of the variance), Kohonen self-organizing map (9 → 2 dimensions) and K-Means, in 10 folds. Two clusters in every fold. *Medium* criterion, test set: TP 13.42% ± 1.97%, TN 36.51% ± 27.23%, FP 13.40% ± 2.01%, FN 36.68% ± 27.28% (approximate 95% CI) |
| [Market Forecast](market-forecast/) | Time Series / Finance | Predicts the daily direction of the IBOVESPA index correctly on 59.5% ± 2.1% of days, +7.6 ± 2.9 pp over always predicting a rise; with trade filtering, Sharpe 2.45 ± 0.66 (backtest 2017-2024, 95% CI) |
| [Logo Forgery Detection](logo-forgery-detection/) | Computer Vision | Recognizes the brand of a logo: AUC-ROC 0.957 ± 0.020 on photos not seen in training, and similarity search is correct for 94.4% ± 1.4% of queries (95% CI). Still accepts most tampered copies |
| [NLP Sentiment](nlp-sentiment/) | Natural Language Processing | Fine-tuned FinBERT classifies 93.8% ± 1.8% of financial sentences correctly, +10.7 ± 2.9 pp over SVM with TF-IDF (83.1% ± 3.0%); always answering neutral reaches 62.1% ± 3.7% (95% CI) |
| [Fraud Detection](fraud-detection/README.en.md) | Binary Classification / Finance | PR-AUC 0.9987 ± 0.0037 on 1.27M test transactions; recall of 99.82% ± 0.36% with 64 ± 16 false alarms (95% CI) |
| [Rocket Landing RL](rocket-landing-rl/README.en.md) | Deep Reinforcement Learning (multitask PPO) | Success rate on 12 challenges: 99.72% ± 0.03% (PPO-MT23-s1 network, 20,490 parameters) and 99.93% ± 0.02% (CC-P classical controller); across three trainings, mean difference of −0.40 ± 0.69 pp, not significant. On three disturbance challenges: 91.42% ± 0.32% (PPO-MT26b-sel) and 98.19% ± 0.16% (CC-X). 95% CI. [Browser game](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/) |
| [Pokemon TCG Agent](pokemon-tcg-agent/) | Agents / Measurement Methodology | Pokemon TCG AI Battle Challenge (Strategy), closed on September 13, 2026: 37 pp of win rate attributed to the agent belonged to the cards; the deck list alone wins 89.2% ± 1.2% |
| [Iris Classifier](iris-classifier/) | Multiclass Classification | 7 algorithms compared: LDA and SVM with 97.5% ± 2.9% in 10-fold; LDA classifies 30 of 30 test flowers correctly, 100% ± 11.4% (95% CI) |

---

## Technical Skills

| Category | Technologies |
|----------|--------------|
| **ML and Deep Learning** | PyTorch, TensorFlow/Keras, scikit-learn, XGBoost, LightGBM, CatBoost, Hugging Face, FAISS |
| **Reinforcement Learning** | PPO, Gymnasium, Stable-Baselines3, genetic algorithms |
| **Time Series** | ARIMA (statsmodels, pmdarima), Prophet |
| **NLP** | TF-IDF, Word2Vec, BERT, FinBERT, NLTK, Gensim, sentiment analysis |
| **Computer Vision** | Siamese Networks, EfficientNetV2, torchvision, timm, metric learning, contrastive loss |
| **Generative AI** | Llama 3.3 70B (Groq), Google Gemini, llama.cpp, fine-tuning with LoRA/QLoRA (PEFT, TRL, Unsloth), Diffusers, Whisper (STT), Piper (TTS), SSE streaming |
| **Validation and Optimization** | Walk-Forward, Stratified K-Fold, PR-AUC, t-test, 95% CI, Optuna |
| **Interpretability** | SHAP, LIME |
| **Data and Scientific Computing** | Python, NumPy, pandas, SciPy, Numba, Matplotlib, Seaborn |
| **Full-Stack** | Next.js, React, TypeScript, Node.js, Express, FastAPI, Tailwind, Supabase, Docker |
| **Security** | LGPD, rate limiting, input sanitization, CSP, OWASP |
| **Testing and Infrastructure** | pytest, Vitest, Docker, Railway, Vercel, Google Cloud, GitHub Actions |

---

## Author

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandomarciano/)

---

## License

All projects are under an **All Rights Reserved** license, unless stated otherwise.

> Interested in the source code or a demo? Get in touch on [LinkedIn](https://www.linkedin.com/in/fernandomarciano/).
