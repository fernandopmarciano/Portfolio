🇧🇷 **Português**  ·  🇬🇧 [English](1-introducao.en.md)

[Artigo](../README.md) · [Capítulo 2](2-fisica-de-particulas.md) →

<a id="sec-1"></a>

# 1. Introdução

A geração de informações atinge níveis significativos nos dias de hoje, com volume crescente exponencial. Esse fenômeno, impulsionado pela proliferação de dispositivos conectados e pelos contínuos avanços tecnológicos, caracteriza o contexto atual de aquisição e utilização de informações. A geração massiva de dados, oriunda de uma miríade de canais e de fontes diversas, coloca em evidência um desafio: Big Data. Como extrair conhecimento significativo e relevante em meio a essa abundância de informações? A complexidade desse problema demanda não apenas capacidades tecnológicas avançadas, mas também abordagens estratégicas que assegurem a aquisição, processamento e interpretação dos dados de maneira eficiente.

O conceito de Big Data refere-se a conjuntos de dados tão extensos e complexos que se tornam difíceis de serem processados e analisados utilizando métodos tradicionais de gerenciamento de banco de dados ou ferramentas de processamento. Nesse contexto, torna-se essencial o desenvolvimento de mecanismos robustos de filtragem e análise para extrair algo construtivo desses dados, de forma eficiente, permitindo assim a identificação e extração de informações relevantes, descartando ruídos e dados irrelevantes, como *outliers*.

A eficácia das análises em cenários de Big Data está intrinsecamente ligada à qualidade e à estrutura dos dados. Um banco de dados eficaz deve conter informações específicas e relevantes para cada tipo de trabalho. A escolha do banco de dados apropriado é crucial para garantir que as análises sejam conduzidas de maneira eficiente. Por exemplo, se o objetivo é obter a maior quantidade de informações possível, é necessário utilizar um banco de dados robusto que contenha uma vasta quantidade de dados, incluindo sinais e ruídos, aproximando a distribuição local da global. Isso permite uma análise abrangente e a descoberta de padrões ou tendências que podem não ser imediatamente evidentes. No entanto, para problemas mais específicos, onde a precisão e a clareza dos dados são fundamentais, é essencial o uso de dados mais puros. Isso significa que os dados devem ser cuidadosamente filtrados e processados para remover ruídos, *outliers* e irrelevâncias, mantendo apenas informações importantes para a finalidade da análise.

Os desafios associados a esses problemas não se limitam apenas à análise e armazenamento, mas também à filtragem eficiente dos dados em tempo real ou de forma online. A filtragem online representa um processo contínuo e dinâmico de seleção de dados à medida que são gerados. Este processo é crucial para assegurar que somente dados relevantes sejam considerados para análise subsequente, especialmente em contextos onde decisões rápidas são necessárias.

A utilização de filtros online efetivos exige a combinação de tecnologias diversas e, em alguns casos, técnicas de inteligência artificial desempenham um papel central, permitindo a detecção automática de padrões, a identificação de *outliers* e a eliminação de ruídos. Esses algoritmos são treinados para reconhecer dados significativos dentro de um contexto específico, diferenciando-os daqueles que não agregam valor ou que podem potencialmente distorcer os resultados da análise.

Portanto, a seleção e a estruturação adequadas do banco de dados são fundamentais para a realização de análises eficazes. A utilização de bancos de dados robustos e específicos, ajustados às necessidades particulares de cada pesquisa ou aplicação, garante que o conhecimento extraído seja tanto significativo quanto relevante.

<a id="sec-1-1"></a>

## 1.1 Motivação

