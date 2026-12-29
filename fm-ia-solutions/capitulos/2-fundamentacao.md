[Artigo](../README.md) · [3. Sistema e dados](../README.md#sec-3) →

# 2. Fundamentação teórica

Este capítulo reúne os conceitos usados no artigo: a segurança em nível de linha, as funções com privilégio, a janela deslizante, a diferença entre código e instrução injetados e a comparação entre textos.

## 2.1 Segurança em nível de linha

Em um banco comum, a permissão vale para a tabela inteira: quem pode ler a tabela lê todas as linhas. Na segurança em nível de linha, cada tabela tem políticas, que são condições avaliadas para cada linha [[13]](../README.md#ref-13). Uma política típica compara o dono da linha com a identidade de quem pede.

Duas características do mecanismo importam aqui.

A primeira é que a política escolhe **linhas**, e não colunas. Permitir que a pessoa altere a própria linha permite alterar todos os campos dela, inclusive um que guarde o seu papel no sistema. Restringir colunas exige outro recurso, a permissão por coluna.

A segunda é que uma política pode consultar tabelas, e essas consultas também obedecem a políticas. Se a política de uma tabela consulta a própria tabela, forma-se um ciclo. O PostgreSQL detecta o ciclo e recusa o comando com erro.

Quando o navegador fala diretamente com o banco, como no Supabase [[3]](../README.md#ref-3), essas políticas são a única barreira. Uma verificação feita só no código do site pode ser contornada por quem envia o pedido sem passar por ele.

## 2.2 Menor privilégio e funções do banco

O princípio do menor privilégio pede que cada parte do sistema tenha só as permissões de que precisa [[8]](../README.md#ref-8). O mesmo trabalho propõe a recusa como padrão: o acesso é negado até que uma regra o conceda.

Algumas operações legítimas precisam de mais do que a pessoa pode ter. Gastar um crédito altera o saldo, mas a pessoa não deve poder escolher o saldo. A solução é uma função que roda com o privilégio de quem a criou e faz só aquela operação [[14]](../README.md#ref-14). Ela tem três cuidados: obter a identidade da sessão, e não de um parâmetro; fixar onde os nomes são procurados; e limitar quem pode chamá-la. Uma função que aceita o identificador do dono como parâmetro, sem conferir, permite agir em nome de outra pessoa.

## 2.3 Janela deslizante

Para limitar pedidos, guarda-se o instante de cada pedido aceito de um endereço. Um novo pedido no instante *t* é aceito se

```math
\#\{\, i : t - t_i < W \,\} < L
```

em que W é a duração da janela e L é o limite. Aqui, W é 60 segundos e L é 50. A janela acompanha o relógio, e por isso não há um instante em que a contagem volta a zero, como ocorreria se ela fosse feita por minuto fechado.

Com um ritmo constante acima do limite, a taxa aceita tende a L por janela. O pedido recusado recebe o código 429, que pode informar quanto esperar [[10]](../README.md#ref-10).

## 2.4 Código e instrução injetados

Um texto enviado por um visitante pode fazer mal de duas formas.

Na injeção de código, o texto contém HTML ou JavaScript e é executado pelo navegador de quem o vê. A defesa principal é tratar o texto como texto ao exibi-lo; retirar tags é uma camada a mais [[15]](../README.md#ref-15). O alvo tem uma sintaxe conhecida, e um filtro pode reconhecê-la.

Na injeção de instruções, o texto está em linguagem comum e tenta mudar o comportamento do modelo. O modelo recebe as regras do sistema e a mensagem do visitante no mesmo fluxo de texto, sem uma separação garantida entre as duas [[11]](../README.md#ref-11). Não há sintaxe a reconhecer. A recomendação é reduzir o que o modelo pode fazer, separar o conteúdo externo e exigir aprovação humana para ações de risco [[12]](../README.md#ref-12).

## 2.5 Semelhança entre textos

No modelo vetorial, cada texto vira um vetor com um peso por palavra. O peso TF-IDF cresce com a frequência da palavra no texto e diminui quando ela é comum em toda a coleção [[9]](../README.md#ref-9):

```math
w_{p,d} = (1 + \ln f_{p,d}) \left( \ln \frac{1 + N}{1 + n_p} + 1 \right)
```

em que f é o número de vezes que a palavra p aparece no texto d, N é o número de textos e n é o número de textos com a palavra. A semelhança entre dois textos é o cosseno entre os seus vetores:

```math
\cos(a, b) = \frac{a \cdot b}{\lVert a \rVert \, \lVert b \rVert}
```

Ela vai de 0, sem palavras em comum, a 1. Para procurar repetições, basta olhar, para cada texto, o seu vizinho mais próximo: um texto copiado teria semelhança próxima de 1.

---

[Artigo](../README.md) · [3. Sistema e dados](../README.md#sec-3) →
