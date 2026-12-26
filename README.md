# Portfolio — Fernando Marciano

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c?logo=pytorch&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.0+-f7931e?logo=scikit-learn&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000?logo=next.js&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-20+-339933?logo=node.js&logoColor=white)

**Formacao:** Mestre em Engenharia Eletrica (Inteligencia Computacional e Machine Learning) [COPPE-UFRJ] | Graduado em Fisica Bacharelado [UERJ]

**Pesquisa:** colaboracao com o experimento ATLAS, no CERN, durante o mestrado — [ver a dissertacao](dissertacao-mestrado/)

---

## Produtos de IA

| Projeto | O que faz | Resultado |
|---------|-----------|-----------|
| [AVTP — Assistente Totalmente Privado](avtp/) | Assistente de IA 100% local (LLM, RAG, voz, 30+ tools criadas) rodando no proprio hardware | TTFT ~32-140ms, ~37 tok/s em uma RX 6600, speculative decoding +33,1% [29,9; 36,3] em tarefas com ferramentas (IC 95%), ~975 testes (e2e e de segurança), custo R$ 0/mes |
| [FM IA Solutions](fm-ia-solutions/) | Plataforma de IA com chatbot, TTS e painel administrativo | produtos, 924+ prompts estruturados para profissionais de diversas areas de atuacao, LGPD compliant |
| [Hermes Telegram Bot](hermes-telegram-bot/) | Assistente pessoal no Telegram com controle financeiro, agenda e automações | 12 skills, 8 cron jobs, 124 testes E2E, operando 24/7 | Validado |

---

## Machine Learning e Data Science

| Projeto | Area | Resultado Principal |
|---------|------|---------------------|
| [Dissertacao de mestrado, em colaboracao com o ATLAS/CERN](dissertacao-mestrado/) | Aprendizado Semi-Supervisionado / Fisica de Particulas | 189.360 candidatos a eletron de colisoes reais do LHC; reducao de 84 → 9 → 2 dimensoes com PCA e mapa de Kohonen de 2.178 neuronios, e K-Means, com 10 folds. 2 grupos em todos os folds e um novo ponto de operacao, o medium+, com alta variacao entre os folds |
| [Market Forecast](market-forecast/) | Series Temporais / Finanças | Acerta a direcao do IBOVESPA em 59,5% [57,6; 61,6] dos dias, +7,6 pp [4,9; 10,5] sobre chutar sempre alta; com filtro de operacoes, Sharpe 2,45 [1,84; 3,11] (backtest 2017-2024, IC 95%) |
| [Logo Forgery Detection](logo-forgery-detection/) | Visao Computacional | Reconhece a marca de um logo: AUC-ROC 0,957 [0,937; 0,973] em fotos que o treino nao viu, e a busca por similaridade acerta 94,4% [93,0; 95,7] das consultas (IC 95%). Ainda aceita a maioria das copias adulteradas |
| [NLP Sentiment](nlp-sentiment/) | Processamento de Linguagem Natural | FinBERT ajustado acerta 93,8% ± 0,1% [92,0; 95,4] das sentencas financeiras, +10,7 pp [7,9; 13,6] sobre o SVM com TF-IDF (83,1% [80,1; 85,7]); responder sempre neutro acerta 62,1% [58,4; 65,6] (IC 95%) |
| [Fraud Detection](fraud-detection/) | Classificação Binaria / Financas | PR-AUC 0,9987 [0,9950; 0,9997] em 1,27M de transacoes de teste; recall de 99,82% [99,46; 99,94] com 64 ± 16 alertas falsos (IC 95%) |
| [Rocket Landing RL](rocket-landing-rl/) | Aprendizado por Reforco Profundo (PPO multitarefa) | Redes de 20 mil parametros, treinadas do zero em CPU: uma conclui 99,72% [99,69; 99,75] dos voos na media de 12 desafios (IC 95%, 10.000 voos por desafio); o melhor modelo anterior concluia 28,35% [27,79; 28,93]. A outra conclui 91,42% [91,09; 91,73] de tres provas mais dificeis. [Jogue contra a IA no navegador](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/). Com [artigo](rocket-landing-rl/artigo/) e [simulador aberto](rocket-landing-rl/simulador/) para jogar contra a IA |
| [Pokemon TCG Agent](pokemon-tcg-agent/) | Agentes / Metodologia de Medicao | Pokemon TCG AI Battle Challenge (Strategy), encerrado em 13/09/2026: 37 pp de vitoria atribuidos ao agente pertenciam as cartas; lista sozinha vence 89,2% [88,0; 90,2] |
| [Iris Classifier](iris-classifier/) | Classificacao Multiclasse | 7 algoritmos comparados: LDA e SVM com 97,5% [94,6; 100] no 10-fold; o LDA acerta 30 de 30 flores no teste, 100% [88,6; 100] (IC 95%) |

---

## Competencias Tecnicas

| Categoria | Tecnologias |
|-----------|-------------|
| **ML e Deep Learning** | PyTorch, scikit-learn, XGBoost, Hugging Face, FAISS |
| **NLP** | TF-IDF, Word2Vec, BERT, FinBERT, analise de sentimento |
| **Visao Computacional** | Redes Siamesas, EfficientNetV2, metric learning, contrastive loss |
| **IA Generativa** | Llama 3.3 70B (Groq), Google Gemini, TTS, streaming SSE |
| **Validacao** | Walk-Forward, Stratified K-Fold, PR-AUC, t-test |
| **Full-Stack** | Next.js, React, TypeScript, Node.js, Tailwind, Supabase, Docker |
| **Seguranca** | LGPD, rate limiting, sanitizacao de input, CSP, OWASP |
| **Infraestrutura** | Docker, Railway, Vercel, Google Cloud, GitHub Actions |

---

## Autor

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

## Licenca

Todos os projetos estao sob licenca **All Rights Reserved**, salvo indicacao contraria.

> Interessado no codigo-fonte ou em uma demonstracao? Entre em contato pelo [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
