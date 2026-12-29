# Portfolio — Fernando Marciano

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c?logo=pytorch&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Keras-FF6F00?logo=tensorflow&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.0+-f7931e?logo=scikit-learn&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000?logo=next.js&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-20+-339933?logo=node.js&logoColor=white)

**Formacao:** 
- Mestre em Engenharia Eletrica (Inteligencia Computacional e Machine Learning) [COPPE-UFRJ]
- Graduado em Fisica Bacharelado [UERJ]

**Pesquisa:** colaboração com o experimento ATLAS, no CERN, durante o mestrado

---

## Produtos de IA

| Projeto | O que faz | Resultado |
|---------|-----------|-----------|
| [AVTP — Assistente Totalmente Privado](avtp/) | Assistente com modelo de linguagem, busca, voz e ferramentas no próprio computador | Qwen3-8B em uma RX 6600: 34,85 ± 0,03 tokens/s em agosto e 6,64 ± 0,00 em dezembro de 2026, queda em investigação; lista fixa de ferramentas: espera por turno de 6,86 ± 0,03 s para 0,49 ± 0,01 s (média ± desvio-padrão entre repetições) |
| [FM IA Solutions](fm-ia-solutions/) | Plataforma web com assistente de conversa, voz, organização de laudos e catálogo de *prompts* | Regras de acesso do banco: 7 de 7 abusos barrados e 6 de 6 usos atendidos após a correção; limite de 50 pedidos por minuto; 924 *prompts* escritos, e 221 no arquivo entregue |
| [Hermes](hermes-telegram-bot/) | Assistente pessoal no Telegram com registro de gastos, agenda e relatórios | Gastos registrados sem o modelo de linguagem; 5 de 8 frases de teste com o tratamento correto; projeto encerrado |

---

## Machine Learning e Data Science

| Projeto | Area | Resultado Principal |
|---------|------|---------------------|
| [Dissertação de Mestrado (colaboração com ATLAS/CERN)](dissertacao-mestrado/) | Aprendizado Semi-Supervisionado / Física de Partículas | Filtragem *offline* de elétrons com PCA (84 → 9 componentes, 95% da variância), mapa auto-organizável de Kohonen (9 → 2 dimensões) e K-Means, em 10 *folds*. Dois *clusters* em todos os *folds*. No critério *medium*, conjunto de teste: VP 13,42% ± 1,97%, VN 36,51% ± 27,23%, FP 13,40% ± 2,01%, FN 36,68% ± 27,28% (IC 95% aproximado) |
| [Market Forecast](market-forecast/) | Séries temporais / Finanças | Sem sinal para a direção diária do BOVA11: no pregão, 50,09% ± 0,71% no teste e 49,13% ± 0,83% na validação, abaixo da aposta fixa (51,23% e 52,33%); média ± desvio-padrão de 5 treinos |
| [Logo Forgery Detection](logo-forgery-detection/) | Visao Computacional | Reconhece a marca de um logo em fotos que o treino não viu: AUC-ROC 0,957 ± 0,012, e a busca por similaridade acerta 93,56% ± 2,64% das consultas (média ± desvio-padrão de 5 treinos). Ainda não detecta falsificação: aceita a maioria das cópias adulteradas |
| [NLP Sentiment](nlp-sentiment/) | Processamento de Linguagem Natural | Acurácia do FinBERT ajustado: teste 92,94% ± 0,88%, validação 93,52% ± 0,31%, validação externa 75,20% ± 0,52% (média ± desvio-padrão de 5 treinos) |
| [Fraud Detection](fraud-detection/) | Classificação binária / Finanças | PR-AUC do XGBoost em pagamentos simulados: teste 0,465 ± 0,018, validação 0,501 ± 0,009 (média ± desvio-padrão de 10 treinos); sem ganho na validação externa |
| [Rocket Landing RL](rocket-landing-rl/) | Aprendizado por Reforço Profundo (PPO multitarefa) | Taxa de sucesso em 11 desafios: 99,84% ± 0,03% (rede PPO-MT23-s1, 20.490 parâmetros) e 99,97% ± 0,01% (controlador clássico CC-P); entre três treinos, diferença média de −0,30 ± 0,65 p.p., não significativa. Em três desafios com perturbação: 91,42% ± 0,32% (PPO-MT26b-sel) e 98,19% ± 0,16% (CC-X). IC 95%. [Jogo no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/) |
| [Pokemon TCG Agent](pokemon-tcg-agent/) | Agentes / Metodologia de Medicao | Pokemon TCG AI Battle Challenge (Strategy), encerrado em 13/09/2026: 37 pp de vitoria atribuidos ao agente pertenciam as cartas; lista sozinha vence 89,2% ± 1,2% |
| [Iris Classifier](iris-classifier/) | Classificacao Multiclasse | 7 algoritmos comparados. LDA: F1-macro de 97,46% ± 4,09% no teste e 100,00% ± 0,00% na validação |

---

## Competências Técnicas

| Categoria | Tecnologias |
|-----------|-------------|
| **ML e Deep Learning** | PyTorch, TensorFlow/Keras, scikit-learn, XGBoost, LightGBM, CatBoost, Hugging Face, FAISS |
| **Aprendizado por Reforço** | PPO, Gymnasium, Stable-Baselines3, algoritmos genéticos |
| **Séries Temporais** | ARIMA (statsmodels, pmdarima), Prophet |
| **NLP** | TF-IDF, Word2Vec, BERT, FinBERT, NLTK, Gensim, análise de sentimento |
| **Visão Computacional** | Redes Siamesas, EfficientNetV2, torchvision, timm, metric learning, contrastive loss |
| **IA Generativa** | Llama 3.3 70B (Groq), Google Gemini, llama.cpp, fine-tuning com LoRA/QLoRA (PEFT, TRL, Unsloth), Diffusers, Whisper (STT), Piper (TTS), streaming SSE |
| **Validação e Otimização** | Walk-Forward, Stratified K-Fold, PR-AUC, t-test, IC 95%, Optuna |
| **Interpretabilidade** | SHAP, LIME |
| **Dados e Computação Científica** | Python, NumPy, pandas, SciPy, Numba, Matplotlib, Seaborn |
| **Full-Stack** | Next.js, React, TypeScript, Node.js, Express, FastAPI, Tailwind, Supabase, Docker |
| **Segurança** | LGPD, rate limiting, sanitização de input, CSP, OWASP |
| **Testes e Infraestrutura** | pytest, Vitest, Docker, Railway, Vercel, Google Cloud, GitHub Actions |

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandomarciano/)

---

## Licenca

Todos os projetos estao sob licenca **All Rights Reserved**, salvo indicacao contraria.

> Interessado no codigo-fonte ou em uma demonstracao? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandomarciano/).
