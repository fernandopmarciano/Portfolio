# Portfolio — Fernando Marciano

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c?logo=pytorch&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.0+-f7931e?logo=scikit-learn&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000?logo=next.js&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-20+-339933?logo=node.js&logoColor=white)

**Education:** 
- M.Sc. in Electrical Engineering (Computational Intelligence and Machine Learning) [COPPE-UFRJ]
- B.Sc. in Physics [UERJ]

**Research:** collaboration with the ATLAS experiment at CERN during the master's degree

---

## AI Products

| Project | What it does | Result |
|---------|--------------|--------|
| [AVTP — Fully Private Assistant](avtp/README.en.md) | Assistant with a language model, search, voice and tools on the user's own computer | Qwen3-8B on an RX 6600: 34.85 ± 0.03 tokens/s in August and 6.64 ± 0.00 in December 2026, drop under investigation; fixed tool list: waiting time per turn from 6.86 ± 0.03 s to 0.49 ± 0.01 s (mean ± standard deviation between repetitions) |
| [FM IA Solutions](fm-ia-solutions/README.en.md) | Web platform with a conversational assistant, voice, report organisation and a prompt catalogue | Database access rules: 7 of 7 abuses blocked and 6 of 6 uses served after the correction; limit of 50 requests per minute; 924 prompts written, and 221 in the delivered file |
| [Hermes](hermes-telegram-bot/README.en.md) | Personal assistant on Telegram with expense tracking, calendar and reports | Expenses recorded without the language model; 5 of 8 test sentences handled correctly; project closed |

---

## Machine Learning and Data Science

| Project | Area | Main Result |
|---------|------|-------------|
| [Master's Dissertation (collaboration with ATLAS/CERN)](dissertacao-mestrado/README.en.md) | Semi-Supervised Learning / Particle Physics | *Offline* electron filtering with PCA (84 → 9 components, 95% of the variance), Kohonen self-organizing map (9 → 2 dimensions) and K-Means, in 10 folds. Two clusters in every fold. *Medium* criterion, test set: TP 13.42% ± 1.97%, TN 36.51% ± 27.23%, FP 13.40% ± 2.01%, FN 36.68% ± 27.28% (approximate 95% CI) |
| [Market Forecast](market-forecast/README.en.md) | Time series / Finance | No signal for the daily direction of BOVA11: in the trading day, 50.09% ± 0.71% in the test and 49.13% ± 0.83% in validation, below the fixed bet (51.23% and 52.33%); mean ± standard deviation of 5 trainings |
| [Logo Forgery Detection](logo-forgery-detection/README.en.md) | Computer Vision | Recognizes the brand of a logo in photos not seen in training: AUC-ROC 0.957 ± 0.012, and similarity search is correct for 93.56% ± 2.64% of queries (mean ± standard deviation of 5 trainings). It does not detect forgery yet: it accepts most tampered copies |
| [NLP Sentiment](nlp-sentiment/README.en.md) | Natural Language Processing | Fine-tuned FinBERT accuracy: test 92.94% ± 0.88%, validation 93.52% ± 0.31%, external validation 75.20% ± 0.52% (mean ± standard deviation across 5 trainings) |
| [Fraud Detection](fraud-detection/README.en.md) | Binary classification / Finance | XGBoost PR-AUC on simulated payments: test 0.465 ± 0.018, validation 0.501 ± 0.009 (mean ± standard deviation of 10 trainings); no gain in the external validation |
| [Rocket Landing RL](rocket-landing-rl/README.en.md) | Deep Reinforcement Learning (multitask PPO) | Success rate on 11 challenges: 99.84% ± 0.03% (PPO-MT23-s1 network, 20,490 parameters) and 99.97% ± 0.01% (CC-P classical controller); across three trainings, mean difference of −0.30 ± 0.65 pp, not significant. On three disturbance challenges: 91.42% ± 0.32% (PPO-MT26b-sel) and 98.19% ± 0.16% (CC-X). 95% CI. [Browser game](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/) |
| [Pokemon TCG Agent](pokemon-tcg-agent/) | Agents / Measurement Methodology | Pokemon TCG AI Battle Challenge (Strategy), closed on September 13, 2026: 37 pp of win rate attributed to the agent belonged to the cards; the deck list alone wins 89.2% ± 1.2% |
| [Iris Classifier](iris-classifier/) | Multiclass Classification | 7 algorithms compared. LDA: macro F1 of 97.46% ± 4.09% in the test and 100.00% ± 0.00% in the validation |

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
