[Artigo](../README.md) · [3. Sistema e dados](../README.md#sec-3) →

# 2. Fundamentação teórica

Este capítulo reúne os conceitos usados no artigo: a geração de texto e a memória da placa, a decodificação especulativa, o reaproveitamento de *cache*, a busca em documentos, a injeção de instruções e a comparação entre medidas.

## 2.1 Geração de texto e memória da placa

Um modelo de linguagem do tipo *Transformer* gera um *token* por vez, e cada token novo depende de todos os anteriores [[16]](../README.md#ref-16). O tempo de um pedido tem, por isso, duas partes: a leitura das instruções, em que muitos tokens são processados juntos, e a geração, em que eles saem um a um:

```math
t_{\text{total}} = t_{\text{leitura}} + \frac{n_{\text{gerados}}}{v_{\text{geração}}}
```

A velocidade de ponta a ponta divide os tokens gerados pelo tempo total. Ela é sempre menor que a de geração, e a diferença cresce quando a resposta é curta.

A cada token gerado, os pesos do modelo são lidos da memória. Se todos estão na memória da placa, a leitura é rápida. Se parte deles fica na memória comum do computador, cada token espera por ela, e uma fração pequena fora da placa já reduz muito a velocidade.

Para caber em 8 GB, os pesos são guardados com menos bits. Com 4 bits por peso, a perda de qualidade costuma ser pequena para o espaço que se economiza [[5]](../README.md#ref-5).

## 2.2 Decodificação especulativa

Na decodificação especulativa, um modelo pequeno propõe alguns tokens, e o modelo grande os confere de uma vez [[6]](../README.md#ref-6). Os aceitos são aproveitados; no primeiro recusado, o modelo grande assume. A regra de aceitação garante que o texto siga a distribuição do modelo grande.

Se cada token proposto é aceito com probabilidade α e são propostos γ por vez, o número esperado de tokens por passo do modelo grande é:

```math
E = \frac{1 - \alpha^{\gamma + 1}}{1 - \alpha}
```

O ganho depende, portanto, de quanto os dois modelos concordam e do custo do pequeno. Com pouca concordância, o método pode até atrasar.

## 2.3 Reaproveitamento de *cache*

Ao ler as instruções, o modelo calcula valores intermediários para cada token. Como cada um depende só dos anteriores, os valores do começo do texto continuam válidos enquanto o começo não mudar. O servidor os guarda e, no pedido seguinte, só processa o que vem depois da primeira diferença [[12]](../README.md#ref-12).

Em um assistente, o começo reúne as instruções e a lista de ferramentas, e a conversa vem depois. Uma mudança na lista invalida tudo o que a segue, inclusive a conversa inteira.

## 2.4 Busca em documentos

Um modelo pequeno guarda pouco conhecimento e nada sabe dos arquivos do usuário. A geração com busca procura trechos relacionados à pergunta e os entrega ao modelo com ela [[1]](../README.md#ref-1).

**Por palavras.** O BM25 soma, para cada termo da pergunta, um peso maior quando ele é raro no conjunto e quando se repete no documento, com desconto para documentos longos [[7]](../README.md#ref-7):

```math
s(q, d) = \sum_{t \in q \cap d} \ln\!\left(1 + \frac{N - n_t + 0{,}5}{n_t + 0{,}5}\right) \left(\frac{f_{t,d}\,(k_1 + 1)}{f_{t,d} + k_1\left(1 - b + b\,\frac{|d|}{\bar{d}}\right)} + \delta\right)
```

*N* é o número de documentos, *n* o dos que contêm o termo, *f* o número de vezes que ele aparece no documento, e as barras indicam o tamanho do documento e a média do conjunto. A parcela δ = 1 é a do BM25+, que evita que documentos longos sejam punidos demais [[17]](../README.md#ref-17). O assistente usa *k*₁ = 1,2 e *b* = 0,75. Reduzir as palavras ao radical faz "reunião" e "reuniões" contarem como o mesmo termo.

**Por significado.** Uma rede transforma cada texto em um vetor, de modo que textos de sentido parecido fiquem próximos, mesmo com palavras diferentes [[9]](../README.md#ref-9). A proximidade é o cosseno do ângulo entre os vetores da pergunta e do documento.

**As duas juntas.** As notas das duas buscas têm escalas diferentes. A fusão por posições evita o problema: cada documento soma o inverso da sua posição em cada lista, com uma constante *k* = 60 [[10]](../README.md#ref-10):

```math
\mathrm{RRF}(d) = \sum_{i} \frac{1}{k + r_i(d)}
```

## 2.5 Injeção de instruções

O modelo recebe em um só texto as regras do sistema, o pedido do usuário e o conteúdo dos arquivos. Não há separação rígida entre ordem e dado, e um arquivo pode trazer uma frase escrita para ser obedecida. É a injeção indireta de instruções [[11]](../README.md#ref-11).

Uma defesa simples é procurar frases típicas de ataque com padrões de texto. Ela é rápida e fácil de entender, mas só reconhece o que foi previsto. Textos codificados ou com letras trocadas mantêm o sentido para o modelo e escapam do padrão [[13]](../README.md#ref-13). Por isso, a defesa precisa também limitar o que o modelo pode fazer sem a aprovação do usuário.

## 2.6 Comparação entre medidas

Um mesmo teste repetido dá valores um pouco diferentes, por causa da temperatura da placa, de outros programas e do sorteio dos tokens. O desvio-padrão amostral entre repetições descreve essa variação. No quociente entre duas médias independentes, os desvios relativos se combinam:

```math
\frac{\sigma_r}{r} = \sqrt{\left(\frac{\sigma_a}{\bar{a}}\right)^2 + \left(\frac{\sigma_b}{\bar{b}}\right)^2}
```

O teste de Welch compara duas médias sem supor que as variações sejam iguais [[14]](../README.md#ref-14). Para duas buscas avaliadas nas mesmas perguntas, o teste de McNemar considera só aquelas em que uma acerta e a outra erra [[15]](../README.md#ref-15). Se as duas forem equivalentes, esses casos se dividem meio a meio.

---

[Artigo](../README.md) · [3. Sistema e dados](../README.md#sec-3) →
