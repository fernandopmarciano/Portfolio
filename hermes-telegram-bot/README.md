# Hermes: assistente pessoal no Telegram com registro de gastos independente do modelo de linguagem

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Telegram](https://img.shields.io/badge/Telegram-Bot_API-26A5E4?logo=telegram&logoColor=white)](https://core.telegram.org/bots/api)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · dezembro de 2026

## Resumo

**Contexto.** Um assistente que envia toda mensagem a um modelo de linguagem para de funcionar quando o provedor do modelo falha. **Objetivo.** Descrever um assistente pessoal no Telegram em que o registro de gastos não depende do modelo. **Método.** As mensagens do tópico de gastos passam por um analisador escrito com expressões regulares antes de chegar ao modelo. O código e a configuração guardados foram lidos, e o analisador foi executado com oito frases. **Resultados.** Cinco das oito frases tiveram o tratamento correto. Um valor com ponto de milhar, uma quantidade e um horário foram registrados como gastos errados. **Conclusão.** A separação mantém o registro disponível sem o modelo, mas as regras escritas à mão erram em silêncio. O projeto está encerrado.

**Palavras-chave:** assistente pessoal; modelos de linguagem; expressões regulares; automação.

## 1. Introdução

O Hermes é um assistente pessoal usado em um grupo do Telegram, com um tópico para cada assunto. Ele registra gastos, resume a agenda e os e-mails, e acompanha repositórios de código. A base é o Hermes Agent [[1]](#ref-1), um agente de código aberto da Nous Research. Este projeto acrescentou o roteador de mensagens, o analisador de gastos, os relatórios e as funções próprias.

A pergunta que orienta o texto é quais funções continuam disponíveis quando o modelo de linguagem não responde, e a que custo.

## 2. Sistema

**Tabela 1.** Componentes.

| Função | Componente |
|---|---|
| Agente | Hermes Agent [[1]](#ref-1), em Python |
| Modelo principal | Gemini 2.5 Flash [[2]](#ref-2) |
| Modelo alternativo | Llama 3.3 70B, pelo serviço da Groq [[3]](#ref-3) |
| Mensagens | Telegram Bot API [[4]](#ref-4) |
| Agenda e e-mail | Google Calendar API [[5]](#ref-5) e Gmail API [[6]](#ref-6) |
| Gastos | SQLite |
| Ambiente | Ubuntu no Windows, pelo WSL |

![Caminho de uma mensagem no Hermes](figuras/fig-1-fluxo.png)

**Figura 1.** Caminho de uma mensagem. No tópico de gastos, o registro acontece antes do modelo, que só escreve a confirmação.

## 3. Método

### 3.1 Registro de gastos

O roteador identifica o tópico de cada mensagem. No tópico de gastos, o analisador procura um valor, escolhe uma categoria por palavras-chave e extrai a descrição. Há oito categorias, e uma nona, "outros", para o que não foi reconhecido. A categoria também pode ser escrita após uma vírgula.

Se há um valor, o gasto é gravado no banco, e o modelo recebe apenas a ordem de confirmar. Se não há, ou se a mensagem começa como uma pergunta, ela segue para o modelo.

### 3.2 Relatórios e tarefas agendadas

O relatório diário reúne agenda, e-mails e gastos em um programa que envia o texto diretamente ao Telegram, sem o modelo. O Telegram limita cada mensagem a 4.096 caracteres [[4]](#ref-4), e o programa divide o texto em partes de até 4.000.

**Tabela 2.** Tarefas agendadas no último registro da configuração, de maio de 2026.

| Tarefa | Horário | Situação |
|---|---|---|
| Relatório diário | 23h59 | Ligada |
| Dependências desatualizadas | 23h50 | Ligada |
| Resumo de e-mails | 23h30 | Ligada |
| *Pull requests* | 10h, 16h e 22h | Ligada |
| Resumo mensal | Dia 1, 8h | Ligada |
| Fechamento mensal dos gastos | Dia 1, 8h | Ligada |
| Auditoria de repositórios | A cada 2 horas | Desligada |
| Relatório da auditoria | 23h59 | Desligada |
| Monitor de orçamento | A cada 6 horas | Desligada |
| Resumo diário dos gastos | 23h59 | Desligada |

### 3.3 Verificação

O analisador foi executado sem gravar no banco, com oito frases: três do uso previsto e cinco escolhidas para testar os seus limites. É um teste de comportamento, e não uma estimativa da taxa de acerto. O resultado não varia entre execuções.

## 4. Resultados

**Tabela 3.** Resposta do analisador a cada frase.

| Mensagem | Resposta | Correta |
|---|---|---|
| gastei 50 no mercado | R$ 50,00, alimentação | Sim |
| uber 23,50 | R$ 23,50, transporte | Sim |
| pokehome 10,90, lazer | R$ 10,90, lazer | Sim |
| quanto gastei esse mes? | Enviada ao modelo | Sim |
| paguei cinquenta no mercado | Enviada ao modelo | Sim |
| aluguel 1.500,00 | R$ 500,00, moradia | Não |
| comprei 3 pizzas por 45 | R$ 3,00, alimentação | Não |
| reuniao as 15 amanha | R$ 15,00, outros | Não |

As frases simples são registradas sem o modelo. Os três erros têm a mesma origem: o analisador aceita o primeiro trecho que se parece com um valor. O ponto de milhar corta o número, a quantidade de itens vem antes do preço, e um horário também é um número.

## 5. Discussão

Quando o modelo não responde, o gasto já está gravado, e só a confirmação pode faltar. O relatório diário também não depende dele. As demais funções, como a conversa e o resumo de e-mails, param.

O custo aparece na Tabela 3. O modelo poderia entender "3 pizzas por 45", mas não chega a ler a frase com essa finalidade, porque o analisador já respondeu. A confirmação mostra o valor registrado, e cabe à pessoa perceber o engano. Pedir confirmação antes de gravar, quando a frase tem mais de um número, reduziria esse risco.

## 6. Limitações

- As oito frases não representam o uso real, e a taxa de acerto não foi medida.
- O tempo em que o serviço ficou no ar não foi medido.
- A situação das tarefas é a do último registro guardado, e não a de hoje.
- Uma versão anterior desta página informava 124 testes, 118 deles aprovados, 8 tarefas ativas e operação contínua. Os testes não foram encontrados nos repositórios do projeto, a configuração guardada tem 6 tarefas ligadas entre 10, e não há medida de operação contínua. Esses números foram retirados.
- Os erros da Tabela 3 não foram corrigidos, porque o projeto está encerrado.

## 7. Conclusão

Colocar regras simples antes do modelo de linguagem mantém o registro de gastos disponível durante falhas do provedor. As mesmas regras gravam valores errados quando a frase foge do formato previsto, e isso precisa de uma conferência que o projeto não tem.

## Disponibilidade

A figura é gerada por [`figuras.py`](figuras.py). O código está em repositório privado, porque inclui dados pessoais.

## Referências

1. <a id="ref-1"></a>Nous Research. *Hermes Agent*. [github.com](https://github.com/NousResearch/hermes-agent)
2. <a id="ref-2"></a>Google. *Gemini API: Models*. [ai.google.dev](https://ai.google.dev/gemini-api/docs/models)
3. <a id="ref-3"></a>Groq. *Supported Models*. [console.groq.com](https://console.groq.com/docs/models)
4. <a id="ref-4"></a>Telegram. *Telegram Bot API*. [core.telegram.org](https://core.telegram.org/bots/api#sendmessage)
5. <a id="ref-5"></a>Google. *Google Calendar API*. [developers.google.com](https://developers.google.com/workspace/calendar/api/guides/overview)
6. <a id="ref-6"></a>Google. *Gmail API*. [developers.google.com](https://developers.google.com/workspace/gmail/api/guides)

---

Todos os direitos reservados.
