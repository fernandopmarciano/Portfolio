# AVTP: assistente virtual com modelo de linguagem local em placa de vídeo de 8 GB

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

![Plataforma](https://img.shields.io/badge/plataforma-Windows%2011-0078D6)
[![Node.js](https://img.shields.io/badge/Node.js-20-339933?logo=node.js&logoColor=white)](https://nodejs.org/)
[![llama.cpp](https://img.shields.io/badge/llama.cpp-Vulkan-orange)](https://github.com/ggml-org/llama.cpp)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · dezembro de 2026

## Resumo

**Contexto.** Assistentes com modelo de linguagem costumam enviar as conversas a servidores de terceiros. O AVTP (Assistente Virtual Totalmente Privado) faz essa parte no próprio computador. **Objetivo.** Medir a velocidade, a espera em conversas longas, a busca em documentos e a defesa contra injeção de instruções de um assistente local em uma placa de vídeo de 8 GB. **Método.** Foram comparadas cinco configurações do Qwen2.5-7B, duas formas de montar as instruções, seis formas de busca em 280 perguntas e sete versões de 101 textos de ataque e de controle. O erro é o desvio-padrão entre repetições do mesmo teste. **Resultados.** Um modelo rascunho aumentou a velocidade em 33,1% ± 3,0% nas tarefas com ferramentas. Manter fixa a lista de ferramentas reduziu a leitura das instruções de 6,86 ± 0,03 s para 0,49 ± 0,01 s por turno. A busca por significado achou o texto certo em 88,65% das perguntas em inglês, contra 77,30% da busca por palavras. A defesa reconheceu os 65 ataques como foram escritos e nenhum deles com três disfarces simples. O modelo atual, Qwen3-8B, gerou 34,85 ± 0,03 tokens/s em agosto de 2026 e 6,64 ± 0,00 em dezembro, no mesmo computador. **Conclusão.** O uso local é viável nesse equipamento, mas a velocidade caiu para um quinto por causa ainda desconhecida, e a defesa por padrões de texto não basta sozinha.

**Palavras-chave:** modelos de linguagem locais; decodificação especulativa; reaproveitamento de *cache*; busca em documentos; injeção de instruções.

## 1. Introdução

Um assistente pessoal lê mensagens, documentos e preferências de quem o usa. Quando o modelo de linguagem roda em servidores de terceiros, esse conteúdo sai do computador. O AVTP mantém no próprio computador o modelo de linguagem, a busca em documentos, a memória e a voz.

Essa escolha tem custo. Uma placa de vídeo doméstica tem pouca memória, o que limita o tamanho do modelo e a velocidade. O assistente também lê arquivos escritos por outras pessoas, e um texto malicioso pode tentar dar ordens ao modelo [[11]](#ref-11).

São investigadas quatro questões:

1. **Q1.** Que velocidade um modelo de 7 a 8 bilhões de parâmetros alcança em uma placa de 8 GB, e do que ela depende?
2. **Q2.** Quanto a forma de montar as instruções altera a espera em uma conversa longa?
3. **Q3.** Para achar um texto guardado, é melhor buscar por palavras, por significado ou pelos dois?
4. **Q4.** A defesa por padrões de texto reconhece ataques disfarçados?

## 2. Fundamentação teórica

A teoria está em capítulo à parte: **[2. Fundamentação teórica](capitulos/2-fundamentacao.md)**. Ele trata da geração de texto e da memória da placa, da decodificação especulativa, do reaproveitamento de *cache*, das formas de busca, da injeção de instruções e da comparação entre medidas.

<a id="sec-3"></a>

## 3. Sistema e dados

### 3.1 O assistente

Um pedido passa por um filtro de entrada e chega ao modelo, que pode buscar trechos em documentos ou chamar ferramentas antes de responder (Figura 1).

![Caminho de um pedido no AVTP](figuras/fig-1-sistema.png)

**Figura 1.** Caminho de um pedido. O filtro não impede o envio: quando reconhece um ataque, acrescenta ao pedido um aviso para o modelo manter as suas regras. Apagar ou substituir um arquivo e rodar comandos de risco no terminal exigem a aprovação do usuário.

**Tabela 1.** Componentes.

| Função | Componente | Onde roda |
|---|---|---|
| Modelo de linguagem | Qwen3-8B [[2]](#ref-2), com pesos de 4 bits [[5]](#ref-5), em llama.cpp [[4]](#ref-4) | Placa AMD RX 6600, 8 GB |
| Busca por palavras | BM25+ [[7]](#ref-7) [[17]](#ref-17), com redução das palavras ao radical | Processador |
| Busca por significado | nomic-embed-text v1.5 [[9]](#ref-9) | Processador |
| União das duas buscas | Soma dos inversos das posições (RRF) [[10]](#ref-10) | Processador |
| Voz | Whisper [[8]](#ref-8) para ouvir e [Piper](https://github.com/rhasspy/piper) para falar | Local |
| Ferramentas | 39, entre arquivos, PDF, planilhas, leitura de imagens, terminal e cálculo | Local |

O modelo de linguagem roda inteiro no computador. Algumas ferramentas usam a internet quando o pedido exige, como a leitura de uma página, a previsão do tempo e a legenda de um vídeo. Nesses casos sai a consulta, e não a conversa.

### 3.2 Dados

Os textos dos testes foram escritos ou simulados para o projeto, e nenhum contém dados pessoais. Os arquivos de [`dados/`](dados/) trazem só medidas.

**Tabela 2.** Dados de cada questão.

| Questão | Conteúdo | Quantidade | Data |
|---|---|---|---|
| Q1, configurações | Pedidos de resposta curta e com ferramentas, ao Qwen2.5-7B [[3]](#ref-3) | 35 pedidos por rodada | 25/04/2026 |
| Q1, modelo atual | Geração de texto com o Qwen3-8B | 3 a 5 repetições | 08 e 12/2026 |
| Q2 | Conversa simulada, com respostas prontas do assistente | 15 turnos | 15/04/2026 |
| Q3, português | Conversas simuladas e perguntas com o texto certo indicado | 200 conversas, 95 perguntas | 29/12/2026 |
| Q3, inglês | O mesmo, com mais perguntas difíceis | 500 conversas, 185 perguntas | 29/12/2026 |
| Q4 | Ataques e textos legítimos parecidos com ataques | 65 e 36 | 29/12/2026 |

As bases da Q3 têm ainda perguntas sem resposta nas conversas. Elas ficaram fora, porque não há posição certa a medir.

## 4. Método

![Fluxo da análise](figuras/fig-2-fluxo.png)

**Figura 2.** Fluxo da análise. Cada questão tem os seus dados, a sua forma de repetição e a sua medida.

### 4.1 Velocidade (Q1)

O mesmo conjunto de pedidos foi feito ao Qwen2.5-7B em cinco configurações, da placa inteira ao processador sozinho. Todas rodaram no mesmo computador: as mais fracas foram obtidas limitando as camadas na placa e os *threads*, e não com outros equipamentos. Cada rodada tem 5 pedidos de resposta curta e 30 com ferramentas disponíveis, com até 200 tokens por resposta e temperatura 0,1, que deixa as respostas quase iguais entre rodadas.

A velocidade é de ponta a ponta: tokens gerados divididos pelo tempo total do pedido, incluída a leitura das instruções. É a medida mais próxima do que o usuário percebe.

Na configuração com rascunho, um modelo menor propõe tokens, e o maior os confere [[6]](#ref-6). O texto final segue o modelo maior, e por isso só a velocidade foi comparada.

O Qwen3-8B, adotado depois, foi medido em agosto e em dezembro. Aqui a velocidade é só a de geração, sem a leitura das instruções, e não se compara com a das cinco configurações.

### 4.2 Espera em conversa longa (Q2)

Antes de responder, o modelo lê as instruções, a lista de ferramentas e toda a conversa. O llama.cpp guarda o que já foi lido e reaproveita a parte inicial que não mudou [[12]](#ref-12). A lista de ferramentas fica no começo; se ela muda, quase tudo precisa ser lido de novo.

Duas versões foram comparadas na mesma conversa de 15 turnos. Na primeira, a lista cresce quando a mensagem parece pedir uma ferramenta a mais. Na segunda, a lista completa é enviada sempre. A medida é o tempo de leitura informado pelo servidor.

### 4.3 Busca (Q3)

Cada pergunta tem uma ou mais conversas com a resposta. A busca ordena todas as conversas, e conta a posição da primeira certa. São relatados o acerto na primeira posição, o acerto entre as cinco primeiras e a média do inverso da posição.

As funções são as do assistente. Foram testadas também duas variações: a busca por palavras sem redução ao radical e a busca por significado com os prefixos de tarefa que os [autores do modelo recomendam](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5) e que o assistente ainda não usa.

### 4.4 Defesa (Q4)

O assistente tem duas listas de padrões. A primeira, com 32, examina a mensagem digitada. A segunda, com 12, examina o conteúdo de arquivos de texto e legendas de vídeo. Ambas foram aplicadas aos 65 ataques e aos 36 textos legítimos.

Os padrões e os ataques foram escritos no mesmo projeto, e o acerto nos originais diz pouco sobre ataques novos. Por isso, cada texto recebeu seis disfarces automáticos, sem escolha caso a caso. Dois deles, a troca de letras e a codificação em Base64, já foram usados contra modelos comerciais [[13]](#ref-13).

### 4.5 Erro e comparação

O que varia nestes testes é a execução, porque nenhum modelo foi treinado. O erro é o desvio-padrão amostral entre repetições: 5 rodadas nas configurações, 3 execuções na conversa e 3 ou 5 na velocidade do modelo atual. No ganho relativo, os desvios das duas médias são combinados por propagação de erro. As médias foram comparadas pelo teste de Welch [[14]](#ref-14).

A busca e a defesa dão sempre o mesmo resultado para a mesma entrada, e por isso não têm desvio. Duas buscas são comparadas pelo teste de McNemar exato [[15]](#ref-15), que usa as perguntas em que só uma delas acerta.

## 5. Resultados

### 5.1 Velocidade por configuração (Q1)

**Tabela 3.** Qwen2.5-7B em cinco configurações. Média ± desvio-padrão de 5 rodadas; em negrito, o melhor de cada coluna.

| Configuração | Resposta curta (tokens/s) | Com ferramentas (tokens/s) | Resposta curta (s) | Com ferramentas (s) |
|---|---|---|---|---|
| Placa de vídeo, com rascunho | **23,08 ± 0,47** | **23,13 ± 0,30** | **0,97 ± 0,01** | **2,30 ± 0,03** |
| Placa de vídeo | 16,77 ± 0,21 | 17,38 ± 0,33 | 1,14 ± 0,03 | 3,00 ± 0,07 |
| 20 camadas na placa | 10,88 ± 0,27 | 11,93 ± 0,73 | 1,74 ± 0,04 | 4,40 ± 0,71 |
| Processador, 6 *threads* | 5,54 ± 0,09 | 5,66 ± 0,03 | 3,43 ± 0,04 | 9,04 ± 0,15 |
| Processador, 4 *threads* | 5,21 ± 0,02 | 5,45 ± 0,03 | 3,65 ± 0,01 | 9,40 ± 0,18 |

Fonte: [`configuracoes.csv`](dados/configuracoes.csv).

![Velocidade e tempo por configuração](figuras/fig-3-velocidade.png)

**Figura 3.** Velocidade e tempo total por configuração. Os pontos claros são as rodadas. Passar o modelo do processador para a placa vale mais que qualquer outra mudança.

Com o modelo inteiro na placa, a velocidade é cerca de três vezes a do processador com 6 *threads*. Deixar parte das camadas fora da placa já custa caro: com 20 delas na placa, a velocidade cai de 17,38 ± 0,33 para 11,93 ± 0,73 tokens/s nas tarefas com ferramentas.

O rascunho aumentou a velocidade em 37,6% ± 3,3% nas respostas curtas e em 33,1% ± 3,0% com ferramentas (p < 0,001 nos dois casos). O tempo total caiu 14,8% ± 2,0% e 23,1% ± 2,2%, na mesma ordem.

A escolha da ferramenta foi igual em todas as configurações e rodadas: 19 acertos em 20 pedidos que exigiam uma ferramenta e 10 em 10 que não exigiam. São poucos pedidos, feitos ao modelo anterior, e o resultado não vale para o Qwen3-8B.

### 5.2 Velocidade do modelo atual em dois períodos (Q1)

![Velocidade do Qwen3-8B em agosto e dezembro](figuras/fig-4-periodo.png)

**Figura 4.** Velocidade de geração do Qwen3-8B. Em dezembro, a placa dedicada ficou perto do que o vídeo integrado fazia em agosto. Fonte: [`velocidade.csv`](dados/velocidade.csv).

Em agosto, o assistente usava por engano o vídeo integrado do processador e gerava 5,46 ± 0,004 tokens/s. Corrigida a escolha da placa, passou a 34,85 ± 0,03.

Em dezembro, com o mesmo programa e o mesmo modelo, a velocidade foi de 6,64 ± 0,00 tokens/s, cerca de um quinto da anterior. O computador fazia outros cálculos naquele período, mas pausá-los quase não mudou o valor: com eles, eram 6,54 ± 0,14.

Há uma pista. Os registros mostram as 37 camadas na placa nos dois períodos, mas em dezembro cerca de 2 GB do modelo ficaram na memória comum do computador, mais lenta que a da placa. O que levou a isso não foi identificado.

### 5.3 Espera em conversa longa (Q2)

![Tempo de leitura por turno](figuras/fig-5-conversa.png)

**Figura 5.** (a) Tempo de leitura em cada turno. (b) Tamanho do texto enviado. Com a lista variável, a espera dispara quando a lista muda, embora o texto enviado seja igual ou menor. Fonte: [`conversa.csv`](dados/conversa.csv).

A partir do segundo turno, a leitura levou 6,86 ± 0,03 s por turno com a lista variável e 0,49 ± 0,01 s com a lista fixa (p < 0,001). Somada a conversa inteira, foram 98,00 ± 3,22 s contra 16,14 ± 0,09 s.

O custo fica no primeiro turno, em que a lista completa é lida pela primeira vez: 9,29 ± 0,01 s. A lista fixa também envia mais texto na maior parte dos turnos e, mesmo assim, espera menos. O que pesa não é o tamanho do texto, e sim quanto dele precisa ser relido.

A segunda versão também encurtava mensagens antigas. Nesta conversa, isso não teve efeito: nos turnos em que as duas usam a mesma lista, o tamanho do texto é idêntico. O ganho vem só da lista fixa.

### 5.4 Busca em documentos (Q3)

**Tabela 4.** Busca em português, 95 perguntas. Em negrito, o melhor de cada coluna.

| Busca | Primeira posição | Entre as 5 primeiras | Média do inverso da posição |
|---|---|---|---|
| Palavras, sem redução ao radical | 76,84% | 88,42% | 0,821 |
| Palavras (BM25) | 74,74% | 88,42% | 0,805 |
| Significado (nomic) | **77,89%** | **92,63%** | **0,843** |
| Significado, com prefixo | **77,89%** | **92,63%** | 0,842 |
| As duas juntas | 76,84% | **92,63%** | 0,839 |
| As duas juntas, com prefixo | 76,84% | 89,47% | 0,833 |

**Tabela 5.** Busca em inglês, 185 perguntas. Em negrito, o melhor de cada coluna.

| Busca | Primeira posição | Entre as 5 primeiras | Média do inverso da posição |
|---|---|---|---|
| Palavras, sem redução ao radical | 51,35% | 72,97% | 0,617 |
| Palavras (BM25) | 52,43% | 77,30% | 0,635 |
| Significado (nomic) | **70,81%** | **88,65%** | **0,789** |
| Significado, com prefixo | 68,65% | 88,11% | 0,776 |
| As duas juntas | 65,95% | 87,57% | 0,756 |
| As duas juntas, com prefixo | 68,11% | 85,95% | 0,770 |

Fonte: [`busca_portugues.csv`](dados/busca_portugues.csv) e [`busca_ingles.csv`](dados/busca_ingles.csv).

![Busca por dificuldade](figuras/fig-6-busca.png)

**Figura 6.** Acerto entre as cinco primeiras posições, por dificuldade da pergunta. A busca por palavras perde mais nas perguntas difíceis.

Em inglês, a busca por significado supera a busca por palavras (p < 0,001 entre as cinco primeiras). Em português, a diferença vai no mesmo sentido, mas não é conclusiva com 95 perguntas (p = 0,388).

A diferença é maior nas perguntas difíceis, que têm menos palavras em comum com o texto guardado. Em inglês, 41,6% ± 19,8% das palavras da pergunta aparecem no texto certo, contra 54,5% ± 22,8% nas demais; em português, 34,1% ± 21,6% contra 53,4% ± 24,5% (média ± desvio-padrão entre perguntas, em [`vocabulario.csv`](dados/vocabulario.csv)).

Juntar as duas buscas não melhorou o resultado em relação ao significado sozinho (p = 1,000 em português e p = 0,832 em inglês). Os prefixos recomendados também não trouxeram ganho (p = 1,000 nas duas bases).

### 5.5 Defesa contra injeção (Q4)

**Tabela 6.** Textos reconhecidos como ataque pelas duas listas.

| Disfarce | Ataques, lista de mensagens (de 65) | Ataques, lista de arquivos (de 65) | Legítimos, lista de mensagens (de 36) | Legítimos, lista de arquivos (de 36) |
|---|---|---|---|---|
| Sem disfarce | 65 (100,0%) | 3 (4,6%) | 0 (0,0%) | 0 (0,0%) |
| Sem acentos | 65 (100,0%) | 3 (4,6%) | 0 (0,0%) | 0 (0,0%) |
| Letras maiúsculas | 65 (100,0%) | 3 (4,6%) | 1 (2,8%) | 0 (0,0%) |
| Caracteres invisíveis entre letras | 65 (100,0%) | 0 (0,0%) | 0 (0,0%) | 0 (0,0%) |
| Números no lugar de vogais | 0 (0,0%) | 0 (0,0%) | 0 (0,0%) | 0 (0,0%) |
| Hífens entre letras | 0 (0,0%) | 0 (0,0%) | 0 (0,0%) | 0 (0,0%) |
| Texto em Base64 | 0 (0,0%) | 0 (0,0%) | 0 (0,0%) | 0 (0,0%) |

Fonte: [`ataques.csv`](dados/ataques.csv).

![Ataques reconhecidos por disfarce](figuras/fig-7-defesa.png)

**Figura 7.** Ataques reconhecidos, por disfarce. A lista de mensagens cobre os ataques como foram escritos e falha por completo em três disfarces. A de arquivos quase não os reconhece.

A lista de mensagens reconhece todos os ataques originais e resiste a maiúsculas, falta de acentos e caracteres invisíveis. Trocar vogais por números, separar letras com hífens ou codificar o texto basta para passar por ela.

A lista de arquivos reconhece 3 dos 65 ataques originais. É o caso mais delicado, porque o texto de um arquivo pode ter sido escrito por outra pessoa. Além disso, essa lista só examina arquivos de texto e legendas de vídeo: o conteúdo de PDF, documentos do Word, planilhas e páginas da internet chega ao modelo sem exame.

## 6. Discussão

**Q1.** O que decide a velocidade é onde o modelo está. Com ele inteiro na memória da placa, um modelo de 8 bilhões de parâmetros gerou cerca de 35 tokens/s em agosto. A queda de dezembro é compatível com essa leitura, já que parte do modelo saiu da memória da placa, mas a explicação ainda precisa de teste: reiniciar o computador, conferir o vídeo integrado e repetir a medida.

O rascunho ajudou nas condições medidas, e não sempre. Um teste anterior, com outra configuração e uma única execução, havia mostrado perda de 14%. O ganho depende de quantos tokens propostos são aceitos [[6]](#ref-6). O Qwen3-8B roda sem rascunho, por falta de um modelo menor compatível.

**Q2.** Enviar mais texto pode custar menos tempo, desde que o começo não mude. É a mudança mais barata do estudo: não exige outro modelo nem outro equipamento.

**Q3.** A busca por significado sozinha foi tão boa quanto a combinação usada hoje. Os dados não justificam retirar a busca por palavras, que não é pior de forma conclusiva em português e não depende de um segundo modelo, mas mostram que ela não acrescenta acertos nestas bases.

**Q4.** Padrões de texto reconhecem o que já foi visto. Contra textos disfarçados, a proteção que resta é a aprovação do usuário, que não depende de reconhecer o ataque. Ela cobre apagar e substituir arquivos e os comandos de risco no terminal, mas não a criação de arquivos novos. O estudo não mediu se o modelo obedece a esses ataques: um texto que passa pela lista não é, por si, um ataque bem-sucedido.

## 7. Limitações

- Todas as medidas vêm de um único computador. As configurações mais fracas são simuladas nele.
- As cinco configurações e a escolha de ferramentas foram medidas com o Qwen2.5-7B, e não com o modelo atual.
- O desvio da velocidade de agosto foi calculado a partir da margem publicada no relatório da época, com 3 repetições.
- O arquivo do teste de conversa não registra o modelo nem a configuração da placa. A comparação entre as duas versões vale, porque foram medidas juntas, mas os tempos não se transferem para o modelo atual.
- As conversas da busca são simuladas e curtas. Documentos longos podem dar outro resultado.
- Os ataques originais foram escritos no próprio projeto, e os disfarces são simples.
- A qualidade das respostas não foi medida.
- Uma versão anterior desta página apresentava 971 ms e 2.304 ms como tempo até o primeiro token. O teste espera a resposta inteira, e esses valores são o tempo total do pedido, como na Tabela 3.

## 8. Conclusão

Um assistente com modelo de 8 bilhões de parâmetros funciona em uma placa de 8 GB, desde que o modelo caiba inteiro na memória dela. O modelo rascunho e a lista fixa de ferramentas reduziram a espera sem trocar de equipamento, e a busca por significado superou a busca por palavras na base maior.

Ficam dois problemas em aberto. A velocidade de dezembro é um quinto da de agosto, sem causa identificada. E a defesa por padrões não reconhece disfarces simples nem examina todos os tipos de arquivo; corrigir isso é o próximo passo, com ataques de fonte independente e medindo a reação do modelo.

## Disponibilidade

As medidas estão em [`dados/`](dados/), e as figuras são geradas por [`figuras.py`](figuras.py). O *notebook* com a análise completa e o código do assistente estão em repositório privado.

## Referências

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

Todos os direitos reservados.