O experimento ATLAS [[18]](../README.md#ref-18) no *Conseil Européen pour la Recherche Nucléaire* (CERN) [[19]](../README.md#ref-19) é um exemplo prático dessa problemática, enfrentando a geração massiva de dados provenientes de inúmeros canais de leitura em seus subdetectores. O ATLAS, um experimento de propósito geral, é o maior detector de partículas do mundo, coletando informações de eventos subatômicos com o objetivo de explorar fenômenos físicos raros, como a produção do bóson de Higgs e outras partículas fundamentais. Localizado no *Large Hadron Collider* (LHC) [[20]](../README.md#ref-20) no CERN, em Genebra, Suíça, o ATLAS é um exemplo da problemática enfrentada na análise de grandes volumes de dados.

O LHC teve seu primeiro período de tomada de dados (*Run 1*) [[20]](../README.md#ref-20) entre 2009 e 2013, com feixes de prótons a 3,5 TeV ou 4 TeV de energia, resultando em colisões com 7 TeV ou 8 TeV de energia de centro de massa[^1]. O segundo período de tomada de dados(*Run 2*) [[21]](../README.md#ref-21) iniciou em 2015 e terminou em 2018, com feixes de prótons a 6,5 TeV de energia, totalizando 13 TeV de energia de centro de massa na colisão próton-próton. O terceiro período de tomada de dados (*Run 3*) [[22]](../README.md#ref-22) está em curso com energia de centro de massa de 13,6 TeV de energia. A projeção é que a energia aumente ainda mais para o *Run 4*, chegando a uma energia de centro de massa de 14 TeV nas colisões próton-próton.

O ATLAS [[23]](../README.md#ref-23), [[24]](../README.md#ref-24) é dividido em três principais componentes: detector interno, sistema de calorimetria e espectrômetro de múons. Ele conta com milhares de canais que captam sinais a uma taxa de ~70 TB/s, impossíveis de serem processados por qualquer computador. Para não perder a informação de eventos raros, é necessário um sistema de filtragem robusto, capaz de suprir as demandas impostas. O sistema de filtragem do ATLAS é dividido em dois níveis, *Level-1 Trigger System* (L1) e o *High Level Trigger* (HLT), que reduzem a taxa de dados para uma quantidade possível de ser analisada.

O primeiro nível de filtragem, L1, é implementado em hardware e tem como um dos objetivos criar regiões de interesse (RoI) a partir das informações obtidas do sistema de calorimetria (calorímetro) e outras regiões do detector. O segundo nível de filtragem, HLT, é implementado em software e utiliza as informações obtidas do primeiro nível, em conjunto com outras informações do calorímetro, para decidir quais eventos devem ser mantidos ou descartados. O L1 é considerado um filtro rápido, necessário para baixar a taxa de eventos a um nível que o HLT consiga processar, sendo este último um filtro mais preciso. O HLT utiliza a informação anelada da calorimetria, representando toda a informação através de 100 anéis, construídos por um ensemble de redes neurais[^2] especialistas, baseadas em características do detector, como sua granularidade.

A magnitude e a complexidade dos dados gerados pelo ATLAS exigem uma abordagem de análise multidimensional, que explora simultaneamente várias variáveis físicas de um evento. As diversas variáveis e suas interações precisam ser consideradas para obter uma compreensão completa dos eventos registrados. O maior desafio enfrentado no ATLAS é a detecção e estudo de eventos muito raros. Como não se tem o rótulo se a partícula detectada é, por exemplo, um elétron, a natureza não supervisionada desse problema complica ainda mais o processo de análise. Sem rótulos, técnicas tradicionais de aprendizado supervisionado não podem ser aplicadas diretamente, exigindo o desenvolvimento de métodos inovadores e adaptativos para a classificação e interpretação dos dados.

Para que métodos de aprendizado de máquina sejam eficazes na classificação de partículas no ATLAS, a qualidade dos dados de treinamento é crucial. A performance de métodos supervisionados depende significativamente da natureza dos dados utilizados durante o treinamento. Uma base de dados rica em verdadeiros positivos e verdadeiros negativos, onde são amostras corretamente classificadas, tende a proporcionar resultados superiores em comparação a uma base de dados contaminada com muitos falsos positivos e falsos negativos, que são amostras classificadas de forma errada. Dados de treinamento bem rotulados permitem que o modelo aprenda com maior precisão as características distintivas dos eventos que se deseja identificar. Em um cenário ideal, o conjunto de treinamento incluiria uma grande quantidade de exemplos verdadeiramente representativos das classes de interesse.

Como no ATLAS é impossível uma rotulagem manual, devido ao grande volume de dados, a classificação das partículas atualmente depende de quatro pontos de operação que variam em seus níveis de pureza: *Tight*, *Medium*, *Loose* e *Very Loose*. O *Tight* é uma classificação com critérios restritivos mais rigorosos, resultando em menos amostras classificadas como elétrons, enquanto *Very Loose* incorpora critérios menos restritivos, incorporando mais partículas sendo classificadas como elétrons. Assim, esses critérios podem atender às mais diversas demandas do ATLAS, onde os pesquisadores enfrentam o desafio de obter bancos de dados que sejam cada vez mais robustos e, ao mesmo tempo, tenham uma “pureza” elevada.

O *NeuralRinger* [[25]](../README.md#ref-25), inicialmente proposto na década de 90, é um algoritmo desenvolvido na COPPE/UFRJ e solucionou o problema de empilhamento de dados criado com o aumento da taxa de colisões no detector. É utilizado tanto para o cálculo e construção de anéis concêntricos de energia no L1 quanto para criar um filtro online no HLT, utilizando a informação anelada, oriunda da calorimetria e do L1, para reduzir ainda mais os eventos a serem processados para análise posterior.

No Detector do ATLAS, o *NeuralRinger* atualmente está em funcionamento apenas na região do Barril em $`\lvert\eta\rvert \lt 2\text{,}5`$, por isso, há aqui uma boa oportunidade para estender essa implementação para a região vizinha, onde o *NeuralRinger* não é aplicado atualmente. Existem outros estudos [[4]](../README.md#ref-4), [[2]](../README.md#ref-2) aplicados a essa região no ATLAS, que devem ser considerados para este trabalho.

<a id="sec-1-2"></a>

## 1.2 Objetivo

O objetivo deste trabalho é criar um sistema de filtragem de elétrons no experimento ATLAS, na região frontal, onde regiões de interesse (RoI) ainda não foram definidas no *NeuralRinger*. Para isso, será feita uma emulação do *NeuralRinger* nessa região, utilizando a resolução de energia e granularidade da região central do detector (Barril), mas mantendo as características da região frontal, tais como não possuir detector de traços e a terceira camada do calorímetro eletromagnético. Para isso, serão removidos os anéis referentes a essa região e será aplicada uma abordagem semi-supervisionada, onde serão utilizadas tanto técnicas não supervisionadas para se obter um rótulo sobre os dados de colisão, registrados em 2017 e 2018. Quando forem utilizadas as técnicas supervisionadas, os rótulos obtidos do treinamento não supervisionado serão aplicados a algoritmos de clusterização, que classificarão se uma partícula não aprovada em um dado ponto de operação, pelo treinamento não supervisionado, pode ou não ser incorporada àquele ponto que anteriormente não pertencia. Com isso, haverá um ponto de operação intermediário, nomeado *Medium+*, possuindo a mesma pureza do *Medium* mas com uma quantidade maior de registros. Incorporando mais dados para treinamento e utilizando esse mesmo ponto de operação para refazer o treinamento supervisionado, será possível melhorar o resultado de classificação para a região frontal e avaliar a eficiência desse método quando aplicado a diferentes faixas de energia.

<a id="sec-1-3"></a>

## 1.3 Organização da Dissertação

Esta dissertação está estruturada em sete capítulos, organizados de forma a apresentar progressivamente o contexto. A seguir, apresenta-se um resumo da estrutura do trabalho.

O [Capítulo 2](2-fisica-de-particulas.md#sec-2) trata da fundamentação teórica necessária para a compreensão do estudo. São abordados conceitos fundamentais da física de partículas, incluindo o Modelo Padrão, os processos físicos de interesse[^3] e a descrição de aceleradores e detectores de partículas.

O [Capítulo 3](3-cern-lhc-atlas.md#sec-3) introduz o experimento ATLAS, descrevendo o Grande Colisor de Hádrons (LHC) e a estrutura do detector. São apresentados os principais subsistemas do experimento e a organização do sistema de coordenadas utilizado.

O [Capítulo 4](4-identificacao-de-eletrons.md#sec-4) é dedicado ao sistema de identificação e filtragem de elétrons do ATLAS. Nele, são descritos os diferentes níveis de filtragem, incluindo o primeiro nível (L1) e o Filtro de Alto Nível (HLT). Além disso, são apresentados os métodos de reconstrução e identificação de elétrons, bem como os critérios utilizados para discriminar elétrons de outros tipos de partículas.

O [Capítulo 5](../README.md#sec-5) detalha o método adotado para esse estudo. São descritos os métodos para o paradigma semi-supervisionado, a seleção das amostras, o pré-processamento dos dados e os modelos utilizados.

O [Capítulo 6](../README.md#sec-6) apresenta os resultados obtidos a partir da aplicação dos métodos descritos no capítulo anterior.

Por fim, o [Capítulo 7](../README.md#sec-7) traz as conclusões do estudo, destacando as contribuições do trabalho e apontando possíveis direções para pesquisas futuras.

[^1]: A energia de centro de massa é a energia total disponível no referencial onde o momento total do sistema é zero, sendo crucial para determinar a energia efetiva em colisões de partículas.

[^2]: *Ensemble* de redes neurais é uma técnica de aprendizado de máquina que combina múltiplas redes neurais treinadas de forma independente para melhorar a performance.

[^3]: Processos de Drell-Yan, interações $`\gamma\gamma`$, decaimentos $`pp \rightarrow WW(ZZ)`$, $`pp \rightarrow \tau^+ \tau^-`$, entre outros. Serão retratados no [capítulo 2](2-fisica-de-particulas.md#sec-2).

---

[Artigo](../README.md) · [Capítulo 2](2-fisica-de-particulas.md) →
