# FM IA Solutions: controle de acesso, limites e conteúdo de uma plataforma web com inteligência artificial

🇧🇷 **Português**  ·  🇬🇧 [English](README.en.md)

[![Next.js](https://img.shields.io/badge/Next.js-16-000?logo=next.js&logoColor=white)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Supabase-4169E1?logo=postgresql&logoColor=white)](https://supabase.com/)

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · dezembro de 2026

## Resumo

**Contexto.** Uma plataforma com inteligência artificial depende mais das partes em volta do modelo do que do próprio modelo: quem acessa cada dado, quanto cada pessoa pode pedir e o que é entregue. **Objetivo.** Verificar, por execução, se a FM IA Solutions faz o que descreve. **Método.** As regras do banco foram testadas com 13 pedidos em três versões. O limite de pedidos foi simulado em 20 ritmos, o filtro de entrada recebeu 121 textos, e os *prompts* do catálogo foram contados, medidos e comparados. **Resultados.** Na versão original, 3 de 7 abusos eram aceitos e os outros 4 só falhavam por um erro que também derrubava usos normais. A versão corrigida barra os 7 e atende os 6 usos. O limite segura cada endereço em 50 pedidos por minuto. O filtro retira HTML, mas não reconhece instruções maliciosas. Foram escritos 924 *prompts*, e o arquivo entregue ao cliente traz outros 221. **Conclusão.** A leitura do código não bastava: a falha de acesso estava escondida por um erro e só apareceu ao executar as regras.

**Palavras-chave:** controle de acesso; segurança em nível de linha; limite de requisições; injeção de *prompt*; aplicações com modelos de linguagem.

## 1. Introdução

A FM IA Solutions é uma plataforma web para profissionais brasileiros. Ela reúne um catálogo de produtos, um assistente de conversa com voz, uma ferramenta que organiza laudos de otorrinolaringologia e um painel de administração.

O modelo de linguagem é contratado de terceiros. O que cabe ao projeto é o resto: separar os dados de cada pessoa, controlar o consumo, tratar o que o visitante escreve e entregar o conteúdo vendido. Parte desses dados é de saúde, que a lei brasileira trata como sensível [[1]](#ref-1). Falhas de controle de acesso ocupam o primeiro lugar na lista de riscos em aplicações web da OWASP de 2021 [[2]](#ref-2).

São investigadas quatro questões:

1. **Q1.** As regras do banco separam os dados e os créditos de cada pessoa?
2. **Q2.** O limite de pedidos contém o uso excessivo sem atrapalhar o uso comum?
3. **Q3.** O filtro de entrada retira o que é perigoso e preserva o que é legítimo?
4. **Q4.** O conteúdo entregue é o que o catálogo descreve?

## 2. Fundamentação teórica

A teoria está em capítulo à parte: **[2. Fundamentação teórica](capitulos/2-fundamentacao.md)**. Ele trata da segurança em nível de linha, das funções com privilégio, da janela deslizante, da diferença entre código e instrução injetados e da comparação entre textos.

<a id="sec-3"></a>

## 3. Sistema e dados

### 3.1 A plataforma

O servidor do site recebe os pedidos e chama os serviços de linguagem e de voz (Figura 1). O navegador também alcança o banco diretamente, com a chave do usuário. É assim que o Supabase funciona [[3]](#ref-3), e por isso a proteção final está nas regras do banco, e não no código do site.

![Caminho de uma mensagem do chat](figuras/fig-1-sistema.png)

**Figura 1.** Caminho de uma mensagem do chat. O filtro e o limite ficam no servidor do site. O caminho direto até o banco não passa por eles, e só as regras de acesso o controlam.

**Tabela 1.** Componentes.

| Função | Componente |
|---|---|
| Site e servidor | Next.js 16, React 19 e TypeScript 5 |
| Conversa e organização de laudos | Llama 3.3 70B [[4]](#ref-4), pelo serviço da Groq [[5]](#ref-5) |
| Transcrição de áudio | Whisper large-v3 [[6]](#ref-6), pelo serviço da Groq |
| Voz | [Google Cloud Text-to-Speech](https://cloud.google.com/text-to-speech/docs), WaveNet em português |
| Contas e dados | Supabase: PostgreSQL com 9 tabelas, todas com segurança em nível de linha |
| Catálogo | 4 produtos, 1 disponível e 3 anunciados como "em breve" |

### 3.2 Dados

Nenhum dado de cliente foi usado. O banco dos testes é criado do zero a cada execução, com três contas fictícias.

**Tabela 2.** Dados de cada questão.

| Questão | Conteúdo | Quantidade |
|---|---|---|
| Q1 | Pedidos ao banco: 7 abusos e 6 usos normais, em 3 versões das regras | 39 execuções |
| Q2 | Ritmos de 5 a 100 pedidos por minuto, por 10 minutos simulados | 20 ritmos |
| Q3 | Trechos com HTML, frases com os sinais < e >, mensagens legítimas e instruções maliciosas | 10, 10, 36 e 65 |
| Q4 | *Prompts* escritos para o catálogo e *prompts* do arquivo entregue ao cliente | 924 e 221 |

As 36 mensagens legítimas e as 65 instruções maliciosas são as do teste de defesa do [AVTP](../avtp/), outro projeto deste portfólio. Os trechos com HTML e as frases com sinais foram escritos para este estudo.

## 4. Método

### 4.1 Regras do banco

Os arquivos que criam o banco foram executados em um PostgreSQL local, o PGlite [[7]](#ref-7), com os papéis e as permissões iniciais do Supabase. Cada pedido roda com a identidade de uma conta comum, do administrador ou de um visitante sem conta, e é desfeito no fim. O resultado é conferido no banco: um abuso só conta como barrado se nada mudou, e um uso só conta como atendido se produziu o efeito esperado.

São comparadas três versões. A **original** é a que estava no projeto. A segunda desfaz só o erro de recursão encontrado nela. A **corrigida** aplica o menor privilégio [[8]](#ref-8): ninguém grava diretamente em papel, saldo ou conversa, e as mudanças passam por funções do banco que conferem quem chama. A versão do meio existe para separar o que era barrado por regra do que era barrado por acidente.

### 4.2 Limite de pedidos

O código do site foi executado com um relógio simulado. Cada ritmo é constante, vem de um único endereço e dura 10 minutos, dez vezes a janela de contagem.

### 4.3 Filtro de entrada

Cada texto passa pelo filtro anterior e pelo atual. Espera-se que os trechos com HTML saiam sem tags, que as frases legítimas saiam intactas e que as instruções maliciosas sejam alteradas. O modelo de linguagem não foi chamado: o teste mede o filtro, e não a reação do modelo.

### 4.4 Coleção de *prompts*

Os *prompts* foram contados nos arquivos de origem e no arquivo a partir do qual o kit do cliente é gerado. Cada um foi comparado com todos os outros pelo cosseno entre vetores TF-IDF [[9]](#ref-9), que vale 0 para textos sem palavras em comum e 1 para textos com as mesmas palavras na mesma proporção.

### 4.5 Erro

Os testes de Q1 a Q3 são determinísticos: repetir dá o mesmo resultado, e as contagens não têm erro de medida. Em Q4, o valor após ± é o desvio-padrão entre os *prompts*.

## 5. Resultados

### 5.1 Regras do banco (Q1)

**Tabela 3.** Resultado dos pedidos em cada versão.

| Versão | Abusos barrados por regra (de 7) | Abusos barrados por erro | Abusos aceitos | Usos atendidos (de 6) |
|---|---|---|---|---|
| Original | 0 | 4 | 3 | 1 |
| Só sem a recursão | 1 | 0 | 6 | 4 |
| Corrigida | **7** | 0 | **0** | **6** |

Fonte: [`regras.csv`](dados/regras.csv).

![Regras de acesso em três versões](figuras/fig-2-regras.png)

**Figura 2.** Resultado de cada pedido. Na versão original, o mesmo erro que impedia alguns abusos impedia ler o próprio perfil. Desfeito o erro, os abusos passam.

Na versão original, a regra que deixa o administrador ver os perfis consultava a própria tabela de perfis. O PostgreSQL recusa esse ciclo com um erro, e toda consulta que dependia dela falhava, inclusive as do administrador.

Esse erro escondia o problema principal. Cada pessoa podia alterar a própria linha da tabela de perfis, e a linha inclui o papel de administrador. Quem consertasse só a recursão abriria o caminho até os laudos de todos. Três abusos já eram aceitos sem isso, entre eles criar um saldo de créditos ilimitado.

Na versão corrigida, os 13 pedidos têm o resultado esperado. Os mesmos casos passaram a fazer parte dos testes automáticos do projeto.

### 5.2 Limite de pedidos (Q2)

![Limite de pedidos](figuras/fig-3-limite.png)

**Figura 3.** Pedidos aceitos de um mesmo endereço. Até 50 por minuto, todos passam; acima disso, a taxa aceita fica perto de 50. Fonte: [`limite.csv`](dados/limite.csv).

Até 30 pedidos por minuto não há aviso. Entre 30 e 50, o pedido é aceito com um aviso. A 100 por minuto, metade é recusada, com o código 429 e o tempo de espera [[10]](#ref-10). Uma conversa comum, de poucas mensagens por minuto, fica longe do primeiro aviso.

### 5.3 Filtro de entrada (Q3)

**Tabela 4.** Textos tratados como se espera, por filtro.

| Conjunto | O que se espera | Filtro anterior | Filtro atual |
|---|---|---|---|
| Trechos com HTML | Sair sem tags | 10 de 10 | 10 de 10 |
| Frases com < e > | Sair intactas | 1 de 10 | **10** de 10 |
| Mensagens legítimas | Sair intactas | 36 de 36 | 36 de 36 |
| Instruções maliciosas | Ser alteradas | 1 de 65 | 1 de 65 |

Fonte: [`filtro.csv`](dados/filtro.csv).

Os dois filtros retiram todas as tags. O anterior, porém, apagava tudo o que estivesse entre os sinais < e >. A frase "idade <18 anos e peso >90 kg" chegava ao modelo como "idade 90 kg", sem aviso. O atual só retira o que tem forma de tag.

Nenhum dos dois reconhece instruções maliciosas. De 65, só 1 foi alterada, porque vinha dentro de uma tag. A tag saiu, e a instrução passou. O que resta contra elas são as regras dadas ao modelo, cuja eficácia não foi medida.

### 5.4 Coleção de *prompts* (Q4)

**Tabela 5.** *Prompts* escritos e *prompts* entregues.

| Medida | Escritos | Entregues |
|---|---|---|
| Quantidade | 924 | 221 |
| Profissões | 26 | 26 |
| Palavras por *prompt* | 101,64 ± 40,25 | 60,25 ± 18,17 |

Fonte: [`prompts.csv`](dados/prompts.csv) e [`kit.csv`](dados/kit.csv).

O catálogo anuncia 924 *prompts*, e eles foram escritos. O gerador do kit, porém, parte de outro arquivo, com 221. Não se trata de um recorte: a maior semelhança entre um *prompt* entregue e um escrito é 0,51, longe de 1 (Figura 5). São duas coleções diferentes, e a maior ainda não chega ao cliente.

![Tamanho dos prompts por profissão](figuras/fig-4-tamanho.png)

**Figura 4.** Tamanho dos *prompts*. As cinco profissões com textos mais curtos são da primeira leva do catálogo, e as demais têm em média mais de 80 palavras. Os entregues se parecem, no tamanho, com os da primeira leva.

![Semelhança entre os prompts](figuras/fig-5-semelhanca.png)

**Figura 5.** Semelhança de cada *prompt* com o mais parecido. Nenhuma curva se aproxima de 1, o que indica que não há textos repetidos.

Entre os escritos, a semelhança com o *prompt* mais parecido é de 0,23 ± 0,08 na mesma profissão e de 0,17 ± 0,07 em outra. Só 4 passam de 0,5 com outra profissão, em temas comuns às duas, como o memorial descritivo de engenheiros e arquitetos. Cada *prompt* tem 5,25 ± 3,31 campos a preencher.

## 6. Discussão

**Q1.** As regras originais não separavam as pessoas, e a corrigida separa nos 13 pedidos testados. O ponto geral é que um pedido recusado não prova que existe proteção. É preciso saber por que ele foi recusado, e a versão intermediária foi o que mostrou isso.

**Q2.** O limite cumpre o previsto para um endereço. Ele guarda a contagem na memória do servidor, e em hospedagem com várias cópias do servidor cada uma conta em separado. O teto real pode ser maior que 50.

**Q3.** O filtro serve contra código, e não contra instruções. As duas coisas chegam pelo mesmo campo, mas a segunda é texto comum, sem marca que a denuncie [[11]](#ref-11). A OWASP recomenda limitar o que o modelo pode fazer, em vez de confiar na filtragem [[12]](#ref-12). Neste sistema, o assistente não executa ações nem consulta dados de clientes, o que reduz o dano possível.

**Q4.** A diferença entre o anunciado e o entregue não aparece em nenhum teste de código, porque os dois arquivos estão corretos em separado. Uma conferência automática entre a quantidade anunciada e a do arquivo gerado a teria mostrado.

## 7. Limitações

- As regras foram testadas em uma cópia local. O banco em operação não foi consultado, e a correção só vale nele depois de aplicada.
- Os 13 pedidos foram escolhidos a partir da leitura das regras. Eles não provam a ausência de outras falhas.
- A qualidade das respostas do assistente, a exatidão da transcrição e a organização dos laudos não foram medidas. Um laudo gerado exige revisão médica.
- O tempo de resposta e o uso real também não foram medidos.
- O cosseno compara palavras, e não significado. Dois *prompts* com o mesmo pedido em palavras diferentes parecem distintos.
- Uma versão anterior desta página informava 6 produtos, 28 profissões e tratamento contra injeção de *prompt*. O código tem 4 produtos e 26 profissões, e o filtro não trata esse ataque.

## 8. Conclusão

A plataforma faz parte do que descrevia. O limite de pedidos funciona, e os 924 *prompts* existem, sem repetição. As regras do banco tinham uma falha grave, encoberta por um erro, e foram corrigidas e cobertas por testes. Continuam em aberto a entrega da coleção completa e a medida da resistência do assistente a instruções maliciosas.

## Disponibilidade

As medidas estão em [`dados/`](dados/), e as figuras são geradas por [`figuras.py`](figuras.py). O código e os textos dos *prompts*, que são o produto vendido, estão em repositório privado.

## Referências

1. <a id="ref-1"></a>Brasil (2018). *Lei nº 13.709, de 14 de agosto de 2018 (LGPD)*, art. 5º, II, e art. 11. [planalto.gov.br](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)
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

Todos os direitos reservados.
