🇧🇷 **Português**  ·  🇬🇧 [English](2-trabalhos-relacionados.en.md)

[Artigo](../README.md) · [3. Método](../README.md#sec-3) →

# 2. Trabalhos relacionados

**Orientação para o pouso.** Açıkmeşe e Ploen formularam a descida propulsada em Marte como programação convexa [[2]](../README.md#ref-2). A abordagem foi estendida para minimizar o erro de pouso [[3]](../README.md#ref-3) e para tratar limites não convexos do motor e da inclinação sem perda [[4]](../README.md#ref-4). O controle clássico deste trabalho não resolve otimização em voo; a comparação da seção 4 não se estende a esses métodos.

**Aprendizado por reforço no pouso.** Gaudet, Linares e Furfaro treinaram uma política para pouso planetário com seis graus de liberdade [[5]](../README.md#ref-5). Aqui o voo usa três graus, e as tarefas incluem alvos no ar e missões.

**Treino em muitos cenários.** Variar o simulador a cada voo é a ideia do *domain randomization*, proposto para levar redes da simulação ao mundo real [[6]](../README.md#ref-6). Escolher a ordem ou a frequência das tarefas é aprendizado por currículo [[7]](../README.md#ref-7), [[8]](../README.md#ref-8). Simular muitos agentes em paralelo encurta o treino de horas para minutos [[9]](../README.md#ref-9). Este trabalho combina as três técnicas, sem avaliar transferência para um veículo real.

**Neuroevolução.** Algoritmos genéticos podem treinar redes profundas em tarefas de reforço [[10]](../README.md#ref-10). Quatro dos modelos de referência deste trabalho foram obtidos assim.

**Avaliação.** Resultados de aprendizado por reforço variam muito com a semente e com detalhes de implementação [[11]](../README.md#ref-11), e poucas repetições pedem que a variação entre elas seja mostrada, além da média [[12]](../README.md#ref-12). O protocolo da [seção 3.7](../README.md#sec-3) segue essas recomendações.

---

[Artigo](../README.md) · [3. Método](../README.md#sec-3) →
